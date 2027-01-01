"""업무 규칙. HTTP를 알지 못하며, 규칙 위반은 DomainError로 알린다."""

from collections.abc import Sequence
from datetime import date, datetime, timedelta
from typing import Any, cast

from sqlalchemy import CursorResult, Update, delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.config import (
    BUSINESS_TIMEZONE,
    MAX_ITEM_QUANTITY,
    MAX_LOAN_DAYS,
    MAX_LOAN_QUANTITY,
    SESSION_LIFETIME,
)
from app.models import Item, Loan, LoanExtension, LoanStatus, LoginSession, Role, User
from app.security import (
    DUMMY_PASSWORD_HASH,
    hash_password,
    hash_token,
    new_token,
    verify_password,
)


class DomainError(Exception):
    """업무 규칙 위반."""


class NotFound(DomainError):
    pass


class Forbidden(DomainError):
    pass


class Conflict(DomainError):
    pass


class Invalid(DomainError):
    pass


# 대여가 그 사이 바뀌었거나 처리할 상태가 아닐 때의 공통 문장.
LOAN_CHANGED = "이미 처리되었거나 처리할 수 없는 상태입니다"


def business_date(now: datetime) -> date:
    return now.astimezone(BUSINESS_TIMEZONE).date()


# --- 사용자와 로그인 ---


def create_user(db: Session, username: str, password: str, role: Role) -> User:
    if not 1 <= len(username) <= 50:
        raise Invalid("사용자 이름은 1~50자여야 합니다")
    if not 10 <= len(password) <= 200:
        raise Invalid("비밀번호는 10~200자여야 합니다")
    user = User(username=username, password_hash=hash_password(password), role=role)
    db.add(user)
    _commit_unique(db, "이미 있는 사용자입니다")
    return user


def login(db: Session, username: str, password: str, now: datetime) -> tuple[str, User] | None:
    """성공하면 (토큰, 사용자), 실패하면 이유를 구분하지 않고 None."""
    user = db.scalar(select(User).where(User.username == username))
    password_ok = verify_password(password, user.password_hash if user else DUMMY_PASSWORD_HASH)
    if user is None or not password_ok:
        return None
    db.execute(delete(LoginSession).where(LoginSession.expires_at <= now))
    token = new_token()
    db.add(
        LoginSession(
            token_hash=hash_token(token), user_id=user.id, expires_at=now + SESSION_LIFETIME
        )
    )
    db.commit()
    return token, user


def find_user_by_token(db: Session, token: str, now: datetime) -> User | None:
    login_session = db.get(LoginSession, hash_token(token))
    if login_session is None or login_session.expires_at <= now:
        return None
    return login_session.user


def logout(db: Session, token: str) -> None:
    db.execute(delete(LoginSession).where(LoginSession.token_hash == hash_token(token)))
    db.commit()


# --- 비품 ---


def list_items(db: Session) -> Sequence[Item]:
    return db.scalars(select(Item).order_by(Item.name)).all()


def create_item(db: Session, actor: User, name: str, total_quantity: int) -> Item:
    _require_manager(actor)
    if not 1 <= total_quantity <= MAX_ITEM_QUANTITY:
        raise Invalid(f"보유 수량은 1~{MAX_ITEM_QUANTITY}개여야 합니다")
    item = Item(name=name, total_quantity=total_quantity, on_loan=0)
    db.add(item)
    _commit_unique(db, "같은 이름의 비품이 이미 있습니다")
    return item


# --- 대여 ---


def list_loans(db: Session, actor: User) -> Sequence[Loan]:
    query = (
        select(Loan)
        .options(joinedload(Loan.item), joinedload(Loan.borrower), joinedload(Loan.extension))
        .order_by(Loan.id)
    )
    if actor.role is not Role.MANAGER:
        query = query.where(Loan.borrower_id == actor.id)
    return db.scalars(query).all()


def request_loan(
    db: Session, actor: User, item_id: int, quantity: int, due_date: date, now: datetime
) -> Loan:
    today = business_date(now)
    if not 1 <= quantity <= MAX_LOAN_QUANTITY:
        raise Invalid(f"수량은 1~{MAX_LOAN_QUANTITY}개여야 합니다")
    if not today <= due_date <= today + timedelta(days=MAX_LOAN_DAYS):
        raise Invalid(f"반납 기한은 오늘부터 {MAX_LOAN_DAYS}일 이내여야 합니다")
    item = db.get(Item, item_id)
    if item is None:
        raise NotFound("비품을 찾을 수 없습니다")
    if quantity > item.available:
        raise Conflict("대여 가능한 수량이 부족합니다")
    loan = Loan(
        item=item,
        borrower=actor,
        quantity=quantity,
        due_date=due_date,
        status=LoanStatus.REQUESTED,
        requested_at=now,
    )
    db.add(loan)
    db.commit()
    return loan


def approve_loan(db: Session, actor: User, loan_id: int, now: datetime) -> Loan:
    loan = _get_loan_to_decide(db, actor, loan_id)
    _change_status(
        db,
        loan,
        LoanStatus.REQUESTED,
        status=LoanStatus.APPROVED,
        decided_by_id=actor.id,
        decided_at=now,
    )
    # 조건과 차감을 한 문장으로 처리해, 동시에 승인해도 보유 수량을 넘지 않게 한다.
    reserved = _update(
        db,
        update(Item)
        .where(Item.id == loan.item_id, Item.on_loan + loan.quantity <= Item.total_quantity)
        .values(on_loan=Item.on_loan + loan.quantity),
    )
    if not reserved:
        db.rollback()
        raise Conflict("대여 가능한 수량이 부족합니다")
    return _commit_and_refresh(db, loan)


def reject_loan(db: Session, actor: User, loan_id: int, reason: str, now: datetime) -> Loan:
    loan = _get_loan_to_decide(db, actor, loan_id)
    _change_status(
        db,
        loan,
        LoanStatus.REQUESTED,
        status=LoanStatus.REJECTED,
        decided_by_id=actor.id,
        decided_at=now,
        reject_reason=reason,
    )
    return _commit_and_refresh(db, loan)


def return_loan(db: Session, actor: User, loan_id: int, now: datetime) -> Loan:
    loan = _get_visible_loan(db, actor, loan_id)
    _change_status(db, loan, LoanStatus.APPROVED, status=LoanStatus.RETURNED, returned_at=now)
    _update(
        db,
        update(Item).where(Item.id == loan.item_id).values(on_loan=Item.on_loan - loan.quantity),
    )
    return _commit_and_refresh(db, loan)


def extend_loan(db: Session, actor: User, loan_id: int, due_date: date, now: datetime) -> Loan:
    loan = _get_visible_loan(db, actor, loan_id)
    _check_extendable(loan, due_date, now)
    # 검사한 뒤에 반납이나 다른 연장이 먼저 끝났으면 바꾸지 않는다.
    changed = _update(
        db,
        update(Loan)
        .where(
            Loan.id == loan.id,
            Loan.status == LoanStatus.APPROVED,
            Loan.due_date == loan.due_date,
        )
        .values(due_date=due_date),
    )
    if not changed:
        db.rollback()  # 되돌리면 loan을 다시 읽으므로 바뀐 내용으로 이유를 찾는다.
        _check_extendable(loan, due_date, now)
        raise Conflict(LOAN_CHANGED)
    db.add(
        LoanExtension(
            loan_id=loan.id,
            previous_due_date=loan.due_date,
            new_due_date=due_date,
            extended_by_id=actor.id,
            extended_at=now,
        )
    )
    try:
        return _commit_and_refresh(db, loan)
    except IntegrityError:
        db.rollback()
        # 이미 연장된 대여면 그 이유로 거절하고, 아니면 모르는 오류이므로 숨기지 않는다.
        _check_extendable(loan, due_date, now)
        raise


def get_extension(db: Session, actor: User, loan_id: int) -> LoanExtension:
    loan = _get_visible_loan(db, actor, loan_id)
    extension = db.scalar(
        select(LoanExtension)
        .options(joinedload(LoanExtension.extended_by))
        .where(LoanExtension.loan_id == loan.id)
    )
    if extension is None:
        raise NotFound("연장 기록이 없습니다")
    return extension


def is_overdue(loan: Loan, now: datetime) -> bool:
    return loan.status is LoanStatus.APPROVED and loan.due_date < business_date(now)


# --- 내부 함수 ---


def _require_manager(actor: User) -> None:
    if actor.role is not Role.MANAGER:
        raise Forbidden("관리자만 할 수 있습니다")


def _get_visible_loan(db: Session, actor: User, loan_id: int) -> Loan:
    loan = db.get(Loan, loan_id)
    # 남의 대여는 있는지조차 알리지 않는다.
    if loan is None or (actor.role is not Role.MANAGER and loan.borrower_id != actor.id):
        raise NotFound("대여 내역을 찾을 수 없습니다")
    return loan


def _get_loan_to_decide(db: Session, actor: User, loan_id: int) -> Loan:
    _require_manager(actor)
    loan = _get_visible_loan(db, actor, loan_id)
    if loan.borrower_id == actor.id:
        raise Forbidden("자기가 신청한 대여는 처리할 수 없습니다")
    return loan


def _check_extendable(loan: Loan, due_date: date, now: datetime) -> None:
    """가장 먼저 걸린 이유로 거절한다. 날짜를 바꿔도 소용없는 이유를 앞에 둔다."""
    if loan.status is not LoanStatus.APPROVED:
        raise Conflict("대여 중인 비품만 연장할 수 있습니다")
    if is_overdue(loan, now):
        raise Conflict("연체된 대여는 연장할 수 없습니다")
    if loan.extension is not None:
        raise Conflict("이미 연장한 대여입니다. 연장은 한 번만 할 수 있습니다")
    if due_date <= loan.due_date:
        raise Invalid("새 반납 기한은 지금 기한보다 늦어야 합니다")
    if due_date > business_date(now) + timedelta(days=MAX_LOAN_DAYS):
        raise Invalid(f"새 반납 기한은 오늘부터 {MAX_LOAN_DAYS}일 이내여야 합니다")


def _change_status(db: Session, loan: Loan, expected: LoanStatus, **values: Any) -> None:
    """현재 상태가 expected일 때만 바꾼다. 동시에 처리하면 한쪽만 성공한다."""
    changed = _update(
        db, update(Loan).where(Loan.id == loan.id, Loan.status == expected).values(**values)
    )
    if not changed:
        db.rollback()
        raise Conflict(LOAN_CHANGED)


def _update(db: Session, statement: Update) -> int:
    result = db.execute(statement.execution_options(synchronize_session=False))
    return cast(CursorResult[Any], result).rowcount


def _commit_and_refresh(db: Session, loan: Loan) -> Loan:
    db.commit()
    db.refresh(loan)
    return loan


def _commit_unique(db: Session, message: str) -> None:
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise Conflict(message) from error
