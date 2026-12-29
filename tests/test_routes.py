import json
import re

from app.plan import QUESTIONS

GOAL = {"who": "me", "when_kind": "whenever", "points": 3}


def send(client, path, **body):
    return client.post(f"/api{path}", json=body)


def state(client):
    return client.get("/api/state").json


def answer(client, text, question="health", **form):
    return send(client, f"/answer/{question}", **GOAL | {"text": text} | form)


def finish(client):
    for q in QUESTIONS:
        send(client, f"/answer/{q.key}/next")


def goal_id(conn, text):
    return conn.execute("SELECT id FROM goals WHERE text = ?", (text,)).fetchone()[0]


def texts(goals):
    return [x["text"] for x in goals]


def every_url(app, method, ids):
    """Every address in the app, with every question and goal id filled in."""
    for rule in app.url_map.iter_rules():
        if method not in rule.methods or rule.endpoint in ("static", "favicon"):
            continue
        for key in [q.key for q in QUESTIONS] if "<key>" in rule.rule else [""]:
            for i in ids if "<int:goal_id>" in rule.rule else [0]:
                path = rule.rule.replace("<key>", key).replace("<int:goal_id>", str(i))
                yield path.replace("<token>", "guess")


def test_nothing_sends_the_others_answers_before_both_finish(app, conn, alex, sam):
    answer(alex, "Secret run")
    answer(alex, "Secret trip", "travel", who="together")
    send(alex, "/answer/each-other", text="Secret favour")
    finish(alex)
    ids = [r[0] for r in conn.execute("SELECT id FROM goals")]
    assert len(ids) == 3
    urls = list(every_url(app, "GET", ids))
    assert "/api/state" in urls and len(urls) > 20
    for url in urls:
        assert "Secret" not in sam.get(url, follow_redirects=True).text, url
    body = {"points": 3, "vote": "in", "mine": 0, "status": "done", "choice": "in", "text": "x"}
    for url in every_url(app, "POST", ids):
        if url.startswith("/api/") and url not in ("/api/reopen",) and "/next" not in url:
            assert "Secret" not in sam.post(url, json=body).text, url


def test_from_first_answer_to_the_plan(conn, alex, sam):
    answer(alex, "Run a 10k", when_kind="by", by_month=6, points=4)
    answer(alex, "Japan", "travel", who="together", points=5)
    answer(sam, "Swim", when_kind="often", often_n=1, often_unit="week", points=5)
    send(sam, "/answer/each-other", text="Cook on Tuesdays")
    finish(alex)
    assert state(alex)["step"] == ["waiting", None]
    finish(sam)

    run, japan, swim = (goal_id(conn, t) for t in ("Run a 10k", "Japan", "Swim"))
    seen = state(alex)
    assert seen["step"] == ["swap", "health"]
    assert (seen["theirs"][0]["text"], seen["theirs"][0]["when"]) == ("Swim", "Once a week")
    assert seen["theirs"][0]["points_author"] is None
    seen = send(alex, f"/rate/{swim}", points=5).json
    assert (seen["theirs"][0]["points_author"], seen["theirs"][0]["total"]) == (5, 10)
    send(alex, f"/comment/{swim}", comment="Go on")
    assert state(sam)["mine"][0]["comment"] == "Go on"

    assert send(sam, f"/rate/{run}", points=2).json["step"] == ["imin", japan]
    seen = send(sam, f"/vote/{japan}", vote="in", points=4).json
    assert seen["ideas"][0]["total"] == 9

    assert texts(state(alex)["help"]) == ["Cook on Tuesdays"]
    send(alex, "/promises", promises={str(swim): "drive us there"})
    send(sam, "/promises", promises={})
    send(sam, "/settle", **{f"month-{japan}": 10})

    for client in (alex, sam):
        seen = state(client)
        assert seen["step"] == ["plan", None]
        assert [(x["text"], x["when"]) for x in seen["ours"]] == [("Japan", "By October")]
    assert state(sam)["mine"][0]["promise"] == "drive us there"

    markdown = alex.get("/plan.md")
    assert markdown.mimetype == "text/markdown"
    assert "- Japan (By October, 9 points)" in markdown.text
    assert "  - Alex promises to: drive us there" in markdown.text
    assert "Japan" in alex.get("/plan/print").text


def test_the_page_carries_its_state_safely(alex):
    answer(alex, "</script><script>alert(1)</script>")
    page = alex.get("/answer/health").text
    assert "<script>alert(1)" not in page
    embedded = re.search(r'<script type="application/json" id="state">(.*?)</script>', page, re.S)
    assert texts(json.loads(embedded[1])["answers"]) == ["</script><script>alert(1)</script>"]


def test_a_mistake_explains_itself(alex):
    r = answer(alex, " ")
    assert (r.status_code, r.json["error"]) == (400, "Your answer is empty.")


def test_too_early_sends_back_where_things_stand(conn, alex):
    r = send(alex, "/settle")
    assert (r.status_code, r.json["step"]) == (409, ["answer", "health"])


def test_unknown_goals_and_pages_are_404(alex):
    assert alex.get("/nope").status_code == 404
    assert send(alex, "/answer/nope", **GOAL, text="Gym").status_code == 404
    assert send(alex, "/answer/health/remove/99").status_code == 404


def test_signed_out_requests_get_a_401_not_a_login_page(app, alex):
    assert app.test_client().get("/api/state").status_code == 401


def test_editing_replaces_an_answer_and_removing_deletes_it(conn, alex):
    answer(alex, "Gym")
    i = goal_id(conn, "Gym")
    assert texts(answer(alex, "Gym, properly", id=i).json["answers"]) == ["Gym, properly"]
    assert send(alex, f"/answer/health/remove/{i}").json["answers"] == []


def test_plan_changes_afterwards(conn, alex, sam):
    answer(alex, "Gym")
    finish(alex)
    finish(sam)
    gym = goal_id(conn, "Gym")
    send(sam, f"/rate/{gym}", points=2)
    send(alex, "/promises", promises={})
    send(sam, "/promises", promises={})
    send(alex, "/settle")
    send(alex, f"/goal/{gym}", text="Gym, less", when_kind="by", by_month=3)
    assert texts(state(sam)["theirs"]) == ["Gym, less"]
    send(alex, "/add", **GOAL | {"text": "Kayak", "who": "together"})
    kayak = goal_id(conn, "Kayak")
    assert [x["id"] for x in state(sam)["new_ideas"]] == [kayak]
    assert send(sam, f"/vote/{kayak}", vote="maybe").json["maybes"][0]["text"] == "Kayak"
    assert texts(send(alex, f"/decide/{kayak}", choice="in").json["ours"]) == ["Kayak"]
    assert send(sam, f"/goal/{gym}/status", status="dropped").status_code == 404
    assert send(alex, f"/goal/{gym}/status", status="dropped").json["mine"] == []
