from concurrent.futures import ThreadPoolExecutor

import pytest


def request_loan(client, headers, item_id, quantity=1, due_date="2026-03-20"):
    body = {"item_id": item_id, "quantity": quantity, "due_date": due_date}
    return client.post("/api/loans", json=body, headers=headers)


def available(client, headers):
    return client.get("/api/items", headers=headers).json()[0]["available"]


def test_loan_from_request_to_return(client, manager, member, laptop):
    loan = request_loan(client, member, laptop, quantity=2).json()
    assert (loan["status"], loan["borrower"], loan["item_name"]) == (
        "requested",
        "member",
        "노트북",
    )
    assert available(client, member) == 3

    approved = client.post(f"/api/loans/{loan['id']}/approve", headers=manager)
    assert approved.json()["status"] == "approved"
    assert available(client, member) == 1

    returned = client.post(f"/api/loans/{loan['id']}/return", headers=member)
    assert returned.json()["status"] == "returned"
    assert available(client, member) == 3


@pytest.mark.parametrize(
    ("quantity", "due_date", "expected"),
    [
        (1, "2026-03-10", 201),
        (3, "2026-04-09", 201),
        (0, "2026-03-20", 422),
        (6, "2026-03-20", 422),
        (4, "2026-03-20", 409),
        (1, "2026-03-09", 422),
        (1, "2026-04-10", 422),
    ],
)
def test_request_boundaries(client, member, laptop, quantity, due_date, expected):
    assert request_loan(client, member, laptop, quantity, due_date).status_code == expected


def test_today_follows_seoul_time(client, login, laptop, clock):
    clock.advance(hours=15)  # 서울은 3월 11일 0시, UTC는 아직 3월 10일
    member = login("member")

    assert request_loan(client, member, laptop, due_date="2026-03-10").status_code == 422
    assert request_loan(client, member, laptop, due_date="2026-03-11").status_code == 201


def test_unknown_item(client, member):
    assert request_loan(client, member, 999).status_code == 404


def test_member_cannot_approve_or_reject(client, member, login, laptop):
    loan_id = request_loan(client, member, laptop).json()["id"]
    other = login("other")

    assert client.post(f"/api/loans/{loan_id}/approve", headers=other).status_code == 403
    response = client.post(f"/api/loans/{loan_id}/reject", json={"reason": "x"}, headers=member)
    assert response.status_code == 403


def test_manager_cannot_decide_own_request(client, manager, login, laptop):
    loan_id = request_loan(client, manager, laptop).json()["id"]

    assert client.post(f"/api/loans/{loan_id}/approve", headers=manager).status_code == 403
    manager2 = login("manager2")
    assert client.post(f"/api/loans/{loan_id}/approve", headers=manager2).status_code == 200


def test_reject_needs_reason_and_keeps_stock(client, manager, member, laptop):
    loan_id = request_loan(client, member, laptop).json()["id"]
    url = f"/api/loans/{loan_id}/reject"

    assert client.post(url, json={"reason": "  "}, headers=manager).status_code == 422
    rejected = client.post(url, json={"reason": "점검 중"}, headers=manager).json()
    assert (rejected["status"], rejected["reject_reason"]) == ("rejected", "점검 중")
    assert available(client, member) == 3


def test_decision_and_return_happen_only_once(client, manager, member, laptop):
    loan_id = request_loan(client, member, laptop).json()["id"]
    approve, give_back = f"/api/loans/{loan_id}/approve", f"/api/loans/{loan_id}/return"

    assert client.post(give_back, headers=member).status_code == 409
    assert client.post(approve, headers=manager).status_code == 200
    assert client.post(approve, headers=manager).status_code == 409
    assert client.post(give_back, headers=member).status_code == 200
    assert client.post(give_back, headers=member).status_code == 409
    assert available(client, member) == 3


def test_stock_is_checked_again_on_approval(client, manager, member, laptop):
    first = request_loan(client, member, laptop, quantity=2).json()["id"]
    second = request_loan(client, member, laptop, quantity=2).json()["id"]

    assert client.post(f"/api/loans/{first}/approve", headers=manager).status_code == 200
    assert client.post(f"/api/loans/{second}/approve", headers=manager).status_code == 409
    statuses = [loan["status"] for loan in client.get("/api/loans", headers=member).json()]
    assert statuses == ["approved", "requested"]


def test_concurrent_approvals_do_not_exceed_stock(client, manager, member, laptop):
    loan_ids = [request_loan(client, member, laptop, quantity=2).json()["id"] for _ in range(4)]

    def approve(loan_id):
        return client.post(f"/api/loans/{loan_id}/approve", headers=manager).status_code

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(approve, loan_ids))

    assert sorted(results) == [200, 409, 409, 409]
    assert available(client, member) == 1


def test_member_sees_only_own_loans(client, manager, member, login, laptop):
    loan_id = request_loan(client, member, laptop).json()["id"]
    client.post(f"/api/loans/{loan_id}/approve", headers=manager)
    other = login("other")

    assert client.get("/api/loans", headers=other).json() == []
    assert client.post(f"/api/loans/{loan_id}/return", headers=other).status_code == 404
    assert len(client.get("/api/loans", headers=manager).json()) == 1


def test_overdue_starts_the_day_after_due_date(client, manager, member, laptop, clock, login):
    loan_id = request_loan(client, member, laptop, due_date="2026-03-10").json()["id"]
    client.post(f"/api/loans/{loan_id}/approve", headers=manager)

    assert client.get("/api/loans", headers=member).json()[0]["overdue"] is False
    clock.advance(days=1)
    assert client.get("/api/loans", headers=login("member")).json()[0]["overdue"] is True
