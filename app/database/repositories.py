import asyncio
import hashlib
import logging
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status

from app.database.client import db_client
from app.database.seed_data import DEFAULT_BLOG_POSTS

logger = logging.getLogger("texttech.db")


# Verified fallback catalog used when running standalone unit tests without a live DB
DEFAULT_CATEGORIES = [
    {"slug": "ai-automation", "name": "AI Automation", "description": "WhatsApp automation, chatbots, voicebots, and business workflows."},
    {"slug": "websites-software", "name": "Websites & Software", "description": "Web development pricing, business websites, and custom software."},
    {"slug": "language-ai-nlp", "name": "Language AI & NLP", "description": "Sindhi, Urdu, Punjabi, Saraiki, and Dhatki NLP research and corpora."},
    {"slug": "business-optimization", "name": "Business Optimization", "description": "Operational systems, fuel station management, and margin protection."},
    {"slug": "case-studies-updates", "name": "Case Studies & Updates", "description": "Company updates and project case studies."},
    {"slug": "sustainability", "name": "Sustainability", "description": "Sustainable business and digital efficiency."},
]

DEFAULT_SERVICES = [
    {
        "slug": "websites",
        "number_label": "01",
        "title": "Digital Business Solutions",
        "summary": "Build a stronger digital presence with professional websites and digital experiences designed around your customers and business goals.",
        "bullet_points": ["Business websites", "Landing pages", "Online catalogues", "Service and portfolio websites", "Responsive web applications", "Basic technical SEO and search visibility setup"],
        "cta_label": "Build Your Website",
        "cta_href": "/services/#websites",
    },
    {
        "slug": "automation",
        "number_label": "02",
        "title": "AI & Business Automation",
        "summary": "Reduce repetitive work, streamline customer communication, and connect everyday business processes with useful automation.",
        "bullet_points": ["AI-powered chatbots", "Voicebots and voice-based assistants", "WhatsApp automation", "Customer enquiry and lead-capture workflows", "Appointment and notification workflows", "Custom business process automation"],
        "cta_label": "Explore Automation",
        "cta_href": "/services/#automation",
    },
    {
        "slug": "language-ai",
        "number_label": "03",
        "title": "Language AI & NLP",
        "summary": "Build and evaluate language technologies for multilingual and under-resourced language environments, with a focus on Dhatki, Sindhi, Urdu, Punjabi and Saraiki.",
        "bullet_points": ["Local-language datasets and corpora", "Data annotation and quality control", "NLP tools and language resources", "Language-model training and fine-tuning", "Model evaluation and benchmarking", "Multilingual text processing", "Language-specific AI development"],
        "cta_label": "Explore Language AI",
        "cta_href": "/language-ai/",
    },
    {
        "slug": "software",
        "number_label": "04",
        "title": "Custom Software & Business Optimization",
        "summary": "When existing tools do not fit your workflow, we design practical software and technology solutions around the way your business operates.",
        "bullet_points": ["Internal business software", "Reporting and management dashboards", "Workflow analysis and optimization", "Custom operational systems", "Database-backed applications", "SaaS product development and integrations"],
        "cta_label": "Discuss Your Requirements",
        "cta_href": "/services/#software",
    },
]

DEFAULT_PRODUCTS = [
    {
        "slug": "petroa",
        "name": "PetroA",
        "category_label": "Petrol station management",
        "tagline": "One system for running a fuel station.",
        "summary": "Fuel station operations software for sales, stock, shift meter readings, customer credit and expenses — with a live browser demo.",
        "status_badges": ["Live demo", "In development"],
        "features": ["Shift opening and closing nozzle meter readings", "Customer credit (Udhar), recoveries and daily expenses", "Tank dips checked against book stock", "Shift summary, sales and receivable reports"],
        "image_url": "/images/petroa-live-demo.webp",
    },
    {
        "slug": "twinly",
        "name": "Twinly",
        "category_label": "Application writing assistant",
        "tagline": "Your facts. Your voice. Never invented.",
        "summary": "A desktop Chrome extension that drafts personalised answers to application questions from your own CV and profile, right inside supported web forms.",
        "status_badges": ["Private beta"],
        "features": ["CV-based answer drafting", "Inline grey ghost-text suggestions", "Tab to accept and Esc to discard", "Explicit placeholders when information is missing"],
        "image_url": "/images/twinly-mark.png",
    },
    {
        "slug": "extracto",
        "name": "Extracto",
        "category_label": "Business lead research",
        "tagline": "The Leads Expert",
        "summary": "A Chrome extension for extracting business information from Google Maps listings and exporting it to CSV files.",
        "status_badges": ["Chrome extension"],
        "features": ["Collect relevant business listing information", "Organize extracted information", "Export collected information to CSV", "Support lead-research workflows"],
        "image_url": "/images/extracto-logo.jpg",
    },
    {
        "slug": "an1-crm",
        "name": "AN1 CRM",
        "category_label": "Customer and sales management",
        "tagline": "Your leads, sales and follow-ups in one place.",
        "summary": "Manage leads, sales opportunities, customer interactions and follow-ups in one organized workspace.",
        "status_badges": ["In development"],
        "features": ["Lead and contact management", "Sales pipeline with clear deal stages", "Follow-ups, tasks and reminders", "Customer activity history and a sales dashboard"],
        "image_url": "/images/an1-crm-mark.webp",
    },
    {
        "slug": "martbook-ledger",
        "name": "MartBook Ledger",
        "category_label": "Retail and grocery POS",
        "tagline": "The counter and the books, on one ledger.",
        "summary": "Grocery POS, inventory and customer khata with double-entry accounting underneath.",
        "status_badges": ["Live demo", "Early access"],
        "features": ["POS with barcode and camera scanning", "Stock, margins, reorder alerts and barcode labels", "Customer khata with limits, overdue flags and statements", "Live trial balance, immutable journal and CSV or PDF exports"],
        "image_url": "/images/martbook-owner-dashboard.webp",
    },
]

DEFAULT_INDUSTRIES = [
    {"slug": "professional", "title": "Professional services", "summary": "Websites, enquiry capture and booking for firms and consultancies.", "audience": "Consultancies, firms and service providers.", "challenges": ["Enquiries missed after hours"], "solutions": ["Business websites", "Lead capture"], "tags": ["Websites", "Lead capture"]},
    {"slug": "retail", "title": "Retail and e-commerce", "summary": "Catalogues, WhatsApp ordering and stock dashboards.", "audience": "Grocery marts, shops and online stores.", "challenges": ["Manual stock and khata drift"], "solutions": ["Online catalogues", "MartBook Ledger"], "tags": ["Catalogues", "WhatsApp orders"]},
    {"slug": "real-estate", "title": "Real estate and construction", "summary": "Listing sites, instant lead replies and project updates.", "audience": "Developers and agencies.", "challenges": ["Leads spread across portals"], "solutions": ["Listing sites", "Instant lead replies"], "tags": ["Listings", "Follow-ups"]},
    {"slug": "healthcare", "title": "Clinics and healthcare", "summary": "Appointment workflows, reminders and FAQ chatbots.", "audience": "Clinics, labs and diagnostic centres.", "challenges": ["Phone-only bookings", "Missed appointments"], "solutions": ["Clinic websites", "Appointment reminders"], "tags": ["Bookings", "Reminders"]},
    {"slug": "education", "title": "Education and training", "summary": "Admission chatbots, notifications and records.", "audience": "Schools, academies and training institutes.", "challenges": ["Seasonal admission enquiries"], "solutions": ["Admission chatbots", "WhatsApp notifications"], "tags": ["Admissions", "Notifications"]},
    {"slug": "fuel", "title": "Fuel stations and energy", "summary": "Station operations with PetroA and reporting dashboards.", "audience": "Petrol pump owners and operators.", "challenges": ["Paper registers and slow shift checks"], "solutions": ["PetroA", "Reporting dashboards"], "tags": ["PetroA", "Reporting"]},
    {"slug": "hospitality", "title": "Restaurants and hospitality", "summary": "Menus, ordering and reservation flows.", "audience": "Restaurants, cafes and hotels.", "challenges": ["Calls during peak hours"], "solutions": ["Menus", "WhatsApp ordering"], "tags": ["Menus", "Reservations"]},
    {"slug": "ai-teams", "title": "Startups and AI teams", "summary": "Language data, evaluation and product development.", "audience": "AI teams and research labs.", "challenges": ["No data for regional languages"], "solutions": ["Datasets", "Evaluation", "MVPs"], "tags": ["Datasets", "MVPs"]},
]


class MemoryStore:
    """In-memory store used only when SUPABASE_URL is unset during unit tests."""

    def __init__(self) -> None:
        self.profiles: dict[str, dict[str, Any]] = {}
        self.roles: dict[str, str] = {}
        self.contact_enquiries: list[dict[str, Any]] = []
        self.project_enquiries: list[dict[str, Any]] = []
        self.waitlist: list[dict[str, Any]] = []
        self.feedback: list[dict[str, Any]] = []
        self.newsletter: dict[str, dict[str, Any]] = {}
        self.blog_posts: list[dict[str, Any]] = [dict(p) for p in DEFAULT_BLOG_POSTS]
        self.services: list[dict[str, Any]] = [dict(s) for s in DEFAULT_SERVICES]
        self.products: list[dict[str, Any]] = [dict(p) for p in DEFAULT_PRODUCTS]
        self.email_logs: list[dict[str, Any]] = []


memory_store = MemoryStore()

# --- per-session profile/role cache -------------------------------------------------------------------------------
# Every protected request used to run two Supabase queries (profile + role), one after the other. The admin dashboard
# fires several requests at once at login, so that was a lot of repeated work. The result is now remembered for a short
# time per (user, token) and concurrent requests share one lookup. A role change or profile edit clears it at once.
_AUTH_TTL_SECONDS = 30.0
_auth_cache: dict[tuple[str, str], tuple[float, tuple[dict[str, Any] | None, str]]] = {}
_auth_locks: dict[tuple[str, str], asyncio.Lock] = {}


def _auth_key(user_id: str, user_jwt: str | None) -> tuple[str, str]:
    return user_id, hashlib.sha256((user_jwt or "").encode()).hexdigest()[:20]


def invalidate_auth_cache(user_id: str) -> None:
    for key in [k for k in _auth_cache if k[0] == user_id]:
        _auth_cache.pop(key, None)


def _prune_auth_cache() -> None:
    if len(_auth_cache) < 500:
        return
    now = time.monotonic()
    for key in [k for k, (exp, _) in _auth_cache.items() if exp <= now]:
        _auth_cache.pop(key, None)
        _auth_locks.pop(key, None)
    if len(_auth_cache) >= 500:  # still too many live sessions: start over, it is only a cache
        _auth_cache.clear()
        _auth_locks.clear()


class ContentRepository:
    """Data access layer for profiles, enquiries, newsletter, catalog, and blog."""

    async def upsert_profile(self, user_id: str, full_name: str, email: str, email_verified: bool = False) -> dict[str, Any]:
        if not db_client.is_configured:
            existing = memory_store.profiles.get(user_id, {})
            rec = {
                "id": user_id,
                "full_name": full_name,
                "email": email,
                "company_name": existing.get("company_name", ""),
                "phone": existing.get("phone", ""),
                "email_verified": email_verified,
            }
            memory_store.profiles[user_id] = rec
            memory_store.roles.setdefault(user_id, "user")
            return rec

        profile = await db_client.upsert(
            "profiles",
            {"id": user_id, "full_name": full_name, "email": email, "email_verified": email_verified},
            on_conflict="id",
            service_role=True,
        )
        await db_client.upsert(
            "user_roles",
            {"user_id": user_id, "role": "user"},
            on_conflict="user_id,role",
            service_role=True,
        )
        return profile

    async def ensure_profile(self, user_id: str, full_name: str, email: str) -> dict[str, Any]:
        """Login/verify helper: create the profile if missing, otherwise only mark it verified.

        Unlike upsert_profile it never overwrites a name the user changed on the Account page.
        """
        if not db_client.is_configured:
            existing = memory_store.profiles.get(user_id)
            if existing:
                existing["email_verified"] = True
                return existing
            return await self.upsert_profile(user_id, full_name, email, email_verified=True)

        invalidate_auth_cache(user_id)
        rows = await db_client.select("profiles", params={"id": f"eq.{user_id}", "select": "*"}, service_role=True)
        if not rows:
            return await self.upsert_profile(user_id, full_name, email, email_verified=True)
        profile = rows[0]
        if not profile.get("email_verified"):
            updated = await db_client.update(
                "profiles", {"id": f"eq.{user_id}"}, {"email_verified": True}, service_role=True
            )
            profile = updated[0] if updated else {**profile, "email_verified": True}
        return profile

    async def get_profile_and_role(self, user_id: str, user_jwt: str | None = None) -> tuple[dict[str, Any] | None, str]:
        if not db_client.is_configured:
            return memory_store.profiles.get(user_id), memory_store.roles.get(user_id, "user")

        key = _auth_key(user_id, user_jwt)
        hit = _auth_cache.get(key)
        if hit and hit[0] > time.monotonic():
            return (dict(hit[1][0]) if hit[1][0] else None), hit[1][1]

        lock = _auth_locks.setdefault(key, asyncio.Lock())
        async with lock:
            hit = _auth_cache.get(key)  # another request may have finished the lookup while this one waited
            if hit and hit[0] > time.monotonic():
                return (dict(hit[1][0]) if hit[1][0] else None), hit[1][1]
            rows, role_rows = await asyncio.gather(
                db_client.select("profiles", params={"id": f"eq.{user_id}", "select": "*"}, user_jwt=user_jwt),
                db_client.select("user_roles", params={"user_id": f"eq.{user_id}", "select": "role"}, user_jwt=user_jwt),
            )
            roles = [r.get("role") for r in role_rows]
            role = "admin" if "admin" in roles else "user"
            result: tuple[dict[str, Any] | None, str] = ((rows[0] if rows else None), role)
            _prune_auth_cache()
            _auth_cache[key] = (time.monotonic() + _AUTH_TTL_SECONDS, result)
        return (dict(result[0]) if result[0] else None), result[1]

    async def update_own_profile(self, user_id: str, user_jwt: str, payload: dict[str, Any]) -> dict[str, Any]:
        allowed = {
            "full_name": payload["full_name"],
            "company_name": payload.get("company_name", ""),
            "phone": payload.get("phone", ""),
        }
        if not db_client.is_configured:
            if user_id not in memory_store.profiles:
                raise HTTPException(status_code=404, detail="Profile not found.")
            memory_store.profiles[user_id].update(allowed)
            return memory_store.profiles[user_id]

        rows = await db_client.update("profiles", {"id": f"eq.{user_id}"}, allowed, user_jwt=user_jwt)
        invalidate_auth_cache(user_id)
        if not rows:
            raise HTTPException(status_code=404, detail="Profile not found.")
        return rows[0]

    async def create_contact_enquiry(self, data: dict[str, Any], user_id: str | None) -> dict[str, Any]:
        row = {
            "user_id": user_id,
            "full_name": data["full_name"],
            "business": data.get("business", ""),
            "service": data["service"],
            "message": data["message"],
            "phone": data["phone"],
            "email": str(data.get("email", "")),
            "source_page": data.get("source_page", "/contact/"),
        }
        if not db_client.is_configured:
            row["id"] = str(uuid.uuid4())
            row["status"] = "new"
            row["created_at"] = datetime.now(timezone.utc).isoformat()
            memory_store.contact_enquiries.append(row)
            return row
        return await db_client.insert("contact_enquiries", row, service_role=True)

    async def create_project_enquiry(self, data: dict[str, Any], user_id: str | None) -> dict[str, Any]:
        row = {
            "user_id": user_id,
            "enquiry_type": data["enquiry_type"],
            "services": data.get("services", []),
            "order_ref": data.get("order_ref", ""),
            "project_details": data["project_details"],
            "budget": data.get("budget", ""),
            "timeline": data.get("timeline", ""),
            "files_link": data.get("files_link", ""),
            "full_name": data["full_name"],
            "business": data.get("business", ""),
            "phone": data["phone"],
            "email": str(data.get("email", "")),
            "city": data.get("city", ""),
            "contact_pref": data.get("contact_pref", "WhatsApp"),
            "consent_accepted": bool(data.get("consent_accepted", True)),
        }
        if not db_client.is_configured:
            row["id"] = str(uuid.uuid4())
            row["status"] = "new"
            row["created_at"] = datetime.now(timezone.utc).isoformat()
            memory_store.project_enquiries.append(row)
            return row
        return await db_client.insert("project_enquiries", row, service_role=True)

    async def list_user_enquiries(self, user_id: str, user_jwt: str | None) -> dict[str, list[dict[str, Any]]]:
        if not db_client.is_configured:
            return {
                "contact_enquiries": [e for e in memory_store.contact_enquiries if e.get("user_id") == user_id],
                "project_enquiries": [e for e in memory_store.project_enquiries if e.get("user_id") == user_id],
            }
        contacts = await db_client.select(
            "contact_enquiries",
            params={"user_id": f"eq.{user_id}", "order": "created_at.desc"},
            user_jwt=user_jwt,
        )
        projects = await db_client.select(
            "project_enquiries",
            params={"user_id": f"eq.{user_id}", "order": "created_at.desc"},
            user_jwt=user_jwt,
        )
        return {"contact_enquiries": contacts, "project_enquiries": projects}

    async def create_waitlist_request(self, data: dict[str, Any], user_id: str | None) -> dict[str, Any]:
        row = {
            "user_id": user_id,
            "product_slug": data["product_slug"],
            "full_name": data["full_name"],
            "business": data.get("business", ""),
            "email": str(data["email"]),
            "phone": data.get("phone", ""),
            "lead_tracking": data.get("lead_tracking", ""),
            "team_size": data.get("team_size", ""),
            "use_case": data.get("use_case", ""),
            "notes": data.get("notes", ""),
        }
        if not db_client.is_configured:
            row["id"] = str(uuid.uuid4())
            memory_store.waitlist.append(row)
            return row
        return await db_client.insert("product_waitlist_enquiries", row, service_role=True)

    async def create_feedback(self, data: dict[str, Any], user_id: str | None) -> dict[str, Any]:
        row = {
            "user_id": user_id,
            "full_name": data["full_name"],
            "business": data.get("business", ""),
            "website": data.get("website", ""),
            "service": data["service"],
            "rating": data["rating"],
            "feedback": data["feedback"],
            "publish_ok": data["publish_ok"],
            "email": str(data["email"]),
        }
        if not db_client.is_configured:
            row["id"] = str(uuid.uuid4())
            memory_store.feedback.append(row)
            return row
        return await db_client.insert("feedback_submissions", row, service_role=True)

    async def subscribe_newsletter(self, email: str, first_name: str = "") -> tuple[dict[str, Any], bool]:
        norm_email = email.strip().lower()
        if not db_client.is_configured:
            existing = memory_store.newsletter.get(norm_email)
            if existing and existing["status"] == "confirmed":
                return existing, True
            rec = existing or {
                "id": str(uuid.uuid4()),
                "email": norm_email,
                "first_name": first_name,
                "status": "pending",
                "confirmation_token": str(uuid.uuid4()),
                "unsubscribe_token": str(uuid.uuid4()),
            }
            rec["status"] = "pending"
            memory_store.newsletter[norm_email] = rec
            return rec, False

        existing_rows = await db_client.select("newsletter_subscribers", params={"email": f"eq.{norm_email}"}, service_role=True)
        if existing_rows:
            row = existing_rows[0]
            if row.get("status") == "confirmed":
                return row, True
            updated = await db_client.update(
                "newsletter_subscribers",
                {"email": f"eq.{norm_email}"},
                {"status": "pending", "first_name": first_name},
                service_role=True,
            )
            return updated[0], False

        created = await db_client.insert(
            "newsletter_subscribers",
            {"email": norm_email, "first_name": first_name, "status": "pending"},
            service_role=True,
        )
        return created, False

    async def confirm_newsletter(self, token: str) -> dict[str, Any]:
        if not db_client.is_configured:
            for rec in memory_store.newsletter.values():
                if rec["confirmation_token"] == token:
                    rec["status"] = "confirmed"
                    return rec
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid confirmation token.")

        rows = await db_client.select("newsletter_subscribers", params={"confirmation_token": f"eq.{token}"}, service_role=True)
        if not rows:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid confirmation token.")
        updated = await db_client.update(
            "newsletter_subscribers",
            {"confirmation_token": f"eq.{token}"},
            {"status": "confirmed", "confirmed_at": datetime.now(timezone.utc).isoformat()},
            service_role=True,
        )
        return updated[0]

    async def unsubscribe_newsletter(self, token: str) -> dict[str, Any]:
        if not db_client.is_configured:
            for rec in memory_store.newsletter.values():
                if rec["unsubscribe_token"] == token:
                    rec["status"] = "unsubscribed"
                    return rec
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid unsubscribe token.")

        rows = await db_client.select("newsletter_subscribers", params={"unsubscribe_token": f"eq.{token}"}, service_role=True)
        if not rows:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid unsubscribe token.")
        updated = await db_client.update(
            "newsletter_subscribers",
            {"unsubscribe_token": f"eq.{token}"},
            {"status": "unsubscribed", "unsubscribed_at": datetime.now(timezone.utc).isoformat()},
            service_role=True,
        )
        return updated[0]

    # ------------------------------------------------------------------
    # ClickUp linkage
    # ------------------------------------------------------------------
    _CLICKUP_MEMORY_LISTS = {
        "contact_enquiries": "contact_enquiries",
        "project_enquiries": "project_enquiries",
        "product_waitlist_enquiries": "waitlist",
        "feedback_submissions": "feedback",
    }

    async def attach_clickup_task(self, table: str, record_id: str, task_id: str, task_url: str) -> None:
        payload = {"clickup_task_id": task_id, "clickup_task_url": task_url}
        if not db_client.is_configured:
            if table == "profiles":
                if record_id in memory_store.profiles:
                    memory_store.profiles[record_id].update(payload)
                return
            for rec in getattr(memory_store, self._CLICKUP_MEMORY_LISTS.get(table, ""), []):
                if str(rec.get("id")) == record_id:
                    rec.update(payload)
            return
        await db_client.update(table, {"id": f"eq.{record_id}"}, payload, service_role=True)

    # ClickUp status name -> our enquiry status
    _STATUS_MAP = {
        "contact_enquiries": {
            "to do": "new", "open": "new", "new": "new",
            "in progress": "reviewed", "review": "reviewed", "reviewed": "reviewed",
            "contacted": "replied", "replied": "replied", "complete": "replied", "completed": "replied",
            "closed": "archived", "done": "archived", "archived": "archived",
        },
        "project_enquiries": {
            "to do": "new", "open": "new", "new": "new",
            "in progress": "qualified", "qualified": "qualified",
            "quoted": "quoted", "contacted": "quoted", "complete": "quoted", "completed": "quoted",
            "closed": "archived", "done": "archived", "archived": "archived",
        },
    }

    async def apply_clickup_status(self, clickup_task_id: str, clickup_status: str) -> dict[str, str] | None:
        """Mirror a ClickUp status change onto the matching enquiry. Returns what changed."""
        key = (clickup_status or "").strip().lower()
        for table, mapping in self._STATUS_MAP.items():
            new_status = mapping.get(key)
            if not new_status:
                continue
            if not db_client.is_configured:
                for rec in getattr(memory_store, table):
                    if rec.get("clickup_task_id") == clickup_task_id:
                        rec["status"] = new_status
                        return {"table": table, "id": str(rec.get("id")), "status": new_status}
                continue
            rows = await db_client.update(
                table, {"clickup_task_id": f"eq.{clickup_task_id}"}, {"status": new_status}, service_role=True
            )
            if rows:
                return {"table": table, "id": str(rows[0].get("id")), "status": new_status}
        return None

    async def log_email(self, recipient: str, subject: str, template_name: str, result: dict[str, Any]) -> None:
        """Write one delivery to the email log: final status, the reason, which provider delivered it, and every attempt."""
        raw = result.get("status")
        status_val = "sent" if raw == "sent" else ("queued" if raw == "skipped" else "failed")
        reason = str(result.get("reason") or "")
        provider = str(result.get("provider") or "")
        fallback_used = bool(result.get("fallback_used"))
        attempts = list(result.get("attempts") or [])
        base = {"recipient_email": recipient, "subject": subject, "template_name": template_name, "status": status_val, "error_message": reason}

        if not db_client.is_configured:
            memory_store.email_logs.append(
                {**base, "provider": provider, "fallback_used": fallback_used, "attempts": attempts, "created_at": datetime.now(timezone.utc).isoformat()}
            )
            return
        try:
            await db_client.insert(
                "email_logs",
                {**base, "provider": provider, "fallback_used": fallback_used, "attempts": attempts},
                service_role=True,
            )
            return
        except Exception as exc:
            # most likely migrations/007_email_log_details.sql has not been run yet: keep logging with the original columns
            logger.warning("email_logs insert with provider/attempts columns failed (%s); retrying without them", exc)
        try:
            await db_client.insert("email_logs", base, service_role=True)
        except Exception:
            logger.exception("Could not write the email log for %s (%s)", recipient, template_name)

    async def list_services(self) -> list[dict[str, Any]]:
        if not db_client.is_configured:
            return DEFAULT_SERVICES
        rows = await db_client.select("services", params={"order": "sort_order.asc"})
        return rows or DEFAULT_SERVICES

    async def list_products(self) -> list[dict[str, Any]]:
        if not db_client.is_configured:
            return DEFAULT_PRODUCTS
        rows = await db_client.select("products", params={"order": "sort_order.asc"})
        return rows or DEFAULT_PRODUCTS

    async def get_product(self, slug: str) -> dict[str, Any]:
        norm = "petroa" if slug == "petroos" else slug
        items = await self.list_products()
        for item in items:
            if item["slug"] == norm:
                return item
        raise HTTPException(status_code=404, detail="Product not found.")

    async def list_industries(self) -> list[dict[str, Any]]:
        if not db_client.is_configured:
            return DEFAULT_INDUSTRIES
        rows = await db_client.select("industries", params={"order": "sort_order.asc"})
        return rows or DEFAULT_INDUSTRIES

    async def list_blog(self, category: str | None = None, search: str | None = None, page: int = 1, page_size: int = 12) -> dict[str, Any]:
        if not db_client.is_configured:
            items = list(memory_store.blog_posts)
            if category:
                items = [p for p in items if any(c["slug"] == category for c in p.get("categories", []))]
            if search:
                q = search.lower()
                items = [p for p in items if q in p["title"].lower() or q in p["excerpt"].lower()]
            start = (page - 1) * page_size
            return {"items": items[start:start + page_size], "total": len(items), "page": page, "page_size": page_size, "categories": DEFAULT_CATEGORIES}

        cats, posts, links = await asyncio.gather(
            db_client.select("blog_categories", params={"order": "name.asc"}),
            db_client.select("blog_posts", params={"is_published": "eq.true", "order": "published_at.desc"}),
            db_client.select("blog_post_categories"),
        )
        cat_by_id = {c["id"]: {"slug": c["slug"], "name": c["name"], "description": c.get("description", "")} for c in cats}
        cats_for_post: dict[str, list[dict[str, str]]] = {}
        for ln in links:
            c = cat_by_id.get(ln["category_id"])
            if c:
                cats_for_post.setdefault(ln["post_id"], []).append(c)

        enriched = []
        for p in posts:
            p_cats = cats_for_post.get(p["id"], [])
            if category and not any(c["slug"] == category for c in p_cats):
                continue
            if search and search.lower() not in (p["title"] + " " + p["excerpt"]).lower():
                continue
            p_copy = dict(p)
            p_copy["categories"] = p_cats
            enriched.append(p_copy)

        start = (page - 1) * page_size
        return {
            "items": enriched[start:start + page_size],
            "total": len(enriched),
            "page": page,
            "page_size": page_size,
            "categories": [{"slug": c["slug"], "name": c["name"], "description": c.get("description", "")} for c in cats],
        }

    async def get_blog_post(self, slug: str) -> dict[str, Any]:
        res = await self.list_blog(page=1, page_size=100)
        items = res["items"]
        target = next((p for p in items if p["slug"] == slug), None)
        if not target:
            raise HTTPException(status_code=404, detail="Article not found.")
        related = [p for p in items if p["slug"] != slug][:3]
        detail = dict(target)
        detail["related_posts"] = related
        return detail

    async def admin_list_enquiries(self) -> dict[str, list[dict[str, Any]]]:
        if not db_client.is_configured:
            return {
                "contact_enquiries": list(reversed(memory_store.contact_enquiries)),
                "project_enquiries": list(reversed(memory_store.project_enquiries)),
                "waitlist_enquiries": list(reversed(memory_store.waitlist)),
                "feedback_submissions": list(reversed(memory_store.feedback)),
            }
        newest_first = {"order": "created_at.desc"}
        contacts, projects, waitlist, feedback = await asyncio.gather(
            db_client.select("contact_enquiries", params=newest_first, service_role=True),
            db_client.select("project_enquiries", params=newest_first, service_role=True),
            db_client.select("product_waitlist_enquiries", params=newest_first, service_role=True),
            db_client.select("feedback_submissions", params=newest_first, service_role=True),
        )
        return {
            "contact_enquiries": contacts,
            "project_enquiries": projects,
            "waitlist_enquiries": waitlist,
            "feedback_submissions": feedback,
        }

    async def admin_update_enquiry_status(self, kind: str, enquiry_id: str, new_status: str) -> dict[str, Any]:
        table_map = {
            "contact": "contact_enquiries",
            "project": "project_enquiries",
            "waitlist": "product_waitlist_enquiries",
            "feedback": "feedback_submissions",
        }
        table = table_map.get(kind)
        if not table:
            raise HTTPException(status_code=400, detail="Unsupported enquiry category.")

        if not db_client.is_configured:
            bucket_map = {
                "contact": memory_store.contact_enquiries,
                "project": memory_store.project_enquiries,
                "waitlist": memory_store.waitlist,
                "feedback": memory_store.feedback,
            }
            for item in bucket_map[kind]:
                if item.get("id") == enquiry_id:
                    item["status"] = new_status
                    return item
            raise HTTPException(status_code=404, detail="Enquiry not found.")

        rows = await db_client.update(table, {"id": f"eq.{enquiry_id}"}, {"status": new_status}, service_role=True)
        if not rows:
            raise HTTPException(status_code=404, detail="Enquiry not found.")
        return rows[0]

    async def admin_list_subscribers(self) -> list[dict[str, Any]]:
        if not db_client.is_configured:
            return list(memory_store.newsletter.values())
        return await db_client.select("newsletter_subscribers", params={"order": "created_at.desc"}, service_role=True)

    async def admin_list_users(self) -> list[dict[str, Any]]:
        if not db_client.is_configured:
            out = []
            for uid, prof in memory_store.profiles.items():
                rec = dict(prof)
                rec["role"] = memory_store.roles.get(uid, "user")
                out.append(rec)
            return out
        profiles, roles = await asyncio.gather(
            db_client.select("profiles", params={"order": "created_at.desc"}, service_role=True),
            db_client.select("user_roles", service_role=True),
        )
        role_map: dict[str, list[str]] = {}
        for r in roles:
            role_map.setdefault(r["user_id"], []).append(r["role"])
        out = []
        for p in profiles:
            rec = dict(p)
            rec["role"] = "admin" if "admin" in role_map.get(p["id"], []) else "user"
            out.append(rec)
        return out

    async def admin_update_user_role(self, target_user_id: str, new_role: str) -> dict[str, Any]:
        if new_role not in ("user", "admin"):
            raise HTTPException(status_code=400, detail="Role must be 'user' or 'admin'.")
        if not db_client.is_configured:
            if target_user_id not in memory_store.profiles:
                raise HTTPException(status_code=404, detail="User not found.")
            memory_store.roles[target_user_id] = new_role
            return {"user_id": target_user_id, "role": new_role}

        await db_client.upsert("user_roles", {"user_id": target_user_id, "role": new_role}, on_conflict="user_id,role", service_role=True)
        invalidate_auth_cache(target_user_id)
        return {"user_id": target_user_id, "role": new_role}

    async def admin_create_blog_post(self, payload: dict[str, Any]) -> dict[str, Any]:
        now_iso = datetime.now(timezone.utc).isoformat()
        cat_slugs = payload.get("category_slugs") or ["business-optimization"]
        cats_by_slug = {c["slug"]: c for c in DEFAULT_CATEGORIES}
        if not db_client.is_configured:
            if any(p["slug"] == payload["slug"] for p in memory_store.blog_posts):
                raise HTTPException(status_code=409, detail="Article slug already exists.")
            post = {
                "id": str(uuid.uuid4()),
                "slug": payload["slug"],
                "title": payload["title"],
                "h1": payload["h1"],
                "excerpt": payload["excerpt"],
                "meta_description": payload["meta_description"],
                "cover_image": payload.get("cover_image", ""),
                "cover_alt": payload.get("cover_alt", ""),
                "read_time": payload.get("read_time", "5 min read"),
                "author_name": "Text Tech Ai innovations",
                "is_featured": bool(payload.get("is_featured", False)),
                "is_published": bool(payload.get("is_published", True)),
                "published_at": now_iso,
                "body_html": payload["body_html"],
                "categories": [cats_by_slug.get(s, {"slug": s, "name": s, "description": ""}) for s in cat_slugs],
            }
            memory_store.blog_posts.insert(0, post)
            return post

        inserted = await db_client.insert(
            "blog_posts",
            {
                "slug": payload["slug"],
                "title": payload["title"],
                "h1": payload["h1"],
                "excerpt": payload["excerpt"],
                "meta_description": payload["meta_description"],
                "cover_image": payload.get("cover_image", ""),
                "cover_alt": payload.get("cover_alt", ""),
                "read_time": payload.get("read_time", "5 min read"),
                "body_html": payload["body_html"],
                "is_featured": bool(payload.get("is_featured", False)),
                "is_published": bool(payload.get("is_published", True)),
                "published_at": now_iso,
            },
            service_role=True,
        )
        cats = await db_client.select("blog_categories", service_role=True)
        cat_id_map = {c["slug"]: c["id"] for c in cats}
        for s in cat_slugs:
            cid = cat_id_map.get(s)
            if cid:
                await db_client.upsert("blog_post_categories", {"post_id": inserted["id"], "category_id": cid}, on_conflict="post_id,category_id", service_role=True)
        inserted["categories"] = [cats_by_slug.get(s, {"slug": s, "name": s, "description": ""}) for s in cat_slugs]
        return inserted

    async def admin_update_product(self, slug: str, payload: dict[str, Any]) -> dict[str, Any]:
        patch = {k: v for k, v in payload.items() if v is not None}
        if not db_client.is_configured:
            for item in memory_store.products:
                if item["slug"] == slug:
                    item.update(patch)
                    return item
            raise HTTPException(status_code=404, detail="Product not found.")
        rows = await db_client.update("products", {"slug": f"eq.{slug}"}, patch, service_role=True)
        if not rows:
            raise HTTPException(status_code=404, detail="Product not found.")
        return rows[0]

    async def admin_update_service(self, slug: str, payload: dict[str, Any]) -> dict[str, Any]:
        patch = {k: v for k, v in payload.items() if v is not None}
        if not db_client.is_configured:
            for item in memory_store.services:
                if item["slug"] == slug:
                    item.update(patch)
                    return item
            raise HTTPException(status_code=404, detail="Service not found.")
        rows = await db_client.update("services", {"slug": f"eq.{slug}"}, patch, service_role=True)
        if not rows:
            raise HTTPException(status_code=404, detail="Service not found.")
        return rows[0]

    async def admin_overview_counts(self) -> dict[str, int]:
        """The dashboard's number cards, counted by the database instead of downloading every row of seven tables."""
        if not db_client.is_configured:
            enquiries = await self.admin_list_enquiries()
            blog = await self.list_blog(page=1, page_size=50)
            return {
                "contact_enquiries": len(enquiries["contact_enquiries"]),
                "project_enquiries": len(enquiries["project_enquiries"]),
                "waitlist_enquiries": len(enquiries["waitlist_enquiries"]),
                "feedback_submissions": len(enquiries["feedback_submissions"]),
                "newsletter_subscribers": len(await self.admin_list_subscribers()),
                "users": len(await self.admin_list_users()),
                "blog_posts": blog["total"],
            }
        names = [
            ("contact_enquiries", "contact_enquiries", {}),
            ("project_enquiries", "project_enquiries", {}),
            ("waitlist_enquiries", "product_waitlist_enquiries", {}),
            ("feedback_submissions", "feedback_submissions", {}),
            ("newsletter_subscribers", "newsletter_subscribers", {}),
            ("users", "profiles", {}),
            ("blog_posts", "blog_posts", {"is_published": "eq.true"}),
        ]
        totals = await asyncio.gather(*[db_client.count(table, params=params, service_role=True) for _, table, params in names])
        return {key: total for (key, _, _), total in zip(names, totals)}

    async def admin_list_email_logs(self, limit: int = 100, status_filter: str = "") -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 500))
        wanted = status_filter if status_filter in ("sent", "failed", "queued") else ""
        if not db_client.is_configured:
            rows = [r for r in reversed(memory_store.email_logs) if not wanted or r.get("status") == wanted]
            return rows[:limit]
        params = {"order": "created_at.desc", "limit": str(limit)}
        if wanted:
            params["status"] = f"eq.{wanted}"
        return await db_client.select("email_logs", params=params, service_role=True)


repository = ContentRepository()
