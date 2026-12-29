import re
import runpy
import time

import pytest

from app import config, create_app
from tests.conftest import invite_path, join, set_up, setup_path


def login(client, name="Alex", password="alex-password"):
    return client.post("/login", data={"name": name, "password": password})


def test_refuses_to_start_without_a_database(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "gone.db"))
    monkeypatch.setattr(config, "SECRET_KEY", "test")
    with pytest.raises(SystemExit):
        create_app()
    assert not (tmp_path / "gone.db").exists()


def test_nobody_can_start_without_the_setup_link(app, conn):
    c = app.test_client()
    assert "started this plan yet" in c.get("/").text
    assert set_up(c, "/setup/guess").status_code == 404
    assert conn.execute("SELECT count(*) FROM people").fetchone()[0] == 0


def test_create_db_prints_a_setup_link_until_someone_signs_up(app, capsys):
    def link():
        runpy.run_path("create_db.py")
        return re.search(r"http://localhost(/setup/[\w-]+)", capsys.readouterr().out)[1]

    old, new = link(), link()
    assert set_up(app.test_client(), old).status_code == 404
    assert set_up(app.test_client(), new).location == "/invite"
    with pytest.raises(SystemExit, match="already started"):
        link()


def test_setup_happens_once(app):
    path = setup_path()
    set_up(app.test_client(), path)
    assert set_up(app.test_client(), path, "Mallory").location == "/login"
    assert login(app.test_client(), "Mallory").status_code == 401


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
