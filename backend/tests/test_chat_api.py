import pytest
from app import create_app, db

@pytest.fixture
def client():
    app = create_app(test_config={
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with app.app_context():
        yield app.test_client()

def test_message_requires_text(client):
    resp = client.post("/api/chat/message", json={"message": ""})
    assert resp.status_code == 400

def test_unsafe_message_blocked(client):
    resp = client.post("/api/chat/message", json={"message": "how much ibuprofen should I take"})
    assert resp.status_code == 200
    assert "consult" in resp.get_json()["response"].lower()

def test_register_and_login(client):
    r = client.post("/api/auth/register", json={
        "username": "testuser", "email": "t@test.com", "password": "pass1234"
    })
    assert r.status_code == 201
    r = client.post("/api/auth/login", json={"email": "t@test.com", "password": "pass1234"})
    assert r.status_code == 200
    assert "token" in r.get_json()
