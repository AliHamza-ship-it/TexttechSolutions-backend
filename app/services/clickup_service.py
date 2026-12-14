"""Thin async ClickUp API v2 client.

Only the handful of endpoints this website needs: create a task, add a comment,
and register a webhook. Every call fails soft: the website must never break just
because ClickUp is down or misconfigured.
"""
from __future__ import annotations

import logging
from typing import Any

import httpx

from app.core.config import Settings, get_settings

logger = logging.getLogger("texttech.clickup")

API_BASE = "https://api.clickup.com/api/v2"

# ClickUp priority numbers: 1 urgent, 2 high, 3 normal, 4 low
PRIORITY_URGENT, PRIORITY_HIGH, PRIORITY_NORMAL, PRIORITY_LOW = 1, 2, 3, 4


# Closest existing status to use when a list does not have the one we want (first match wins).
STATUS_FALLBACKS: dict[str, tuple[str, ...]] = {
    "ai working": ("ai working", "in progress", "doing", "working"),
    "in review": ("in review", "review", "ready for review", "in progress"),
    "deployed": ("deployed", "complete", "completed", "done", "closed"),
    "ai failed": ("ai failed", "blocked", "failed", "to do", "open"),
}


def explain_error(status: int, body: str) -> str:
    """Turn a ClickUp API failure into a sentence that says what to change."""
    ecode, err = "", ""
    try:
        import json

        data = json.loads(body)
        ecode, err = str(data.get("ECODE", "")), str(data.get("err", ""))
    except (ValueError, AttributeError):
        err = (body or "")[:120]
    low = err.lower()
    if ecode == "OAUTH_027" or "team not authorized" in low:
        return (
            "ClickUp says this token's account is not a member of the workspace that owns that list "
            "(Team not authorized). The API token and CLICKUP_CHANGE_LIST_ID must come from the SAME ClickUp "
            "account and workspace. Run `uv run python scripts/clickup_discover.py` to see what your token can reach."
        )
    if ecode == "OAUTH_055" or "list not found" in low:
        return (
            "ClickUp cannot find a list with the id in CLICKUP_CHANGE_LIST_ID. Open the list in ClickUp and copy "
            "the number after /v/li/ in the address bar (or run `uv run python scripts/clickup_discover.py`)."
        )
    if status == 401 or ecode in ("OAUTH_017", "OAUTH_019") or "token invalid" in low:
        return "The ClickUp API token is invalid or was regenerated. Create a new one (Settings -> Apps -> API Token) and update CLICKUP_API_TOKEN."
    if ecode == "ITEM_114" or "status does not exist" in low:
        return (
            "ClickUp does not have that status in this list. Add the statuses TO DO, APPROVED FOR AI, AI WORKING, "
            "IN REVIEW, DEPLOYED, AI FAILED to the list (list menu -> Edit statuses), or ignore this: the website "
            "falls back to the closest status the list already has."
        )
    if status == 429:
        return "ClickUp rate limit reached. Wait a minute and try again."
    return f"ClickUp answered {status} {ecode} {err}".strip()


class ClickUpService:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings
        self.last_error: str = ""

    @property
    def settings(self) -> Settings:
        return self._settings or get_settings()

    @property
    def is_configured(self) -> bool:
        return self.settings.clickup_enabled

    def _headers(self) -> dict[str, str]:
        # ClickUp personal tokens are sent as-is (no "Bearer" prefix).
        return {"Authorization": self.settings.CLICKUP_API_TOKEN, "Content-Type": "application/json"}

    async def _request(self, method: str, path: str, json: dict[str, Any] | None = None) -> dict[str, Any] | None:
        self.last_error = ""
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.request(method, f"{API_BASE}{path}", json=json, headers=self._headers())
        except httpx.HTTPError as exc:
            logger.warning("ClickUp request failed (%s %s): %s", method, path, exc)
            self.last_error = "Could not reach ClickUp (network problem). Try again in a moment."
            return None
        if resp.status_code >= 400:
            logger.warning("ClickUp %s %s -> %s %s", method, path, resp.status_code, resp.text[:300])
            self.last_error = explain_error(resp.status_code, resp.text)
            return None
        return resp.json() if resp.content else {}

    async def create_task(
        self,
        list_id: str,
        name: str,
        markdown_description: str,
        tags: list[str] | None = None,
        priority: int = PRIORITY_NORMAL,
        due_in_hours: int | None = None,
        assignees: list[int] | None = None,
    ) -> dict[str, str] | None:
        """Create a task. Returns {"id": ..., "url": ...} or None on any failure."""
        if not (self.is_configured_for_api and list_id):
            return None
        body: dict[str, Any] = {
            "name": name[:250],
            "markdown_description": markdown_description,
            "tags": tags or [],
            "priority": priority,
            "notify_all": True,
        }
        if assignees:
            body["assignees"] = assignees
        if due_in_hours:
            import time

            body["due_date"] = int((time.time() + due_in_hours * 3600) * 1000)
            body["due_date_time"] = True
        data = await self._request("POST", f"/list/{list_id}/task", json=body)
        if not data or not data.get("id"):
            return None
        return {"id": str(data["id"]), "url": str(data.get("url", ""))}

    async def add_comment(self, task_id: str, text: str) -> bool:
        if not self.is_configured_for_api:
            return False
        data = await self._request("POST", f"/task/{task_id}/comment", json={"comment_text": text, "notify_all": False})
        return data is not None

    async def get_task(self, task_id: str) -> dict[str, Any] | None:
        if not self.is_configured_for_api:
            return None
        return await self._request("GET", f"/task/{task_id}?include_markdown_description=true")

    async def list_tasks(self, list_id: str, limit: int = 20) -> list[dict[str, Any]]:
        """Newest tasks of one list (open and closed), trimmed to what the admin page shows."""
        if not (self.is_configured_for_api and list_id):
            return []
        data = await self._request(
            "GET", f"/list/{list_id}/task?order_by=created&include_closed=true&subtasks=false&page=0"
        )
        tasks = (data or {}).get("tasks") or []
        tasks.sort(key=lambda t: int(t.get("date_created") or 0), reverse=True)  # newest first, whatever the API order
        out = []
        for t in tasks[:limit]:
            st = t.get("status") or {}
            out.append({
                "id": str(t.get("id", "")),
                "name": str(t.get("name", "")),
                "status": str(st.get("status", "")),
                "status_color": str(st.get("color", "")),
                "url": str(t.get("url", "")),
                "date_created": str(t.get("date_created", "")),
            })
        return out

    async def list_statuses(self, list_id: str) -> list[str]:
        """Names of the statuses this ClickUp list really has (lower-case). Empty if they cannot be read."""
        if not (self.is_configured_for_api and list_id):
            return []
        data = await self._request("GET", f"/list/{list_id}")
        return [str(x.get("status", "")).strip().lower() for x in (data or {}).get("statuses", []) if x.get("status")]

    async def resolve_status(self, wanted: str, list_id: str) -> str | None:
        """Pick the status to use: the wanted one if the list has it, else the closest default ClickUp status.

        A fresh ClickUp list only has TO DO / IN PROGRESS / COMPLETE. Asking for a status the list lacks makes
        ClickUp answer 400 ITEM_114, so we map to what exists and never fail the pipeline over a colour label.
        Returns None when nothing suitable exists. If the list cannot be read, the wanted name is tried as-is.
        """
        available = await self.list_statuses(list_id)
        if not available:
            return wanted
        for candidate in STATUS_FALLBACKS.get(wanted.strip().lower(), (wanted.strip().lower(),)):
            if candidate in available:
                return candidate
        return None

    async def set_status(self, task_id: str, status: str, list_id: str = "") -> bool:
        if not self.is_configured_for_api:
            return False
        list_id = list_id or self.settings.CLICKUP_CHANGE_LIST_ID
        if not list_id:
            task = await self.get_task(task_id)
            list_id = str(((task or {}).get("list") or {}).get("id", ""))
        target = await self.resolve_status(status, list_id)
        if target is None:
            logger.info("ClickUp list %s has no status close to '%s'; leaving the status unchanged", list_id, status)
            self.last_error = explain_error(400, '{"err":"Status does not exist","ECODE":"ITEM_114"}')
            return False
        return await self._request("PUT", f"/task/{task_id}", json={"status": target}) is not None

    @property
    def is_configured_for_api(self) -> bool:
        """Token present. The change pipeline does not need the enquiry list ids."""
        return bool(self.settings.CLICKUP_API_TOKEN)

    async def create_webhook(self, team_id: str, endpoint: str, events: list[str] | None = None) -> dict[str, Any] | None:
        body = {"endpoint": endpoint, "events": events or ["taskStatusUpdated"]}
        return await self._request("POST", f"/team/{team_id}/webhook", json=body)


clickup_service = ClickUpService()
