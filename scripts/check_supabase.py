"""Checks your Supabase set-up and prints the exact problem, in plain words.

Run from the backend folder:   uv run python scripts/check_supabase.py
"""
from __future__ import annotations

import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx  # noqa: E402

from app.core.config import get_settings  # noqa: E402

OK, BAD = "[ OK ]", "[FAIL]"
TABLES = ["profiles", "user_roles", "contact_enquiries", "project_enquiries", "product_waitlist_enquiries",
          "feedback_submissions", "newsletter_subscribers", "blog_posts", "products", "services", "industries"]


def explain(code: str, msg: str) -> str:
    if code == "42501" or "permission denied" in msg:
        return "The table exists but the API roles have no privileges. Run migrations/005_grants.sql in Supabase SQL Editor."
    if code in ("42P01", "PGRST205") or "does not exist" in msg or "schema cache" in msg:
        return "The table is missing. Run migrations 001, 002, 003, 004 in order in Supabase SQL Editor."
    if "Invalid API key" in msg or "JWT" in msg:
        return "The key in .env is wrong for this project (check SUPABASE_URL and the keys come from the same project)."
    if code == "42703":
        return "A column is missing. Run migrations/004_clickup_integration.sql."
    return "See the message above."


async def main() -> int:
    s = get_settings()
    bad = 0
    print("Supabase URL        :", s.SUPABASE_URL or "(empty)")
    for name in ("SUPABASE_URL", "SUPABASE_ANON_KEY", "SUPABASE_SERVICE_ROLE_KEY"):
        v = getattr(s, name)
        print(f"{OK if v else BAD} {name} is {'set' if v else 'EMPTY in .env'}")
        bad += 0 if v else 1
    if bad:
        return 1
    key = s.SUPABASE_SERVICE_ROLE_KEY
    headers = {"apikey": key, "Content-Type": "application/json"}
    if not key.startswith("sb_"):
        headers["Authorization"] = f"Bearer {key}"
    base = s.SUPABASE_URL.rstrip("/")
    async with httpx.AsyncClient(timeout=15) as c:
        for t in TABLES:
            r = await c.get(f"{base}/rest/v1/{t}", params={"select": "*", "limit": "1"}, headers=headers)
            if r.status_code < 400:
                print(f"{OK} table {t}")
                continue
            bad += 1
            b = r.json() if r.content else {}
            print(f"{BAD} table {t}: HTTP {r.status_code} {b.get('code','')} {b.get('message','')}")
            print("       ->", explain(str(b.get("code", "")), str(b.get("message", ""))))
        # The exact write that registration does (with a throw-away id): expect an FK error, NOT a permission error.
        r = await c.post(f"{base}/rest/v1/profiles", params={"on_conflict": "id"}, headers={**headers, "Prefer": "resolution=merge-duplicates,return=representation"},
                         json={"id": str(uuid.uuid4()), "full_name": "Check Script", "email": "check@example.invalid"})
        b = r.json() if r.content else {}
        if r.status_code == 409 or b.get("code") == "23503":
            print(f"{OK} profiles write reaches the database (foreign-key error for a fake user is expected)")
        elif r.status_code >= 400:
            bad += 1
            print(f"{BAD} profiles write: HTTP {r.status_code} {b.get('code','')} {b.get('message','')}")
            print("       ->", explain(str(b.get("code", "")), str(b.get("message", ""))))
        else:
            print(f"{OK} profiles write")
        a = await c.get(f"{base}/auth/v1/settings", headers={"apikey": s.SUPABASE_ANON_KEY})
        if a.status_code == 200:
            j = a.json()
            print(f"{OK} Auth reachable. Email sign-up disabled: {j.get('disable_signup')}. Auto-confirm email: {j.get('mailer_autoconfirm')}")
        else:
            bad += 1
            print(f"{BAD} Auth settings: HTTP {a.status_code} (check SUPABASE_URL / SUPABASE_ANON_KEY)")
    print("\nAll good." if not bad else f"\n{bad} problem(s) found. Fix the lines marked [FAIL].")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
