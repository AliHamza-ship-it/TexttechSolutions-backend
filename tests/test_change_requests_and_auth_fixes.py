"""Prompt -> ClickUp change ticket endpoints, plus the login/sign-up fixes."""
from unittest.mock import AsyncMock

import httpx
import jwt
import pytest
from fastapi import HTTPException

from app.core.config import get_settings
from app.core.security import SupabaseJWTVerifier, jwt_verifier
from app.database.repositories import memory_store
from app.services import supabase_service as sbs
from app.services.clickup_service import clickup_service
from app.services.github_dispatch import github_dispatch
from app.services.supabase_service import supabase_auth_client

H = {"Authorization": "Bearer test.jwt"}


@pytest.fixture
def change_list(monkeypatch):
    monkeypatch.setenv("CLICKUP_API_TOKEN", "pk_test")
    monkeypatch.setenv("CLICKUP_CHANGE_LIST_ID", "901")
    monkeypatch.setenv("GITHUB_DISPATCH_TOKEN", "ghp_test")
    monkeypatch.setenv("GITHUB_FRONTEND_REPO", "me/texttech-frontend")
    monkeypatch.setenv("AI_API_KEY", "")
    get_settings.cache_clear()
    created = AsyncMock(return_value={"id": "86abc", "url": "https://app.clickup.com/t/86abc"})
    monkeypatch.setattr(clickup_service, "create_task", created)
    monkeypatch.setattr(clickup_service, "add_comment", AsyncMock(return_value=True))
    monkeypatch.setattr(clickup_service, "set_status", AsyncMock(return_value=True))
    monkeypatch.setattr(
        clickup_service,
        "get_task",
        AsyncMock(return_value={"id": "86abc", "name": "Make hero button green", "markdown_description": "stored text",
                                "url": "https://app.clickup.com/t/86abc", "list": {"id": "901"}}),
    )
    dispatch = AsyncMock(return_value=True)
    monkeypatch.setattr(github_dispatch, "dispatch_change_request", dispatch)
    yield {"create": created, "dispatch": dispatch}
    get_settings.cache_clear()


def test_change_request_requires_admin(client, auth_as_user, change_list):
    r = client.post("/api/v1/integrations/clickup/change-requests", headers=H, json={"prompt": "Make the hero button green"})
    assert r.status_code == 403


def test_draft_uses_template_without_ai_key(client, auth_as_admin, change_list):
    r = client.post("/api/v1/integrations/clickup/change-requests/draft", headers=H,
                    json={"prompt": "Make the hero button green. Keep the text.", "page": "/"})
    assert r.status_code == 200
    d = r.json()
    assert d["source"] == "template" and d["title"] == "Make the hero button green."
    assert "**Page:** /" in d["description"] and "Acceptance criteria" in d["description"]
    change_list["create"].assert_not_awaited()


def test_create_ticket_waits_for_approval_by_default(client, auth_as_admin, change_list):
    r = client.post("/api/v1/integrations/clickup/change-requests", headers=H,
                    json={"prompt": "Make the hero button green", "page": "/about/", "priority": "high"})
    assert r.status_code == 201, r.text
    assert r.json()["outcome"] == "waiting-for-approval"
    kw = change_list["create"].await_args.kwargs
    assert kw["list_id"] == "901" and kw["priority"] == 2
    assert "website-change" in kw["tags"] and "page-about" in kw["tags"]
    change_list["dispatch"].assert_not_awaited()


def test_create_ticket_start_now_dispatches_stored_ticket(client, auth_as_admin, change_list):
    r = client.post("/api/v1/integrations/clickup/change-requests", headers=H,
                    json={"prompt": "Make the hero button green", "title": "Edited title",
                          "description": "Edited description", "start_now": True})
    assert r.status_code == 201, r.text
    assert r.json()["outcome"] == "dispatched"
    # What GitHub receives is the ticket as stored in ClickUp, not the request body.
    assert change_list["dispatch"].await_args.kwargs["description"] == "stored text"
    assert change_list["create"].await_args.kwargs["name"] == "Edited title"


def test_start_existing_ticket_rejects_other_lists(client, auth_as_admin, change_list, monkeypatch):
    monkeypatch.setattr(clickup_service, "get_task", AsyncMock(return_value={"id": "x1", "list": {"id": "999"}}))
    r = client.post("/api/v1/integrations/clickup/change-requests/x1abc/start", headers=H)
    assert r.status_code == 404
    change_list["dispatch"].assert_not_awaited()


def test_list_change_tickets(client, auth_as_admin, change_list, monkeypatch):
    monkeypatch.setattr(clickup_service, "list_tasks", AsyncMock(return_value=[{"id": "1", "name": "A", "status": "to do"}]))
    r = client.get("/api/v1/integrations/clickup/change-requests", headers=H)
    assert r.status_code == 200 and r.json()["tasks"][0]["name"] == "A" and r.json()["pipeline_enabled"] is True


# ----------------------------- auth fixes -----------------------------

def test_hs256_accepted_only_with_configured_secret(monkeypatch):
    secret = "x" * 40
    token = jwt.encode({"sub": "u1", "aud": "authenticated", "iss": "https://p.supabase.co/auth/v1",
                        "exp": 9999999999, "email": "a@b.co", "amr": [{"method": "password"}]}, secret, algorithm="HS256")
    monkeypatch.setenv("SUPABASE_JWT_SECRET", secret)
    monkeypatch.setenv("SUPABASE_URL", "https://p.supabase.co")
    get_settings.cache_clear()
    try:
        v = SupabaseJWTVerifier(get_settings())
        assert v.verify_access_token(token).user_id == "u1"
        forged = jwt.encode({"sub": "u1", "aud": "authenticated", "iss": "https://p.supabase.co/auth/v1",
                             "exp": 9999999999}, "wrong" * 10, algorithm="HS256")
        with pytest.raises(HTTPException):
            v.verify_access_token(forged)
    finally:
        get_settings.cache_clear()


@pytest.mark.asyncio
async def test_unsupported_alg_falls_back_to_supabase(monkeypatch):
    token = jwt.encode({"sub": "u1", "aud": "authenticated"}, "s" * 40, algorithm="HS256")
    monkeypatch.setattr(supabase_auth_client, "get_user_by_token",
                        AsyncMock(return_value={"id": "u1", "email": "a@b.co", "email_confirmed_at": "2026-01-01"}))
    u = await SupabaseJWTVerifier().verify(token)
    assert u.user_id == "u1" and u.email_verified


def test_signup_sends_redirect_as_query_and_detects_existing(monkeypatch):
    seen = {}

    def handler(request: httpx.Request):
        seen["url"] = str(request.url)
        return httpx.Response(200, json={"id": "u9", "email": "a@b.co", "identities": []})

    transport = httpx.MockTransport(handler)
    real = httpx.AsyncClient
    monkeypatch.setattr(sbs.httpx, "AsyncClient", lambda **kw: real(transport=transport, **kw))
    monkeypatch.setattr(supabase_auth_client._settings, "SUPABASE_URL", "https://p.supabase.co")
    monkeypatch.setattr(supabase_auth_client._settings, "SUPABASE_ANON_KEY", "anon")
    import asyncio

    with pytest.raises(HTTPException) as exc:
        asyncio.run(supabase_auth_client.sign_up("Ali Khan", "a@b.co", "Password123"))
    assert exc.value.status_code == 409
    assert "redirect_to=" in seen["url"] and "verify-email" in seen["url"]


def test_login_keeps_edited_name_and_survives_db_errors(client, monkeypatch):
    uid = "u-55"
    memory_store.profiles[uid] = {"id": uid, "full_name": "Name I Edited", "email": "x@example.com",
                                  "company_name": "", "phone": "", "email_verified": True}
    monkeypatch.setattr(supabase_auth_client, "sign_in_with_password", AsyncMock(return_value={
        "access_token": "a.b.c", "refresh_token": "r",
        "user": {"id": uid, "email": "x@example.com", "user_metadata": {"full_name": "Old Signup Name"}}}))
    r = client.post("/api/v1/auth/login", json={"email": "x@example.com", "password": "pw"})
    assert r.status_code == 200 and r.json()["user"]["full_name"] == "Name I Edited"

    from app.database.repositories import repository
    monkeypatch.setattr(repository, "ensure_profile", AsyncMock(side_effect=HTTPException(status_code=502, detail="db")))
    r = client.post("/api/v1/auth/login", json={"email": "x@example.com", "password": "pw"})
    assert r.status_code == 200 and "tt_access_token" in r.cookies


def test_verify_email_with_access_token_signs_in(client, monkeypatch):
    monkeypatch.setattr(supabase_auth_client, "get_user_by_token", AsyncMock(return_value={
        "id": "u-77", "email": "new@example.com", "email_confirmed_at": "2026-12-14T00:00:00Z",
        "user_metadata": {"full_name": "New Person"}}))
    r = client.post("/api/v1/auth/verify-email", json={"access_token": "header.payload.sig", "refresh_token": "rt"})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["signed_in"] and d["user"]["full_name"] == "New Person" and "tt_access_token" in r.cookies
    assert memory_store.profiles["u-77"]["email_verified"] is True


def test_verify_email_needs_some_token(client):
    r = client.post("/api/v1/auth/verify-email", json={})
    assert r.status_code == 422
