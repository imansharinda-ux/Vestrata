from datetime import datetime
from typing import Literal

from pydantic import EmailStr, Field

from app.core.schemas import CamelModel

Goal = Literal["rent", "live", "both"]
Purpose = Literal["rent", "live"]


class ProfileFields(CamelModel):
    contact_email: EmailStr | None = None
    phone: str | None = Field(None, max_length=30)
    state: str | None = Field(None, max_length=60)
    city: str | None = Field(None, max_length=80)
    goal: Goal | None = None
    experience: str | None = Field(None, max_length=60)
    wants_emails: bool | None = None


class SignupRequest(ProfileFields):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(CamelModel):
    email: EmailStr
    password: str


class GoogleLoginRequest(CamelModel):
    credential: str


class ProfileUpdate(ProfileFields):
    full_name: str | None = Field(None, min_length=2, max_length=120)
    username: str | None = Field(None, min_length=3, max_length=30, pattern=r"^[a-z0-9_.]+$")


class PasswordChange(CamelModel):
    current_password: str | None = None
    new_password: str = Field(min_length=8, max_length=128)


class PreferencesUpdate(CamelModel):
    default_purpose: Purpose
    default_down_payment: int = Field(ge=5, le=40)
    default_loan_years: Literal[15, 30]
    email_settings: dict[str, bool]


class DeleteAccountRequest(CamelModel):
    confirm: Literal["DELETE"]


class UserOut(CamelModel):
    id: int
    email: str
    full_name: str
    username: str
    contact_email: str | None
    phone: str | None
    state: str | None
    city: str | None
    goal: str
    experience: str | None
    wants_emails: bool
    default_purpose: str
    default_down_payment: int
    default_loan_years: int
    email_settings: dict[str, bool]
    has_password: bool
    has_google: bool
    created_at: datetime


class AuthResponse(CamelModel):
    access_token: str
    token_type: str = "bearer"
    is_new_user: bool = False
    user: UserOut


class UsernameCheck(CamelModel):
    available: bool
    message: str
