"""Time source. All services use this so that tests can simulate days passing."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

_frozen: datetime | None = None


def now() -> datetime:
    return _frozen if _frozen is not None else datetime.now(timezone.utc)


def now_iso() -> str:
    return now().isoformat(timespec="seconds")


def freeze(dt: datetime | None) -> None:
    """Freeze the clock (tests only). Pass None to resume real time."""
    global _frozen
    _frozen = dt


def advance(days: int = 0, hours: int = 0) -> None:
    global _frozen
    base = _frozen if _frozen is not None else datetime.now(timezone.utc)
    _frozen = base + timedelta(days=days, hours=hours)


def local_today(utc_offset_minutes: int = 0) -> date:
    """The user's current calendar day. `utc_offset_minutes` is minutes *east* of UTC."""
    return (now() + timedelta(minutes=utc_offset_minutes)).date()
