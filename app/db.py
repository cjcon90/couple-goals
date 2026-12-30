import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE people (
    id INTEGER PRIMARY KEY CHECK (id IN (1, 2)),
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    photo BLOB,
    emails INTEGER NOT NULL DEFAULT 1,
    session_version INTEGER NOT NULL DEFAULT 1,
    fails INTEGER NOT NULL DEFAULT 0,
    locked_until REAL NOT NULL DEFAULT 0,
    answers_done INTEGER NOT NULL DEFAULT 0,
    promises_done INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE links (
    token TEXT PRIMARY KEY,
    kind TEXT NOT NULL CHECK (kind IN ('invite', 'reset')),
    person_id INTEGER REFERENCES people (id),
    expires_at REAL NOT NULL
);
CREATE TABLE answered (
    person_id INTEGER NOT NULL REFERENCES people (id),
    question TEXT NOT NULL,
    PRIMARY KEY (person_id, question)
);
CREATE TABLE goals (
    id INTEGER PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES people (id),
    question TEXT NOT NULL,
    text TEXT NOT NULL,
    who TEXT NOT NULL CHECK (who IN ('me', 'together', 'help')),
    when_kind TEXT CHECK (when_kind IN ('often', 'by')),
    often_n INTEGER,
    often_unit TEXT CHECK (often_unit IN ('week', 'month', 'year')),
    by_month INTEGER CHECK (by_month BETWEEN 1 AND 12),
    points_author INTEGER CHECK (points_author BETWEEN 1 AND 5),
    points_other INTEGER CHECK (points_other BETWEEN 1 AND 5),
    comment TEXT NOT NULL DEFAULT '',
    vote TEXT CHECK (vote IN ('in', 'maybe', 'no')),
    merged_into INTEGER REFERENCES goals (id),
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'done', 'dropped'))
);
CREATE TABLE promises (
    goal_id INTEGER PRIMARY KEY REFERENCES goals (id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    declined INTEGER NOT NULL DEFAULT 0
);
"""


def connect(path: str) -> sqlite3.Connection:
    # mode=rw: a missing file is an error, never a fresh empty plan.
    db = sqlite3.connect(f"file:{path}?mode=rw", uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def prepare(path: str) -> None:
    """Make the database on the very first run, and never again."""
    folder = Path(path).parent
    marker = folder / "in-use.txt"
    if not Path(path).exists():
        if marker.exists():
            raise SystemExit(f"{path} is missing. Put it back, or empty {folder} to start again.")
        folder.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.executescript(SCHEMA)
        db.close()
    marker.write_text("A year plan lives here. It won't start if the database goes missing.\n")
