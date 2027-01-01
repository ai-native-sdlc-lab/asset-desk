"""요청과 응답 형식."""

from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.config import MAX_ITEM_QUANTITY, MAX_LOAN_QUANTITY
from app.models import LoanStatus, Role

ItemName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class LoginRequest(BaseModel):
    username: str = Field(max_length=50)
    password: str = Field(max_length=200)


class LoginResponse(BaseModel):
    token: str
    username: str
    role: Role


class ItemCreate(BaseModel):
    name: ItemName
    total_quantity: int = Field(ge=1, le=MAX_ITEM_QUANTITY)


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    total_quantity: int
    available: int


class LoanCreate(BaseModel):
    item_id: int
    quantity: int = Field(ge=1, le=MAX_LOAN_QUANTITY)
    due_date: date


class LoanReject(BaseModel):
    reason: Reason


class LoanExtend(BaseModel):
    due_date: date


class ExtensionRead(BaseModel):
    previous_due_date: date
    new_due_date: date
    extended_by: str
    extended_at: datetime


class LoanRead(BaseModel):
    id: int
    item_id: int
    item_name: str
    borrower: str
    quantity: int
    due_date: date
    status: LoanStatus
    overdue: bool
    extended: bool
    requested_at: datetime
    reject_reason: str | None
