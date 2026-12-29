import re
import secrets
import sqlite3
import time

from flask import Blueprint, abort, g, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from app import config
from app.errors import UserError

bp = Blueprint("auth", __name__)

MAX_FAILS = 10
LOCK_SECONDS = 15 * 60
SIGN_IN_PAGES = {"auth.signup", "auth.login", "auth.join"}
OPEN_PAGES = SIGN_IN_PAGES | {"auth.reset", "favicon"}
CODE_LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # none that look alike
UNKNOWN_PERSON_HASH = generate_password_hash(secrets.token_urlsafe())


def require_login():
    people = {p["id"]: p for p in g.db.execute("SELECT * FROM people")}
    person = people.get(session.get("person"))
    if person and session.get("version") == person["session_version"]:
        g.person, g.other = person, people.get(3 - person["id"])
        return redirect("/") if request.endpoint in SIGN_IN_PAGES else None
    if request.path.startswith("/api/"):
        abort(401)
    if request.endpoint in OPEN_PAGES:
        return None
    return redirect("/login" if people else "/signup")


def add_person(person_id: int, name: str, password_hash: str) -> None:
    # A random version, so phones signed in to last year's plan aren't signed in to this one.
    with g.db:
        g.db.execute("DELETE FROM links WHERE kind = 'invite'")
        g.db.execute(
            "INSERT INTO people (id, name, password_hash, session_version) VALUES (?, ?, ?, ?)",
            (person_id, name, password_hash, secrets.randbelow(2**40)),
        )


def sign_in(person_id: int) -> None:
    row = g.db.execute("SELECT session_version FROM people WHERE id = ?", (person_id,)).fetchone()
    session.clear()
    session.permanent = True
    session["person"], session["version"] = person_id, row["session_version"]


def new_link(db: sqlite3.Connection, kind: str, person_id: int | None, days: int) -> str:
    if kind == "invite":
        token = tidy_code("".join(secrets.choice(CODE_LETTERS) for _ in range(8)))
    else:
        token = secrets.token_urlsafe(24)
    with db:
        db.execute("DELETE FROM links WHERE kind = ? AND person_id IS ?", (kind, person_id))
        db.execute(
            "INSERT INTO links VALUES (?, ?, ?, ?)",
            (token, kind, person_id, time.time() + days * 86400),
        )
    return token


def tidy_code(code: str) -> str:
    letters = re.sub(r"[^A-Z0-9]", "", code.upper())
    return f"{letters[:4]}-{letters[4:]}"


def find_link(token: str, kind: str) -> sqlite3.Row | None:
    return g.db.execute(
        "SELECT * FROM links WHERE token = ? AND kind = ? AND expires_at > ?",
        (token, kind, time.time()),
    ).fetchone()


def joined() -> int:
    return g.db.execute("SELECT count(*) FROM people").fetchone()[0]


def read_name() -> str:
    name = request.form.get("name", "").strip()
    if not 1 <= len(name) <= 30:
        raise UserError("Your name needs to be between 1 and 30 letters.")
    return name


def read_password() -> str:
    password = request.form.get("password", "")
    if len(password) < 8:
        raise UserError("Your password needs at least 8 characters.")
    return generate_password_hash(password)


def setting(key: str, default: str = "") -> str:
    row = g.db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def save_setting(key: str, value) -> None:
    with g.db:
        g.db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (key, str(value)))


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if joined() == 2:
        return redirect("/")
    if joined() == 1:
        if request.method == "POST":
            return redirect(f"/join/{tidy_code(request.form.get('code', ''))}")
        return render_template("code.html")
    if request.method != "POST":
        return render_template("signup.html", next_year=time.localtime().tm_year + 1)
    year = request.form.get("year", "")
    if not (year.isascii() and year.isdigit() and len(year) == 4):
        raise UserError("The year needs four digits.")
    name, password_hash = read_name(), read_password()
    add_person(1, name, password_hash)
    save_setting("year", year)
    new_link(g.db, "invite", None, days=7)
    sign_in(1)
    return redirect("/invite")


@bp.route("/invite", methods=["GET", "POST"])
def invite():
    if g.other:
        return redirect("/")
    if request.method == "POST":
        new_link(g.db, "invite", None, days=7)
        return redirect("/invite")
    row = g.db.execute(
        "SELECT token FROM links WHERE kind = 'invite' AND expires_at > ?", (time.time(),)
    ).fetchone()
    return render_template("invite.html", code=row and row["token"], site=config.SITE_URL)


@bp.route("/join/<code>", methods=["GET", "POST"])
def join(code: str):
    if joined() != 1:
        return redirect("/")
    if not find_link(tidy_code(code), "invite"):
        return render_template("code.html", wrong=True), 404
    host = g.db.execute("SELECT name FROM people WHERE id = 1").fetchone()["name"]
    if request.method != "POST":
        return render_template("join.html", host=host)
    name, password_hash = read_name(), read_password()
    if name.casefold() == host.casefold():
        raise UserError(f"{host} already has that name. Add an initial or use a nickname.")
    add_person(2, name, password_hash)
    sign_in(2)
    return redirect("/")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method != "POST":
        return render_template("login.html", wrong=False, joined=joined())
    name, password = request.form.get("name", "").strip(), request.form.get("password", "")
    person = g.db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    if person is None:
        check_password_hash(UNKNOWN_PERSON_HASH, password)  # same delay as a real name
    elif person["locked_until"] <= time.time():
        if check_password_hash(person["password_hash"], password):
            with g.db:
                g.db.execute("UPDATE people SET fails = 0 WHERE id = ?", (person["id"],))
            sign_in(person["id"])
            return redirect("/")
        fails = person["fails"] + 1
        locked_until = time.time() + LOCK_SECONDS if fails >= MAX_FAILS else 0
        with g.db:
            g.db.execute(
                "UPDATE people SET fails = ?, locked_until = ? WHERE id = ?",
                (fails % MAX_FAILS, locked_until, person["id"]),
            )
    return render_template("login.html", wrong=True, joined=joined()), 401


@bp.route("/reset/<token>", methods=["GET", "POST"])
def reset(token: str):
    link = find_link(token, "reset") or abort(404)
    if request.method != "POST":
        return render_template("reset.html")
    password_hash = read_password()
    with g.db:
        g.db.execute(
            "UPDATE people SET password_hash = ?, session_version = session_version + 1,"
            " fails = 0, locked_until = 0 WHERE id = ?",
            (password_hash, link["person_id"]),
        )
        g.db.execute("DELETE FROM links WHERE token = ?", (token,))
    sign_in(link["person_id"])
    return redirect("/")
