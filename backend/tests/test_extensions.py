import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from threading import Barrier

import pytest
from conftest import PASSWORD, PASSWORD_HASH
from fastapi.testclient import TestClient
from sqlalchemy import event, text
from sqlalchemy.exc import IntegrityError

from app.main import create_app, get_now

# 연장 기능이 없던 버전이 만든 문장이다(줄 끝 빈칸만 뺐다). 모델에서 만들면 새 테이블이 섞인다.
OLD_SCHEMA = """
CREATE TABLE users (
	id INTEGER NOT NULL,
	username VARCHAR(50) NOT NULL,
	password_hash VARCHAR(200) NOT NULL,
	role VARCHAR(7) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (username),
	CONSTRAINT role CHECK (role IN ('member', 'manager'))
);
CREATE TABLE items (
	id INTEGER NOT NULL,
	name VARCHAR(100) NOT NULL,
	total_quantity INTEGER NOT NULL,
	on_loan INTEGER NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT on_loan_in_range CHECK (on_loan >= 0 AND on_loan <= total_quantity),
	UNIQUE (name)
);
CREATE TABLE login_sessions (
	token_hash VARCHAR(64) NOT NULL,
	user_id INTEGER NOT NULL,
	expires_at DATETIME NOT NULL,
	PRIMARY KEY (token_hash),
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE TABLE loans (
	id INTEGER NOT NULL,
	item_id INTEGER NOT NULL,
	borrower_id INTEGER NOT NULL,
	quantity INTEGER NOT NULL,
	due_date DATE NOT NULL,
	status VARCHAR(9) NOT NULL,
	requested_at DATETIME NOT NULL,
	decided_by_id INTEGER,
	decided_at DATETIME,
	reject_reason VARCHAR(200),
	returned_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(item_id) REFERENCES items (id),
	FOREIGN KEY(borrower_id) REFERENCES users (id),
	CONSTRAINT loanstatus CHECK (status IN ('requested', 'approved', 'rejected', 'returned')),
	FOREIGN KEY(decided_by_id) REFERENCES users (id)
);
CREATE INDEX ix_loans_borrower_id ON loans (borrower_id);
"""
SELECT_OLD_ROWS = (
    "SELECT * FROM users",
    "SELECT * FROM items",
    "SELECT * FROM login_sessions",
    "SELECT * FROM loans",
)
OLD_TIME = "2026-03-02 00:00:00.000000"
OLD_LOANS = [
    (1, 1, 1, 1, "2026-03-20", "approved", OLD_TIME, 2, OLD_TIME, None, None),
    (2, 1, 1, 2, "2026-03-25", "requested", OLD_TIME, None, None, None, None),
    (3, 1, 1, 1, "2026-03-20", "rejected", OLD_TIME, 2, OLD_TIME, "점검 중", None),
    (4, 1, 1, 1, "2026-03-05", "returned", OLD_TIME, 2, OLD_TIME, None, OLD_TIME),
]

# 연장 기능이 생기기 전부터 대여 응답에 있던 항목.
LOAN_FIELDS = {
    "id",
    "item_id",
    "item_name",
    "borrower",
    "quantity",
    "due_date",
    "status",
    "overdue",
    "requested_at",
    "reject_reason",
}
MALFORMED_BODIES = [{}, {"due_date": ""}, {"due_date": "다음 주"}]

NOT_ON_LOAN = (409, "대여 중인 비품만 연장할 수 있습니다")
OVERDUE = (409, "연체된 대여는 연장할 수 없습니다")
ALREADY_EXTENDED = (409, "이미 연장한 대여입니다. 연장은 한 번만 할 수 있습니다")
NOT_LATER = (422, "새 반납 기한은 지금 기한보다 늦어야 합니다")
TOO_LATE = (422, "새 반납 기한은 오늘부터 30일 이내여야 합니다")
NOT_FOUND = (404, "대여 내역을 찾을 수 없습니다")


@pytest.fixture
def old_database(tmp_path):
    """연장 기능이 없던 버전으로 쓰던 DB 파일."""
    path = tmp_path / "old.db"
    with closing(sqlite3.connect(path)) as db:
        db.executescript(OLD_SCHEMA)
        db.executemany(
            "INSERT INTO users VALUES (?, ?, ?, ?)",
            [(1, "member", PASSWORD_HASH, "member"), (2, "manager", PASSWORD_HASH, "manager")],
        )
        db.execute("INSERT INTO items VALUES (1, '노트북', 3, 1)")
        db.executemany("INSERT INTO loans VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", OLD_LOANS)
        db.commit()
    return path


@contextmanager
def start_app(path, clock):
    app = create_app(f"sqlite:///{path}")
    app.dependency_overrides[get_now] = lambda: clock.now
    with TestClient(app) as client:
        yield client


def sign_in(client, username):
    """conftest의 login은 기본 DB에만 쓸 수 있어, 따로 시작한 앱에는 이것을 쓴다."""
    body = {"username": username, "password": PASSWORD}
    token = client.post("/api/login", json=body).json()["token"]
    return {"Authorization": f"Bearer {token}"}


def read_database(path):
    """테이블과 인덱스를 만든 문장, 그리고 전부터 있던 테이블의 내용."""
    with closing(sqlite3.connect(path)) as db:
        schema = dict(db.execute("SELECT name, sql FROM sqlite_master"))
        rows = {query: db.execute(query).fetchall() for query in SELECT_OLD_ROWS}
    return schema, rows


def run_sql(client, statement, **values):
    """화면과 API로는 볼 수 없는 것을 DB에서 바로 보거나 바꾼다."""
    with client.app.state.session_factory() as db:
        result = db.execute(text(statement), values)
        rows = [tuple(row) for row in result] if result.returns_rows else []
        db.commit()
    return rows


@contextmanager
def before_each_statement(client, listener):
    """DB로 문장이 나가기 직전마다 listener를 부른다."""
    engine = client.app.state.session_factory.kw["bind"]

    def call_listener(_connection, _cursor, statement, *_rest):
        listener(statement)

    event.listen(engine, "before_cursor_execute", call_listener)
    try:
        yield
    finally:
        event.remove(engine, "before_cursor_execute", call_listener)


@contextmanager
def before_due_date_changes(client, *actions):
    """기한을 바꾸는 문장이 나가기 직전마다 actions를 하나씩 끝낸다."""
    waiting = list(actions)

    def run_next(statement):
        # 끼어든 요청이 기한을 바꿀 때는 waiting이 비어 있어 다시 끼어들지 않는다.
        if statement.startswith("UPDATE loans SET due_date") and waiting:
            waiting.pop()()

    with before_each_statement(client, run_next):
        yield
    assert waiting == [], "기한을 바꾸는 문장이 나가지 않아 끼어들지 못했다"


def approved_loan(client, borrower, manager, item_id, due_date="2026-03-20"):
    """승인까지 끝난 대여의 id."""
    body = {"item_id": item_id, "quantity": 1, "due_date": due_date}
    loan_id = client.post("/api/loans", json=body, headers=borrower).json()["id"]
    assert client.post(f"/api/loans/{loan_id}/approve", headers=manager).status_code == 200
    return loan_id


def extend(client, headers, loan_id, due_date="2026-03-25"):
    return client.post(f"/api/loans/{loan_id}/extend", json={"due_date": due_date}, headers=headers)


def find_loan(client, headers, loan_id):
    loans = client.get("/api/loans", headers=headers).json()
    return next(loan for loan in loans if loan["id"] == loan_id)


def available(client, headers):
    return client.get("/api/items", headers=headers).json()[0]["available"]


def stored(client, loan_id):
    """DB에 있는 대여 한 줄과 그 대여의 연장 기록."""
    loan = run_sql(client, "SELECT * FROM loans WHERE id = :id", id=loan_id)
    records = run_sql(
        client,
        "SELECT previous_due_date, new_due_date, username, extended_at"
        " FROM loan_extensions JOIN users ON users.id = extended_by_id WHERE loan_id = :id",
        id=loan_id,
    )
    return loan, records


def assert_reason(response, reason):
    code, message = reason
    assert (response.status_code, response.json()) == (code, {"detail": message})


def assert_refused(client, headers, loan_id, due_date, reason):
    """이유를 알리고, 대여와 기록은 그대로인지 함께 본다."""
    before = stored(client, loan_id)
    assert_reason(extend(client, headers, loan_id, due_date), reason)
    assert stored(client, loan_id) == before


def add_record(client, loan_id):
    """요청을 거치지 않고 관리자가 연장한 기록만 넣는다."""
    run_sql(
        client,
        "INSERT INTO loan_extensions"
        " (loan_id, previous_due_date, new_due_date, extended_by_id, extended_at)"
        " SELECT :loan_id, '2026-03-20', '2026-03-30', id, '2026-03-10 00:00:00.000000'"
        " FROM users WHERE username = 'manager'",
        loan_id=loan_id,
    )


# --- 데이터 모델과 전에 만든 DB ---


def test_starting_on_an_old_database_only_adds_the_extension_table(old_database, clock):
    old_schema, old_rows = read_database(old_database)

    with start_app(old_database, clock) as client:
        schema, rows = read_database(old_database)
        loans = client.get("/api/loans", headers=sign_in(client, "member")).json()

    added = {name for name in schema.keys() - old_schema.keys() if not name.startswith("ix_")}
    assert added == {"loan_extensions"}
    assert {name: schema[name] for name in old_schema} == old_schema
    assert rows == old_rows
    assert [
        (loan["id"], loan["quantity"], loan["due_date"], loan["status"], loan["reject_reason"])
        for loan in loans
    ] == [(row[0], row[3], row[4], row[5], row[9]) for row in OLD_LOANS]
    assert [loan["extended"] for loan in loans] == [False] * len(OLD_LOANS)


def test_old_loan_is_extended_and_stays_extended_after_a_restart(old_database, clock):
    old_loan_id = OLD_LOANS[0][0]

    with start_app(old_database, clock) as client:
        response = extend(client, sign_in(client, "member"), old_loan_id, "2026-03-25")
        assert response.status_code == 200
        assert (response.json()["due_date"], response.json()["extended"]) == ("2026-03-25", True)

    with start_app(old_database, clock) as client:
        member = sign_in(client, "member")
        assert find_loan(client, member, old_loan_id) == response.json()
        assert_refused(client, member, old_loan_id, "2026-03-30", ALREADY_EXTENDED)


def test_database_refuses_a_second_record_of_the_same_loan(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)
    add_record(client, loan_id)

    with pytest.raises(IntegrityError, match="UNIQUE"):
        add_record(client, loan_id)
    assert run_sql(client, "SELECT loan_id FROM loan_extensions") == [(loan_id,)]
    # 제약이면 지울 때 데이터를 옮겨야 한다. 따로 만든 인덱스("c")여야 한다.
    indexes = run_sql(client, "SELECT \"unique\", origin FROM pragma_index_list('loan_extensions')")
    assert indexes == [(1, "c")]


# --- 대여 조회 ---


def test_loan_responses_only_gain_whether_it_was_extended(client, manager, member, laptop):
    url, body = "/api/loans", {"item_id": laptop, "quantity": 1, "due_date": "2026-03-20"}
    first, second = (client.post(url, json=body, headers=member).json() for _ in range(2))
    approved = client.post(f"{url}/{first['id']}/approve", headers=manager).json()
    returned = client.post(f"{url}/{first['id']}/return", headers=member).json()
    reason = {"reason": "점검 중"}
    rejected = client.post(f"{url}/{second['id']}/reject", json=reason, headers=manager).json()
    listed = client.get(url, headers=member).json()

    for loan in [first, second, approved, returned, rejected, *listed]:
        assert loan.keys() == LOAN_FIELDS | {"extended"}
        assert loan["extended"] is False


def test_listing_takes_as_many_queries_for_20_loans_as_for_one(client, member, laptop):
    body = {"item_id": laptop, "quantity": 1, "due_date": "2026-03-20"}

    def count_queries(loans):
        statements = []
        with before_each_statement(client, statements.append):
            assert len(client.get("/api/loans", headers=member).json()) == loans
        return len(statements)

    client.post("/api/loans", json=body, headers=member)
    for_one = count_queries(loans=1)
    for _ in range(19):
        client.post("/api/loans", json=body, headers=member)
    assert count_queries(loans=20) == for_one


# --- 연장과 권한 ---


def test_borrower_extends_and_only_the_due_date_changes(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)
    before, stock = find_loan(client, member, loan_id), available(client, member)

    response = extend(client, member, loan_id, "2026-03-25")

    assert response.status_code == 200
    assert response.json() == {**before, "due_date": "2026-03-25", "extended": True}
    assert find_loan(client, member, loan_id) == response.json()
    assert available(client, member) == stock


def test_extended_loan_is_overdue_the_day_after_the_new_due_date(
    client, manager, member, laptop, clock, login
):
    loan_id = approved_loan(client, member, manager, laptop)
    extend(client, member, loan_id, "2026-03-25")

    clock.advance(days=15)  # 3월 25일
    assert find_loan(client, login("member"), loan_id)["overdue"] is False
    clock.advance(days=1)
    assert find_loan(client, login("member"), loan_id)["overdue"] is True


@pytest.mark.parametrize("borrower", ["member", "manager"])
def test_manager_extends_loans_of_others_and_their_own(client, manager, login, laptop, borrower):
    loan_id = approved_loan(client, login(borrower), login("manager2"), laptop)

    response = extend(client, manager, loan_id, "2026-03-25")

    assert response.status_code == 200
    assert (response.json()["borrower"], response.json()["due_date"]) == (borrower, "2026-03-25")


def test_record_keeps_both_due_dates_who_extended_and_when(client, manager, member, laptop, clock):
    loan_id = approved_loan(client, member, manager, laptop)
    clock.advance(minutes=30)

    extend(client, manager, loan_id, "2026-03-25")

    _, records = stored(client, loan_id)
    assert records == [("2026-03-20", "2026-03-25", "manager", "2026-03-10 00:30:00.000000")]


def test_list_tells_extended_loans_from_the_others(client, manager, member, laptop):
    extended, untouched = (approved_loan(client, member, manager, laptop) for _ in range(2))
    extend(client, member, extended)

    for viewer in (member, manager):
        loans = client.get("/api/loans", headers=viewer).json()
        assert {loan["id"]: loan["extended"] for loan in loans} == {
            extended: True,
            untouched: False,
        }


def test_extending_requires_login(client, manager, member, laptop, clock):
    loan_id = approved_loan(client, member, manager, laptop)
    before = stored(client, loan_id)

    anonymous = [extend(client, {}, loan_id), extend(client, {}, loan_id, "날짜가 아님")]
    clock.advance(hours=8)
    expired = extend(client, member, loan_id)

    for response in [*anonymous, expired]:
        assert (response.status_code, response.json()) == (401, {"detail": "로그인이 필요합니다"})
    assert stored(client, loan_id) == before


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ({"due_date": "2026-03-25"}, 404),
        ({"due_date": "2026-03-19"}, 404),
        *((body, 422) for body in MALFORMED_BODIES),
    ],
)
def test_loan_of_someone_else_looks_like_a_missing_one(
    client, manager, member, login, laptop, body, expected
):
    loan_id = approved_loan(client, member, manager, laptop)
    before, other = stored(client, loan_id), login("other")

    others = client.post(f"/api/loans/{loan_id}/extend", json=body, headers=other)
    missing = client.post("/api/loans/999/extend", json=body, headers=other)

    assert (others.status_code, others.json()) == (missing.status_code, missing.json())
    assert others.status_code == expected
    if expected == 404:
        assert others.json() == {"detail": NOT_FOUND[1]}
    assert stored(client, loan_id) == before


@pytest.mark.parametrize("body", MALFORMED_BODIES)
def test_missing_or_malformed_date_changes_nothing(client, manager, member, laptop, body):
    loan_id = approved_loan(client, member, manager, laptop)
    before = stored(client, loan_id)

    response = client.post(f"/api/loans/{loan_id}/extend", json=body, headers=member)

    assert response.status_code == 422
    assert stored(client, loan_id) == before


# --- 제한과 거절 이유 ---


def test_new_due_date_must_be_later_than_the_current_one(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop, due_date="2026-03-20")

    assert_refused(client, member, loan_id, "2026-03-19", NOT_LATER)
    assert_refused(client, member, loan_id, "2026-03-20", NOT_LATER)
    assert extend(client, member, loan_id, "2026-03-21").status_code == 200


def test_new_due_date_is_at_most_30_days_from_today(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)
    assert_refused(client, member, loan_id, "2026-04-10", TOO_LATE)
    assert extend(client, member, loan_id, "2026-04-09").status_code == 200

    # 기한이 이미 30일 뒤면 고를 날짜가 없다.
    at_limit = approved_loan(client, member, manager, laptop, due_date="2026-04-09")
    assert_refused(client, member, at_limit, "2026-04-09", NOT_LATER)
    assert_refused(client, member, at_limit, "2026-04-10", TOO_LATE)


def test_30_days_are_counted_from_the_seoul_date(client, manager, member, laptop, clock, login):
    loan_id = approved_loan(client, member, manager, laptop)
    clock.advance(hours=14, minutes=59)  # 서울은 3월 10일 23시 59분
    member = login("member")

    assert_refused(client, member, loan_id, "2026-04-10", TOO_LATE)
    clock.advance(minutes=1)  # 서울은 3월 11일 0시, UTC는 아직 3월 10일
    assert extend(client, member, loan_id, "2026-04-10").status_code == 200


@pytest.mark.parametrize("first", ["member", "manager"])
def test_second_extension_is_refused_whoever_went_first(
    client, manager, member, login, laptop, first
):
    loan_id = approved_loan(client, member, manager, laptop)
    assert extend(client, login(first), loan_id, "2026-03-25").status_code == 200

    assert_refused(client, member, loan_id, "2026-03-30", ALREADY_EXTENDED)
    assert_refused(client, manager, loan_id, "2026-03-30", ALREADY_EXTENDED)
    assert find_loan(client, member, loan_id)["due_date"] == "2026-03-25"


@pytest.mark.parametrize(
    ("steps", "status"),
    [([], "requested"), (["reject"], "rejected"), (["approve", "return"], "returned")],
)
def test_loan_that_is_not_on_loan_cannot_be_extended(
    client, manager, member, laptop, steps, status
):
    body = {"item_id": laptop, "quantity": 1, "due_date": "2026-03-20"}
    loan_id = client.post("/api/loans", json=body, headers=member).json()["id"]
    for step in steps:
        client.post(f"/api/loans/{loan_id}/{step}", json={"reason": "점검 중"}, headers=manager)

    assert_refused(client, member, loan_id, "2026-03-25", NOT_ON_LOAN)
    assert find_loan(client, member, loan_id)["status"] == status


def test_loan_due_today_is_extended_but_an_overdue_one_stays_overdue(
    client, manager, member, laptop, clock, login
):
    yesterday = approved_loan(client, member, manager, laptop, due_date="2026-03-10")
    today = approved_loan(client, member, manager, laptop, due_date="2026-03-11")
    clock.advance(hours=15)  # 서울은 3월 11일 0시
    member = login("member")

    assert extend(client, member, today, "2026-03-12").status_code == 200
    assert_refused(client, member, yesterday, "2026-03-12", OVERDUE)
    assert find_loan(client, member, yesterday)["overdue"] is True


def test_first_reason_in_the_agreed_order_is_reported(
    client, manager, member, laptop, clock, login
):
    loan_id = approved_loan(client, member, manager, laptop)
    wrong_dates = ("2026-03-01", "2026-12-31")  # 지금 기한보다 앞, 30일 넘음

    def assert_still_first(username, reason):
        headers = login(username)
        for due_date in wrong_dates:
            assert_refused(client, headers, loan_id, due_date, reason)

    # 걸리는 이유를 하나씩 더한다. 늘 가장 앞의 이유가 나와야 한다.
    extend(client, member, loan_id, "2026-03-25")
    assert_still_first("member", ALREADY_EXTENDED)
    clock.advance(days=16)  # 3월 26일
    assert_still_first("member", OVERDUE)
    client.post(f"/api/loans/{loan_id}/return", headers=login("member"))
    assert_still_first("member", NOT_ON_LOAN)
    assert_still_first("other", NOT_FOUND)


# --- 겹친 요청과 저장 실패 ---


def test_only_one_of_simultaneous_extensions_succeeds(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)
    due_dates = ["2026-03-21", "2026-03-22", "2026-03-23", "2026-03-24"]
    # 모두 검사를 통과한 다음에야 기한을 바꾸게 해서 반드시 겹치게 한다.
    all_checked = Barrier(len(due_dates), timeout=10)

    with (
        before_due_date_changes(client, *[all_checked.wait] * len(due_dates)),
        ThreadPoolExecutor(max_workers=len(due_dates)) as pool,
    ):
        responses = list(pool.map(lambda due: extend(client, member, loan_id, due), due_dates))

    (winner,) = [due for due, r in zip(due_dates, responses, strict=True) if r.status_code == 200]
    for response in responses:
        if response.status_code != 200:
            assert_reason(response, ALREADY_EXTENDED)
    assert find_loan(client, member, loan_id)["due_date"] == winner
    _, records = stored(client, loan_id)
    assert records == [("2026-03-20", winner, "member", "2026-03-10 00:00:00.000000")]


@pytest.mark.parametrize(
    ("step", "body", "reason", "left", "records"),
    [
        ("return", None, NOT_ON_LOAN, ("returned", "2026-03-20"), []),
        (
            "extend",
            {"due_date": "2026-03-30"},
            ALREADY_EXTENDED,
            ("approved", "2026-03-30"),
            [("2026-03-20", "2026-03-30", "manager", "2026-03-10 00:00:00.000000")],
        ),
    ],
)
def test_extension_loses_to_the_request_that_finished_first(
    client, manager, member, laptop, step, body, reason, left, records
):
    loan_id = approved_loan(client, member, manager, laptop)

    def finish_first():
        response = client.post(f"/api/loans/{loan_id}/{step}", json=body, headers=manager)
        assert response.status_code == 200

    with before_due_date_changes(client, finish_first):
        response = extend(client, member, loan_id, "2026-03-25")

    assert_reason(response, reason)
    loan = find_loan(client, member, loan_id)
    assert (loan["status"], loan["due_date"]) == left
    assert stored(client, loan_id)[1] == records


def test_due_date_changed_for_an_unknown_reason_is_refused(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)

    def change_without_record():
        run_sql(client, "UPDATE loans SET due_date = '2026-03-22' WHERE id = :id", id=loan_id)

    with before_due_date_changes(client, change_without_record):
        response = extend(client, member, loan_id, "2026-03-25")

    assert_reason(response, (409, "이미 처리되었거나 처리할 수 없는 상태입니다"))
    assert find_loan(client, member, loan_id)["due_date"] == "2026-03-22"
    assert stored(client, loan_id)[1] == []


def test_record_that_appeared_while_saving_means_already_extended(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)

    with before_due_date_changes(client, lambda: add_record(client, loan_id)):
        response = extend(client, member, loan_id, "2026-03-25")

    assert_reason(response, ALREADY_EXTENDED)
    assert find_loan(client, member, loan_id)["due_date"] == "2026-03-20"
    (record,) = stored(client, loan_id)[1]
    assert record[1:3] == ("2026-03-30", "manager")


@pytest.mark.parametrize(
    "failure",
    ["SELECT RAISE(ABORT, '저장을 거부한다')", "INSERT INTO missing VALUES (1)"],
    ids=["constraint", "other"],
)
def test_failure_to_save_the_record_keeps_the_old_due_date(
    client, manager, member, laptop, failure
):
    loan_id = approved_loan(client, member, manager, laptop)
    run_sql(client, f"CREATE TRIGGER fail BEFORE INSERT ON loan_extensions BEGIN {failure}; END")
    before = stored(client, loan_id)

    # 기본 클라이언트는 서버 오류를 응답으로 바꾸지 않고 테스트로 던진다.
    response = extend(TestClient(client.app, raise_server_exceptions=False), member, loan_id)

    assert response.status_code == 500
    assert stored(client, loan_id) == before


# --- 연장 기록 조회 ---


def read_history(client, headers, loan_id):
    return client.get(f"/api/loans/{loan_id}/extension", headers=headers)


@pytest.mark.parametrize("viewer", ["member", "manager"])
def test_history_shows_both_due_dates_who_extended_and_when(
    client, manager, member, login, laptop, clock, viewer
):
    loan_id = approved_loan(client, member, manager, laptop)
    clock.advance(minutes=30)
    extend(client, manager, loan_id, "2026-03-25")

    response = read_history(client, login(viewer), loan_id)

    assert response.status_code == 200
    assert response.json() == {
        "previous_due_date": "2026-03-20",
        "new_due_date": "2026-03-25",
        "extended_by": "manager",
        "extended_at": "2026-03-10T00:30:00Z",
    }


def test_history_of_a_loan_never_extended_is_not_found(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)

    response = read_history(client, member, loan_id)

    assert (response.status_code, response.json()) == (404, {"detail": "연장 기록이 없습니다"})


def test_history_requires_login(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)
    extend(client, member, loan_id)

    response = read_history(client, {}, loan_id)

    assert (response.status_code, response.json()) == (401, {"detail": "로그인이 필요합니다"})


def test_history_of_someone_elses_loan_is_hidden(client, manager, member, login, laptop):
    loan_id = approved_loan(client, member, manager, laptop)
    assert extend(client, member, loan_id).status_code == 200

    assert_reason(read_history(client, login("other"), loan_id), NOT_FOUND)


def test_history_does_not_reveal_which_loans_exist_or_were_extended(
    client, manager, member, login, laptop
):
    extended, untouched = (approved_loan(client, member, manager, laptop) for _ in range(2))
    assert extend(client, member, extended).status_code == 200
    other = login("other")

    responses = [read_history(client, other, loan_id) for loan_id in (extended, untouched, 999)]

    answers = [(response.status_code, response.json()) for response in responses]
    assert answers == [answers[-1]] * 3


@pytest.mark.parametrize("viewer", ["member", "manager"])
def test_history_of_a_missing_loan_is_a_missing_loan(client, login, viewer):
    assert_reason(read_history(client, login(viewer), 999), NOT_FOUND)


def test_manager_is_told_that_a_loan_was_never_extended(client, manager, member, laptop):
    loan_id = approved_loan(client, member, manager, laptop)

    assert_reason(read_history(client, manager, loan_id), (404, "연장 기록이 없습니다"))
