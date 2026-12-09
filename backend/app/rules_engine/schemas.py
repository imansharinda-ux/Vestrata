from datetime import datetime

from app.core.schemas import CamelModel


class StateRuleOut(CamelModel):
    code: str
    name: str
    rent_control: int
    deposit_limit: str
    deposit_return_days: int
    unpaid_rent_notice_days: int
    entry_notice: str
    landlord_friendly: int
    note: str
    tax_rate: float
    insurance_rate: float
    updated_at: datetime
