import re

import pytest

from app import config, create_app, db, mail


@pytest.fixture
def app(tmp_path, monkeypatch):
    path = str(tmp_path / "plan.db")
    monkeypatch.setattr(config, "DB_PATH", path)
    monkeypatch.setattr(config, "SECRET_KEY", "test")
    monkeypatch.setattr(config, "SITE_URL", "http://localhost")
    flask_app = create_app()
    flask_app.config.update(TESTING=True)
    return flask_app


@pytest.fixture
def conn(app):
    c = db.connect(config.DB_PATH)
    yield c
    c.close()


def email_of(name) -> str:
    return f"{name.lower()}@example.com"


@pytest.fixture
def outbox(monkeypatch):
    """Email is set up, and this is what it sent."""
    sent = []
    monkeypatch.setattr(config, "SMTP_HOST", "mail.example.com")
    monkeypatch.setattr(mail, "send", lambda *message: sent.append(message))
    return sent


def sign_up(client, name="Alex"):
    form = {"name": name, "email": email_of(name), "password": "alex-password", "year": "2027"}
    return client.post("/signup", data=form)


def invite_path(client) -> str:
    return re.search(r"http://localhost(/join/[\w-]+)", client.get("/invite").text)[1]


def join(client, path, name="Sam"):
    form = {"name": name, "email": email_of(name), "password": "sams-password"}
    return client.post(path, data=form)


@pytest.fixture
def alex(app):
    c = app.test_client()
    sign_up(c)
    return c


@pytest.fixture
def sam(app, alex):
    c = app.test_client()
    join(c, invite_path(alex))
    return c
