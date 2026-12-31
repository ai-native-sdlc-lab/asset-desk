from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import create_app, get_now
from app.models import Role, User
from app.security import hash_password

PASSWORD = "test-password-1"
PASSWORD_HASH = hash_password(PASSWORD)  # 해시 계산이 느려서 한 번만 한다
USERS = {
    "manager": Role.MANAGER,
    "manager2": Role.MANAGER,
    "member": Role.MEMBER,
    "other": Role.MEMBER,
}

Login = Callable[[str], dict[str, str]]


class Clock:
    """테스트가 정하는 현재 시각. 서울 기준 2026-03-10 09:00에서 시작한다."""

    def __init__(self) -> None:
        self.now = datetime(2026, 3, 10, 0, 0, tzinfo=UTC)

    def advance(self, **delta: float) -> None:
        self.now += timedelta(**delta)


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def client(tmp_path, clock: Clock) -> Iterator[TestClient]:
    app = create_app(f"sqlite:///{tmp_path}/test.db")
    app.dependency_overrides[get_now] = lambda: clock.now
    with TestClient(app) as test_client:
        with app.state.session_factory() as db:
            db.add_all(
                User(username=name, password_hash=PASSWORD_HASH, role=role)
                for name, role in USERS.items()
            )
            db.commit()
        yield test_client


@pytest.fixture
def login(client: TestClient) -> Login:
    def _login(username: str) -> dict[str, str]:
        response = client.post("/api/login", json={"username": username, "password": PASSWORD})
        assert response.status_code == 200
        return {"Authorization": f"Bearer {response.json()['token']}"}

    return _login


@pytest.fixture
def manager(login: Login) -> dict[str, str]:
    return login("manager")


@pytest.fixture
def member(login: Login) -> dict[str, str]:
    return login("member")


@pytest.fixture
def laptop(client: TestClient, manager: dict[str, str]) -> int:
    """보유 수량이 3개인 비품의 id."""
    response = client.post(
        "/api/items", json={"name": "노트북", "total_quantity": 3}, headers=manager
    )
    assert response.status_code == 201
    return response.json()["id"]
