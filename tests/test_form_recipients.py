"""Every website form is emailed to exactly two mailboxes: the SMTP login and the person who submitted it."""
import pytest

from app.services import smtp_service as smtp_module
from app.services.smtp_service import smtp_service

OWNER = "owner.mailbox@gmail.com"
COMPANY = "admin@texttechsolutions.com"


@pytest.fixture
def sent(monkeypatch):
    """Capture what would really go over SMTP."""
    messages = []

    async def fake_send(msg, **kwargs):
        messages.append(msg)

    monkeypatch.setattr(smtp_module.aiosmtplib, "send", fake_send)
    monkeypatch.setattr(smtp_service._mail, "EMAIL_PROVIDER", "smtp")  # these tests exercise the SMTP transport
    s = smtp_service._settings
    monkeypatch.setattr(s, "SMTP_HOST", "smtp.example.com")
    monkeypatch.setattr(s, "SMTP_USERNAME", OWNER)
    monkeypatch.setattr(s, "SMTP_FROM_EMAIL", OWNER)
    monkeypatch.setattr(s, "ADMIN_NOTIFICATION_EMAIL", COMPANY)
    return messages


def _recipients(messages):
    return sorted(m["To"] for m in messages)


CONTACT = {"full_name": "Sana Khan", "service": "Websites", "message": "Hello", "phone": "+92 300 1234567", "email": "sana@clinic.pk"}
PROJECT = {
    "enquiry_type": "I want a new project / quote",
    "services": ["Website / Online Store"],
    "project_details": "Clinic portal",
    "full_name": "Sana Khan",
    "phone": "+92 300 1234567",
    "email": "sana@clinic.pk",
    "contact_pref": "WhatsApp",
    "consent_accepted": True,
}
WAITLIST = {"product_slug": "an1-crm", "full_name": "Kamran Ali", "email": "kamran@motors.pk", "phone": "+923012223344", "team_size": "5–20"}
FEEDBACK = {
    "full_name": "Kamran Ali",
    "service": "Website development",
    "rating": "5 — Excellent",
    "feedback": "Fast handover.",
    "publish_ok": "Yes",
    "email": "kamran@motors.pk",
}


@pytest.mark.parametrize(
    "path,body,submitter",
    [
        ("/api/v1/contact", CONTACT, "sana@clinic.pk"),
        ("/api/v1/projects", PROJECT, "sana@clinic.pk"),
        ("/api/v1/projects/waitlist", WAITLIST, "kamran@motors.pk"),
        ("/api/v1/feedback", FEEDBACK, "kamran@motors.pk"),
    ],
)
def test_form_goes_to_smtp_mailbox_and_submitter_only(client, sent, path, body, submitter):
    assert client.post(path, json=body).status_code == 201
    assert _recipients(sent) == sorted([OWNER, submitter])
    assert all(COMPANY not in str(m) for m in sent)
    owner_msg = next(m for m in sent if m["To"] == OWNER)
    assert owner_msg["Reply-To"] == submitter  # replying to the alert answers the visitor


def test_contact_without_email_only_reaches_smtp_mailbox(client, sent):
    assert client.post("/api/v1/contact", json={**CONTACT, "email": ""}).status_code == 201
    assert _recipients(sent) == [OWNER]


def test_junk_or_header_injection_email_never_becomes_a_recipient(client, sent):
    bad = "x@y.com\nBcc: boss@company.com"
    assert client.post("/api/v1/contact", json={**CONTACT, "email": bad}).status_code == 201
    assert _recipients(sent) == [OWNER]
    assert "Bcc" not in sent[0]


def test_submitter_using_the_smtp_mailbox_gets_one_email_not_two(client, sent):
    assert client.post("/api/v1/contact", json={**CONTACT, "email": OWNER}).status_code == 201
    assert _recipients(sent) == [OWNER]


def test_no_owner_mail_when_smtp_username_is_not_an_email(client, sent, monkeypatch):
    monkeypatch.setattr(smtp_service._settings, "SMTP_USERNAME", "apikey")
    assert client.post("/api/v1/contact", json=CONTACT).status_code == 201
    assert _recipients(sent) == ["sana@clinic.pk"]  # still never falls back to the company address


def test_email_log_lists_the_real_recipients(client, sent):
    from app.database.repositories import memory_store

    client.post("/api/v1/projects/waitlist", json=WAITLIST)
    assert sorted(r["recipient_email"] for r in memory_store.email_logs) == sorted([OWNER, "kamran@motors.pk"])


def test_newsletter_signup_and_confirmation_reach_smtp_mailbox_and_subscriber_only(client, sent):
    from app.database.repositories import memory_store

    r = client.post("/api/v1/newsletter/subscribe", json={"email": "reader@example.com", "first_name": "Rida"})
    assert r.status_code == 201
    assert _recipients(sent) == sorted([OWNER, "reader@example.com"])
    token = next(iter(memory_store.newsletter.values()))["confirmation_token"] if isinstance(memory_store.newsletter, dict) else memory_store.newsletter[0]["confirmation_token"]
    sent.clear()
    assert client.get(f"/api/v1/newsletter/confirm?token={token}").status_code == 200
    assert _recipients(sent) == sorted([OWNER, "reader@example.com"])
    assert all(COMPANY not in str(m) for m in sent)


def test_failed_send_is_logged_with_a_readable_reason(client, monkeypatch):
    """A refused login or a blocked port must show up in the admin email log with advice, not just 'failed'."""
    from app.database.repositories import memory_store

    s = smtp_service._settings
    monkeypatch.setattr(s, "SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setattr(s, "SMTP_USERNAME", OWNER)

    async def blocked(msg, **kwargs):
        raise smtp_module.aiosmtplib.SMTPConnectTimeoutError("Timed out connecting to smtp.gmail.com on port 587")

    monkeypatch.setattr(smtp_module.aiosmtplib, "send", blocked)
    assert client.post("/api/v1/contact", json=CONTACT).status_code == 201  # the visitor still gets a normal answer
    assert memory_store.email_logs and all(l["status"] == "failed" for l in memory_store.email_logs)
    assert "blocking outbound SMTP" in smtp_module.explain_smtp_error(
        smtp_module.aiosmtplib.SMTPConnectTimeoutError("x"), "smtp.gmail.com", 587
    )
    assert "app password" in smtp_module.explain_smtp_error(
        smtp_module.aiosmtplib.SMTPAuthenticationError(535, "bad creds"), "smtp.gmail.com", 587
    )


def test_app_password_spaces_are_ignored(client, monkeypatch):
    seen = {}

    async def fake_send(msg, **kwargs):
        seen.update(kwargs)

    s = smtp_service._settings
    monkeypatch.setattr(smtp_module.aiosmtplib, "send", fake_send)
    monkeypatch.setattr(s, "SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setattr(s, "SMTP_USERNAME", OWNER)
    monkeypatch.setattr(s, "SMTP_PASSWORD", "abcd efgh ijkl mnop")
    client.post("/api/v1/contact", json=CONTACT)
    assert seen["password"] == "abcdefghijklmnop"
