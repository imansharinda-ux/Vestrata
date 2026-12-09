from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class StateRule(Base):
    __tablename__ = "state_rules"

    code: Mapped[str] = mapped_column(String(2), primary_key=True)
    rent_control: Mapped[int] = mapped_column(Integer)
    deposit_limit: Mapped[str] = mapped_column(String(60))
    deposit_return_days: Mapped[int] = mapped_column(Integer)
    unpaid_rent_notice_days: Mapped[int] = mapped_column(Integer)
    entry_notice: Mapped[str] = mapped_column(String(40))
    landlord_friendly: Mapped[int] = mapped_column(Integer)
    note: Mapped[str] = mapped_column(String(300))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
