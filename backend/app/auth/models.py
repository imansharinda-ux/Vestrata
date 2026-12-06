from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

DEFAULT_EMAIL_SETTINGS = {"alerts": True, "rate": True, "listing": False, "digest": True}


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    google_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    full_name: Mapped[str] = mapped_column(String(120))
    username: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    state: Mapped[str | None] = mapped_column(String(60), nullable=True)
    city: Mapped[str | None] = mapped_column(String(80), nullable=True)
    goal: Mapped[str] = mapped_column(String(10), default="rent")
    experience: Mapped[str | None] = mapped_column(String(60), nullable=True)
    wants_emails: Mapped[bool] = mapped_column(Boolean, default=True)
    default_purpose: Mapped[str] = mapped_column(String(10), default="rent")
    default_down_payment: Mapped[int] = mapped_column(Integer, default=20)
    default_loan_years: Mapped[int] = mapped_column(Integer, default=30)
    email_settings: Mapped[dict] = mapped_column(JSON, default=lambda: dict(DEFAULT_EMAIL_SETTINGS))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    @property
    def has_password(self):
        return self.password_hash is not None

    @property
    def has_google(self):
        return self.google_id is not None
