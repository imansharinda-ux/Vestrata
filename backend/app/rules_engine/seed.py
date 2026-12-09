import json
from pathlib import Path

SEED_FILE = Path(__file__).parent / "data" / "state_rules.json"


def load_rule_rows():
    with open(SEED_FILE, encoding="utf-8") as file:
        items = json.load(file)
    return [
        {
            "code": item["code"],
            "rent_control": item["rentControl"],
            "deposit_limit": item["depositLimit"],
            "deposit_return_days": item["depositReturnDays"],
            "unpaid_rent_notice_days": item["unpaidRentNoticeDays"],
            "entry_notice": item["entryNotice"],
            "landlord_friendly": item["landlordFriendly"],
            "note": item["note"],
        }
        for item in items
    ]
