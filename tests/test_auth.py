import re
import time
from pathlib import Path

import pytest

from app import config, create_app
from tests.conftest import email_of, invite_path, join, sign_up


def login(client, name="Alex", password="alex-password"):
    return client.post("/login", data={"email": email_of(name), "password": password})


def test_a_missing_database_never_becomes_an_empty_plan(app, alex):
    create_app()
    assert login(app.test_client()).status_code == 302, "restarting keeps the plan"
    Path(config.DB_PATH).unlink()
    with pytest.raises(SystemExit):
        create_app()
    assert not Path(config.DB_PATH).exists()


def test_the_welcome_page_offers_what_you_can_do(app):
    c = app.test_client()
    assert c.get("/").location == "/welcome"
    assert "Get started" in c.get("/welcome").text and "/login" in c.get("/welcome").text
    alex = app.test_client()
    assert sign_up(alex).location == "/invite"
    assert "invite code" in c.get("/welcome").text and "Get started" not in c.get("/welcome").text
    join(app.test_client(), invite_path(alex))
    assert "/login" in c.get("/welcome").text and "/signup" not in c.get("/welcome").text


@pytest.mark.parametrize("today, year", [("2026-12-29", 2027), ("2027-01-02", 2027)])
def test_signing_up_around_new_year_offers_the_year_ahead(app, monkeypatch, today, year):
    monkeypatch.setattr("time.localtime", lambda: time.strptime(today, "%Y-%m-%d"))
    assert f'value="{year}"' in app.test_client().get("/signup").text


def test_nobody_signs_up_second_without_the_code(app, alex, conn):
    c = app.test_client()
    sign_up(c, "Mallory")
    assert join(c, "/join/ABCD-2345", "Mallory").status_code == 404
    assert conn.execute("SELECT count(*) FROM people").fetchone()[0] == 1


def test_the_code_can_be_typed_any_old_way(app, alex):
    path = invite_path(alex)
    typed = path.removeprefix("/join/").replace("-", " ").lower()
    c = app.test_client()
    assert c.post("/signup", data={"code": f" {typed}"}).location == path
    assert "Alex" in c.get(path).text
    assert "Alex" not in c.get("/signup").text


def test_a_phone_from_an_old_plan_isnt_signed_in_to_a_new_one(app, alex, conn):
    with conn:
        for table in ("links", "settings", "people"):
            conn.execute(f"DELETE FROM {table}")
    sign_up(app.test_client(), "Sam")
    assert alex.get("/").location == "/welcome"


def test_invite_works_once(app, alex):
    path = invite_path(alex)
    join(app.test_client(), path)
    assert join(app.test_client(), path, "Mallory").location == "/"
    assert login(app.test_client(), "Mallory").status_code == 401
    assert alex.get("/invite").location == "/"


def test_old_links_still_lead_back_in(app, alex):
    path = invite_path(alex)
    sam = app.test_client()
    join(sam, path)
    assert "Your name" not in sam.get(path, follow_redirects=True).text
    assert app.test_client().get(path, follow_redirects=True).request.path == "/welcome"


def test_invite_expires_after_a_week(app, alex, monkeypatch):
    path = invite_path(alex)
    later = time.time() + 7 * 86400 + 1
    monkeypatch.setattr("time.time", lambda: later)
    assert join(app.test_client(), path).status_code == 404


def test_a_new_invite_replaces_the_old_one(app, alex):
    old = invite_path(alex)
    alex.post("/invite")
    assert invite_path(alex) != old
    assert join(app.test_client(), old).status_code == 404


def test_names_and_emails_must_differ(app, alex, conn):
    path, c = invite_path(alex), app.test_client()
    form = {"name": "Sam", "email": "sam@example.com", "password": "sams-password"}
    assert c.post(path, data=form | {"name": "ALEX"}).status_code == 400
    assert c.post(path, data=form | {"email": "ALEX@example.com"}).status_code == 400
    assert c.post(path, data=form | {"email": "sam"}).status_code == 400
    assert conn.execute("SELECT count(*) FROM people").fetchone()[0] == 1


def test_strangers_only_see_login(app, alex, sam):
    c = app.test_client()
    for path in ("/", "/plan", "/plan.md", "/plan/print", "/swap", "/invite", "/answer/health"):
        assert c.get(path).location == "/welcome", path
    page = c.get("/welcome").text + c.get("/login").text
    assert "Alex" not in page and "Sam" not in page


def test_login_ignores_case_and_lasts_a_year(app, alex):
    r = login(app.test_client(), "ALEX")
    assert r.status_code == 302
    assert "Expires=" in r.headers["Set-Cookie"] and "HttpOnly" in r.headers["Set-Cookie"]
    assert app.permanent_session_lifetime.days == 365


def test_ten_wrong_passwords_lock_for_15_minutes(app, alex, monkeypatch):
    c = app.test_client()
    for _ in range(10):
        assert login(c, password="nope").status_code == 401
    assert login(c).status_code == 401
    assert alex.get("/").status_code == 200, "people already signed in aren't affected"
    later = time.time() + 15 * 60 + 1
    monkeypatch.setattr("time.time", lambda: later)
    assert login(c).status_code == 302


def test_reset_link_changes_password_and_signs_out_old_phones(app, alex):
    out = app.test_cli_runner().invoke(args=["reset-link", "Alex"]).output
    path = re.search(r"http://localhost(/reset/\S+)", out)[1]
    c = app.test_client()
    assert c.post(path, data={"password": "brand-new-one"}).status_code == 302
    assert c.get("/").status_code == 200
    assert alex.get("/").location == "/welcome"
    assert c.post(path, data={"password": "again-again"}).status_code == 404
    assert login(app.test_client(), password="brand-new-one").status_code == 302


def test_a_forgotten_password_is_reset_by_email(app, alex, outbox):
    c = app.test_client()
    assert "/forgot" in c.get("/login").text
    for _ in range(2):
        assert "on its way" in c.post("/forgot", data={"email": "Alex@example.com"}).text
    [(_to, _subject, _text, on_failure)] = outbox  # asking twice in a row sends one email
    on_failure()
    c.post("/forgot", data={"email": "alex@example.com"})
    to, _subject, text, _on_failure = outbox[1]
    assert to == "alex@example.com"
    path = re.search(r"http://localhost(/reset/\S+)", text)[1]
    assert c.post(path, data={"password": "brand-new-one"}).status_code == 302
    assert login(app.test_client(), password="brand-new-one").status_code == 302


def test_strangers_cant_find_out_who_has_an_account(app, alex, outbox):
    page = app.test_client().post("/forgot", data={"email": "mallory@example.com"}).text
    assert "on its way" in page and not outbox


def test_without_email_nothing_offers_to_send_one(app, alex):
    c = app.test_client()
    assert "/forgot" not in c.get("/login").text
    assert c.get("/forgot").status_code == 404


def test_changing_your_email_or_password_needs_the_current_one(app, alex, sam):
    other_phone = app.test_client()
    login(other_phone)
    form = {"email": "new@example.com", "password": "brand-new-one", "current": "alex-password"}
    assert alex.post("/api/account", json=form | {"current": "nope"}).status_code == 400
    assert alex.post("/api/account", json=form | {"email": "SAM@example.com"}).status_code == 400
    assert alex.post("/api/account", json=form | {"password": "short"}).status_code == 400
    assert alex.get("/api/state").json["me"]["email"] == "alex@example.com", "all of it or none"
    assert alex.post("/api/account", json=form).json["me"]["email"] == "new@example.com"
    assert alex.get("/").status_code == 200, "this phone stays signed in"
    assert other_phone.get("/").location == "/welcome"
    new = {"email": "new@example.com", "password": "brand-new-one"}
    assert app.test_client().post("/login", data=new).status_code == 302


@pytest.mark.parametrize("change", [{"email": "new@example.com"}, {"password": "brand-new-one"}])
def test_a_reset_link_dies_when_the_email_or_password_changes(app, alex, outbox, change):
    app.test_client().post("/forgot", data={"email": "alex@example.com"})
    path = re.search(r"http://localhost(/reset/\S+)", outbox[0][2])[1]
    form = {"email": "alex@example.com", "password": "", "current": "alex-password"}
    assert alex.post("/api/account", json=form | change).status_code == 200
    assert app.test_client().get(path).status_code == 404


def test_an_empty_new_password_keeps_the_old_one(app, alex):
    form = {"email": "new@example.com", "password": "", "current": "alex-password"}
    assert alex.post("/api/account", json=form).status_code == 200
    old = {"email": "new@example.com", "password": "alex-password"}
    assert app.test_client().post("/login", data=old).status_code == 302


def test_signing_out(alex):
    assert "Set-Cookie" not in alex.get("/static/icon.svg").headers, "late replies undo signing out"
    assert alex.post("/signout").location == "/welcome"
    assert alex.get("/").location == "/welcome"


def test_posts_from_other_sites_are_refused(alex):
    r = alex.post("/invite", headers={"Origin": "https://evil.example"})
    assert r.status_code == 403
