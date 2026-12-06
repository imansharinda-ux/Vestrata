from datetime import date

from app.financial_engine.calculator import analyze_deal
from app.financial_engine.estimate import estimate_property
from app.financial_engine.schemas import Deal, Insurance, PropertyDetails
from app.financial_engine.reference import round_to_thousand
from app.listings.scoring import build_summary

LISTING_IMAGES = ["/images/hero.jpg", "/images/kitchen.jpg", "/images/pool.jpg", "/images/dining.jpg", "/images/patio.jpg"]
TYPE_LABELS = {"sfr": "Single family", "duplex": "Duplex", "condo": "Condo"}
DEFAULT_LOT = "0.15"


def format_number(value):
    return f"{value:g}"


def listing_details(listing):
    return PropertyDetails(
        purpose="rent",
        street=listing.street,
        city=listing.city,
        state_code=listing.state_code,
        type=listing.property_type,
        beds=listing.beds,
        baths=listing.baths,
        sqft=str(listing.sqft),
        lot=DEFAULT_LOT,
        year=str(listing.year_built),
        condition="ready",
    )


def listed_text(days):
    if days <= 0:
        return "today"
    if days == 1:
        return "1 day ago"
    return f"{days} days ago"


def listing_tag(listing, estimate, result, days):
    if listing.price <= estimate["value"] * 0.98:
        return "Below our estimate"
    if result["cashFlow"] > 0:
        return "Positive cash flow"
    if days <= 1:
        return "New listing"
    return "Listed " + listed_text(days)


def analyze_listing(listing, today=None):
    today = today or date.today()
    details = listing_details(listing)
    deal = Deal(asking=str(listing.price), offer=str(listing.price), price_touched=True)
    estimate = estimate_property(details)
    result = analyze_deal(details, estimate, deal, Insurance(), 5)
    summary = build_summary(estimate, result)
    days = max(0, (today - listing.listed_on).days)
    beds = format_number(listing.beds)
    baths = format_number(listing.baths)

    return {
        "id": listing.slug,
        "titleLine1": listing.title_line_1,
        "titleLine2": listing.title_line_2,
        "name": listing.street,
        "city": f"{listing.city}, {listing.state_code}",
        "stateCode": listing.state_code,
        "type": TYPE_LABELS[listing.property_type],
        "rooms": f"{beds} bd / {baths} ba",
        "spec": f"{beds} bd · {baths} ba · {listing.sqft:,} sq ft · built {listing.year_built}",
        "price": listing.price,
        "estimate": estimate["value"],
        "rent": result["rent"],
        "cashFlow": result["cashFlow"],
        "capRate": result["capRate"],
        "score": summary["score"],
        "daysListed": days,
        "listedText": listed_text(days),
        "tag": listing_tag(listing, estimate, result, days),
        "image": listing.image,
        "imagePosition": listing.image_position,
        "sellerUrl": listing.seller_url,
        "analyzeInput": {
            "details": details.model_dump(by_alias=True),
            "asking": str(listing.price),
            "offer": str(round_to_thousand(listing.price * 0.97)),
        },
    }


def describe_property(details, estimate):
    beds = format_number(details.beds)
    sqft = int(estimate["sqft"])
    return f"{beds} bd · {sqft:,} sq ft"


def build_saved_property(request, user_id, image_index):
    details = request.details
    estimate = estimate_property(details)
    result = analyze_deal(details, estimate, request.deal, request.insurance, request.horizon)
    summary = build_summary(estimate, result)
    state = estimate["state"]
    city = details.city.strip() or state["name"]

    return {
        "user_id": user_id,
        "name": details.street.strip() or f"Home in {city}",
        "city": f"{city}, {state['code']}",
        "spec": describe_property(details, estimate),
        "image": request.image or LISTING_IMAGES[image_index % len(LISTING_IMAGES)],
        "price": result["price"],
        "score": summary["score"],
        "cash_flow": round(result["cashFlow"], 2),
        "cap_rate": round(result["capRate"] * 100, 1),
        "cash_on_cash": round(result["cashOnCash"] * 100, 1),
        "dscr": round(result["dscr"], 2),
        "risk": result["riskLabel"],
        "risk_score": result["risk"],
        "profit_5_years": round(result["profitIn5Years"]["total"], 2),
        "score_parts": summary["score_parts"],
        "helps": summary["helps"],
        "hurts": summary["hurts"],
        "tip": summary["tip"],
        "analysis_input": request.model_dump(by_alias=True, exclude={"image"}),
    }
