import re
import time
from pathlib import Path

import pytest

from app import config, create_app
from tests.conftest import invite_path, join, sign_up


def login(client, name="Alex", password="alex-password"):
    return client.post("/login", data={"name": name, "password": password})


def test_a_missing_database_never_becomes_an_empty_plan(app, alex):
    create_app()
    assert login(app.test_client()).status_code == 302, "restarting keeps the plan"
    Path(config.DB_PATH).unlink()
    with pytest.raises(SystemExit):
        create_app()
    assert not Path(config.DB_PATH).exists()


def test_the_first_visit_is_sign_up_and_then_sign_in(app):
    c = app.test_client()
    assert c.get("/").location == "/signup"
    assert "/signup" in c.get("/login").text and "/login" in c.get("/signup").text
    assert sign_up(app.test_client()).location == "/invite"
    assert c.get("/").location == "/login"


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
    assert alex.get("/").location == "/login"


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
    assert app.test_client().get(path, follow_redirects=True).request.path == "/login"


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


def test_names_must_differ(app, alex):
    assert join(app.test_client(), invite_path(alex), "ALEX").status_code == 400


def test_strangers_only_see_login(app, alex, sam):
    c = app.test_client()
    for path in ("/", "/plan", "/plan.md", "/plan/print", "/swap", "/invite", "/answer/health"):
        assert c.get(path).location == "/login", path
    page = c.get("/login").text
    assert "Alex" not in page and "Sam" not in page


def test_login_ignores_case_and_lasts_a_year(app, alex):
    r = login(app.test_client(), "alex")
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
    assert alex.get("/").location == "/login"
    assert c.post(path, data={"password": "again-again"}).status_code == 404
    assert login(app.test_client(), password="brand-new-one").status_code == 302


def test_posts_from_other_sites_are_refused(alex):
    r = alex.post("/invite", headers={"Origin": "https://evil.example"})
    assert r.status_code == 403
