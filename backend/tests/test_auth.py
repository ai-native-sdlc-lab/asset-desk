from conftest import PASSWORD


def test_wrong_password_and_unknown_user_look_the_same(client):
    wrong = client.post("/api/login", json={"username": "member", "password": "wrong-password"})
    unknown = client.post("/api/login", json={"username": "nobody", "password": PASSWORD})

    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_api_requires_login(client):
    assert client.get("/api/items").status_code == 401
    assert client.get("/api/loans").status_code == 401
    bad_token = {"Authorization": "Bearer not-a-token"}
    assert client.get("/api/items", headers=bad_token).status_code == 401


def test_session_expires_after_eight_hours(client, member, clock):
    clock.advance(hours=7, minutes=59)
    assert client.get("/api/items", headers=member).status_code == 200

    clock.advance(minutes=1)
    assert client.get("/api/items", headers=member).status_code == 401


def test_logout_invalidates_the_token(client, member):
    assert client.post("/api/logout", headers=member).status_code == 204
    assert client.get("/api/items", headers=member).status_code == 401
