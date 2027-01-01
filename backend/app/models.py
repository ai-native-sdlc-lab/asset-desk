"""테이블 정의."""

from datetime import UTC, date, datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Dialect, Enum, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator


class Role(StrEnum):
    MEMBER = "member"
    MANAGER = "manager"


class LoanStatus(StrEnum):
    REQUESTED = "requested"
    APPROVED = "approved"
    REJECTED = "rejected"
    RETURNED = "returned"


class UtcDateTime(TypeDecorator[datetime]):
    """시간대가 있는 값만 받아 UTC로 저장하고, UTC로 돌려준다."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("시간대가 없는 시각은 저장할 수 없습니다")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: Any, dialect: Dialect) -> datetime | None:
        return None if value is None else value.replace(tzinfo=UTC)


def _enum(enum_class: type[StrEnum]) -> Enum:
    return Enum(
        enum_class,
        native_enum=False,
        create_constraint=True,
        name=enum_class.__name__.lower(),
        values_callable=lambda members: [member.value for member in members],
    )


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[Role] = mapped_column(_enum(Role))


class LoginSession(Base):
    __tablename__ = "login_sessions"

    # 토큰 원문은 저장하지 않는다.
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    expires_at: Mapped[datetime] = mapped_column(UtcDateTime)

    user: Mapped[User] = relationship()


class Item(Base):
    __tablename__ = "items"
    __table_args__ = (
        CheckConstraint("on_loan >= 0 AND on_loan <= total_quantity", name="on_loan_in_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    total_quantity: Mapped[int]
    on_loan: Mapped[int] = mapped_column(default=0)

    @property
    def available(self) -> int:
        return self.total_quantity - self.on_loan


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    borrower_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    quantity: Mapped[int]
    due_date: Mapped[date]
    status: Mapped[LoanStatus] = mapped_column(_enum(LoanStatus), default=LoanStatus.REQUESTED)
    requested_at: Mapped[datetime] = mapped_column(UtcDateTime)
    decided_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    decided_at: Mapped[datetime | None] = mapped_column(UtcDateTime)
    reject_reason: Mapped[str | None] = mapped_column(String(200))
    returned_at: Mapped[datetime | None] = mapped_column(UtcDateTime)

    item: Mapped[Item] = relationship()
    borrower: Mapped[User] = relationship(foreign_keys=[borrower_id])
    extension: Mapped["LoanExtension | None"] = relationship()


class LoanExtension(Base):
    __tablename__ = "loan_extensions"

    id: Mapped[int] = mapped_column(primary_key=True)
    # 테이블의 제약이 아니라 인덱스라서, 횟수를 바꿀 때 데이터를 옮기지 않고 지울 수 있다.
    loan_id: Mapped[int] = mapped_column(ForeignKey("loans.id"), unique=True, index=True)
    previous_due_date: Mapped[date]
    new_due_date: Mapped[date]
    extended_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    extended_at: Mapped[datetime] = mapped_column(UtcDateTime)

    extended_by: Mapped[User] = relationship()
