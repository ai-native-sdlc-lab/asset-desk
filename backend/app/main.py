"""HTTP API."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import services
from app.config import DATABASE_URL
from app.db import build_engine, build_session_factory, get_session
from app.models import Base, Loan, User
from app.schemas import (
    ExtensionRead,
    ItemCreate,
    ItemRead,
    LoanCreate,
    LoanExtend,
    LoanRead,
    LoanReject,
    LoginRequest,
    LoginResponse,
)

ERROR_STATUS: dict[type[services.DomainError], int] = {
    services.NotFound: 404,
    services.Forbidden: 403,
    services.Conflict: 409,
    services.Invalid: 422,
}


def get_now() -> datetime:
    return datetime.now(UTC)


bearer = HTTPBearer(auto_error=False)
Db = Annotated[Session, Depends(get_session)]
Now = Annotated[datetime, Depends(get_now)]


def get_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> str:
    if credentials is None:
        raise _unauthorized("로그인이 필요합니다")
    return credentials.credentials


Token = Annotated[str, Depends(get_token)]


def get_current_user(token: Token, db: Db, now: Now) -> User:
    user = services.find_user_by_token(db, token, now)
    if user is None:
        raise _unauthorized("로그인이 필요합니다")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]

router = APIRouter(prefix="/api")


@router.post("/login")
def login(body: LoginRequest, db: Db, now: Now) -> LoginResponse:
    result = services.login(db, body.username, body.password, now)
    if result is None:
        raise _unauthorized("사용자 이름 또는 비밀번호가 올바르지 않습니다")
    token, user = result
    return LoginResponse(token=token, username=user.username, role=user.role)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(token: Token, db: Db) -> None:
    services.logout(db, token)


@router.get("/items")
def list_items(_user: CurrentUser, db: Db) -> list[ItemRead]:
    return [ItemRead.model_validate(item) for item in services.list_items(db)]


@router.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(body: ItemCreate, user: CurrentUser, db: Db) -> ItemRead:
    return ItemRead.model_validate(services.create_item(db, user, body.name, body.total_quantity))


@router.get("/loans")
def list_loans(user: CurrentUser, db: Db, now: Now) -> list[LoanRead]:
    return [_loan_read(loan, now) for loan in services.list_loans(db, user)]


@router.post("/loans", status_code=status.HTTP_201_CREATED)
def request_loan(body: LoanCreate, user: CurrentUser, db: Db, now: Now) -> LoanRead:
    loan = services.request_loan(db, user, body.item_id, body.quantity, body.due_date, now)
    return _loan_read(loan, now)


@router.post("/loans/{loan_id}/approve")
def approve_loan(loan_id: int, user: CurrentUser, db: Db, now: Now) -> LoanRead:
    return _loan_read(services.approve_loan(db, user, loan_id, now), now)


@router.post("/loans/{loan_id}/reject")
def reject_loan(loan_id: int, body: LoanReject, user: CurrentUser, db: Db, now: Now) -> LoanRead:
    return _loan_read(services.reject_loan(db, user, loan_id, body.reason, now), now)


@router.post("/loans/{loan_id}/return")
def return_loan(loan_id: int, user: CurrentUser, db: Db, now: Now) -> LoanRead:
    return _loan_read(services.return_loan(db, user, loan_id, now), now)


@router.post("/loans/{loan_id}/extend")
def extend_loan(loan_id: int, body: LoanExtend, user: CurrentUser, db: Db, now: Now) -> LoanRead:
    return _loan_read(services.extend_loan(db, user, loan_id, body.due_date, now), now)


@router.get("/loans/{loan_id}/extension")
def get_extension(loan_id: int, user: CurrentUser, db: Db) -> ExtensionRead:
    extension = services.get_extension(db, user, loan_id)
    return ExtensionRead(
        previous_due_date=extension.previous_due_date,
        new_due_date=extension.new_due_date,
        extended_by=extension.extended_by.username,
        extended_at=extension.extended_at,
    )


def _loan_read(loan: Loan, now: datetime) -> LoanRead:
    return LoanRead(
        id=loan.id,
        item_id=loan.item_id,
        item_name=loan.item.name,
        borrower=loan.borrower.username,
        quantity=loan.quantity,
        due_date=loan.due_date,
        status=loan.status,
        overdue=services.is_overdue(loan, now),
        extended=loan.extension is not None,
        requested_at=loan.requested_at,
        reject_reason=loan.reject_reason,
    )


def _unauthorized(message: str) -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED, message, headers={"WWW-Authenticate": "Bearer"}
    )


def _handle_domain_error(_request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, services.DomainError)
    return JSONResponse({"detail": str(error)}, ERROR_STATUS[type(error)])


def create_app(database_url: str = DATABASE_URL) -> FastAPI:
    engine = build_engine(database_url)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        Base.metadata.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="asset-desk", lifespan=lifespan)
    app.state.session_factory = build_session_factory(engine)
    app.add_exception_handler(services.DomainError, _handle_domain_error)
    app.include_router(router)
    return app
