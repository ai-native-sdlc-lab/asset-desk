import pytest

from app import services
from app.models import Role
from app.security import verify_password


@pytest.fixture
def db(client):
    with client.app.state.session_factory() as session:
        yield session


def test_password_is_stored_as_salted_hash(db):
    first = services.create_user(db, "kim", "same-password", Role.MEMBER)
    second = services.create_user(db, "lee", "same-password", Role.MEMBER)

    assert "same-password" not in first.password_hash
    assert first.password_hash != second.password_hash
    assert verify_password("same-password", first.password_hash)
    assert not verify_password("other-password", first.password_hash)


def test_duplicate_username_is_rejected(db):
    with pytest.raises(services.Conflict):
        services.create_user(db, "member", "long-enough-password", Role.MEMBER)


@pytest.mark.parametrize(
    ("username", "password"), [("", "a" * 10), ("a" * 51, "a" * 10), ("kim", "a" * 9)]
)
def test_invalid_user_is_rejected(db, username, password):
    with pytest.raises(services.Invalid):
        services.create_user(db, username, password, Role.MEMBER)
