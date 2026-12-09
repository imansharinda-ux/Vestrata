import pytest

from app.rules_engine.models import StateRule
from app.rules_engine.seed import load_rule_rows
from tests.conftest import TestingSession

MESSAGE = {
    "topic": "question",
    "fullName": "Sanduni Piyathissa",
    "email": "sanduni@example.com",
    "message": "How is cash flow worked out for a duplex?",
}


@pytest.fixture
def seeded():
    with TestingSession() as db:
        db.add_all(StateRule(**row) for row in load_rule_rows())
        db.commit()


def test_list_rules(client, seeded):
    rules = client.get("/api/rules").json()
    assert len(rules) == 51
    texas = next(rule for rule in rules if rule["code"] == "TX")
    assert texas["name"] == "Texas"
    assert texas["landlordFriendly"] == 5
    assert texas["taxRate"] > 0


def test_read_one_rule(client, seeded):
    assert client.get("/api/rules/ca").json()["rentControl"] == 2
    assert client.get("/api/rules/ZZ").status_code == 404


def test_send_contact_message(client):
    response = client.post("/api/contact", json=MESSAGE)
    assert response.status_code == 201
    assert response.json()["id"] == 1


def test_contact_message_validation(client):
    assert client.post("/api/contact", json={**MESSAGE, "message": "short"}).status_code == 422
    assert client.post("/api/contact", json={**MESSAGE, "email": "not-an-email"}).status_code == 422
    assert client.post("/api/contact", json={**MESSAGE, "topic": "other"}).status_code == 422


def test_contact_message_links_signed_in_user(client, auth_headers):
    response = client.post("/api/contact", json=MESSAGE, headers=auth_headers)
    assert response.status_code == 201
