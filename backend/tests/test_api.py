from src.auth.models import User
from src.core.security import hash_password


def _register_and_login(client, email: str, password: str = "pass1234") -> str:
    reg = client.post(
        "/auth/register",
        json={"email": email, "full_name": "Test User", "password": password},
    )
    assert reg.status_code == 201
    login = client.post("/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    return login.json()["access_token"]


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_register_login_and_me(client):
    token = _register_and_login(client, "alice@test.in")
    res = client.get("/auth/me", headers=_auth_header(token))
    assert res.status_code == 200
    assert res.json()["email"] == "alice@test.in"
    assert res.json()["role"] == "user"


def test_duplicate_active_token_returns_409(client, test_queue):
    token = _register_and_login(client, "bob@test.in")
    first = client.post(f"/queues/{test_queue.id}/tokens", headers=_auth_header(token))
    assert first.status_code == 201
    assert first.json()["token_number"] == 1
    assert first.json()["status"] == "waiting"

    second = client.post(f"/queues/{test_queue.id}/tokens", headers=_auth_header(token))
    assert second.status_code == 409


def test_cannot_cancel_another_users_token_returns_403(client, test_queue):
    owner_tok = _register_and_login(client, "owner@test.in")
    other_tok = _register_and_login(client, "other@test.in")

    booking = client.post(f"/queues/{test_queue.id}/tokens", headers=_auth_header(owner_tok))
    token_id = booking.json()["id"]

    res = client.patch(f"/tokens/{token_id}/cancel", headers=_auth_header(other_tok))
    assert res.status_code == 403


def test_call_next_requires_operator_and_advances_queue(client, db_session, test_queue):
    user_tok = _register_and_login(client, "passenger@test.in")
    client.post(f"/queues/{test_queue.id}/tokens", headers=_auth_header(user_tok))

    # Regular user is blocked
    forbidden = client.post(f"/queues/{test_queue.id}/call-next", headers=_auth_header(user_tok))
    assert forbidden.status_code == 403

    # Seed an operator inside the rolled-back test transaction
    op = User(
        email="op@test.in",
        full_name="Test Operator",
        hashed_password=hash_password("oppass123"),
        role="operator",
    )
    db_session.add(op)
    db_session.flush()
    op_login = client.post("/auth/login", json={"email": "op@test.in", "password": "oppass123"})
    op_tok = op_login.json()["access_token"]

    called = client.post(f"/queues/{test_queue.id}/call-next", headers=_auth_header(op_tok))
    assert called.status_code == 200
    assert called.json()["called_token"]["status"] == "called"
    assert called.json()["called_token"]["token_number"] == 1

    empty = client.post(f"/queues/{test_queue.id}/call-next", headers=_auth_header(op_tok))
    assert empty.status_code == 200
    assert empty.json()["completed_token_number"] == 1
    assert empty.json()["called_token"] is None