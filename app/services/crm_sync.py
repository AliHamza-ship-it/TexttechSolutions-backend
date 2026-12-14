"""Turns website events into ClickUp tasks (run as FastAPI background tasks).

Each `sync_*` function builds a readable task, creates it in the right ClickUp
list, and stores the task id/url on the Supabase row so that ClickUp status
changes can be mirrored back (see app/api/v1/clickup.py).
"""
from __future__ import annotations

import logging
from typing import Any

from app.core.config import get_settings
from app.database.repositories import repository
from app.services.clickup_service import (
    PRIORITY_HIGH,
    PRIORITY_LOW,
    PRIORITY_NORMAL,
    clickup_service,
)

logger = logging.getLogger("texttech.crm")


def _md_table(rows: list[tuple[str, Any]]) -> str:
    lines = ["| Field | Value |", "| --- | --- |"]
    for label, value in rows:
        text = str(value if value not in (None, "") else "—").replace("\n", " ").replace("|", "/")
        lines.append(f"| **{label}** | {text} |")
    return "\n".join(lines)


async def _push(kind: str, table: str, record_id: str, name: str, body: str, tags: list[str], priority: int) -> None:
    settings = get_settings()
    if not clickup_service.is_configured:
        return
    list_id = settings.clickup_list_for(kind)
    try:
        task = await clickup_service.create_task(
            list_id=list_id,
            name=name,
            markdown_description=body,
            tags=tags,
            priority=priority,
            due_in_hours=settings.CLICKUP_DUE_IN_HOURS,
            assignees=settings.clickup_assignees,
        )
        if task and record_id and record_id != "ignored":
            await repository.attach_clickup_task(table, record_id, task["id"], task["url"])
    except Exception:  # never let CRM problems surface to the visitor
        logger.exception("ClickUp sync failed for %s %s", kind, record_id)


async def sync_contact(record: dict[str, Any], data: dict[str, Any]) -> None:
    body = _md_table(
        [
            ("Name", data.get("full_name")),
            ("Business", data.get("business")),
            ("Service", data.get("service")),
            ("Phone / WhatsApp", data.get("phone")),
            ("Email", data.get("email")),
            ("Source page", data.get("source_page")),
        ]
    ) + f"\n\n**Message**\n\n{data.get('message', '')}"
    await _push("contact", "contact_enquiries", str(record.get("id", "")),
                f"Contact: {data.get('full_name')} — {data.get('service')}", body,
                ["website", "contact-form"], PRIORITY_HIGH)


async def sync_project(record: dict[str, Any], data: dict[str, Any]) -> None:
    body = _md_table(
        [
            ("Name", data.get("full_name")),
            ("Business", data.get("business")),
            ("Enquiry type", data.get("enquiry_type")),
            ("Services", ", ".join(data.get("services") or [])),
            ("Budget", data.get("budget")),
            ("Timeline", data.get("timeline")),
            ("City", data.get("city")),
            ("Phone / WhatsApp", data.get("phone")),
            ("Email", data.get("email")),
            ("Preferred contact", data.get("contact_pref")),
            ("Files link", data.get("files_link")),
            ("Order ref", data.get("order_ref")),
        ]
    ) + f"\n\n**Project details**\n\n{data.get('project_details', '')}"
    await _push("project", "project_enquiries", str(record.get("id", "")),
                f"Project: {data.get('full_name')} — {data.get('enquiry_type')}", body,
                ["website", "project-request"], PRIORITY_HIGH)


async def sync_waitlist(record: dict[str, Any], data: dict[str, Any]) -> None:
    body = _md_table(
        [
            ("Product", data.get("product_slug")),
            ("Name", data.get("full_name")),
            ("Business", data.get("business")),
            ("Email", data.get("email")),
            ("Phone", data.get("phone")),
            ("Team size", data.get("team_size")),
            ("Use case", data.get("use_case") or data.get("lead_tracking")),
            ("Notes", data.get("notes")),
        ]
    )
    await _push("waitlist", "product_waitlist_enquiries", str(record.get("id", "")),
                f"Waitlist: {data.get('product_slug')} — {data.get('full_name')}", body,
                ["website", "waitlist", str(data.get("product_slug", ""))], PRIORITY_NORMAL)


async def sync_feedback(record: dict[str, Any], data: dict[str, Any]) -> None:
    body = _md_table(
        [
            ("Name", data.get("full_name")),
            ("Business", data.get("business")),
            ("Website", data.get("website")),
            ("Service", data.get("service")),
            ("Rating", data.get("rating")),
            ("OK to publish?", data.get("publish_ok")),
            ("Email", data.get("email")),
        ]
    ) + f"\n\n**Feedback**\n\n{data.get('feedback', '')}"
    await _push("feedback", "feedback_submissions", str(record.get("id", "")),
                f"Feedback: {data.get('full_name')} — {data.get('rating')}", body,
                ["website", "feedback"], PRIORITY_NORMAL)


async def sync_signup(user_id: str, full_name: str, email: str) -> None:
    body = _md_table([("Name", full_name), ("Email", email), ("Supabase user id", user_id)]) + (
        "\n\nNew client account. Onboarding checklist: welcome email, ask about their project, add to CRM."
    )
    await _push("signup", "profiles", user_id, f"New signup: {full_name}", body,
                ["website", "new-signup"], PRIORITY_NORMAL)


async def sync_newsletter(email: str) -> None:
    await _push("newsletter", "newsletter_subscribers", "", f"Newsletter subscriber: {email}",
                _md_table([("Email", email), ("Status", "confirmed (double opt-in)")]),
                ["website", "newsletter"], PRIORITY_LOW)
