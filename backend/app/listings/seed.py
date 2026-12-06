import json
from datetime import date, timedelta
from pathlib import Path

SEED_FILE = Path(__file__).parent / "data" / "listings.json"


def load_listing_rows(today=None):
    today = today or date.today()
    with open(SEED_FILE, encoding="utf-8") as file:
        items = json.load(file)
    return [
        {
            "slug": item["slug"],
            "title_line_1": item["titleLine1"],
            "title_line_2": item["titleLine2"],
            "street": item["street"],
            "city": item["city"],
            "state_code": item["stateCode"],
            "property_type": item["type"],
            "beds": item["beds"],
            "baths": item["baths"],
            "sqft": item["sqft"],
            "year_built": item["yearBuilt"],
            "price": item["price"],
            "listed_on": today - timedelta(days=item["daysListed"]),
            "image": item["image"],
            "image_position": item["imagePosition"],
            "seller_url": item["sellerUrl"],
        }
        for item in items
    ]
