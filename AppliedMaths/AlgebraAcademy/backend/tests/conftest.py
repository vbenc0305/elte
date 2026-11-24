from __future__ import annotations

import json
import re
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app import clock
from app.config import Settings
from app.main import create_app
from app.services.ai import NullProvider


@pytest.fixture(autouse=True)
def frozen_clock():
    clock.freeze(datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc))
    yield
    clock.freeze(None)


@pytest.fixture
def settings(tmp_path):
    return Settings(database_path=str(tmp_path / "test.db"), frontend_dist=str(tmp_path / "nodist"), ai_provider="none")


class ScriptedExerciseProvider:
    """Stands in for the AI: answers every exercise request with `count` valid questions that all cite passage S1."""
    name, available = "scripted", True

    def __init__(self):
        self.calls = 0

    def complete(self, system: str, user: str, max_tokens: int = 900) -> str:
        self.calls += 1
        n = int(re.search(r"Write (\d+) practice problems", user).group(1))
        items = []
        for i in range(n):
            tag = f"{self.calls}.{i}"
            kind = i % 3
            if kind == 0:
                items.append({"type": "numeric", "prompt": f"What is $2+2$? (variant {tag})", "answer": "4", "explanation": "2+2=4.", "hint": "Add.", "source": "S1"})
            elif kind == 1:
                items.append({"type": "true_false", "prompt": f"Zero is a vector in every vector space (variant {tag}).", "answer": True,
                              "explanation": "Axiom.", "hint": "Recall the axioms.", "source": "S1"})
            else:
                items.append({"type": "multiple_choice", "prompt": f"Pick the first option (variant {tag}).", "choices": ["A", "B", "C", "D"],
                              "answer": 0, "explanation": "First.", "hint": "Read the choices.", "source": "S1"})
        return json.dumps(items)


@pytest.fixture
def app(settings):
    return create_app(settings, ai_provider=ScriptedExerciseProvider())


@pytest.fixture
def client(app):
    with TestClient(app) as c:
        yield c


@pytest.fixture
def offline_client(settings):
    """A client without any AI provider configured."""
    with TestClient(create_app(settings, ai_provider=NullProvider())) as c:
        yield c


def register(client: TestClient, username: str = "student", password: str = "correct-horse-1"):
    r = client.post("/api/auth/register", json={"username": username, "email": f"{username}@example.com", "password": password})
    assert r.status_code == 201, r.text
    return r.json()["user"]


@pytest.fixture
def user(client):
    return register(client)

