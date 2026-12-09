from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.financial_engine.reference import STATE_CODES, find_state
from app.rules_engine.models import StateRule
from app.rules_engine.schemas import StateRuleOut

router = APIRouter(prefix="/rules", tags=["rules"])


def to_output(rule):
    state = find_state(rule.code)
    return StateRuleOut(
        code=rule.code,
        name=state["name"],
        rent_control=rule.rent_control,
        deposit_limit=rule.deposit_limit,
        deposit_return_days=rule.deposit_return_days,
        unpaid_rent_notice_days=rule.unpaid_rent_notice_days,
        entry_notice=rule.entry_notice,
        landlord_friendly=rule.landlord_friendly,
        note=rule.note,
        tax_rate=state["taxRate"],
        insurance_rate=state["insuranceRate"],
        updated_at=rule.updated_at,
    )


@router.get("", response_model=list[StateRuleOut])
def list_rules(db: Session = Depends(get_db)):
    return [to_output(rule) for rule in db.scalars(select(StateRule).order_by(StateRule.code))]


@router.get("/{code}", response_model=StateRuleOut)
def read_rule(code: str, db: Session = Depends(get_db)):
    code = code.upper()
    rule = db.get(StateRule, code) if code in STATE_CODES else None
    if rule is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No rules found for this state.")
    return to_output(rule)
