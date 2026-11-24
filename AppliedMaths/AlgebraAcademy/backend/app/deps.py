"""Request-scoped dependencies: database connection, authenticated user, settings, AI provider."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import Request

from . import clock
from . import db as dbm
from .config import Settings
from .errors import unauthorized
from .security import token_digest

COOKIE = "aa_session"


def get_db(request: Request) -> sqlite3.Connection:
    return request.state.db


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_ai(request: Request):
    return request.app.state.ai_provider


def current_user(request: Request) -> dict[str, Any]:
    token = request.cookies.get(COOKIE)
    if not token:
        auth = request.headers.get("authorization", "")
        if auth.lower().startswith("bearer "):
            token = auth[7:].strip()
    if not token:
        raise unauthorized()
    db: sqlite3.Connection = request.state.db
    row = dbm.one(db, """SELECT u.id, u.username, u.email, u.created_at, u.preferences, s.expires_at FROM sessions s
                         JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?""", (token_digest(token),))
    if not row or row["expires_at"] < clock.now_iso():
        raise unauthorized("Your session has expired. Please sign in again.")
    row["preferences"] = dbm.loads(row["preferences"], {})
    return row


def user_public(user: dict[str, Any]) -> dict[str, Any]:
    return {"id": user["id"], "username": user["username"], "email": user["email"], "created_at": user["created_at"],
            "preferences": user["preferences"]}
