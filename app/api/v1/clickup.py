import hashlib
import re
import hmac
import logging

from typing import Literal

from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.deps import RequestAuthContext, get_current_admin
from app.core.config import get_settings
from app.database.repositories import repository
from app.services.change_ticket_writer import write_ticket
from app.services.clickup_service import (
    PRIORITY_HIGH,
    PRIORITY_LOW,
    PRIORITY_NORMAL,
    PRIORITY_URGENT,
    clickup_service,
)
from app.services.github_dispatch import github_dispatch

logger = logging.getLogger("texttech.clickup")
router = APIRouter(prefix="/integrations/clickup", tags=["ClickUp"])


@router.get("/status")
async def clickup_status(_: RequestAuthContext = Depends(get_current_admin)):
    s = get_settings()
    return {
        "enabled": s.clickup_enabled,
        "default_list_id": s.CLICKUP_LIST_ID,
        "webhook_secret_set": bool(s.CLICKUP_WEBHOOK_SECRET),
        "assignees": s.clickup_assignees,
        "change_pipeline_enabled": s.change_pipeline_enabled,
        "change_list_id": s.CLICKUP_CHANGE_LIST_ID,
        "ai_ticket_writer": bool(s.AI_PROVIDER == "gemini" and s.AI_API_KEY),
    }


@router.post("/test-task")
async def clickup_test_task(_: RequestAuthContext = Depends(get_current_admin)):
    """Admin-only: creates one clearly-labelled test task so you can confirm the connection."""
    s = get_settings()
    task = await clickup_service.create_task(
        list_id=s.clickup_list_for("contact"),
        name="Test task from the Text Tech website",
        markdown_description="If you can read this, the ClickUp integration works. You can delete this task.",
        tags=["website", "test"],
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="ClickUp rejected the request. Check token and list id.")
    return task


@router.post("/webhook", include_in_schema=False)
async def clickup_webhook(request: Request):
    """Receives `taskStatusUpdated` events and mirrors the status into Supabase."""
    raw = await request.body()
    secret = get_settings().CLICKUP_WEBHOOK_SECRET
    if not secret:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Webhook secret is not configured.")
    expected = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    given = request.headers.get("X-Signature", "")
    if not hmac.compare_digest(expected, given):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid signature.")

    payload = await request.json()
    if payload.get("event") != "taskStatusUpdated":
        return {"ok": True, "ignored": True}
    task_id = str(payload.get("task_id", ""))
    new_status = ""
    for item in payload.get("history_items", []):
        after = item.get("after") or {}
        if isinstance(after, dict) and after.get("status"):
            new_status = str(after["status"])

    # 1) Website change request approved by a human -> start the AI pipeline.
    started = await _maybe_start_change_pipeline(task_id, new_status)
    if started is not None:
        return {"ok": True, "change_request": started}

    # 2) Otherwise this is an enquiry task: mirror the status into Supabase.
    changed = await repository.apply_clickup_status(task_id, new_status) if task_id and new_status else None
    return {"ok": True, "changed": changed}


async def _maybe_start_change_pipeline(task_id: str, new_status: str) -> str | None:
    """Returns None when the task is not a change request, else a short outcome string.

    Guardrails (all enforced here, NOT by the ticket text):
      * the task must live in CLICKUP_CHANGE_LIST_ID (we re-read it from ClickUp, never trust the payload),
      * its status must equal the approval status, which only a human sets by hand.
    """
    s = get_settings()
    if not (task_id and s.change_pipeline_enabled):
        return None
    if new_status.strip().lower() != s.CLICKUP_CHANGE_TRIGGER_STATUS.strip().lower():
        # Could still be a change-list task with another status: ignore it, do not fall through to enquiries.
        task = await clickup_service.get_task(task_id)
        if task and str((task.get("list") or {}).get("id", "")) == s.CLICKUP_CHANGE_LIST_ID:
            return "ignored-status"
        return None
    task = await clickup_service.get_task(task_id)
    if not task or str((task.get("list") or {}).get("id", "")) != s.CLICKUP_CHANGE_LIST_ID:
        return None
    return await _dispatch_task(task_id, task)


async def _dispatch_task(task_id: str, task: dict) -> str:
    """Send a change-list ticket (as stored in ClickUp, never as typed in a request) to the GitHub AI workflow."""
    ok = await github_dispatch.dispatch_change_request(
        task_id=task_id,
        name=str(task.get("name", "")),
        description=str(task.get("markdown_description") or task.get("text_content") or task.get("description") or ""),
        url=str(task.get("url", "")),
    )
    if ok:
        await clickup_service.set_status(task_id, "ai working")
        await clickup_service.add_comment(task_id, "AI change started. A pull request will be linked here when it is ready.")
        return "dispatched"
    await clickup_service.add_comment(task_id, "Could not start the AI change (GitHub dispatch failed). Check the backend logs.")
    return "dispatch-failed"


# ---------------------------------------------------------------------------------------------------------------
# Admin prompt box: "describe the change" -> AI-written ticket -> ClickUp "Website Change Requests" list
# ---------------------------------------------------------------------------------------------------------------
_PRIORITY = {"urgent": PRIORITY_URGENT, "high": PRIORITY_HIGH, "normal": PRIORITY_NORMAL, "low": PRIORITY_LOW}


class ChangePromptDraft(BaseModel):
    prompt: str = Field(..., min_length=8, max_length=4000)
    page: str = Field(default="", max_length=200)


class ChangeTicketCreate(BaseModel):
    prompt: str = Field(..., min_length=8, max_length=4000)
    page: str = Field(default="", max_length=200)
    # Optional: the (edited) draft. If empty the ticket is written from the prompt now.
    title: str = Field(default="", max_length=200)
    description: str = Field(default="", max_length=8000)
    priority: Literal["urgent", "high", "normal", "low"] = "normal"
    # True = you approve it here, the AI starts immediately. False = it waits in TO DO until you set APPROVED FOR AI.
    start_now: bool = False


def _require_change_list() -> None:
    s = get_settings()
    if not (s.CLICKUP_API_TOKEN and s.CLICKUP_CHANGE_LIST_ID):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Set CLICKUP_API_TOKEN and CLICKUP_CHANGE_LIST_ID in the backend .env, then restart the backend.",
        )


@router.post("/change-requests/draft")
async def draft_change_ticket(body: ChangePromptDraft, _: RequestAuthContext = Depends(get_current_admin)):
    """Preview only: returns the ticket the AI would write. Nothing is created in ClickUp."""
    return await write_ticket(body.prompt, body.page.strip())


@router.post("/change-requests", status_code=status.HTTP_201_CREATED)
async def create_change_ticket(body: ChangeTicketCreate, ctx: RequestAuthContext = Depends(get_current_admin)):
    _require_change_list()
    s = get_settings()
    page = body.page.strip()
    if body.title.strip() and body.description.strip():
        ticket = {"title": body.title.strip(), "description": body.description.strip(), "blocked": False, "source": "edited"}
    else:
        ticket = await write_ticket(body.prompt, page)
    if ticket.get("blocked") and body.start_now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This request touches protected code (login, API, CI or secrets), so the AI won't run it. Untick 'Start the AI now' to save it as a normal ticket.",
        )

    slug = re.sub(r"[^a-z0-9]+", "-", page.lower()).strip("-")[:40]
    page_tag = f"page-{slug}" if slug else ""
    footer = f"\n\n---\nCreated from the website admin prompt box by {ctx.user.email or ctx.user.user_id}."
    created = await clickup_service.create_task(
        list_id=s.CLICKUP_CHANGE_LIST_ID,
        name=ticket["title"],
        markdown_description=ticket["description"] + footer,
        tags=["website-change", "from-prompt"] + ([page_tag] if page_tag else []),
        priority=_PRIORITY[body.priority],
        assignees=s.clickup_assignees or None,
    )
    if not created:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="ClickUp rejected the ticket. Check CLICKUP_API_TOKEN and CLICKUP_CHANGE_LIST_ID (backend log: texttech.clickup).",
        )

    outcome = "waiting-for-approval"
    if body.start_now:
        if not s.change_pipeline_enabled:
            outcome = "pipeline-not-configured"
            await clickup_service.add_comment(
                created["id"], "Start-now was requested but GITHUB_DISPATCH_TOKEN / GITHUB_FRONTEND_REPO are not set on the backend."
            )
        else:
            # Re-read what ClickUp stored, exactly like the webhook path does.
            task = await clickup_service.get_task(created["id"]) or {
                "name": ticket["title"], "markdown_description": ticket["description"], "url": created["url"],
            }
            await clickup_service.add_comment(created["id"], f"Approved for AI from the admin panel by {ctx.user.email or ctx.user.user_id}.")
            outcome = await _dispatch_task(created["id"], task)

    return {
        "id": created["id"],
        "url": created["url"],
        "title": ticket["title"],
        "source": ticket.get("source", ""),
        "outcome": outcome,
    }


@router.get("/change-requests")
async def list_change_tickets(_: RequestAuthContext = Depends(get_current_admin)):
    s = get_settings()
    return {
        "configured": bool(s.CLICKUP_API_TOKEN and s.CLICKUP_CHANGE_LIST_ID),
        "pipeline_enabled": s.change_pipeline_enabled,
        "trigger_status": s.CLICKUP_CHANGE_TRIGGER_STATUS,
        "tasks": await clickup_service.list_tasks(s.CLICKUP_CHANGE_LIST_ID) if s.CLICKUP_CHANGE_LIST_ID else [],
    }


@router.post("/change-requests/{task_id}/start")
async def start_change_ticket(task_id: str, ctx: RequestAuthContext = Depends(get_current_admin)):
    """Approve an existing ticket from the admin panel (same as moving it to APPROVED FOR AI in ClickUp)."""
    _require_change_list()
    s = get_settings()
    if not s.change_pipeline_enabled:
        raise HTTPException(status_code=503, detail="Set GITHUB_DISPATCH_TOKEN and GITHUB_FRONTEND_REPO on the backend first.")
    if not task_id.isalnum() or len(task_id) > 20:
        raise HTTPException(status_code=400, detail="Bad task id.")
    task = await clickup_service.get_task(task_id)
    if not task or str((task.get("list") or {}).get("id", "")) != s.CLICKUP_CHANGE_LIST_ID:
        raise HTTPException(status_code=404, detail="That ticket is not in the Website Change Requests list.")
    await clickup_service.add_comment(task_id, f"Approved for AI from the admin panel by {ctx.user.email or ctx.user.user_id}.")
    return {"id": task_id, "outcome": await _dispatch_task(task_id, task)}


class CICallback(BaseModel):
    task_id: str
    stage: str  # pr_opened | merged | failed | no_change
    pr_url: str = ""
    message: str = ""


_STAGE_STATUS = {"pr_opened": "in review", "merged": "deployed", "failed": "ai failed", "no_change": "ai failed"}


@router.post("/ci-callback", include_in_schema=False)
async def ci_callback(body: CICallback, request: Request):
    """Called by the frontend GitHub workflows to report progress back onto the ClickUp ticket."""
    secret = get_settings().CI_CALLBACK_SECRET
    if not secret:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Callback secret is not configured.")
    given = request.headers.get("X-Callback-Secret", "")
    if not hmac.compare_digest(secret, given):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid secret.")
    if body.stage not in _STAGE_STATUS:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Unknown stage.")
    texts = {
        "pr_opened": f"AI opened a pull request for review: {body.pr_url}",
        "merged": f"Merged and deploying. {body.pr_url}",
        "failed": f"The AI change failed. {body.message[:500]} {body.pr_url}".strip(),
        "no_change": f"The AI made no code change. {body.message[:500]}".strip(),
    }
    await clickup_service.add_comment(body.task_id, texts[body.stage])
    await clickup_service.set_status(body.task_id, _STAGE_STATUS[body.stage])
    return {"ok": True}
