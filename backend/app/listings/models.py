from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True)
    title_line_1: Mapped[str] = mapped_column(String(80))
    title_line_2: Mapped[str] = mapped_column(String(80))
    street: Mapped[str] = mapped_column(String(120))
    city: Mapped[str] = mapped_column(String(80))
    state_code: Mapped[str] = mapped_column(String(2), index=True)
    property_type: Mapped[str] = mapped_column(String(10))
    beds: Mapped[float] = mapped_column(Float)
    baths: Mapped[float] = mapped_column(Float)
    sqft: Mapped[int] = mapped_column(Integer)
    year_built: Mapped[int] = mapped_column(Integer)
    price: Mapped[int] = mapped_column(Integer)
    listed_on: Mapped[date] = mapped_column(Date)
    image: Mapped[str] = mapped_column(String(200))
    image_position: Mapped[str] = mapped_column(String(30), default="50% 50%")
    seller_url: Mapped[str] = mapped_column(String(300), default="#")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SavedProperty(Base):
    __tablename__ = "saved_properties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    city: Mapped[str] = mapped_column(String(100))
    spec: Mapped[str] = mapped_column(String(80))
    image: Mapped[str] = mapped_column(String(200))
    price: Mapped[float] = mapped_column(Float)
    score: Mapped[int] = mapped_column(Integer)
    cash_flow: Mapped[float] = mapped_column(Float)
    cap_rate: Mapped[float] = mapped_column(Float)
    cash_on_cash: Mapped[float] = mapped_column(Float)
    dscr: Mapped[float] = mapped_column(Float)
    risk: Mapped[str] = mapped_column(String(10))
    risk_score: Mapped[int] = mapped_column(Integer)
    profit_5_years: Mapped[float] = mapped_column(Float)
    score_parts: Mapped[list] = mapped_column(JSON)
    helps: Mapped[list] = mapped_column(JSON)
    hurts: Mapped[list] = mapped_column(JSON)
    tip: Mapped[str] = mapped_column(String(300))
    analysis_input: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
