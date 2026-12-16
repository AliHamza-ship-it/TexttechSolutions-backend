"""Resend first, SMTP as fallback, and every attempt saved to the email log that the admin dashboard shows."""
import json

import httpx
import pytest

from app.database.repositories import memory_store
from app.services import resend_mail, smtp_service as smtp_module
from app.services.smtp_service import smtp_service

OWNER = "luxycarry463@gmail.com"
VISITOR = "visitor@clinic.pk"
CONTACT = {"full_name": "Sana Khan", "service": "Websites", "message": "Hello there", "phone": "+92 300 1234567", "email": VISITOR}
TESTING_MODE = "You can only send testing emails to your own email address (alihamzacs2003@gmail.com)."
H = {"Authorization": "Bearer admin.jwt"}


@pytest.fixture
def both(monkeypatch):
    """Resend + SMTP both configured. `state` controls what each transport does; nothing touches the network."""
    state = {"resend": "ok", "smtp": "ok", "resend_calls": 0, "smtp_calls": []}

    def respond(request: httpx.Request) -> httpx.Response:
        state["resend_calls"] += 1
        if state["resend"] == "ok":
            return httpx.Response(200, json={"id": "email_1"})
        return httpx.Response(403, json={"name": "validation_error", "message": TESTING_MODE})

    async def fake_smtp_send(msg, **kwargs):
        state["smtp_calls"].append(msg["To"])
        if state["smtp"] != "ok":
            raise OSError("Network is unreachable")

    async def no_wait(_s):
        return None

    m = smtp_service._mail
    monkeypatch.setattr(m, "EMAIL_PROVIDER", "auto")
    monkeypatch.setattr(m, "EMAIL_FALLBACK", True)
    monkeypatch.setattr(m, "RESEND_API_KEY", "re_test_key")
    monkeypatch.setattr(m, "RESEND_FROM_EMAIL", "no-reply@texttech.example")
    monkeypatch.setattr(m, "OWNER_EMAIL", "")
    s = smtp_service._settings
    monkeypatch.setattr(s, "SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setattr(s, "SMTP_USERNAME", OWNER)
    monkeypatch.setattr(s, "SMTP_PASSWORD", "app password")
    monkeypatch.setattr(s, "SMTP_FROM_EMAIL", OWNER)
    monkeypatch.setattr(smtp_service, "_resend_transport", httpx.MockTransport(respond))
    monkeypatch.setattr(resend_mail, "_sleep", no_wait)
    monkeypatch.setattr(smtp_module.aiosmtplib, "send", fake_smtp_send)
    memory_store.email_logs.clear()
    return state


async def _send(**kw):
    return await smtp_service.send_email(VISITOR, "Subject", "text", "<p>text</p>", template_name="t", **kw)


@pytest.mark.asyncio
async def test_resend_success_does_not_touch_smtp(both):
    out = await _send()
    assert out["status"] == "sent" and out["provider"] == "resend" and out["fallback_used"] is False
    assert [a["provider"] for a in out["attempts"]] == ["resend"]
    assert both["smtp_calls"] == []


@pytest.mark.asyncio
async def test_resend_failure_falls_back_to_smtp(both):
    both["resend"] = "testing_mode"
    out = await _send()
    assert out["status"] == "sent" and out["provider"] == "smtp" and out["fallback_used"] is True
    assert [(a["provider"], a["status"]) for a in out["attempts"]] == [("resend", "failed"), ("smtp", "sent")]
    assert "testing" in out["reason"].lower() and "SMTP" in out["reason"]
    assert both["smtp_calls"] == [VISITOR]


@pytest.mark.asyncio
async def test_both_fail_reports_both_reasons(both):
    both["resend"] = "testing_mode"
    both["smtp"] = "down"
    out = await _send()
    assert out["status"] == "failed" and out["fallback_used"] is False
    assert [a["status"] for a in out["attempts"]] == ["failed", "failed"]
    assert "Resend failed" in out["reason"] and "SMTP failed" in out["reason"]
    assert all(a["reason"] for a in out["attempts"])


@pytest.mark.asyncio
async def test_fallback_can_be_switched_off(both, monkeypatch):
    monkeypatch.setattr(smtp_service._mail, "EMAIL_FALLBACK", False)
    both["resend"] = "testing_mode"
    out = await _send()
    assert out["status"] == "failed" and [a["provider"] for a in out["attempts"]] == ["resend"]
    assert both["smtp_calls"] == []


@pytest.mark.asyncio
async def test_smtp_first_choice_falls_back_to_resend(both, monkeypatch):
    monkeypatch.setattr(smtp_service._mail, "EMAIL_PROVIDER", "smtp")
    both["smtp"] = "down"
    out = await _send()
    assert out["status"] == "sent" and out["provider"] == "resend" and out["fallback_used"] is True
    assert [a["provider"] for a in out["attempts"]] == ["smtp", "resend"]


@pytest.mark.asyncio
async def test_unconfigured_fallback_is_not_attempted(both, monkeypatch):
    monkeypatch.setattr(smtp_service._settings, "SMTP_HOST", "")
    both["resend"] = "testing_mode"
    out = await _send()
    assert out["status"] == "failed" and [a["provider"] for a in out["attempts"]] == ["resend"]


@pytest.mark.asyncio
async def test_only_tests_a_single_transport(both):
    both["resend"] = "testing_mode"
    out = await _send(only="resend")
    assert out["status"] == "failed" and len(out["attempts"]) == 1
    assert both["smtp_calls"] == []


@pytest.mark.asyncio
async def test_contact_form_logs_provider_and_attempts(client, both):
    both["resend"] = "testing_mode"
    assert client.post("/api/v1/contact", json=CONTACT).status_code in (200, 201)
    rows = memory_store.email_logs
    assert len(rows) == 2  # owner copy + visitor confirmation
    for row in rows:
        assert row["status"] == "sent" and row["provider"] == "smtp" and row["fallback_used"] is True
        assert [a["provider"] for a in row["attempts"]] == ["resend", "smtp"]
        assert "testing" in row["error_message"].lower()


def test_admin_email_logs_show_failures_and_filter(client, auth_as_admin, both):
    both["resend"] = "testing_mode"
    both["smtp"] = "down"
    client.post("/api/v1/contact", json=CONTACT)
    rows = client.get("/api/v1/admin/email-logs", headers=H).json()
    assert len(rows) == 2 and all(r["status"] == "failed" and len(r["attempts"]) == 2 for r in rows)
    assert client.get("/api/v1/admin/email-logs?status=sent", headers=H).json() == []
    assert len(client.get("/api/v1/admin/email-logs?status=failed&limit=1", headers=H).json()) == 1


def test_admin_email_status_hides_secrets(client, auth_as_admin, both):
    body = client.get("/api/v1/admin/email-status", headers=H).json()
    assert body["order"] == ["resend", "smtp"] and body["fallback_enabled"] is True
    assert body["resend"]["configured"] and body["smtp"]["configured"]
    flat = json.dumps(body)
    assert "re_test_key" not in flat and "app password" not in flat


def test_admin_email_status_flags_resend_test_sender(client, auth_as_admin, both, monkeypatch):
    monkeypatch.setattr(smtp_service._mail, "RESEND_FROM_EMAIL", "onboarding@resend.dev")
    assert client.get("/api/v1/admin/email-status", headers=H).json()["resend"]["testing_sender"] is True


def test_admin_test_email_goes_only_to_the_admin_and_is_logged(client, auth_as_admin, both):
    r = client.post("/api/v1/admin/email-test", headers=H, json={"provider": "auto"})
    assert r.status_code == 200 and r.json()["status"] == "sent" and r.json()["to"] == "admin@texttechsolutions.com"
    assert memory_store.email_logs[-1]["template_name"] == "admin_test_email"
    both["resend"] = "testing_mode"
    r = client.post("/api/v1/admin/email-test", headers=H, json={"provider": "resend"})
    assert r.json()["status"] == "failed" and len(r.json()["attempts"]) == 1
    assert memory_store.email_logs[-1]["status"] == "failed"


def test_email_endpoints_reject_non_admin(client, auth_as_user):
    u = {"Authorization": "Bearer user.jwt"}
    assert client.get("/api/v1/admin/email-status", headers=u).status_code == 403
    assert client.post("/api/v1/admin/email-test", headers=u, json={}).status_code == 403
