import sqlite3
import tomllib
from calendar import month_name
from dataclasses import dataclass
from pathlib import Path

from app.errors import UserError

MAX_PROMISES = 3


@dataclass(frozen=True)
class Question:
    key: str
    title: str
    text: str
    nudge: str
    who: str
    help: bool = False


QUESTIONS = [
    Question(**q)
    for q in tomllib.loads((Path(__file__).parent / "questions.toml").read_text())["question"]
]
BY_KEY = {q.key: q for q in QUESTIONS}
ORDER = list(BY_KEY)


# Any goal until the plan is settled, then their own and the shared ones.
MAY_CHANGE = (
    "g.merged_into IS NULL AND (? OR g.author_id = ? OR (g.who = 'together' AND g.vote = 'in'))"
)


class NotYet(Exception):
    """Asked for something that isn't open yet, such as the other person's answers."""


class NotFound(Exception):
    """No such goal, or not one this person may touch."""


def when(goal) -> str | None:
    if goal["when_kind"] == "often":
        n = goal["often_n"]
        return f"{ {1: 'Once', 2: 'Twice'}.get(n, f'{n} times') } a {goal['often_unit']}"
    if goal["when_kind"] == "by":
        return f"By {month_name[goal['by_month']]}"
    return None  # not a goal


def in_order(goal) -> tuple[int, int]:
    """The order the questions were asked in, then the order the answers were written in."""
    question = goal["question"]
    return ORDER.index(question) if question in ORDER else -1, goal["id"]


def read_text(value: str | None, what: str, limit: int = 200) -> str:
    text = " ".join((value or "").split())
    if not text:
        raise UserError(f"{what} is empty.")
    if len(text) > limit:
        raise UserError(f"{what} is too long. Keep it under {limit} letters.")
    return text


def read_number(value, low: int, high: int, what: str) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = low - 1
    if not low <= number <= high:
        raise UserError(f"Pick {what}.")
    return number


def read_when(form) -> dict:
    kind = form.get("when_kind")
    result = {"when_kind": kind, "often_n": None, "often_unit": None, "by_month": None}
    if kind == "often":
        result["often_n"] = read_number(form.get("often_n"), 1, 31, "how often")
        result["often_unit"] = form.get("often_unit")
        if result["often_unit"] not in ("week", "month", "year"):
            raise UserError("Pick how often.")
    elif kind == "by":
        result["by_month"] = read_number(form.get("by_month"), 1, 12, "a month")
    else:
        raise UserError("Pick a when.")
    return result


def points_by_person(goal) -> dict[int, int | None]:
    author = goal["author_id"]
    return {author: goal["points_author"], 3 - author: goal["points_other"]}


def belonging_to(whose, author: int, points: dict[int, int | None]) -> dict:
    """How to store one person's goal, or a shared one. Points stay with whoever gave them."""
    shared = whose == "both"
    if not shared:
        author = read_number(whose, 1, 2, "who it's for")
    return {
        "who": "together" if shared else "me",
        "vote": "in" if shared else None,
        "author_id": author,
        "points_author": points[author] or 1,
        "points_other": points[3 - author] or (1 if shared else None),
    }


class Plan:
    """The shared plan as one person sees it."""

    def __init__(self, db: sqlite3.Connection, person_id: int):
        self.db, self.me, self.them = db, person_id, 3 - person_id

    # Where things stand

    def _flag(self, column: str, person_id: int) -> bool:
        row = self.db.execute(f"SELECT {column} FROM people WHERE id = ?", (person_id,)).fetchone()
        return bool(row and row[0])

    @property
    def both_answered(self) -> bool:
        return self._flag("answers_done", self.me) and self.they_answered

    @property
    def they_answered(self) -> bool:
        return self._flag("answers_done", self.them)

    def _reached(self, key: str) -> bool:
        row = self.db.execute("SELECT 1 FROM settings WHERE key = ?", (key,)).fetchone()
        return row is not None

    @property
    def is_drafted(self) -> bool:
        """Everything's decided. From here until it's settled, either person can change any goal."""
        return self._reached("drafted")

    @property
    def is_settled(self) -> bool:
        return self._reached("settled")

    def _require(self, ok: bool) -> None:
        if not ok:
            raise NotYet

    def answered(self, person_id: int) -> set[str]:
        rows = self.db.execute("SELECT question FROM answered WHERE person_id = ?", (person_id,))
        return {r["question"] for r in rows} & BY_KEY.keys()

    def next_step(self) -> tuple[str, str | int | None]:
        if self.is_settled:
            return "plan", None
        if self.is_drafted:
            return "draft", None
        if not self._flag("answers_done", self.me):
            done = self.answered(self.me)
            return "answer", next(q.key for q in QUESTIONS if q.key not in done)
        if not self.both_answered:
            return "waiting", None
        unrated = [x for x in self.theirs() if x["points_other"] is None]
        if unrated:
            return "swap", min(unrated, key=in_order)["id"]
        for idea in self.shared():
            if idea["vote"] is None:
                return "imin", idea["id"]
        if not self._flag("promises_done", self.me):
            return "promises", None
        return ("settle" if self._flag("promises_done", self.them) else "waiting"), None

    # Reading goals

    def _goals(self, where: str, *params) -> list[dict]:
        rows = self.db.execute(
            "SELECT g.*, p.text AS promise FROM goals g"
            " LEFT JOIN promises p ON p.goal_id = g.id AND NOT p.declined"
            f" WHERE {where} ORDER BY g.id",
            params,
        )
        drafted = self.is_drafted
        goals = []
        for row in rows:
            goal = dict(row) | {"when": when(row)}
            both = goal["points_author"] is not None and goal["points_other"] is not None
            goal["total"] = (goal["points_author"] or 0) + (goal["points_other"] or 0)
            undecided = goal["who"] == "together" and goal["vote"] is None
            if goal["author_id"] == self.them and not both and (undecided or not drafted):
                goal["points_author"] = goal["total"] = None
            goals.append(goal)
        return sorted(goals, key=lambda x: (-(x["total"] or 0), -(x["points_author"] or 0)))

    def _one(self, where: str, *params) -> dict:
        found = self._goals(where, *params)
        if not found:
            raise NotFound
        return found[0]

    def mine(self) -> list[dict]:
        return self._goals("g.who = 'me' AND g.author_id = ? AND g.status != 'dropped'", self.me)

    def theirs(self) -> list[dict]:
        self._require(self.both_answered)
        return self._goals("g.who = 'me' AND g.author_id = ? AND g.status != 'dropped'", self.them)

    def shared(self) -> list[dict]:
        """The other person's Together ideas, one question after another."""
        self._require(self.both_answered)
        goals = self._goals("g.who = 'together' AND g.author_id = ?", self.them)
        return sorted(goals, key=in_order)

    def idea(self, goal_id: int) -> dict:
        self._require(self.both_answered)
        return self._one("g.id = ? AND g.who = 'together' AND g.author_id = ?", goal_id, self.them)

    def my_ideas(self) -> list[dict]:
        return self._goals(
            "g.who = 'together' AND g.author_id = ? AND g.merged_into IS NULL", self.me
        )

    def their_help(self) -> list[dict]:
        self._require(self.both_answered)
        return self._goals("g.who = 'help' AND g.author_id = ?", self.them)

    def answers(self) -> list[dict]:
        goals = self._goals("g.author_id = ? AND g.question != ''", self.me)
        return sorted(goals, key=lambda x: x["id"])

    def ours(self) -> list[dict]:
        return self._goals(
            "g.who = 'together' AND g.vote = 'in' AND g.merged_into IS NULL"
            " AND g.status != 'dropped'"
        )

    def maybes(self) -> list[dict]:
        return self._goals("g.who = 'together' AND g.vote = 'maybe' AND g.status = 'active'")

    def turned_down(self) -> list[dict]:
        return self._goals("g.who = 'together' AND g.vote = 'no' AND g.status = 'active'")

    def new_ideas(self) -> list[dict]:
        return [x for x in self.shared() if x["vote"] is None and x["status"] == "active"]

    def dropped(self) -> list[dict]:
        return self._goals(f"g.status = 'dropped' AND {MAY_CHANGE}", not self.is_settled, self.me)

    def goal(self, goal_id: int) -> dict:
        """A goal this person may change."""
        return self._one(f"g.id = ? AND {MAY_CHANGE}", goal_id, not self.is_settled, self.me)

    # Step 1: answer

    def _require_answers_open(self) -> None:
        if self.both_answered:
            raise UserError("You've both finished, so the answers are locked now.")

    def _update(self, goal_id: int, **values) -> None:
        columns = ", ".join(f"{k} = ?" for k in values)
        with self.db:
            self.db.execute(f"UPDATE goals SET {columns} WHERE id = ?", (*values.values(), goal_id))

    def _insert(self, **values) -> int:
        marks = ", ".join("?" for _ in values)
        with self.db:
            return self.db.execute(
                f"INSERT INTO goals ({', '.join(values)}) VALUES ({marks})", tuple(values.values())
            ).lastrowid

    def _read_goal(self, form) -> dict:
        if form.get("who") not in ("me", "together"):
            raise UserError("Pick who it's for.")
        return {
            "text": read_text(form.get("text"), "Your answer"),
            "who": form["who"],
            "points_author": read_number(form.get("points"), 1, 5, "how much you want it"),
            **read_when(form),
        }

    def save_answer(self, question: str, form, goal_id: int | None = None) -> int:
        self._require_answers_open()
        if question not in BY_KEY:
            raise NotFound
        if BY_KEY[question].help:
            values = {"text": read_text(form.get("text"), "Your answer"), "who": "help"}
        else:
            values = self._read_goal(form)
        if goal_id is None:
            return self._insert(author_id=self.me, question=question, **values)
        self._one("g.id = ? AND g.author_id = ? AND g.question = ?", goal_id, self.me, question)
        self._update(goal_id, **values)
        return goal_id

    def remove_answer(self, goal_id: int) -> None:
        self._require_answers_open()
        self._one("g.id = ? AND g.author_id = ?", goal_id, self.me)
        with self.db:
            self.db.execute("DELETE FROM goals WHERE id = ?", (goal_id,))

    def finish_question(self, question: str) -> None:
        if question not in BY_KEY:
            raise NotFound
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO answered VALUES (?, ?)", (self.me, question))
            if self.answered(self.me) == BY_KEY.keys():
                self.db.execute("UPDATE people SET answers_done = 1 WHERE id = ?", (self.me,))

    def reopen_answers(self) -> None:
        """Go through the questions again. Does nothing once both people have finished."""
        if self.both_answered:
            return
        with self.db:
            self.db.execute("DELETE FROM answered WHERE person_id = ?", (self.me,))
            self.db.execute("UPDATE people SET answers_done = 0 WHERE id = ?", (self.me,))

    # Step 2: swap

    def rate(self, goal_id: int, points) -> dict:
        self._require(self.both_answered)
        self._one("g.id = ? AND g.who = 'me' AND g.author_id = ?", goal_id, self.them)
        self._update(goal_id, points_other=read_number(points, 1, 5, "1 to 5"))
        return self._one("g.id = ?", goal_id)

    def comment(self, goal_id: int, text: str) -> None:
        self._require(self.both_answered)
        self._one("g.id = ? AND g.who = 'me' AND g.author_id = ?", goal_id, self.them)
        text = " ".join(text.split())
        self._update(goal_id, comment=read_text(text, "Your comment", 140) if text else "")

    # Step 3: I'm in

    def vote(self, goal_id: int, vote: str, points=None) -> None:
        idea = self.idea(goal_id)
        if vote not in ("in", "maybe", "no"):
            raise UserError("Pick one.")
        if self.is_drafted and idea["vote"] is not None:
            raise UserError("That one's already settled.")
        given = read_number(points, 1, 5, "how much you're in") if vote == "in" else None
        if idea["merged_into"]:
            self._update(idea["merged_into"], vote=None, points_other=None)
        self._update(goal_id, vote=vote, points_other=given, merged_into=None)
        if self.is_drafted and vote == "no":
            self._update(goal_id, status="dropped")

    def same_as_mine(self, their_id: int, my_id: int) -> None:
        theirs = self.idea(their_id)
        mine = self._one("g.id = ? AND g.who = 'together' AND g.author_id = ?", my_id, self.me)
        if theirs["merged_into"] or mine["merged_into"]:
            return
        their_points = self.db.execute(
            "SELECT points_author FROM goals WHERE id = ?", (their_id,)
        ).fetchone()[0]
        joined = {"vote": "in", "points_other": mine["points_other"] or their_points}
        self._update(my_id, **joined)
        self._update(their_id, vote="in", points_other=mine["points_author"], merged_into=my_id)

    # Step 4: promises

    def make_promises(self, promises: dict[int, str]) -> None:
        if self.is_drafted:
            raise UserError("It's too late to change your promises.")
        allowed = {x["id"] for x in self.theirs()}
        if len(promises) > MAX_PROMISES:
            raise UserError(f"Pick up to {MAX_PROMISES}.")
        if not promises.keys() <= allowed:
            raise NotFound
        texts = {i: read_text(t, "One of your promises") for i, t in promises.items()}
        with self.db:
            self.db.executemany("DELETE FROM promises WHERE goal_id = ?", [(i,) for i in allowed])
            self.db.executemany(
                "INSERT INTO promises (goal_id, text) VALUES (?, ?)", list(texts.items())
            )
            self.db.execute("UPDATE people SET promises_done = 1 WHERE id = ?", (self.me,))

    # Step 5: settle

    def _require_promises_made(self) -> None:
        self._require(self._flag("promises_done", 1) and self._flag("promises_done", 2))

    def decide(self, goal_id: int, choice: str) -> None:
        """Settle a Maybe. Whoever wasn't sure gives it 1 point if it goes in."""
        self._require_promises_made()
        self._one("g.id = ? AND g.who = 'together' AND g.vote = 'maybe'", goal_id)
        if choice == "in":
            self._update(goal_id, vote="in", points_other=1)
        elif choice == "out":
            self._update(goal_id, vote="no", status="dropped")

    def draft(self, form) -> None:
        """What they decided side by side. The first of the two phones to send it wins."""
        if self.is_drafted:
            return
        self._require_promises_made()
        for goal in self.maybes():
            self.decide(goal["id"], form.get(f"maybe-{goal['id']}", "later"))
        for goal in self.turned_down():
            if form.get(f"keep-{goal['id']}"):
                self._update(goal["id"], who="me", vote=None)
            else:
                self._update(goal["id"], status="dropped")
        with self.db:
            for goal in self.mine() + self.theirs():
                if form.get(f"decline-{goal['id']}"):
                    self.db.execute(
                        "UPDATE promises SET declined = 1 WHERE goal_id = ?", (goal["id"],)
                    )
            self.db.execute("INSERT OR IGNORE INTO settings VALUES ('drafted', '1')")

    def settle(self) -> None:
        self._require(self.is_drafted)
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO settings VALUES ('settled', '1')")

    # Afterwards

    def add_later(self, form) -> int:
        self._require(self.is_settled)
        question = BY_KEY.get(form.get("question"))
        if question is None or question.help:
            raise UserError("Pick what it's about.")
        return self._insert(author_id=self.me, question=question.key, **self._read_goal(form))

    def change(self, goal_id: int, form) -> None:
        self._require(self.is_drafted)
        goal = self.goal(goal_id)
        values = {"text": read_text(form.get("text"), "The goal"), **read_when(form)}
        if not self.is_settled:
            author = goal["author_id"]
            values |= belonging_to(form.get("whose"), author, points_by_person(goal))
            if values["author_id"] != author:
                with self.db:  # whose goal it is now is who made the promise
                    self.db.execute("DELETE FROM promises WHERE goal_id = ?", (goal_id,))
        self._update(goal_id, **values)

    def combine(self, goal_id: int, other_id: int, form) -> None:
        """Make one goal of two. Each person keeps the higher of the points they gave."""
        self._require(self.is_drafted)
        goals = [self.goal(goal_id), self.goal(other_id)]
        if any(x["who"] == "together" and x["vote"] != "in" for x in goals):
            raise NotFound  # the other person hasn't said they're in
        values = {"text": read_text(form.get("text"), "The goal"), **read_when(form)}
        # A promise belongs to its goal's author, so the goal that has one is the one to keep.
        keep, gone = sorted(goals, key=lambda x: not x["promise"])
        mine = all(x["who"] == "me" for x in goals) and keep["author_id"] == gone["author_id"]
        first, second = map(points_by_person, goals)
        points = {p: max(first[p] or 0, second[p] or 0) or None for p in first}
        whose = keep["author_id"] if mine else "both"
        self._update(gone["id"], who="together", vote="in", merged_into=keep["id"])
        self._update(
            keep["id"],
            question=goals[0]["question"],
            comment=keep["comment"] or gone["comment"],
            **values,
            **belonging_to(whose, keep["author_id"], points),
        )

    def set_status(self, goal_id: int, status: str) -> None:
        self._require(self.is_drafted)
        if status not in ("active", "done", "dropped"):
            raise UserError("Pick one.")
        goal = self.goal(goal_id)
        self._update(goal_id, status=status)
        if status == "active" and goal["vote"] == "no":
            self._update(goal_id, who="me", vote=None)
