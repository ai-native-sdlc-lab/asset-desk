import pytest


def test_manager_creates_item_and_member_sees_it(client, member, laptop):
    items = client.get("/api/items", headers=member).json()

    assert items == [{"id": laptop, "name": "노트북", "total_quantity": 3, "available": 3}]


def test_member_cannot_create_item(client, member):
    body = {"name": "모니터", "total_quantity": 1}
    assert client.post("/api/items", json=body, headers=member).status_code == 403


def test_duplicate_name_is_rejected(client, manager, laptop):
    body = {"name": " 노트북 ", "total_quantity": 1}
    assert client.post("/api/items", json=body, headers=manager).status_code == 409


@pytest.mark.parametrize(
    ("name", "quantity", "expected"),
    [
        ("가", 1, 201),
        ("가" * 100, 1000, 201),
        ("", 1, 422),
        ("   ", 1, 422),
        ("가" * 101, 1, 422),
        ("모니터", 0, 422),
        ("모니터", 1001, 422),
    ],
)
def test_item_boundaries(client, manager, name, quantity, expected):
    body = {"name": name, "total_quantity": quantity}
    assert client.post("/api/items", json=body, headers=manager).status_code == expected
