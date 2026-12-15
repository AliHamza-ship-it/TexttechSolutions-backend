import logging
import re
from email.message import EmailMessage
from email.utils import formataddr

import aiosmtplib

from app.core.config import Settings, get_settings
from app.services.email_templates import render_email_template

logger = logging.getLogger(__name__)

# one plain address only: no names, commas, semicolons, angle brackets or whitespace
_ADDRESS_RE = re.compile(r"^[^@\s<>,;\"']+@[^@\s<>,;\"']+\.[^@\s<>,;\"']+$")


def clean_address(value: object) -> str:
    """Return the address if it is a single valid-looking email address, otherwise an empty string."""
    addr = str(value or "").strip()
    return addr if _ADDRESS_RE.match(addr) else ""


class SMTPEmailService:
    """Outgoing email delivery exclusively via SMTP (no third-party email SDKs)."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def is_configured(self) -> bool:
        return bool(self._settings.SMTP_HOST and self._settings.SMTP_FROM_EMAIL)

    async def send_email(
        self,
        to_email: str,
        subject: str,
        plain_text: str,
        html_body: str,
        template_name: str = "generic",
        reply_to: str = "",
    ) -> dict[str, str]:
        if not self.is_configured():
            logger.info("SMTP host not configured; skipping network send for %s (%s)", to_email, template_name)
            return {"status": "skipped", "reason": "SMTP_HOST not configured"}

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = formataddr((self._settings.SMTP_FROM_NAME, self._settings.SMTP_FROM_EMAIL))
        msg["To"] = to_email
        if reply_to:
            msg["Reply-To"] = reply_to
        msg.set_content(plain_text)
        msg.add_alternative(html_body, subtype="html")

        try:
            await aiosmtplib.send(
                msg,
                hostname=self._settings.SMTP_HOST,
                port=self._settings.SMTP_PORT,
                username=self._settings.SMTP_USERNAME or None,
                password=self._settings.SMTP_PASSWORD or None,
                start_tls=self._settings.SMTP_USE_TLS and not self._settings.SMTP_USE_SSL,
                use_tls=self._settings.SMTP_USE_SSL,
                timeout=15,
            )
            return {"status": "sent", "reason": ""}
        except Exception as exc:
            logger.warning("SMTP send failed for %s: %s", to_email, exc)
            return {"status": "failed", "reason": str(exc)}

    # ------------------------------------------------------------------
    # Form submissions
    #
    # Every website form (contact, project, product waitlist, feedback) is delivered to exactly two
    # mailboxes and nobody else:
    #   1. the SMTP account itself (SMTP_USERNAME), with the full submission, and
    #   2. the person who submitted the form (a confirmation copy), when they gave a valid email.
    # No company / admin address is ever used as a recipient.
    # ------------------------------------------------------------------

    def owner_email(self) -> str:
        """The mailbox of the SMTP login (SMTP_USERNAME). Empty if that username is not an email address."""
        return clean_address(self._settings.SMTP_USERNAME)

    async def _deliver_form(
        self,
        *,
        submitter_email: object,
        owner_subject: str,
        owner_template: str,
        owner_title: str,
        owner_intro: str,
        owner_rows: list[tuple[str, str]],
        ack_subject: str,
        ack_template: str,
        ack_title: str,
        ack_intro: str,
        ack_rows: list[tuple[str, str]],
    ) -> list[dict]:
        """Send the owner copy + the submitter copy. Returns one delivery record per recipient (for the email log)."""
        records: list[dict] = []
        owner = self.owner_email()
        submitter = clean_address(submitter_email)

        if owner:
            plain, html = render_email_template(title=owner_title, intro=owner_intro, rows=owner_rows)
            result = await self.send_email(
                to_email=owner,
                subject=owner_subject,
                plain_text=plain,
                html_body=html,
                template_name=owner_template,
                reply_to=submitter,
            )
            records.append({"recipient": owner, "subject": owner_subject, "template_name": owner_template, "result": result})
        else:
            logger.warning("SMTP_USERNAME is not an email address; the owner copy of %s was not sent", owner_template)

        # the submitter gets their own copy (skipped if they are the SMTP mailbox itself: they already received it above)
        if submitter and submitter.lower() != owner.lower():
            plain, html = render_email_template(
                title=ack_title,
                intro=ack_intro,
                rows=ack_rows,
                action_label="Visit Text Tech Ai innovations",
                action_url=self._settings.FRONTEND_URL,
            )
            result = await self.send_email(
                to_email=submitter,
                subject=ack_subject,
                plain_text=plain,
                html_body=html,
                template_name=ack_template,
            )
            records.append({"recipient": submitter, "subject": ack_subject, "template_name": ack_template, "result": result})
        return records

    async def send_contact_notification(self, payload: dict) -> list[dict]:
        service = str(payload.get("service", ""))
        name = str(payload.get("full_name", ""))
        return await self._deliver_form(
            submitter_email=payload.get("email"),
            owner_subject=f"[Text Tech Contact] {service or 'Enquiry'} \u2014 {name}",
            owner_template="contact_notification",
            owner_title="New Contact Enquiry",
            owner_intro="A visitor submitted a new message via the Text Tech Ai innovations contact form.",
            owner_rows=[
                ("Name", name),
                ("Business", str(payload.get("business", "") or "\u2014")),
                ("Service", service),
                ("WhatsApp / Phone", str(payload.get("phone", ""))),
                ("Email", str(payload.get("email", "") or "\u2014")),
                ("Message", str(payload.get("message", ""))),
                ("Source Page", str(payload.get("source_page", "/contact/"))),
            ],
            ack_subject="We received your message \u2014 Text Tech Ai innovations",
            ack_template="contact_acknowledgement",
            ack_title="We received your message",
            ack_intro="Thank you for contacting Text Tech Ai innovations. This is a copy of what you sent us. Our team will reply shortly.",
            ack_rows=[
                ("Service", service),
                ("Your message", str(payload.get("message", ""))),
            ],
        )

    async def send_project_notification(self, payload: dict) -> list[dict]:
        services = ", ".join(payload.get("services") or []) or "Not specified"
        return await self._deliver_form(
            submitter_email=payload.get("email"),
            owner_subject=f"[Text Tech Project] {payload.get('full_name', '')} \u2014 {services}",
            owner_template="project_notification",
            owner_title="New Project Enquiry",
            owner_intro="A new project request was submitted on /start-a-project/.",
            owner_rows=[
                ("Enquiry Type", str(payload.get("enquiry_type", ""))),
                ("Services", services),
                ("Order Ref", str(payload.get("order_ref", "") or "\u2014")),
                ("Name", str(payload.get("full_name", ""))),
                ("Business", str(payload.get("business", "") or "\u2014")),
                ("WhatsApp / Phone", str(payload.get("phone", ""))),
                ("Email", str(payload.get("email", "") or "\u2014")),
                ("City", str(payload.get("city", "") or "\u2014")),
                ("Budget", str(payload.get("budget", "") or "Optional")),
                ("Timeline", str(payload.get("timeline", "") or "Optional")),
                ("Preferred Reply", str(payload.get("contact_pref", "WhatsApp"))),
                ("Details", str(payload.get("project_details", ""))),
            ],
            ack_subject="We received your project enquiry \u2014 Text Tech Ai innovations",
            ack_template="project_acknowledgement",
            ack_title="We received your project enquiry",
            ack_intro="Thank you for reaching out to Text Tech Ai innovations. Our team has received your project details and will reply via your preferred channel.",
            ack_rows=[
                ("Enquiry Type", str(payload.get("enquiry_type", ""))),
                ("Services", services),
                ("Preferred Reply", str(payload.get("contact_pref", "WhatsApp"))),
            ],
        )

    async def send_waitlist_notification(self, payload: dict) -> list[dict]:
        product = str(payload.get("product_slug", ""))
        name = str(payload.get("full_name", ""))
        return await self._deliver_form(
            submitter_email=payload.get("email"),
            owner_subject=f"[Text Tech Product] {product} \u2014 {name}",
            owner_template="product_waitlist",
            owner_title=f"New Product Access Request: {product}",
            owner_intro="A visitor requested access or updates for a Text Tech Ai innovations product.",
            owner_rows=[
                ("Product", product),
                ("Name", name),
                ("Business", str(payload.get("business") or "\u2014")),
                ("Email", str(payload.get("email", ""))),
                ("Phone / WhatsApp", str(payload.get("phone") or "\u2014")),
                ("Use Case / Tracking", str(payload.get("use_case") or payload.get("lead_tracking") or "\u2014")),
                ("Notes", str(payload.get("notes") or "\u2014")),
            ],
            ack_subject="Your early-access request \u2014 Text Tech Ai innovations",
            ack_template="product_waitlist_acknowledgement",
            ack_title="We received your early-access request",
            ack_intro="Thank you for your interest. You are on the list and we will contact you as soon as access opens.",
            ack_rows=[("Product", product)],
        )

    async def send_feedback_notification(self, payload: dict) -> list[dict]:
        service = str(payload.get("service", ""))
        rating = str(payload.get("rating", ""))
        return await self._deliver_form(
            submitter_email=payload.get("email"),
            owner_subject=f"[Text Tech Feedback] {service} \u2014 {rating}",
            owner_template="client_feedback",
            owner_title="New Client Feedback Submitted",
            owner_intro="A visitor submitted feedback via /feedback/.",
            owner_rows=[
                ("Name", str(payload.get("full_name", ""))),
                ("Business", str(payload.get("business") or "\u2014")),
                ("Website", str(payload.get("website") or "\u2014")),
                ("Service", service),
                ("Rating", rating),
                ("Publish Permission", str(payload.get("publish_ok", ""))),
                ("Email", str(payload.get("email", ""))),
                ("Feedback", str(payload.get("feedback", ""))),
            ],
            ack_subject="Thank you for your feedback \u2014 Text Tech Ai innovations",
            ack_template="client_feedback_acknowledgement",
            ack_title="Thank you for your feedback",
            ack_intro="We appreciate you taking the time. This is a copy of what you shared with us.",
            ack_rows=[
                ("Service", service),
                ("Rating", rating),
                ("Your feedback", str(payload.get("feedback", ""))),
            ],
        )

    async def send_newsletter_confirmation(self, email: str, confirm_token: str, unsub_token: str) -> dict[str, str]:
        base = self._settings.FRONTEND_URL.rstrip("/")
        confirm_url = f"{base}/newsletter/confirm?token={confirm_token}"
        unsub_url = f"{base}/newsletter/unsubscribe?token={unsub_token}"
        plain, html = render_email_template(
            title="Confirm your newsletter subscription",
            intro="Please confirm your email address to receive occasional articles and product updates from Text Tech Ai innovations. No spam, unsubscribe anytime.",
            rows=[
                ("Email", email),
                ("Unsubscribe link", unsub_url),
            ],
            action_label="Confirm Subscription",
            action_url=confirm_url,
        )
        return await self.send_email(
            to_email=email,
            subject="Confirm your subscription — Text Tech Ai innovations",
            plain_text=plain,
            html_body=html,
            template_name="newsletter_confirmation",
        )

    async def send_newsletter_confirmed_notice(self, email: str) -> dict[str, str]:
        plain, html = render_email_template(
            title="Subscription confirmed",
            intro="You are now subscribed to Text Tech Ai innovations updates on AI automation, software products, and regional language AI.",
            rows=[("Subscribed Email", email)],
            action_label="Read the Blog",
            action_url=f"{self._settings.FRONTEND_URL.rstrip('/')}/blog/",
        )
        return await self.send_email(
            to_email=email,
            subject="You're subscribed — Text Tech Ai innovations",
            plain_text=plain,
            html_body=html,
            template_name="newsletter_welcome",
        )


smtp_service = SMTPEmailService()
