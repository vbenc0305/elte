from __future__ import annotations


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_auth_required(client):
    r = client.get("/api/dashboard")
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "unauthorized"


def test_register_login_logout(client):
    r = client.post("/api/auth/register", json={"username": "ann", "email": "ann@example.com", "password": "password-123"})
    assert r.status_code == 201
    assert "httponly" in r.headers["set-cookie"].lower()
    assert client.get("/api/auth/me").json()["user"]["username"] == "ann"
    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401
    bad = client.post("/api/auth/login", json={"identifier": "ann", "password": "wrong-password"})
    assert bad.status_code == 401
    ok = client.post("/api/auth/login", json={"identifier": "ann@example.com", "password": "password-123"})
    assert ok.status_code == 200


def test_register_validation(client):
    r = client.post("/api/auth/register", json={"username": "a", "email": "nope", "password": "x"})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_duplicate_user(client):
    body = {"username": "ann", "email": "ann@example.com", "password": "password-123"}
    assert client.post("/api/auth/register", json=body).status_code == 201
    assert client.post("/api/auth/register", json=body).status_code == 409


def test_empty_dashboard(client, user):
    d = client.get("/api/dashboard").json()
    assert d["has_content"] is False
    assert d["continue"]["kind"] == "import"
    assert d["level"]["level"] == 1
