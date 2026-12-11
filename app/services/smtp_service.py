import logging
from email.message import EmailMessage
from email.utils import formataddr

import aiosmtplib

from app.core.config import Settings, get_settings
from app.services.email_templates import render_email_template

logger = logging.getLogger(__name__)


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
    ) -> dict[str, str]:
        if not self.is_configured():
            logger.info("SMTP host not configured; skipping network send for %s (%s)", to_email, template_name)
            return {"status": "skipped", "reason": "SMTP_HOST not configured"}

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = formataddr((self._settings.SMTP_FROM_NAME, self._settings.SMTP_FROM_EMAIL))
        msg["To"] = to_email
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

    async def send_contact_notification(self, payload: dict) -> dict[str, str]:
        plain, html = render_email_template(
            title="New Contact Enquiry",
            intro="A visitor submitted a new message via the Text Tech Ai innovations contact form.",
            rows=[
                ("Name", str(payload.get("full_name", ""))),
                ("Business", str(payload.get("business", "") or "—")),
                ("Service", str(payload.get("service", ""))),
                ("WhatsApp / Phone", str(payload.get("phone", ""))),
                ("Email", str(payload.get("email", "") or "—")),
                ("Message", str(payload.get("message", ""))),
                ("Source Page", str(payload.get("source_page", "/contact/"))),
            ],
        )
        return await self.send_email(
            to_email=self._settings.ADMIN_NOTIFICATION_EMAIL,
            subject=f"[Text Tech Contact] {payload.get('service', 'Enquiry')} — {payload.get('full_name', '')}",
            plain_text=plain,
            html_body=html,
            template_name="contact_notification",
        )

    async def send_project_notification(self, payload: dict) -> dict[str, str]:
        services = ", ".join(payload.get("services") or []) or "Not specified"
        plain, html = render_email_template(
            title="New Project Enquiry",
            intro="A new project request was submitted on /start-a-project/.",
            rows=[
                ("Enquiry Type", str(payload.get("enquiry_type", ""))),
                ("Services", services),
                ("Order Ref", str(payload.get("order_ref", "") or "—")),
                ("Name", str(payload.get("full_name", ""))),
                ("Business", str(payload.get("business", "") or "—")),
                ("WhatsApp / Phone", str(payload.get("phone", ""))),
                ("Email", str(payload.get("email", "") or "—")),
                ("City", str(payload.get("city", "") or "—")),
                ("Budget", str(payload.get("budget", "") or "Optional")),
                ("Timeline", str(payload.get("timeline", "") or "Optional")),
                ("Preferred Reply", str(payload.get("contact_pref", "WhatsApp"))),
                ("Details", str(payload.get("project_details", ""))),
            ],
        )
        admin_res = await self.send_email(
            to_email=self._settings.ADMIN_NOTIFICATION_EMAIL,
            subject=f"[Text Tech Project] {payload.get('full_name', '')} — {services}",
            plain_text=plain,
            html_body=html,
            template_name="project_notification",
        )
        if payload.get("email"):
            user_plain, user_html = render_email_template(
                title="We received your project enquiry",
                intro="Thank you for reaching out to Text Tech Ai innovations. Our team has received your project details and will reply via your preferred channel.",
                rows=[
                    ("Enquiry Type", str(payload.get("enquiry_type", ""))),
                    ("Services", services),
                    ("Preferred Reply", str(payload.get("contact_pref", "WhatsApp"))),
                ],
                action_label="Visit Text Tech Ai innovations",
                action_url=self._settings.FRONTEND_URL,
            )
            await self.send_email(
                to_email=str(payload["email"]),
                subject="We received your project enquiry — Text Tech Ai innovations",
                plain_text=user_plain,
                html_body=user_html,
                template_name="project_acknowledgement",
            )
        return admin_res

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
