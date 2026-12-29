from calendar import month_name
from dataclasses import asdict

from flask import Blueprint, Response, abort, g, render_template, request

from app import auth
from app.errors import UserError
from app.plan import MAX_PROMISES, QUESTIONS, NotFound, NotYet, Plan

pages = Blueprint("pages", __name__)
api = Blueprint("api", __name__, url_prefix="/api")


@pages.before_request
@api.before_request
def open_plan():
    g.plan = Plan(g.db, g.person["id"])


def person(row) -> dict | None:
    return row and {"id": row["id"], "name": row["name"]}


def state() -> dict:
    """Everything this person may see right now. The app draws every screen from it."""
    plan = g.plan
    seen = {
        "year": auth.setting("year"),
        "me": person(g.person),
        "other": person(g.other),
        "step": plan.next_step(),
        "months": month_name[1:],
        "max_promises": MAX_PROMISES,
        "questions": [asdict(q) for q in QUESTIONS],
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


# Pages


@pages.get("/")
@pages.get("/answer/<key>")
@pages.get("/swap/<key>")
@pages.get("/imin/<int:goal_id>")
@pages.get("/promises")
@pages.get("/settle")
@pages.get("/plan")
@pages.get("/add")
@pages.get("/goal/<int:goal_id>")
def app_page(**_target):
    return render_template("app.html", state=state())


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
    g.plan.finish_question(key)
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
    g.plan.make_promises({int(i): text for i, text in request.json.get("promises", {}).items()})
    return state()


@api.post("/settle")
def settle():
    g.plan.settle(request.json)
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


@api.post("/goal/<int:goal_id>/status")
def set_status(goal_id: int):
    g.plan.set_status(goal_id, request.json.get("status"))
    return state()
