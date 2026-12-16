"""Email delivery over HTTPS through Resend (https://resend.com).

Why this exists: Railway Free / Trial / Hobby plans block outbound SMTP (ports 25, 465, 587, 2525), so a Gmail
app password can never connect from there. Resend is an HTTPS API (port 443), which every Railway plan allows.

Settings live here (not in app/core/config.py) so adding Resend does not touch any existing file's settings:

    RESEND_API_KEY       the key from resend.com/api-keys (starts with re_)
    RESEND_FROM_EMAIL    sender address; onboarding@resend.dev while testing, then an address on YOUR verified domain
    RESEND_FROM_NAME     sender display name (optional)
    GMAIL_RELAY_URL      Google Apps Script web app URL (ends in /exec): sends from your own Gmail over HTTPS, no domain
    GMAIL_RELAY_TOKEN    the secret typed into that script (see scripts/gmail_relay.gs and app/services/gmail_relay.py)
    EMAIL_PROVIDER       auto (default) | resend | gmail | smtp.  Which transport is tried FIRST.
                         auto = Resend when RESEND_API_KEY is set, else the Gmail relay when GMAIL_RELAY_URL is set, else SMTP
    EMAIL_FALLBACK       true (default) | false.  When the first transport fails, try the other configured ones
                         (order: Resend, Gmail relay, SMTP) before giving up. Every attempt is written to Admin > Email Logs.
    OWNER_EMAIL          optional; only used when SMTP_USERNAME is not an email address
"""
import asyncio
import logging

import httpx
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

RESEND_API_URL = "https://api.resend.com/emails"
_MAX_ATTEMPTS = 3


class MailSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    EMAIL_PROVIDER: str = Field(default="auto")
    RESEND_API_KEY: str = Field(default="")
    RESEND_FROM_EMAIL: str = Field(default="onboarding@resend.dev")
    RESEND_FROM_NAME: str = Field(default="Text Tech Ai innovations")
    EMAIL_FALLBACK: bool = Field(default=True)
    GMAIL_RELAY_URL: str = Field(default="")
    GMAIL_RELAY_TOKEN: str = Field(default="")
    OWNER_EMAIL: str = Field(default="")

    def provider(self) -> str:
        choice = (self.EMAIL_PROVIDER or "auto").strip().lower()
        if choice in ("smtp", "resend", "gmail"):
            return choice
        if self.RESEND_API_KEY.strip():
            return "resend"
        return "gmail" if self.GMAIL_RELAY_URL.strip() else "smtp"


async def _sleep(seconds: float) -> None:  # separate function so tests can skip the wait
    await asyncio.sleep(seconds)


def _read_error(resp: httpx.Response) -> tuple[str, str]:
    """(name, message) from a Resend error body, tolerating any shape."""
    try:
        body = resp.json()
    except ValueError:
        return "", (resp.text or "").strip()[:300]
    if isinstance(body, dict):
        return str(body.get("name") or ""), str(body.get("message") or body.get("error") or "")[:300]
    return "", str(body)[:300]


def explain_resend_error(status: int, name: str, message: str) -> str:
    """One sentence a person can act on; this is what Admin > SMTP Email Logs shows in the Reason column."""
    low = message.lower()
    if status == 401:
        return (
            "Resend rejected the API key. Set RESEND_API_KEY on the backend to the full key from "
            f"resend.com/api-keys (it starts with re_). Resend said: {message or name}"
        )
    if status == 403 and "testing emails to your own" in low:
        return (
            "Resend is still in testing mode: until you verify a domain, it only delivers to the email address you signed up "
            "to Resend with. Verify your domain at resend.com/domains, then set RESEND_FROM_EMAIL to an address on that domain. "
            f"Resend said: {message}"
        )
    if status == 403 and ("not verified" in low or ("verify" in low and "domain" in low)):
        return (
            "The domain in RESEND_FROM_EMAIL is not verified in Resend. Finish the DNS records at resend.com/domains "
            f"(or use onboarding@resend.dev while testing). Resend said: {message}"
        )
    if status in (400, 403, 422):
        return f"Resend refused the email ({name or status}): {message}"
    if status == 429:
        return f"Resend sending limit reached ({name or 'rate limit'}): {message}"
    if status >= 500:
        return f"Resend is temporarily unavailable (HTTP {status}); the email was not sent."
    return f"Resend returned HTTP {status} ({name}): {message}"


async def send_via_resend(
    *,
    api_key: str,
    sender: str,
    to: str,
    subject: str,
    text: str,
    html: str,
    reply_to: str = "",
    timeout: float = 15.0,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, str]:
    """Send one email. Returns {"status": "sent" | "failed", "reason": str} like SMTPEmailService.send_email."""
    payload: dict = {"from": sender, "to": [to], "subject": subject, "text": text, "html": html}
    if reply_to:
        payload["reply_to"] = reply_to
    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "Content-Type": "application/json",
        "User-Agent": "texttech-backend/1.0",
    }

    resp: httpx.Response | None = None
    async with httpx.AsyncClient(timeout=timeout, transport=transport) as client:
        for attempt in range(1, _MAX_ATTEMPTS + 1):
            try:
                resp = await client.post(RESEND_API_URL, json=payload, headers=headers)
            except httpx.TimeoutException as exc:
                return {"status": "failed", "reason": f"Timed out contacting api.resend.com ({exc.__class__.__name__}). The email was not sent."}
            except httpx.HTTPError as exc:
                return {"status": "failed", "reason": f"Could not reach api.resend.com ({exc.__class__.__name__}: {exc})."}

            # a per-second rate limit is safe to retry (nothing was sent); quota errors are not
            if resp.status_code == 429 and attempt < _MAX_ATTEMPTS and _read_error(resp)[0] == "rate_limit_exceeded":
                try:
                    wait = float(resp.headers.get("retry-after", "") or attempt)
                except ValueError:
                    wait = float(attempt)
                await _sleep(min(max(wait, 0.5), 5.0))
                continue
            break

    assert resp is not None
    if 200 <= resp.status_code < 300:
        return {"status": "sent", "reason": ""}
    name, message = _read_error(resp)
    reason = explain_resend_error(resp.status_code, name, message)
    logger.warning("Resend send failed for %s: %s", to, reason)
    return {"status": "failed", "reason": reason}
