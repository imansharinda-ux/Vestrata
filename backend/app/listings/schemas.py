from datetime import datetime
from typing import Literal

from app.core.schemas import CamelModel
from app.financial_engine.schemas import AnalysisRequest


class SavePropertyRequest(AnalysisRequest):
    image: str | None = None


class SavedPropertyOut(CamelModel):
    id: int
    name: str
    city: str
    spec: str
    image: str
    price: float
    score: int
    cash_flow: float
    cap_rate: float
    cash_on_cash: float
    dscr: float
    risk: str
    risk_score: int
    profit_5_years: float
    score_parts: list[int]
    helps: list[str]
    hurts: list[str]
    tip: str
    analysis_input: dict
    created_at: datetime


class SavedCount(CamelModel):
    count: int


ListingSort = Literal["score", "price", "newest"]
