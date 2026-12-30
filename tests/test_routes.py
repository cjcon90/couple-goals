import json
import re
from io import BytesIO

import pytest
from PIL import ExifTags, Image

from app.plan import QUESTIONS

GOAL = {"who": "me", "when_kind": "by", "by_month": 12, "points": 3}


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
                path = path.replace("<int:other_id>", str(i))
                yield path.replace("<token>", "guess").replace("<int:person_id>", "1")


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
    answer(alex, "Japan", "travel", who="together", points=5, by_month=10)
    answer(sam, "Swim", when_kind="often", often_n=1, often_unit="week", points=5)
    send(sam, "/answer/each-other", text="Cook on Tuesdays")
    finish(alex)
    assert state(alex)["step"] == ["waiting", None]
    finish(sam)

    run, japan, swim = (goal_id(conn, t) for t in ("Run a 10k", "Japan", "Swim"))
    seen = state(alex)
    assert seen["step"] == ["swap", swim]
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
    send(sam, "/draft")
    send(sam, "/settle")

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


def test_an_email_says_when_its_your_turn_but_not_what_anyone_wrote(conn, alex, sam, outbox):
    answer(alex, "Run a 10k")
    finish(alex)
    [(to, subject, text)] = outbox
    assert to == "sam@example.com" and subject == "Alex is done. Your turn."
    finish(sam)
    send(sam, f"/rate/{goal_id(conn, 'Run a 10k')}", points=3)
    send(sam, "/promises")
    send(alex, "/promises")
    assert [to.split("@")[0] for to, _, _ in outbox] == ["sam", "alex", "alex", "sam"]
    assert not any("10k" in subject + text for _, subject, text in outbox)


def test_your_turn_emails_can_be_turned_off(alex, sam, outbox):
    assert send(sam, "/emails", on=False).json["me"]["emails"] is False
    finish(alex)
    assert not outbox


def picture(kind, size=(1200, 1600), **options):
    out = BytesIO()
    Image.effect_noise(size, 60).convert("RGB").save(out, kind, **options)
    return out.getvalue()


@pytest.mark.parametrize("kind", ["JPEG", "PNG", "HEIF"])
def test_any_kind_of_photo_becomes_a_small_square(alex, kind):
    where = Image.Exif()
    where[ExifTags.Base.ImageDescription] = "Taken at home"
    path = alex.post("/api/photo", data=picture(kind, exif=where)).json["me"]["photo"]
    kept = Image.open(BytesIO(alex.get(path).data))
    assert (kept.format, kept.size, dict(kept.getexif())) == ("JPEG", (240, 240), {})


def test_a_photo_with_damaged_details_still_works(alex):
    damaged = picture("JPEG", exif=b"Exif\0\0 not really")
    assert alex.post("/api/photo", data=damaged).json["me"]["photo"]


def test_a_photo_is_only_for_the_two_of_you(app, alex, sam):
    whole = picture("JPEG")
    for broken in (b"<script>", whole[:3000], picture("HEIF")[:3000]):
        assert alex.post("/api/photo", data=broken).status_code == 400
    path = alex.post("/api/photo", data=whole).json["me"]["photo"]
    assert state(sam)["other"]["photo"] == path
    assert sam.get(path).mimetype == "image/jpeg"
    assert app.test_client().get(path).location == "/welcome"
    assert alex.post("/api/photo", data=b"").json["me"]["photo"] is None
    assert sam.get(path).status_code == 404


def test_the_page_carries_its_state_safely(alex):
    answer(alex, "</script><script>alert(1)</script>")
    reply = alex.get("/answer/health")
    page = reply.text
    assert "<script>alert(1)" not in page
    embedded = re.search(r'<script type="application/json" id="state">(.*?)</script>', page, re.S)
    assert texts(json.loads(embedded[1])["answers"]) == ["</script><script>alert(1)</script>"]
    assert reply.headers.get("Cache-Control") == "no-store", "going back would show an old copy"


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
    send(alex, "/draft")
    send(alex, "/settle")
    send(alex, f"/goal/{gym}", text="Gym, less", when_kind="by", by_month=3)
    assert texts(state(sam)["theirs"]) == ["Gym, less"]
    send(alex, "/add", **GOAL | {"text": "Kayak", "who": "together", "question": "hobbies"})
    kayak = goal_id(conn, "Kayak")
    assert [x["id"] for x in state(sam)["new_ideas"]] == [kayak]
    assert send(sam, f"/vote/{kayak}", vote="maybe").json["maybes"][0]["text"] == "Kayak"
    assert texts(send(alex, f"/decide/{kayak}", choice="in").json["ours"]) == ["Kayak"]
    assert send(sam, f"/goal/{gym}/status", status="dropped").status_code == 404
    assert send(alex, f"/goal/{gym}/status", status="dropped").json["mine"] == []
