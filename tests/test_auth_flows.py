from unittest.mock import AsyncMock

from app.database.repositories import memory_store
from app.services.supabase_service import supabase_auth_client


def test_register_and_login_sets_httponly_cookies(client, monkeypatch):
    monkeypatch.setattr(
        supabase_auth_client,
        "sign_up",
        AsyncMock(return_value={"user": {"id": "u-123", "email": "user@example.com"}}),
    )
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Bilal Ahmed",
            "email": "user@example.com",
            "password": "StrongPassword!1",
            "confirm_password": "StrongPassword!1",
        },
    )
    assert reg_resp.status_code == 201
    assert "verify" in reg_resp.json()["message"].lower()

    monkeypatch.setattr(
        supabase_auth_client,
        "sign_in_with_password",
        AsyncMock(
            return_value={
                "access_token": "mock.access.jwt",
                "refresh_token": "mock.refresh.token",
                "user": {
                    "id": "u-123",
                    "email": "user@example.com",
                    "email_confirmed_at": "2026-10-01T00:00:00Z",
                    "user_metadata": {"full_name": "Bilal Ahmed"},
                },
            }
        ),
    )
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "StrongPassword!1"},
    )
    assert login_resp.status_code == 200
    assert "tt_access_token" in login_resp.cookies
    assert "tt_refresh_token" in login_resp.cookies
    assert "tt_csrf_token" in login_resp.cookies


def test_profile_requires_auth_and_updates_when_authenticated(client, auth_as_user):
    unauth = client.get("/api/v1/auth/me")
    assert unauth.status_code == 401

    resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer valid.jwt"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "client@example.com"

    patch_resp = client.patch(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer valid.jwt"},
        json={"full_name": "Updated Client", "company_name": "New Shop", "phone": "+923009998877"},
    )
    assert patch_resp.status_code == 200
    assert memory_store.profiles[auth_as_user]["full_name"] == "Updated Client"
