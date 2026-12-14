"""Starts the AI change workflow in the FRONTEND GitHub repo.

ClickUp -> (this backend) -> GitHub `repository_dispatch` -> GitHub Action -> AI edits code -> pull request.
Fails soft and never raises: a GitHub outage must not break the webhook.
"""
from __future__ import annotations

import logging
from typing import Any

import httpx

from app.core.config import Settings, get_settings

logger = logging.getLogger("texttech.github")

# repository_dispatch client_payload is capped by GitHub (10 top-level keys, ~64 KB). Keep it small.
MAX_DESCRIPTION_CHARS = 6000


class GitHubDispatchService:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings

    @property
    def settings(self) -> Settings:
        return self._settings or get_settings()

    async def dispatch_change_request(self, *, task_id: str, name: str, description: str, url: str) -> bool:
        s = self.settings
        if not (s.GITHUB_DISPATCH_TOKEN and s.GITHUB_FRONTEND_REPO):
            return False
        body: dict[str, Any] = {
            "event_type": s.GITHUB_DISPATCH_EVENT,
            "client_payload": {
                "task_id": task_id,
                "name": name[:250],
                "description": (description or "")[:MAX_DESCRIPTION_CHARS],
                "url": url,
            },
        }
        headers = {
            "Authorization": f"Bearer {s.GITHUB_DISPATCH_TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    f"https://api.github.com/repos/{s.GITHUB_FRONTEND_REPO}/dispatches", json=body, headers=headers
                )
        except httpx.HTTPError as exc:
            logger.warning("GitHub dispatch failed: %s", exc)
            return False
        if resp.status_code != 204:
            logger.warning("GitHub dispatch -> %s %s", resp.status_code, resp.text[:300])
            return False
        return True


github_dispatch = GitHubDispatchService()
