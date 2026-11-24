"""SQLite access and migration runner."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def connect(path: str) -> sqlite3.Connection:
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if path != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    return conn


def migrate(conn: sqlite3.Connection) -> list[str]:
    """Apply pending SQL migrations in filename order. Returns the applied names."""
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL)")
    conn.commit()
    done = {r[0] for r in conn.execute("SELECT name FROM schema_migrations")}
    applied: list[str] = []
    for f in sorted(MIGRATIONS_DIR.glob("*.sql")):
        if f.name in done:
            continue
        conn.executescript("BEGIN;\n" + f.read_text(encoding="utf-8-sig") +
                           f"\nINSERT INTO schema_migrations(name, applied_at) VALUES ('{f.name}', datetime('now'));\nCOMMIT;")
        applied.append(f.name)
    return applied


# --- tiny query helpers -------------------------------------------------------------------

def q(db: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
    return [dict(r) for r in db.execute(sql, tuple(params)).fetchall()]


def one(db: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> dict[str, Any] | None:
    r = db.execute(sql, tuple(params)).fetchone()
    return dict(r) if r is not None else None


def scalar(db: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> Any:
    r = db.execute(sql, tuple(params)).fetchone()
    return r[0] if r is not None else None


def execute(db: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> int:
    """Run a write statement and return lastrowid."""
    return db.execute(sql, tuple(params)).lastrowid or 0


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def loads(value: str | None, default: Any = None) -> Any:
    if value is None or value == "":
        return default
    return json.loads(value)
