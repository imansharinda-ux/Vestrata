import pytest

from app.listings.models import Listing
from app.listings.seed import load_listing_rows
from tests.conftest import TestingSession, sign_up

ANALYSIS = {
    "details": {
        "purpose": "rent",
        "street": "1420 Maple Ave",
        "city": "Austin",
        "stateCode": "TX",
        "type": "sfr",
        "beds": 3,
        "baths": 2,
        "sqft": "1480",
        "lot": "0.18",
        "year": "1998",
        "condition": "ready",
    },
    "deal": {"asking": "275000", "offer": "267000", "loan": "f30", "downPayment": 0.2, "rentMode": "estimate", "hoa": ""},
    "insurance": {"coverage": "standard", "deductible": 2500, "extras": {}},
    "horizon": 5,
}


@pytest.fixture
def seeded():
    with TestingSession() as db:
        db.add_all(Listing(**row) for row in load_listing_rows())
        db.commit()


def test_listings_are_analyzed(client, seeded):
    response = client.get("/api/listings")
    assert response.status_code == 200
    listings = response.json()["listings"]
    assert len(listings) == 6
    assert listings == sorted(listings, key=lambda item: -item["score"])
    first = listings[0]
    assert {"estimate", "rent", "cashFlow", "capRate", "score", "analyzeInput"} <= set(first)


def test_listing_filters(client, seeded):
    ohio = client.get("/api/listings?market=OH").json()["listings"]
    cheap = client.get("/api/listings?maxPrice=200000&sort=price").json()["listings"]
    assert {item["stateCode"] for item in ohio} == {"OH"}
    assert all(item["price"] <= 200000 for item in cheap)
    assert [item["price"] for item in cheap] == sorted(item["price"] for item in cheap)


def test_saved_properties_need_sign_in(client):
    assert client.get("/api/saved").status_code == 401
    assert client.post("/api/saved", json=ANALYSIS).status_code == 401


def test_save_list_and_delete(client, auth_headers):
    created = client.post("/api/saved", json=ANALYSIS, headers=auth_headers)
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == "1420 Maple Ave"
    assert body["city"] == "Austin, TX"
    assert round(body["cashFlow"]) == -183
    assert body["score"] == sum(body["scoreParts"])
    assert 0 <= body["score"] <= 100
    assert body["helps"] and body["tip"]

    assert client.get("/api/saved/count", headers=auth_headers).json() == {"count": 1}
    assert len(client.get("/api/saved", headers=auth_headers).json()) == 1

    other = sign_up(client, email="other@example.com")
    assert client.get("/api/saved", headers=other).json() == []
    assert client.delete(f"/api/saved/{body['id']}", headers=other).status_code == 404

    assert client.delete(f"/api/saved/{body['id']}", headers=auth_headers).status_code == 204
    assert client.get("/api/saved/count", headers=auth_headers).json() == {"count": 0}
