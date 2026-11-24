"""Application settings, read from environment variables. No secrets are ever hardcoded."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent


def _load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip("\"'")
        if key and key not in os.environ:
            os.environ[key] = val


_load_env_file(PROJECT_DIR / ".env")
_load_env_file(BACKEND_DIR / ".env")


@dataclass
class Settings:
    database_path: str = field(default_factory=lambda: os.environ.get(
        "AA_DATABASE_PATH", str(BACKEND_DIR / "data" / "algebra_academy.db")))
    session_days: int = field(default_factory=lambda: int(os.environ.get("AA_SESSION_DAYS", "30")))
    cookie_secure: bool = field(default_factory=lambda: os.environ.get("AA_COOKIE_SECURE", "0") == "1")
    max_upload_mb: int = field(default_factory=lambda: int(os.environ.get("AA_MAX_UPLOAD_MB", "25")))
    frontend_dist: str = field(default_factory=lambda: os.environ.get(
        "AA_FRONTEND_DIST", str(PROJECT_DIR / "frontend" / "dist")))
    cors_origins: list[str] = field(default_factory=lambda: [
        o for o in os.environ.get("AA_CORS_ORIGINS", "http://localhost:5173").split(",") if o])
    # AI provider configuration (all optional). Keys are only ever read from the environment.
    ai_provider: str = field(default_factory=lambda: os.environ.get("AA_AI_PROVIDER", "none"))
    ai_base_url: str = field(default_factory=lambda: os.environ.get("AA_AI_BASE_URL", "https://api.openai.com/v1"))
    ai_api_key: str = field(default_factory=lambda: os.environ.get("AA_AI_API_KEY", ""))
    ai_model: str = field(default_factory=lambda: os.environ.get("AA_AI_MODEL", ""))
    # Bob Shell provider (AA_AI_PROVIDER=bob); the key itself is read by the `bob` CLI from BOB_API_KEY.
    bob_command: str = field(default_factory=lambda: os.environ.get("AA_BOB_COMMAND", "bob"))
    bob_max_cost: str = field(default_factory=lambda: os.environ.get("AA_BOB_MAX_COST", "0.5"))
    bob_team_id: str = field(default_factory=lambda: os.environ.get("AA_BOB_TEAM_ID", ""))


# Product constants (documented in docs/ARCHITECTURE.md)
PASS_THRESHOLD = 0.80
REMEDIAL_LESSON_COUNT = 5
MINI_ZH_QUESTION_COUNT = 10
MINI_ZH_DIFFICULTY_MIX = {"beginner": 3, "intermediate": 4, "advanced": 3}
ZH_REQUIRES_ALL_LESSONS = True
