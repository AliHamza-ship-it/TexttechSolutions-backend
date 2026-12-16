"""Email delivery through YOUR OWN Gmail account, over HTTPS, with no domain needed.

How it works: a tiny Google Apps Script (scripts/gmail_relay.gs) is published as a web app under the Gmail account that
should send the mail. This backend POSTs the email to that script's URL (port 443, which every Railway plan allows) and
the script sends it with MailApp, i.e. from that Gmail account through Google's own servers. So there is no SMTP port,
no DNS record, no OAuth refresh token that expires, and the mail is properly authenticated (SPF/DKIM/DMARC of gmail.com).

Settings (read from the environment / .env, like the Resend ones):

    GMAIL_RELAY_URL     the web app URL that ends in /exec
    GMAIL_RELAY_TOKEN   the secret you typed into the script (SECRET = "...")

Limit: Google allows a normal Gmail account 100 recipients per day through Apps Script (a Google Workspace account 1,500).
"""
import logging

import httpx

logger = logging.getLogger(__name__)


def explain_relay_error(status: int, message: str, looks_like_html: bool) -> str:
    """One sentence a person can act on; shown in Admin > Email Logs."""
    low = message.lower()
    if looks_like_html or status in (302, 401, 403, 404):
        return (
            "The Gmail relay did not answer like the script. Open the Apps Script project > Deploy > Manage deployments and "
            "check: type 'Web app', Execute as 'Me', Who has access 'Anyone', and that GMAIL_RELAY_URL is the URL ending "
            f"in /exec of the LATEST deployment (HTTP {status})."
        )
    if "invalid token" in low or "unauthorized" in low:
        return "The Gmail relay rejected the token: GMAIL_RELAY_TOKEN must equal SECRET in the Apps Script."
    if "too many times" in low or "quota" in low or "limit exceeded" in low:
        return (
            "Gmail's daily sending limit was reached (100 recipients a day on a normal Gmail account, 1,500 on Google "
            f"Workspace). It resets within 24 hours. Google said: {message}"
        )
    if "authorization" in low or "permission" in low:
        return (
            "The Apps Script has not been authorised to send email yet. Open the script, run the function 'authorize' once "
            f"and accept the permission screen. Google said: {message}"
        )
    return f"The Gmail relay could not send the email: {message or f'HTTP {status}'}"


async def send_via_gmail_relay(
    *,
    url: str,
    token: str,
    to: str,
    subject: str,
    text: str,
    html: str,
    reply_to: str = "",
    sender_name: str = "",
    timeout: float = 25.0,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, str]:
    """Send one email through the relay. Returns {"status": "sent" | "failed", "reason": str}."""
    payload = {
        "token": token.strip(),
        "to": to,
        "subject": subject,
        "text": text,
        "html": html,
        "replyTo": reply_to,
        "name": sender_name,
    }
    try:
        # Apps Script answers a POST with a redirect to script.googleusercontent.com that must be followed
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, transport=transport) as client:
            resp = await client.post(url.strip(), json=payload, headers={"User-Agent": "texttech-backend/1.0"})
    except httpx.TimeoutException as exc:
        return {"status": "failed", "reason": f"Timed out contacting the Gmail relay ({exc.__class__.__name__}). The email may not have been sent."}
    except httpx.HTTPError as exc:
        return {"status": "failed", "reason": f"Could not reach the Gmail relay ({exc.__class__.__name__}: {exc})."}

    body: dict = {}
    try:
        parsed = resp.json()
        if isinstance(parsed, dict):
            body = parsed
    except ValueError:
        pass

    if resp.status_code == 200 and body.get("ok") is True:
        return {"status": "sent", "reason": ""}

    message = str(body.get("error") or "")[:300]
    head = (resp.text or "")[:400].lower()
    html_page = not body and ("<html" in head or "<!doctype" in head)
    reason = explain_relay_error(resp.status_code, message, html_page)
    logger.warning("Gmail relay failed for %s: %s", to, reason)
    return {"status": "failed", "reason": reason}
