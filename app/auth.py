import re
import secrets
import sqlite3
import time
from contextlib import closing

from flask import Blueprint, abort, g, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from app import config, db, mail
from app.errors import UserError

bp = Blueprint("auth", __name__)

MAX_FAILS = 10
LOCK_SECONDS = 15 * 60
DAY = 86400
SIGN_IN_PAGES = {"auth.welcome", "auth.signup", "auth.login", "auth.join", "auth.forgot"}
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
    return redirect("/welcome")


def add_person(person_id: int, name: str, email: str, password_hash: str) -> None:
    # A random version, so phones signed in to last year's plan aren't signed in to this one.
    with g.db:
        g.db.execute("DELETE FROM links WHERE kind = 'invite'")
        g.db.execute(
            "INSERT INTO people (id, name, email, password_hash, session_version)"
            " VALUES (?, ?, ?, ?, ?)",
            (person_id, name, email, password_hash, secrets.randbelow(2**40)),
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
            (token, kind, person_id, time.time() + days * DAY),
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


def read_email(form) -> str:
    email = form.get("email", "").strip()
    if not re.fullmatch(r"[^@\s,<>]+@[^@\s,<>]+\.[^@\s,<>]+", email):
        raise UserError("That email address doesn't look right.")
    return email


def check_email_is_free(email: str, other: sqlite3.Row) -> None:
    if email.casefold() == other["email"].casefold():
        raise UserError("That email is already signed up. You'll each need your own.")


def find_person(email: str) -> sqlite3.Row | None:
    return g.db.execute("SELECT * FROM people WHERE email = ?", (email.strip(),)).fetchone()


def read_password(form) -> str:
    password = form.get("password", "")
    if len(password) < 8:
        raise UserError("Your password needs at least 8 characters.")
    return generate_password_hash(password)


def setting(key: str, default: str = "") -> str:
    row = g.db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def save_setting(key: str, value) -> None:
    with g.db:
        g.db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (key, str(value)))


@bp.get("/welcome")
def welcome():
    return render_template("welcome.html", joined=joined())


@bp.post("/signout")
def signout():
    session.clear()
    return redirect("/welcome")


def change_account(form) -> None:
    """A new email or password. Leaving the new password empty keeps the old one."""
    if not check_password_hash(g.person["password_hash"], form.get("current", "")):
        raise UserError("That's not your current password.")
    email = read_email(form)
    if g.other:
        check_email_is_free(email, g.other)
    password_hash = read_password(form) if form.get("password") else None
    with g.db:
        g.db.execute("UPDATE people SET email = ? WHERE id = ?", (email, g.person["id"]))
        g.db.execute("DELETE FROM links WHERE person_id = ?", (g.person["id"],))
    if password_hash:
        set_password(g.person["id"], password_hash)
        sign_in(g.person["id"])


def set_password(person_id: int, password_hash: str) -> None:
    """Signs them out on every phone, and ends any reset link."""
    with g.db:
        g.db.execute(
            "UPDATE people SET password_hash = ?, session_version = session_version + 1,"
            " fails = 0, locked_until = 0 WHERE id = ?",
            (password_hash, person_id),
        )
        g.db.execute("DELETE FROM links WHERE person_id = ?", (person_id,))


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if joined() == 2:
        return redirect("/")
    if joined() == 1:
        if request.method == "POST":
            return redirect(f"/join/{tidy_code(request.form.get('code', ''))}")
        return render_template("code.html")
    if request.method != "POST":
        today = time.localtime()
        return render_template("signup.html", year=today.tm_year + (today.tm_mon > 6))
    year = request.form.get("year", "")
    if not (year.isascii() and year.isdigit() and len(year) == 4):
        raise UserError("The year needs four digits.")
    name, email = read_name(), read_email(request.form)
    password_hash = read_password(request.form)
    add_person(1, name, email, password_hash)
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
    host = g.db.execute("SELECT name, email FROM people WHERE id = 1").fetchone()
    if request.method != "POST":
        return render_template("join.html", host=host["name"])
    name, email = read_name(), read_email(request.form)
    password_hash = read_password(request.form)
    if name.casefold() == host["name"].casefold():
        raise UserError(f"{host['name']} already has that name. Add an initial or use a nickname.")
    check_email_is_free(email, host)
    add_person(2, name, email, password_hash)
    sign_in(2)
    return redirect("/")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method != "POST":
        return login_page()
    person, password = find_person(request.form.get("email", "")), request.form.get("password", "")
    if person is None:
        check_password_hash(UNKNOWN_PERSON_HASH, password)  # same delay as a real email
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
    return login_page(wrong=True), 401


def login_page(wrong: bool = False) -> str:
    return render_template(
        "login.html", wrong=wrong, joined=joined(), has_email=bool(config.SMTP_HOST)
    )


@bp.route("/forgot", methods=["GET", "POST"])
def forgot():
    if not config.SMTP_HOST:
        abort(404)
    if request.method != "POST":
        return render_template("forgot.html")
    person = find_person(request.form.get("email", ""))
    if person and not just_sent(person["id"]):
        token = new_link(g.db, "reset", person["id"], days=1)
        link = f"{config.SITE_URL}/reset/{token}"
        text = f"Pick a new password here. The link works once, for a day.\n\n{link}\n\n"
        text += "If you didn't ask for this, ignore it. Nothing has changed."
        mail.send(person["email"], "Pick a new password", text, lambda: forget_link(token))
    return render_template("forgot.html", sent=request.form.get("email"))


def forget_link(token: str) -> None:
    """For a link that was never delivered, so asking again sends another."""
    with closing(db.connect(config.DB_PATH)) as conn, conn:
        conn.execute("DELETE FROM links WHERE token = ?", (token,))


def just_sent(person_id: int) -> bool:
    """Whether they were sent a link in the last 5 minutes, so nobody can fill up their inbox."""
    return g.db.execute(
        "SELECT 1 FROM links WHERE kind = 'reset' AND person_id = ? AND expires_at > ?",
        (person_id, time.time() + DAY - 5 * 60),
    ).fetchone()


@bp.route("/reset/<token>", methods=["GET", "POST"])
def reset(token: str):
    link = find_link(token, "reset") or abort(404)
    if request.method != "POST":
        return render_template("reset.html")
    password_hash = read_password(request.form)
    set_password(link["person_id"], password_hash)
    sign_in(link["person_id"])
    return redirect("/")
