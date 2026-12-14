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


def test_save_profile_creates_missing_profile(client, monkeypatch):
    from app.core.security import AuthenticatedUser

    uid = "u-missing"
    monkeypatch.setattr(jwt_verifier, "verify_access_token", lambda token, require_verified_email=True: AuthenticatedUser(
        user_id=uid, email="ali@example.com", email_verified=True, role="authenticated", claims={"sub": uid}))
    r = client.patch("/api/v1/auth/me", headers={"Authorization": "Bearer t.t.t"},
                     json={"full_name": "Ali Hamza", "company_name": "SysStacks", "phone": "987562184256"})
    assert r.status_code == 200, r.text
    assert r.json()["company_name"] == "SysStacks" and memory_store.profiles[uid]["phone"] == "987562184256"


def test_db_error_explains_fix_outside_production():
    from app.database.client import _fail
    resp = httpx.Response(403, json={"code": "42501", "message": "permission denied for function is_admin"},
                          request=httpx.Request("GET", "http://x"))
    exc = _fail("query", "profiles", resp)
    assert "006_fix_permissions.sql" in exc.detail and "is_admin" in exc.detail


# ----------------------------- ClickUp error explanations + Gemini fallback -----------------------------

def test_explain_error_names_the_fix():
    from app.services.clickup_service import explain_error

    assert "SAME ClickUp account" in explain_error(401, '{"err":"Team not authorized","ECODE":"OAUTH_027"}')
    assert "/v/li/" in explain_error(404, '{"err":"List not found","ECODE":"OAUTH_055"}')
    assert "token is invalid" in explain_error(401, '{"err":"Token invalid","ECODE":"OAUTH_017"}')


def test_create_ticket_returns_clickup_reason(client, auth_as_admin, change_list, monkeypatch):
    async def fail(**kwargs):
        clickup_service.last_error = "ClickUp says this token's account is not a member of the workspace"
        return None

    monkeypatch.setattr(clickup_service, "create_task", fail)
    r = client.post("/api/v1/integrations/clickup/change-requests", headers=H, json={"prompt": "Make the hero button green"})
    assert r.status_code == 502 and "not a member of the workspace" in r.json()["detail"]


def test_list_reports_problem_when_clickup_refuses(client, auth_as_admin, change_list, monkeypatch):
    async def empty(list_id, limit=20):
        clickup_service.last_error = "ClickUp cannot find a list with the id"
        return []

    monkeypatch.setattr(clickup_service, "list_tasks", empty)
    r = client.get("/api/v1/integrations/clickup/change-requests", headers=H)
    assert r.status_code == 200 and "cannot find a list" in r.json()["problem"]


@pytest.mark.asyncio
async def test_gemini_falls_back_when_model_is_retired(monkeypatch):
    from app.services.gemini_models import candidates, generate

    seen = []

    def handler(request: httpx.Request):
        seen.append(request.url.path)
        if "gemini-2.5-flash:" in request.url.path:
            return httpx.Response(404, json={"error": {"message": "no longer available"}})
        return httpx.Response(200, json={"ok": True})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
        resp = await generate(c, "key", "gemini-2.5-flash", {"contents": []})
    assert resp.status_code == 200 and seen[0].endswith("gemini-2.5-flash:generateContent")
    assert seen[1].endswith("gemini-3.5-flash-lite:generateContent")
    assert candidates("gemini-3.5-flash-lite")[0] == "gemini-3.5-flash-lite"


@pytest.mark.asyncio
async def test_ticket_writer_sends_no_deprecated_temperature(monkeypatch):
    import json as _json

    from app.services import change_ticket_writer as w

    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("AI_API_KEY", "k")
    get_settings.cache_clear()
    captured = {}

    def handler(request: httpx.Request):
        captured["body"] = _json.loads(request.content)
        text = _json.dumps({"title": "Colour the footer line", "description": "**Page:** footer\n\n### What to change\nx", "blocked": False})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": text}]}}]})

    real = httpx.AsyncClient
    monkeypatch.setattr(w.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    try:
        out = await w.write_ticket("Change the footer line colour to coffee", "(footer)")
    finally:
        get_settings.cache_clear()
    assert out["source"] == "gemini" and out["title"] == "Colour the footer line"
    assert "temperature" not in captured["body"]["generationConfig"]


# ----------------------------- GitHub diagnosis -----------------------------

def _gh(monkeypatch, routes, repo="me/texttech-frontend", token="github_pat_x"):
    from app.services.github_dispatch import GitHubDispatchService
    import app.services.github_dispatch as gd

    def handler(request: httpx.Request):
        key = (request.method, request.url.path)
        for (m, suffix), resp in routes.items():
            if request.method == m and request.url.path.endswith(suffix):
                return resp
        return httpx.Response(404, json={"message": "Not Found"})

    real = httpx.AsyncClient
    monkeypatch.setattr(gd.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    monkeypatch.setenv("GITHUB_DISPATCH_TOKEN", token)
    monkeypatch.setenv("GITHUB_FRONTEND_REPO", repo)
    get_settings.cache_clear()
    return GitHubDispatchService()


@pytest.mark.asyncio
async def test_github_404_explains_repo_or_token_access(monkeypatch):
    svc = _gh(monkeypatch, {})  # every URL -> 404, like a repo the token cannot see
    try:
        ok = await svc.dispatch_change_request(task_id="a1", name="n", description="d", url="u")
    finally:
        get_settings.cache_clear()
    assert ok is False
    assert "does not exist OR this token has no access" in svc.last_error and "Resource owner" in svc.last_error


@pytest.mark.asyncio
async def test_github_bad_repo_format_is_caught(monkeypatch):
    svc = _gh(monkeypatch, {}, repo="https://github.com/me/texttech-frontend.git")
    try:
        report = await svc.diagnose()
    finally:
        get_settings.cache_clear()
    assert report["ok"] is False and "OWNER/REPO" in report["message"]


@pytest.mark.asyncio
async def test_github_missing_workflow_file_is_reported(monkeypatch):
    svc = _gh(monkeypatch, {
        ("GET", "/repos/me/texttech-frontend"): httpx.Response(200, json={"default_branch": "main", "permissions": {"push": True}}),
    })
    try:
        report = await svc.diagnose()
    finally:
        get_settings.cache_clear()
    assert report["ok"] is False and "ai-change.yml" in report["message"] and ".github folder" in report["message"]


@pytest.mark.asyncio
async def test_github_all_good_then_dispatch_204(monkeypatch):
    svc = _gh(monkeypatch, {
        ("GET", "/repos/me/texttech-frontend"): httpx.Response(200, json={"default_branch": "main", "permissions": {"push": True}}),
        ("GET", "/.github/workflows/ai-change.yml"): httpx.Response(200, json={"name": "ai-change.yml"}),
        ("POST", "/dispatches"): httpx.Response(204),
    })
    try:
        assert (await svc.diagnose())["ok"] is True
        assert await svc.dispatch_change_request(task_id="a1", name="n", description="d", url="u") is True
    finally:
        get_settings.cache_clear()


def test_start_failure_returns_reason_and_comments(client, auth_as_admin, change_list, monkeypatch):
    async def fail(**kw):
        github_dispatch.last_error = "GitHub says 'me/x' does not exist OR this token has no access to it."
        return False

    monkeypatch.setattr(github_dispatch, "dispatch_change_request", fail)
    r = client.post("/api/v1/integrations/clickup/change-requests/86abc/start", headers=H)
    assert r.status_code == 200
    assert r.json()["outcome"] == "dispatch-failed" and "no access" in r.json()["problem"]
    comment = clickup_service.add_comment.await_args_list[-1].args[1]
    assert "no access" in comment and "Start AI" in comment


# ---- ClickUp lists that only have the default statuses (400 ITEM_114 "Status does not exist") ----
@pytest.fixture
def real_set_status(monkeypatch):
    monkeypatch.setenv("CLICKUP_API_TOKEN", "pk_test")
    monkeypatch.setenv("CLICKUP_CHANGE_LIST_ID", "901")
    get_settings.cache_clear()
    calls = []

    def make(list_statuses):
        async def fake_request(method, path, json=None):
            calls.append((method, path, json))
            if method == "GET" and path == "/list/901":
                return {"statuses": [{"status": s} for s in list_statuses]}
            return {}

        monkeypatch.setattr(clickup_service, "_request", fake_request)
        return calls

    yield make
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_status_falls_back_to_default_clickup_statuses(real_set_status):
    calls = real_set_status(["to do", "in progress", "complete"])
    assert await clickup_service.set_status("t1", "ai working") is True
    assert await clickup_service.set_status("t1", "in review") is True
    assert await clickup_service.set_status("t1", "deployed") is True
    puts = [c[2]["status"] for c in calls if c[0] == "PUT"]
    assert puts == ["in progress", "in progress", "complete"]


@pytest.mark.asyncio
async def test_status_uses_exact_custom_status_when_present(real_set_status):
    calls = real_set_status(["TO DO", "APPROVED FOR AI", "AI WORKING", "IN REVIEW", "DEPLOYED", "AI FAILED"])
    assert await clickup_service.set_status("t1", "ai working") is True
    assert [c[2]["status"] for c in calls if c[0] == "PUT"] == ["ai working"]


@pytest.mark.asyncio
async def test_status_with_no_match_is_skipped_not_fatal(real_set_status):
    calls = real_set_status(["backlog", "shipped"])
    assert await clickup_service.set_status("t1", "ai working") is False
    assert not [c for c in calls if c[0] == "PUT"]
    assert "Edit statuses" in clickup_service.last_error


def test_explain_item_114():
    from app.services.clickup_service import explain_error

    assert "Edit statuses" in explain_error(400, '{"err":"Status does not exist","ECODE":"ITEM_114"}')
