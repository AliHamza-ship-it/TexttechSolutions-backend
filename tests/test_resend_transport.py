"""Resend (HTTPS) transport: same recipients as SMTP, clear failure reasons, no network in tests."""
import json

import httpx
import pytest

from app.services import resend_mail
from app.services.smtp_service import smtp_service

OWNER = "luxycarry463@gmail.com"
VISITOR = "visitor@clinic.pk"

CONTACT = {"full_name": "Sana Khan", "service": "Websites", "message": "Hello there", "phone": "+92 300 1234567", "email": VISITOR}


@pytest.fixture
def resend(monkeypatch):
    """Switch the shared service to Resend and capture every API call. Set `handler.reply` to change the response."""
    calls: list[dict] = []

    class Handler:
        reply = staticmethod(lambda payload: httpx.Response(200, json={"id": "email_123"}))

    def respond(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        calls.append({"headers": dict(request.headers), "payload": payload, "url": str(request.url)})
        return Handler.reply(payload)

    async def no_wait(_seconds):
        return None

    m = smtp_service._mail
    monkeypatch.setattr(m, "EMAIL_PROVIDER", "auto")
    monkeypatch.setattr(m, "RESEND_API_KEY", "re_test_key")
    monkeypatch.setattr(m, "RESEND_FROM_EMAIL", "noreply@texttech.example")
    monkeypatch.setattr(m, "RESEND_FROM_NAME", "Text Tech Ai innovations")
    monkeypatch.setattr(m, "OWNER_EMAIL", "")
    s = smtp_service._settings
    monkeypatch.setattr(s, "SMTP_HOST", "")  # SMTP is not even configured: Resend alone must carry the mail
    monkeypatch.setattr(s, "SMTP_USERNAME", OWNER)
    monkeypatch.setattr(smtp_service, "_resend_transport", httpx.MockTransport(respond))
    monkeypatch.setattr(resend_mail, "_sleep", no_wait)
    Handler.calls = calls
    return Handler


def test_provider_choice(monkeypatch):
    m = resend_mail.MailSettings(EMAIL_PROVIDER="auto", RESEND_API_KEY="")
    assert m.provider() == "smtp"
    assert resend_mail.MailSettings(EMAIL_PROVIDER="auto", RESEND_API_KEY="re_x").provider() == "resend"
    assert resend_mail.MailSettings(EMAIL_PROVIDER="smtp", RESEND_API_KEY="re_x").provider() == "smtp"
    assert resend_mail.MailSettings(EMAIL_PROVIDER="resend", RESEND_API_KEY="").provider() == "resend"


def test_contact_form_goes_to_owner_and_visitor_over_resend(client, resend):
    assert client.post("/api/v1/contact", json=CONTACT).status_code in (200, 201)
    calls = resend.calls
    assert sorted(c["payload"]["to"][0] for c in calls) == sorted([OWNER, VISITOR])
    assert all(c["url"] == "https://api.resend.com/emails" for c in calls)
    assert all(c["headers"]["authorization"] == "Bearer re_test_key" for c in calls)
    assert all(c["payload"]["from"] == "Text Tech Ai innovations <noreply@texttech.example>" for c in calls)
    owner_call = next(c for c in calls if c["payload"]["to"] == [OWNER])
    assert owner_call["payload"]["reply_to"] == VISITOR  # reply from your inbox goes straight to the visitor
    # the company address is never a recipient (it may still appear as a contact line inside the email footer)
    assert all("admin@texttechsolutions.com" not in json.dumps({k: c["payload"].get(k) for k in ("to", "reply_to", "from")}) for c in calls)


def test_email_log_marks_sent(client, resend):
    client.post("/api/v1/contact", json=CONTACT)
    from app.database.repositories import memory_store
    logs = memory_store.email_logs
    assert sorted(l["recipient_email"] for l in logs) == sorted([OWNER, VISITOR])
    assert {l["status"] for l in logs} == {"sent"}


def test_testing_mode_403_is_explained_and_owner_copy_still_sent(client, resend):
    def reply(payload):
        if payload["to"] == [OWNER]:
            return httpx.Response(200, json={"id": "ok"})
        return httpx.Response(403, json={
            "statusCode": 403, "name": "validation_error",
            "message": f"You can only send testing emails to your own email address ({OWNER}). To send emails to other recipients, please verify a domain at resend.com/domains",
        })
    resend.reply = staticmethod(reply)
    client.post("/api/v1/contact", json=CONTACT)
    from app.database.repositories import memory_store
    by_rcpt = {l["recipient_email"]: l for l in memory_store.email_logs}
    assert by_rcpt[OWNER]["status"] == "sent"
    assert by_rcpt[VISITOR]["status"] == "failed"


@pytest.mark.asyncio
async def test_testing_mode_reason_text(resend):
    resend.reply = staticmethod(lambda p: httpx.Response(403, json={
        "statusCode": 403, "name": "validation_error",
        "message": f"You can only send testing emails to your own email address ({OWNER}). To send emails to other recipients, please verify a domain at resend.com/domains",
    }))
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out["status"] == "failed" and "testing mode" in out["reason"] and "resend.com/domains" in out["reason"]


@pytest.mark.asyncio
async def test_bad_key_reason(resend):
    resend.reply = staticmethod(lambda p: httpx.Response(401, json={"statusCode": 401, "name": "validation_error", "message": "API key is invalid"}))
    out = await smtp_service.send_email(OWNER, "s", "t", "<p>t</p>")
    assert out["status"] == "failed" and "RESEND_API_KEY" in out["reason"] and "re_" in out["reason"]


@pytest.mark.asyncio
async def test_unverified_domain_reason(resend):
    resend.reply = staticmethod(lambda p: httpx.Response(403, json={"statusCode": 403, "name": "validation_error", "message": "The texttech.example domain is not verified. Please, add and verify your domain."}))
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out["status"] == "failed" and "not verified" in out["reason"] and "RESEND_FROM_EMAIL" in out["reason"]


@pytest.mark.asyncio
async def test_rate_limit_is_retried_then_succeeds(resend):
    attempts = {"n": 0}

    def reply(payload):
        attempts["n"] += 1
        if attempts["n"] < 3:
            return httpx.Response(429, json={"statusCode": 429, "name": "rate_limit_exceeded", "message": "Too many requests"}, headers={"retry-after": "1"})
        return httpx.Response(200, json={"id": "ok"})

    resend.reply = staticmethod(reply)
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out["status"] == "sent" and attempts["n"] == 3


@pytest.mark.asyncio
async def test_daily_quota_is_not_retried(resend):
    attempts = {"n": 0}

    def reply(payload):
        attempts["n"] += 1
        return httpx.Response(429, json={"statusCode": 429, "name": "daily_quota_exceeded", "message": "You have reached your daily email sending quota."})

    resend.reply = staticmethod(reply)
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out["status"] == "failed" and attempts["n"] == 1 and "daily_quota_exceeded" in out["reason"]


@pytest.mark.asyncio
async def test_network_error_reason(monkeypatch, resend):
    def boom(request):
        raise httpx.ConnectError("no route", request=request)

    monkeypatch.setattr(smtp_service, "_resend_transport", httpx.MockTransport(boom))
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out["status"] == "failed" and "Could not reach api.resend.com" in out["reason"]


@pytest.mark.asyncio
async def test_invalid_from_address_reason(monkeypatch, resend):
    monkeypatch.setattr(smtp_service._mail, "RESEND_FROM_EMAIL", "not-an-email")
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out["status"] == "failed" and "RESEND_FROM_EMAIL" in out["reason"]


@pytest.mark.asyncio
async def test_no_key_with_resend_forced_is_skipped(monkeypatch, resend):
    monkeypatch.setattr(smtp_service._mail, "EMAIL_PROVIDER", "resend")
    monkeypatch.setattr(smtp_service._mail, "RESEND_API_KEY", "")
    out = await smtp_service.send_email(VISITOR, "s", "t", "<p>t</p>")
    assert out == {"status": "skipped", "reason": "RESEND_API_KEY not configured"}


def test_owner_email_fallback_when_smtp_username_is_not_an_email(monkeypatch, resend):
    monkeypatch.setattr(smtp_service._settings, "SMTP_USERNAME", "apikey")
    assert smtp_service.owner_email() == ""
    monkeypatch.setattr(smtp_service._mail, "OWNER_EMAIL", OWNER)
    assert smtp_service.owner_email() == OWNER


def test_newsletter_signup_reaches_owner_and_subscriber_over_resend(client, resend):
    r = client.post("/api/v1/newsletter/subscribe", json={"email": "reader@example.com", "first_name": "Reader"})
    assert r.status_code in (200, 201, 202)
    assert sorted(c["payload"]["to"][0] for c in resend.calls) == sorted([OWNER, "reader@example.com"])
