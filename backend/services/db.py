import sqlite3
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS deployments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT NOT NULL,
    target TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('success', 'failed')),
    note TEXT DEFAULT '',
    deployed_at INTEGER NOT NULL
);
"""


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path):
    with connect(path) as conn:
        conn.executescript(SCHEMA)


def add_deployment(path, version, target, status, note=""):
    with connect(path) as conn:
        conn.execute(
            "INSERT INTO deployments (version, target, status, note, deployed_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (version, target, status, note, int(time.time())),
        )


def list_deployments(path, limit=50):
    with connect(path) as conn:
        rows = conn.execute(
            "SELECT id, version, target, status, note, deployed_at "
            "FROM deployments ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]
