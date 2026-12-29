import re
from contextlib import closing

import pytest

from app import auth, config, create_app, db


@pytest.fixture
def app(tmp_path, monkeypatch):
    path = str(tmp_path / "plan.db")
    monkeypatch.setattr(config, "DB_PATH", path)
    monkeypatch.setattr(config, "SECRET_KEY", "test")
    monkeypatch.setattr(config, "SITE_URL", "http://localhost")
    db.create(path)
    flask_app = create_app()
    flask_app.config.update(TESTING=True)
    return flask_app


@pytest.fixture
def conn(app):
    c = db.connect(config.DB_PATH)
    yield c
    c.close()


def setup_path() -> str:
    with closing(db.connect(config.DB_PATH)) as conn:
        return f"/setup/{auth.new_link(conn, 'invite', None, days=7)}"


def set_up(client, path=None, name="Alex"):
    form = {"name": name, "password": "alex-password", "year": "2027"}
    return client.post(path or setup_path(), data=form)


def invite_path(client) -> str:
    return re.search(r"http://localhost(/join/[\w-]+)", client.get("/invite").text)[1]


def join(client, path, name="Sam"):
    return client.post(path, data={"name": name, "password": "sams-password"})


@pytest.fixture
def alex(app):
    c = app.test_client()
    set_up(c)
    return c


@pytest.fixture
def sam(app, alex):
    c = app.test_client()
    join(c, invite_path(alex))
    return c
