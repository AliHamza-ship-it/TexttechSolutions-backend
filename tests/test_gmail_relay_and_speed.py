"""Gmail relay transport (no domain needed) and the admin-dashboard speed changes."""
import asyncio
import json

import httpx
import pytest

from app.database import repositories
from app.database.client import db_client
from app.database.repositories import memory_store, repository
from app.services import gmail_relay, resend_mail, smtp_service as smtp_module
from app.services.smtp_service import smtp_service

H = {"Authorization": "Bearer admin.jwt"}
OWNER = "luxycarry463@gmail.com"
EXEC_URL = "https://script.google.com/macros/s/AKfyc_TEST/exec"
ECHO_URL = "https://script.googleusercontent.com/macros/echo?user_content_key=abc"


def relay_transport(state):
    """Behaves like Apps Script: POST /exec answers 302, the JSON is served from the echo URL."""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "script.google.com":
            assert request.method == "POST"
            state["payload"] = json.loads(request.content)
            return httpx.Response(302, headers={"Location": ECHO_URL})
        assert request.method == "GET" and request.url.host == "script.googleusercontent.com"
        mode = state.get("mode", "ok")
        if mode == "ok":
            return httpx.Response(200, json={"ok": True, "remaining": 98})
        if mode == "token":
            return httpx.Response(200, json={"ok": False, "error": "Invalid token."})
        if mode == "quota":
            return httpx.Response(200, json={"ok": False, "error": "Service invoked too many times for one day: email."})
        if mode == "auth":
            return httpx.Response(200, json={"ok": False, "error": "You do not have permission to call MailApp.sendEmail. Required permissions: https://www.googleapis.com/auth/script.send_mail"})
        return httpx.Response(200, text="<!doctype html><html><body>Sign in - Google Accounts</body></html>", headers={"content-type": "text/html"})

    return httpx.MockTransport(handler)


@pytest.fixture
def relay(monkeypatch):
    state = {"mode": "ok"}
    m = smtp_service._mail
    monkeypatch.setattr(m, "EMAIL_PROVIDER", "auto")
    monkeypatch.setattr(m, "EMAIL_FALLBACK", True)
    monkeypatch.setattr(m, "RESEND_API_KEY", "")
    monkeypatch.setattr(m, "GMAIL_RELAY_URL", EXEC_URL)
    monkeypatch.setattr(m, "GMAIL_RELAY_TOKEN", "s3cret-token")
    monkeypatch.setattr(m, "OWNER_EMAIL", "")
    s = smtp_service._settings
    monkeypatch.setattr(s, "SMTP_HOST", "")
    monkeypatch.setattr(s, "SMTP_USERNAME", OWNER)
    monkeypatch.setattr(smtp_service, "_gmail_transport", relay_transport(state))
    memory_store.email_logs.clear()
    return state


async def _send(**kw):
    return await smtp_service.send_email("visitor@clinic.pk", "Subject", "plain", "<p>html</p>", template_name="t", reply_to="visitor@clinic.pk", **kw)


# ------------------------------------------------------------------ Gmail relay
@pytest.mark.asyncio
async def test_relay_sends_and_follows_the_apps_script_redirect(relay):
    out = await _send()
    assert out["status"] == "sent" and out["provider"] == "gmail" and out["fallback_used"] is False
    p = relay["payload"]
    assert p["token"] == "s3cret-token" and p["to"] == "visitor@clinic.pk" and p["subject"] == "Subject"
    assert p["text"] == "plain" and p["html"] == "<p>html</p>" and p["replyTo"] == "visitor@clinic.pk"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mode,needle",
    [("token", "GMAIL_RELAY_TOKEN"), ("quota", "100 recipients"), ("auth", "authorize"), ("html", "Web app")],
)
async def test_relay_failures_explain_the_fix(relay, mode, needle):
    relay["mode"] = mode
    out = await _send()
    assert out["status"] == "failed" and needle in out["reason"]


@pytest.mark.asyncio
async def test_relay_unreachable_is_a_clear_failure(relay, monkeypatch):
    def boom(request):
        raise httpx.ConnectError("no route")

    monkeypatch.setattr(smtp_service, "_gmail_transport", httpx.MockTransport(boom))
    out = await _send()
    assert out["status"] == "failed" and "Could not reach the Gmail relay" in out["reason"]


def test_auto_prefers_resend_then_gmail_then_smtp():
    m = resend_mail.MailSettings
    assert m(EMAIL_PROVIDER="auto", RESEND_API_KEY="re_x", GMAIL_RELAY_URL="u").provider() == "resend"
    assert m(EMAIL_PROVIDER="auto", RESEND_API_KEY="", GMAIL_RELAY_URL="u").provider() == "gmail"
    assert m(EMAIL_PROVIDER="auto", RESEND_API_KEY="", GMAIL_RELAY_URL="").provider() == "smtp"
    assert m(EMAIL_PROVIDER="gmail", RESEND_API_KEY="re_x").provider() == "gmail"


@pytest.mark.asyncio
async def test_chain_resend_fails_then_gmail_rescues(relay, monkeypatch):
    m = smtp_service._mail
    monkeypatch.setattr(m, "RESEND_API_KEY", "re_x")
    monkeypatch.setattr(m, "RESEND_FROM_EMAIL", "onboarding@resend.dev")
    monkeypatch.setattr(
        smtp_service,
        "_resend_transport",
        httpx.MockTransport(lambda r: httpx.Response(403, json={"name": "validation_error", "message": "You can only send testing emails to your own email address (a@b.c)."})),
    )
    out = await _send()
    assert out["status"] == "sent" and out["provider"] == "gmail" and out["fallback_used"] is True
    assert [(a["provider"], a["status"]) for a in out["attempts"]] == [("resend", "failed"), ("gmail", "sent")]
    assert "Resend failed" in out["reason"] and "Gmail relay" in out["reason"]


@pytest.mark.asyncio
async def test_gmail_first_choice_then_smtp_fallback(relay, monkeypatch):
    sent = []

    async def fake_smtp(msg, **kw):
        sent.append(msg["To"])

    monkeypatch.setattr(smtp_module.aiosmtplib, "send", fake_smtp)
    s = smtp_service._settings
    monkeypatch.setattr(s, "SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setattr(s, "SMTP_FROM_EMAIL", OWNER)
    monkeypatch.setattr(smtp_service._mail, "EMAIL_PROVIDER", "gmail")
    relay["mode"] = "quota"
    out = await _send()
    assert out["status"] == "sent" and out["provider"] == "smtp"
    assert [a["provider"] for a in out["attempts"]] == ["gmail", "smtp"] and sent == ["visitor@clinic.pk"]


@pytest.mark.asyncio
async def test_relay_needs_both_url_and_token(relay, monkeypatch):
    monkeypatch.setattr(smtp_service._mail, "GMAIL_RELAY_TOKEN", "")
    assert smtp_service.gmail_configured() is False
    out = await _send()
    assert out["status"] == "skipped" and "GMAIL_RELAY_URL" in out["reason"]  # nothing else is configured either


def test_contact_form_goes_through_the_relay(client, relay):
    r = client.post("/api/v1/contact", json={"full_name": "Sana Khan", "service": "Websites", "message": "Hello there", "phone": "+92 300 1234567", "email": "visitor@clinic.pk"})
    assert r.status_code in (200, 201)
    rows = memory_store.email_logs
    assert sorted(x["recipient_email"] for x in rows) == sorted([OWNER, "visitor@clinic.pk"])
    assert all(x["status"] == "sent" and x["provider"] == "gmail" for x in rows)


def test_admin_status_and_test_button_cover_the_relay(client, auth_as_admin, relay):
    body = client.get("/api/v1/admin/email-status", headers=H).json()
    assert body["order"] == ["gmail"] and body["gmail"] == {"configured": True, "url_set": True, "token_set": True}
    assert "s3cret-token" not in json.dumps(body) and "AKfyc_TEST" not in json.dumps(body)
    r = client.post("/api/v1/admin/email-test", headers=H, json={"provider": "gmail"})
    assert r.status_code == 200 and r.json()["status"] == "sent" and r.json()["provider"] == "gmail"
    assert relay["payload"]["to"] == "admin@texttechsolutions.com"


# ------------------------------------------------------------------ speed
@pytest.fixture
def fake_db(monkeypatch):
    """Point the shared database client at a counting mock of Supabase."""
    log: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        log.append(request)
        path = request.url.path
        if "count=exact" in request.headers.get("prefer", ""):
            table = path.rsplit("/", 1)[-1]
            total = {"contact_enquiries": 3, "project_enquiries": 2, "product_waitlist_enquiries": 1, "feedback_submissions": 4, "newsletter_subscribers": 9, "profiles": 5, "blog_posts": 7}[table]
            return httpx.Response(206, json=[{"id": "x"}] if total else [], headers={"content-range": f"0-0/{total}" if total else "*/0"})
        if path.endswith("/profiles"):
            return httpx.Response(200, json=[{"id": "u1", "email": "a@b.c", "full_name": "A"}])
        if path.endswith("/user_roles"):
            return httpx.Response(200, json=[{"role": "admin"}])
        return httpx.Response(200, json=[])

    s = db_client._settings
    monkeypatch.setattr(s, "SUPABASE_URL", "https://x.supabase.co")
    monkeypatch.setattr(s, "SUPABASE_ANON_KEY", "anon")
    monkeypatch.setattr(s, "SUPABASE_SERVICE_ROLE_KEY", "service")
    repositories._auth_cache.clear()
    repositories._auth_locks.clear()
    mock_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(db_client, "_client", mock_client)
    monkeypatch.setattr(db_client, "_client_loop", None)
    return log, mock_client


@pytest.mark.asyncio
async def test_overview_counts_are_counted_by_the_database(fake_db):
    log, client = fake_db
    db_client._client_loop = asyncio.get_running_loop()
    counts = await repository.admin_overview_counts()
    assert counts == {"contact_enquiries": 3, "project_enquiries": 2, "waitlist_enquiries": 1, "feedback_submissions": 4, "newsletter_subscribers": 9, "users": 5, "blog_posts": 7}
    assert len(log) == 7 and all(r.method == "GET" and r.headers["range"] == "0-0" for r in log)
    assert next(r for r in log if r.url.path.endswith("blog_posts")).url.params["is_published"] == "eq.true"


@pytest.mark.asyncio
async def test_empty_table_counts_zero(fake_db):
    db_client._client_loop = asyncio.get_running_loop()
    assert await db_client.count("contact_enquiries", service_role=True) == 3
    log, _ = fake_db
    # a body-less answer with no content-range is a clear error, not a silent 0
    db_client._client = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=[])))
    db_client._client_loop = asyncio.get_running_loop()
    with pytest.raises(Exception) as exc:
        await db_client.count("contact_enquiries", service_role=True)
    assert "count failed" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_parallel_requests_share_one_profile_and_role_lookup(fake_db):
    log, _ = fake_db
    db_client._client_loop = asyncio.get_running_loop()
    results = await asyncio.gather(*[repository.get_profile_and_role("u1", user_jwt="tok") for _ in range(5)])
    assert all(r[1] == "admin" and r[0]["email"] == "a@b.c" for r in results)
    assert len(log) == 2  # one profiles query + one user_roles query for all five requests
    await repository.get_profile_and_role("u1", user_jwt="tok")
    assert len(log) == 2  # answered from the short-lived cache
    await repository.get_profile_and_role("u1", user_jwt="another-token")
    assert len(log) == 4  # a different session is looked up on its own


@pytest.mark.asyncio
async def test_role_change_clears_the_cache(fake_db):
    log, _ = fake_db
    db_client._client_loop = asyncio.get_running_loop()
    await repository.get_profile_and_role("u1", user_jwt="tok")
    await repository.admin_update_user_role("u1", "user")
    n = len(log)
    await repository.get_profile_and_role("u1", user_jwt="tok")
    assert len(log) == n + 2  # looked up again right away, not after the cache expired


@pytest.mark.asyncio
async def test_one_http_client_is_reused_for_every_query(fake_db):
    _, mock_client = fake_db
    db_client._client_loop = asyncio.get_running_loop()
    first = db_client._http()
    await db_client.select("profiles", service_role=True)
    await db_client.select("user_roles", service_role=True)
    assert db_client._http() is first is mock_client


@pytest.mark.asyncio
async def test_a_dropped_keepalive_connection_is_retried_once_for_reads(monkeypatch):
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.RemoteProtocolError("Server disconnected without sending a response.")
        return httpx.Response(200, json=[{"id": 1}])

    s = db_client._settings
    monkeypatch.setattr(s, "SUPABASE_URL", "https://x.supabase.co")
    monkeypatch.setattr(s, "SUPABASE_ANON_KEY", "anon")
    monkeypatch.setattr(db_client, "_client", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    monkeypatch.setattr(db_client, "_client_loop", asyncio.get_running_loop())
    assert await db_client.select("profiles") == [{"id": 1}]
    assert calls["n"] == 2
