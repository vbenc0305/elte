"""Registration, login, logout, current user."""
from __future__ import annotations

import re
import sqlite3
import time
from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field

from .. import clock
from .. import db as dbm
from ..config import Settings
from ..deps import COOKIE, current_user, get_db, get_settings, user_public
from ..errors import AppError, conflict, unauthorized
from ..security import hash_password, new_token, token_digest, verify_password
from ..services import progress

router = APIRouter(prefix="/api/auth", tags=["auth"])

DEFAULT_SUBJECT = ("Algebra and Mathematics", "University-level linear algebra and mathematics, based on your lecture materials.")
_failures: dict[str, list[float]] = {}
MAX_FAILURES, WINDOW_SECONDS = 8, 300


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_.\-]+$")
    email: str = Field(min_length=5, max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=200)


class LoginIn(BaseModel):
    identifier: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=1, max_length=200)


def _set_cookie(response: Response, settings: Settings, token: str) -> None:
    response.set_cookie(COOKIE, token, max_age=settings.session_days * 86400, httponly=True, samesite="lax",
                        secure=settings.cookie_secure, path="/")


def _new_session(db: sqlite3.Connection, settings: Settings, user_id: int) -> str:
    token = new_token()
    dbm.execute(db, "INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?,?,?,?)",
                (token_digest(token), user_id, clock.now_iso(), (clock.now() + timedelta(days=settings.session_days)).isoformat(timespec="seconds")))
    return token


def ensure_default_subject(db: sqlite3.Connection, user_id: int) -> int:
    row = dbm.one(db, "SELECT id FROM subjects WHERE user_id = ? ORDER BY id LIMIT 1", (user_id,))
    if row:
        return row["id"]
    return dbm.execute(db, "INSERT INTO subjects (user_id, name, description, created_at) VALUES (?,?,?,?)",
                       (user_id, DEFAULT_SUBJECT[0], DEFAULT_SUBJECT[1], clock.now_iso()))


@router.post("/register", status_code=201)
def register(body: RegisterIn, response: Response, db: sqlite3.Connection = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    if dbm.scalar(db, "SELECT 1 FROM users WHERE username = ? OR email = ?", (body.username, body.email)):
        raise conflict("That username or email is already registered.", "user_exists")
    uid = dbm.execute(db, "INSERT INTO users (username, email, password_hash, created_at) VALUES (?,?,?,?)",
                      (body.username, body.email, hash_password(body.password), clock.now_iso()))
    ensure_default_subject(db, uid)
    _set_cookie(response, settings, _new_session(db, settings, uid))
    return {"user": user_public({**dbm.one(db, "SELECT * FROM users WHERE id = ?", (uid,)), "preferences": {}})}


@router.post("/login")
def login(body: LoginIn, response: Response, db: sqlite3.Connection = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    key = body.identifier.lower()
    now = time.monotonic()
    recent = [t for t in _failures.get(key, []) if now - t < WINDOW_SECONDS]
    if len(recent) >= MAX_FAILURES:
        raise AppError(429, "too_many_attempts", "Too many failed sign-in attempts. Please wait a few minutes.")
    user = dbm.one(db, "SELECT * FROM users WHERE username = ? OR email = ?", (body.identifier, body.identifier))
    if not user or not verify_password(body.password, user["password_hash"]):
        _failures[key] = recent + [now]
        raise unauthorized("Wrong username/email or password.")
    _failures.pop(key, None)
    ensure_default_subject(db, user["id"])
    _set_cookie(response, settings, _new_session(db, settings, user["id"]))
    return {"user": user_public({**user, "preferences": dbm.loads(user["preferences"], {})})}


@router.post("/logout")
def logout(request: Request, response: Response, db: sqlite3.Connection = Depends(get_db)) -> dict[str, bool]:
    token = request.cookies.get(COOKIE)
    if token:
        db.execute("DELETE FROM sessions WHERE token_hash = ?", (token_digest(token),))
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}


@router.get("/me")
def me(user: dict[str, Any] = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    subject_id = ensure_default_subject(db, user["id"])
    progress.refresh_chapter_statuses(db, user["id"], subject_id)
    return {"user": user_public(user)}
