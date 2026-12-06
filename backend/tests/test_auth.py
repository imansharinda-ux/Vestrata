from unittest.mock import patch

from tests.conftest import sign_up


def test_signup_creates_user_and_token(client):
    response = client.post(
        "/api/auth/signup",
        json={
            "fullName": "Iman Sharinda",
            "email": "Iman@Example.com",
            "password": "Strong#Pass1",
            "state": "Texas",
            "city": "Austin",
            "goal": "rent",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["accessToken"]
    assert body["isNewUser"] is True
    assert body["user"]["email"] == "iman@example.com"
    assert body["user"]["username"] == "iman"
    assert body["user"]["city"] == "Austin"
    assert body["user"]["hasPassword"] is True


def test_signup_rejects_duplicate_email(client):
    sign_up(client)
    response = client.post(
        "/api/auth/signup", json={"fullName": "Other", "email": "iman@example.com", "password": "Strong#Pass1"}
    )
    assert response.status_code == 409


def test_signup_rejects_short_password(client):
    response = client.post("/api/auth/signup", json={"fullName": "Iman", "email": "a@b.com", "password": "short"})
    assert response.status_code == 422


def test_login(client):
    sign_up(client)
    good = client.post("/api/auth/login", json={"email": "iman@example.com", "password": "Strong#Pass1"})
    bad = client.post("/api/auth/login", json={"email": "iman@example.com", "password": "wrong-pass"})
    assert good.status_code == 200
    assert bad.status_code == 401


def test_me_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer nope"}).status_code == 401


def test_update_profile_and_username(client, auth_headers):
    sign_up(client, email="taken@example.com")
    response = client.patch(
        "/api/auth/me", headers=auth_headers, json={"fullName": "Iman S", "username": "iman_s", "phone": "+94 77"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "iman_s"
    taken = client.patch("/api/auth/me", headers=auth_headers, json={"username": "taken"})
    assert taken.status_code == 409
    check = client.get("/api/auth/username-available?username=taken", headers=auth_headers)
    assert check.json()["available"] is False


def test_change_password(client, auth_headers):
    wrong = client.put(
        "/api/auth/me/password", headers=auth_headers, json={"currentPassword": "nope", "newPassword": "NewPass#123"}
    )
    assert wrong.status_code == 400
    ok = client.put(
        "/api/auth/me/password",
        headers=auth_headers,
        json={"currentPassword": "Strong#Pass1", "newPassword": "NewPass#123"},
    )
    assert ok.status_code == 204
    login = client.post("/api/auth/login", json={"email": "iman@example.com", "password": "NewPass#123"})
    assert login.status_code == 200


def test_preferences(client, auth_headers):
    response = client.put(
        "/api/auth/me/preferences",
        headers=auth_headers,
        json={
            "defaultPurpose": "live",
            "defaultDownPayment": 25,
            "defaultLoanYears": 15,
            "emailSettings": {"alerts": False, "rate": True, "listing": True, "digest": False},
        },
    )
    assert response.status_code == 200
    assert response.json()["defaultLoanYears"] == 15
    assert response.json()["emailSettings"]["listing"] is True


def test_delete_account(client, auth_headers):
    assert client.request("DELETE", "/api/auth/me", headers=auth_headers, json={"confirm": "nope"}).status_code == 422
    assert client.request("DELETE", "/api/auth/me", headers=auth_headers, json={"confirm": "DELETE"}).status_code == 204
    assert client.get("/api/auth/me", headers=auth_headers).status_code == 401


def test_google_login_creates_user(client):
    info = {"google_id": "g-123", "email": "alex@gmail.com", "full_name": "Alex Morgan"}
    with patch("app.auth.router.verify_google_credential", return_value=info):
        first = client.post("/api/auth/google", json={"credential": "token"})
        second = client.post("/api/auth/google", json={"credential": "token"})
    assert first.json()["isNewUser"] is True
    assert second.json()["isNewUser"] is False
    assert first.json()["user"]["hasGoogle"] is True
    assert first.json()["user"]["hasPassword"] is False


def test_google_login_without_client_id(client):
    response = client.post("/api/auth/google", json={"credential": "token"})
    assert response.status_code == 401
