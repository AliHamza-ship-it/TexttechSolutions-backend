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
