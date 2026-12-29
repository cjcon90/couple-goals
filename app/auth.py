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
OPEN_PAGES = {"auth.login", "auth.join", "auth.reset", "favicon"}
UNKNOWN_PERSON_HASH = generate_password_hash(secrets.token_urlsafe())


def require_login():
    people = {p["id"]: p for p in g.db.execute("SELECT * FROM people")}
    if not people:
        return None if request.endpoint in ("auth.setup", "favicon") else redirect("/setup")
    person = people.get(session.get("person"))
    if person and session.get("version") == person["session_version"]:
        g.person, g.other = person, people.get(3 - person["id"])
        return None
    if request.path.startswith("/api/"):
        abort(401)
    return None if request.endpoint in OPEN_PAGES else redirect("/login")


def sign_in(person_id: int) -> None:
    row = g.db.execute("SELECT session_version FROM people WHERE id = ?", (person_id,)).fetchone()
    session.clear()
    session.permanent = True
    session["person"], session["version"] = person_id, row["session_version"]


def new_link(db: sqlite3.Connection, kind: str, person_id: int | None, days: int) -> str:
    token = secrets.token_urlsafe(24)
    with db:
        db.execute("DELETE FROM links WHERE kind = ? AND person_id IS ?", (kind, person_id))
        db.execute(
            "INSERT INTO links VALUES (?, ?, ?, ?)",
            (token, kind, person_id, time.time() + days * 86400),
        )
    return token


def live_link(token: str, kind: str) -> sqlite3.Row:
    row = g.db.execute(
        "SELECT * FROM links WHERE token = ? AND kind = ? AND expires_at > ?",
        (token, kind, time.time()),
    ).fetchone()
    return row or abort(404)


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


@bp.route("/setup", methods=["GET", "POST"])
def setup():
    if g.db.execute("SELECT 1 FROM people").fetchone():
        return redirect("/")
    if request.method == "GET":
        return render_template("setup.html", next_year=time.localtime().tm_year + 1)
    if float(setting("setup_locked_until", "0")) > time.time():
        raise UserError("Too many wrong codes. Try again in 15 minutes.")
    if not config.SETUP_CODE or not secrets.compare_digest(
        request.form.get("code", "").encode(), config.SETUP_CODE.encode()
    ):
        fails = int(setting("setup_fails", "0")) + 1
        save_setting("setup_fails", fails % MAX_FAILS)
        if fails >= MAX_FAILS:
            save_setting("setup_locked_until", time.time() + LOCK_SECONDS)
        raise UserError("That's not the setup code. It's in the server's settings.")
    year = request.form.get("year", "")
    if not (year.isascii() and year.isdigit() and len(year) == 4):
        raise UserError("The year needs four digits.")
    name, password_hash = read_name(), read_password()
    with g.db:
        g.db.execute(
            "INSERT INTO people (id, name, password_hash) VALUES (1, ?, ?)", (name, password_hash)
        )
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
    link = f"{config.SITE_URL}/join/{row['token']}" if row else None
    return render_template("invite.html", link=link)


@bp.route("/join/<token>", methods=["GET", "POST"])
def join(token: str):
    live_link(token, "invite")
    host = g.db.execute("SELECT name FROM people WHERE id = 1").fetchone()["name"]
    if request.method == "GET":
        return render_template("join.html", host=host)
    name, password_hash = read_name(), read_password()
    if name.casefold() == host.casefold():
        raise UserError(f"{host} already has that name. Add an initial or use a nickname.")
    with g.db:
        g.db.execute(
            "INSERT INTO people (id, name, password_hash) VALUES (2, ?, ?)", (name, password_hash)
        )
        g.db.execute("DELETE FROM links WHERE kind = 'invite'")
    sign_in(2)
    return redirect("/")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", wrong=False)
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
    return render_template("login.html", wrong=True), 401


@bp.route("/reset/<token>", methods=["GET", "POST"])
def reset(token: str):
    link = live_link(token, "reset")
    if request.method == "GET":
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
