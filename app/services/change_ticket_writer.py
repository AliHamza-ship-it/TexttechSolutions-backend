"""Turns a short admin prompt ("make the hero button green on the home page") into a precise ClickUp ticket.

The ticket is what the GitHub AI agent later reads, so it must say WHICH page, WHAT to change, and how to check it.
Uses Gemini when AI_PROVIDER=gemini and AI_API_KEY are set; otherwise a plain template (still works, less polished).
Never raises: on any AI problem the template is used.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any

import httpx

from app.core.config import get_settings

logger = logging.getLogger("texttech.ticket")

SITE_MAP = """Site facts the developer agent works with (Next.js 15 App Router, TypeScript):
- Page copy/headings/links/images: HTML strings per page slug in src/data/verified-pages.json; blog in src/data/verified-blog.json.
- Styling: src/styles/tt-design-system.css (CSS variables like --tt-primary) and src/styles/tt-motion.css (animations).
- Shared UI: src/components/ (Header.tsx, Footer.tsx, Forms.tsx, PageChrome.tsx, NewsletterSection.tsx, WhatsAppFloat.tsx).
- Off limits for the agent: login/auth code, src/app/api/**, workflows, package.json, env files."""

INSTRUCTIONS = """You write website change tickets for an AI developer agent. Rewrite the admin's request as ONE precise ticket.
Rules:
- Keep the admin's intent exactly. Do not add features, pages or text they did not ask for.
- Name the page (route) and the element (e.g. "the first button in the hero section"). If the page is unclear, say "Page: not specified - find the element site-wide".
- Quote any new text exactly as the admin wrote it.
- Acceptance criteria must be checkable by looking at the page.
- If the request asks to change login/auth, API routes, secrets, CI or dependencies, set "blocked" to true and explain why in "description".
Return JSON only: {"title": "<= 80 chars, imperative", "description": "markdown", "blocked": false}
The description markdown must have these sections: **Page**, ### What to change, ### Acceptance criteria (bullets), ### Do not change (bullets)."""


def _template(prompt: str, page: str) -> dict[str, Any]:
    first = re.split(r"(?<=[.!?])\s|\n", prompt.strip(), maxsplit=1)[0]
    title = (first[:77] + "...") if len(first) > 80 else first
    description = (
        f"**Page:** {page or 'not specified - find the element site-wide'}\n\n"
        f"### What to change\n{prompt.strip()}\n\n"
        "### Acceptance criteria\n- The change above is visible on the page in desktop and mobile widths.\n"
        "- Nothing else on the page looks different.\n- `npm run typecheck` passes.\n\n"
        "### Do not change\n- Login/sign-up, API routes, workflows, package.json, env files.\n"
        "- The load veil, scroll progress bar and reveal animations."
    )
    return {"title": title or "Website change", "description": description, "blocked": False, "source": "template"}


async def write_ticket(prompt: str, page: str = "") -> dict[str, Any]:
    s = get_settings()
    if not (s.AI_PROVIDER == "gemini" and s.AI_API_KEY):
        return _template(prompt, page)
    user_msg = f"{SITE_MAP}\n\nPage chosen by the admin: {page or '(none)'}\n\nAdmin request:\n\"\"\"\n{prompt.strip()}\n\"\"\""
    body = {
        "systemInstruction": {"parts": [{"text": INSTRUCTIONS}]},
        "contents": [{"role": "user", "parts": [{"text": user_msg}]}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json", "maxOutputTokens": 1500},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{s.AI_MODEL}:generateContent"
    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            resp = await client.post(url, params={"key": s.AI_API_KEY}, json=body)
        if resp.status_code >= 400:
            logger.warning("Gemini ticket writer -> %s %s", resp.status_code, resp.text[:200])
            return _template(prompt, page)
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        data = json.loads(text)
        title = str(data.get("title") or "").strip()[:120]
        description = str(data.get("description") or "").strip()
        if not title or not description:
            return _template(prompt, page)
        description += "\n\n---\n**Original request:**\n> " + prompt.strip().replace("\n", "\n> ")
        return {"title": title, "description": description[:7000], "blocked": bool(data.get("blocked")), "source": "gemini"}
    except (httpx.HTTPError, KeyError, IndexError, ValueError, TypeError) as exc:
        logger.warning("Gemini ticket writer failed, using template: %s", exc)
        return _template(prompt, page)
