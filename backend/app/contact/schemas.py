from datetime import datetime
from typing import Literal

from pydantic import EmailStr, Field

from app.core.schemas import CamelModel

MESSAGE_MIN_LENGTH = 10
MESSAGE_MAX_LENGTH = 1000


class ContactRequest(CamelModel):
    topic: Literal["question", "problem", "data", "feedback"]
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    address: str | None = Field(None, max_length=200)
    message: str = Field(min_length=MESSAGE_MIN_LENGTH, max_length=MESSAGE_MAX_LENGTH)
    send_copy: bool = False


class ContactReceipt(CamelModel):
    id: int
    created_at: datetime
