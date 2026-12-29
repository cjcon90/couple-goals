from pathlib import Path

from app import auth, config, db

if not Path(config.DB_PATH).exists():
    db.create(config.DB_PATH)
conn = db.connect(config.DB_PATH)
if conn.execute("SELECT 1 FROM people").fetchone():
    raise SystemExit(f"The plan in {config.DB_PATH} has already started, leaving it alone.")
token = auth.new_link(conn, "invite", None, days=7)
print(f"To start, open {config.SITE_URL}/setup/{token}")
