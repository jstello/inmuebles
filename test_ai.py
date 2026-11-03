from fastapi.testclient import TestClient

import backend.main as main
from backend.auth import AuthenticatedUser, require_firebase_user
from backend.main import app


def test_api_routes_require_authentication():
    client = TestClient(app)

    reservations = client.get("/api/reservations")
    availability = client.get("/api/availability?target_date=2026-04-11")
    chat = client.post("/api/chat", json={"message": "hola", "history": []})
    unknown = client.get("/api/unknown")

    assert reservations.status_code == 401
    assert availability.status_code == 401
    assert chat.status_code == 401
    assert unknown.status_code == 401


def test_reservations_allow_verified_user(monkeypatch):
    app.dependency_overrides[require_firebase_user] = lambda: AuthenticatedUser(
        uid="user-1",
        email="verified@example.com",
        name="Verified User",
    )
    monkeypatch.setattr(main, "get_all_reservations", lambda: [{"id": "event-1"}])

    try:
        response = TestClient(app).get("/api/reservations")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == [{"id": "event-1"}]


def test_chat_uses_verified_identity_not_request_body(monkeypatch):
    captured = {}

    def fake_chat_response(message, user_email=None, user_name=None, history=None):
        captured.update(
            {
                "message": message,
                "user_email": user_email,
                "user_name": user_name,
                "history": history,
            }
        )
        return "ok"

    app.dependency_overrides[require_firebase_user] = lambda: AuthenticatedUser(
        uid="user-1",
        email="verified@example.com",
        name="Verified User",
    )
    monkeypatch.setattr(main, "get_chat_response", fake_chat_response)

    try:
        response = TestClient(app).post(
            "/api/chat",
            json={
                "message": "hola",
                "user_email": "attacker@example.com",
                "user_name": "Attacker",
                "history": [{"role": "user", "content": "antes"}],
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"response": "ok"}
    assert captured == {
        "message": "hola",
        "user_email": "verified@example.com",
        "user_name": "Verified User",
        "history": [{"role": "user", "content": "antes"}],
    }
