from datetime import timedelta
from urllib.parse import urlparse

import click
from flask import Flask, abort, g, redirect, render_template, request, url_for

from app import auth, config, db, routes
from app.errors import UserError


def create_app() -> Flask:
    if not config.SECRET_KEY:
        raise SystemExit("SECRET_KEY is not set.")
    db.prepare(config.DB_PATH)

    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=config.SECRET_KEY,
        MAX_CONTENT_LENGTH=256 * 1024,
        PERMANENT_SESSION_LIFETIME=timedelta(days=365),
        SESSION_COOKIE_SECURE=config.SITE_URL.startswith("https://"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        # Otherwise a late reply, even the icon's, brings the cookie back after signing out.
        SESSION_REFRESH_EACH_REQUEST=False,
    )

    @app.before_request
    def open_db():
        if request.endpoint == "static":
            return None
        origin = request.headers.get("Origin")
        if request.method == "POST" and origin and urlparse(origin).netloc != request.host:
            abort(403)
        g.db = db.connect(config.DB_PATH)
        return auth.require_login()

    @app.teardown_appcontext
    def close_db(_error):
        if "db" in g:
            g.db.close()

    @app.errorhandler(UserError)
    def user_error(e: UserError):
        return render_template("error.html", message=e.message, back=request.referrer), 400

    @app.errorhandler(404)
    def missing(_error):
        message = "That page doesn't exist, or its link has run out."
        return render_template("error.html", message=message, back="/"), 404

    @app.cli.command("reset-link")
    @click.argument("name")
    def reset_link(name: str):
        """Print a link that lets NAME choose a new password."""
        conn = db.connect(config.DB_PATH)
        person = conn.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
        if person is None:
            raise SystemExit(f"Nobody here is called {name}.")
        token = auth.new_link(conn, "reset", person["id"], days=1)
        conn.close()
        click.echo(f"{config.SITE_URL}/reset/{token}")

    app.register_blueprint(auth.bp)
    app.register_blueprint(routes.pages)
    app.register_blueprint(routes.api)

    @app.get("/favicon.ico")
    def favicon():
        return redirect(url_for("static", filename="icon.svg"))

    return app
