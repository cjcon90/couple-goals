from calendar import month_name
from dataclasses import asdict
from hashlib import sha256

from flask import Blueprint, Response, abort, g, render_template, request

from app import auth, config, mail
from app.errors import UserError
from app.photo import MAX_BYTES, shrink
from app.plan import MAX_PROMISES, QUESTIONS, NotFound, NotYet, Plan

pages = Blueprint("pages", __name__)
api = Blueprint("api", __name__, url_prefix="/api")


@pages.before_request
@api.before_request
def open_plan():
    g.plan = Plan(g.db, g.person["id"])


def person(row) -> dict | None:
    if row is None:
        return None
    photo = row["photo"] and f"/photo/{row['id']}?v={sha256(row['photo']).hexdigest()[:8]}"
    return {"id": row["id"], "name": row["name"], "photo": photo}


def state() -> dict:
    """Everything this person may see right now. The app draws every screen from it."""
    plan = g.plan
    helper = g.other["name"] if g.other and not plan.both_answered else "I"
    seen = {
        "year": auth.setting("year"),
        "me": person(g.person) | {"email": g.person["email"], "emails": bool(g.person["emails"])},
        "other": person(g.other),
        "step": plan.next_step(),
        "months": month_name[1:],
        "max_promises": MAX_PROMISES,
        "max_photo": MAX_BYTES,
        "can_email": bool(config.SMTP_HOST),
        "questions": [asdict(q) | {"text": q.text.replace("{name}", helper)} for q in QUESTIONS],
        "answered": sorted(plan.answered(g.person["id"])),
        "they_answered": plan.they_answered,
        "answers": plan.answers(),
    }
    if plan.both_answered:
        seen |= {
            "mine": plan.mine(),
            "theirs": plan.theirs(),
            "ours": plan.ours(),
            "help": plan.their_help(),
            "ideas": plan.shared(),
            "new_ideas": plan.new_ideas(),
            "my_ideas": plan.my_ideas(),
            "maybes": plan.maybes(),
            "turned_down": plan.turned_down(),
            "dropped": plan.dropped(),
        }
    return seen


def tell_other(step_before: str) -> None:
    """Email the other person when it's their move. Never says what anyone wrote."""
    step = g.plan.next_step()[0]
    if step == step_before or not (g.other and g.other["emails"]):
        return
    if step == "waiting":
        subject = f"{g.person['name']} is done. Your turn."
        text = "The next part starts once you've finished too."
    else:
        subject, text = "You've both finished", "The next part is ready."
    mail.send(g.other["email"], subject, f"{text}\n\n{config.SITE_URL}")


# Pages


@pages.get("/")
@pages.get("/answer/<key>")
@pages.get("/swap/<key>")
@pages.get("/imin/<int:goal_id>")
@pages.get("/promises")
@pages.get("/settle")
@pages.get("/year")
@pages.get("/settings")
@pages.get("/plan")
@pages.get("/add")
@pages.get("/add/<key>")
@pages.get("/goal/<int:goal_id>")
@pages.get("/combine/<int:goal_id>")
def app_page(**_target):
    # The page holds the answers so far, so going back to a kept copy would hide newer ones.
    return render_template("app.html", state=state()), {"Cache-Control": "no-store"}


@pages.get("/photo/<int:person_id>")
def photo(person_id: int):
    row = g.db.execute("SELECT photo FROM people WHERE id = ?", (person_id,)).fetchone()
    if not (row and row["photo"]):
        abort(404)
    # The address changes with the photo, so phones can keep it.
    headers = {"Cache-Control": "private, max-age=31536000", "X-Content-Type-Options": "nosniff"}
    return Response(row["photo"], mimetype="image/jpeg", headers=headers)


@pages.get("/plan/print")
def print_plan():
    return render_template("print.html", state=state()) if g.plan.is_settled else abort(404)


@pages.get("/plan.md")
def markdown():
    if not g.plan.is_settled:
        abort(404)
    return Response(render_template("plan.md", state=state()), mimetype="text/markdown")


# What the app sends. Every reply is the new state.


@api.errorhandler(UserError)
def mistake(e: UserError):
    return {"error": e.message}, 400


@api.errorhandler(NotYet)
def not_yet(_error):
    return state(), 409


@api.errorhandler(NotFound)
def not_found(_error):
    return {"error": "That goal isn't there any more."}, 404


@api.get("/state")
def get_state():
    return state()


@api.post("/photo")
def set_photo():
    """Any kind of photo. An empty one takes the photo away."""
    request.max_content_length = MAX_BYTES
    data = request.get_data()
    return change_me("photo", shrink(data) if data else None)


@api.post("/emails")
def set_emails():
    return change_me("emails", bool(request.json.get("on")))


def change_me(column: str, value):
    with g.db:
        g.db.execute(f"UPDATE people SET {column} = ? WHERE id = ?", (value, g.person["id"]))
    return fresh_state()


def fresh_state():
    """The state after a change to the person themselves."""
    g.person = g.db.execute("SELECT * FROM people WHERE id = ?", (g.person["id"],)).fetchone()
    return state()


@api.post("/account")
def account():
    auth.change_account(request.json)
    return fresh_state()


@api.post("/answer/<key>")
def answer(key: str):
    g.plan.save_answer(key, request.json, request.json.get("id"))
    return state()


@api.post("/answer/<key>/remove/<int:goal_id>")
def remove_answer(key: str, goal_id: int):
    g.plan.remove_answer(goal_id)
    return state()


@api.post("/answer/<key>/next")
def finish_question(key: str):
    before = g.plan.next_step()[0]
    g.plan.finish_question(key)
    tell_other(before)
    return state()


@api.post("/reopen")
def reopen():
    g.plan.reopen_answers()
    return state()


@api.post("/rate/<int:goal_id>")
def rate(goal_id: int):
    g.plan.rate(goal_id, request.json.get("points"))
    return state()


@api.post("/comment/<int:goal_id>")
def comment(goal_id: int):
    g.plan.comment(goal_id, request.json.get("comment", ""))
    return state()


@api.post("/vote/<int:goal_id>")
def vote(goal_id: int):
    g.plan.vote(goal_id, request.json.get("vote"), request.json.get("points"))
    return state()


@api.post("/same/<int:goal_id>")
def same_as_mine(goal_id: int):
    g.plan.same_as_mine(goal_id, request.json.get("mine"))
    return state()


@api.post("/promises")
def promises():
    before = g.plan.next_step()[0]
    g.plan.make_promises({int(i): text for i, text in request.json.get("promises", {}).items()})
    tell_other(before)
    return state()


@api.post("/draft")
def draft():
    g.plan.draft(request.json)
    return state()


@api.post("/settle")
def settle():
    g.plan.settle()
    return state()


@api.post("/decide/<int:goal_id>")
def decide(goal_id: int):
    g.plan.decide(goal_id, request.json.get("choice"))
    return state()


@api.post("/add")
def add():
    g.plan.add_later(request.json)
    return state()


@api.post("/goal/<int:goal_id>")
def change(goal_id: int):
    g.plan.change(goal_id, request.json)
    return state()


@api.post("/goal/<int:goal_id>/combine/<int:other_id>")
def combine(goal_id: int, other_id: int):
    g.plan.combine(goal_id, other_id, request.json)
    return state()


@api.post("/goal/<int:goal_id>/status")
def set_status(goal_id: int):
    g.plan.set_status(goal_id, request.json.get("status"))
    return state()
