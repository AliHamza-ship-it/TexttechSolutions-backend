"""Register the webhook that mirrors ClickUp status changes back to your website database.

Run it ONCE after your backend is online on a public HTTPS address:
    python scripts/clickup_register_webhook.py https://api.yourdomain.com
It prints a secret. Put it in .env as CLICKUP_WEBHOOK_SECRET=... and restart the backend.
"""
import os
import sys

import httpx
from dotenv import dotenv_values

env = dotenv_values(".env")
token = os.environ.get("CLICKUP_API_TOKEN") or env.get("CLICKUP_API_TOKEN", "")
team = os.environ.get("CLICKUP_TEAM_ID") or env.get("CLICKUP_TEAM_ID", "")
if len(sys.argv) < 2 or not (token and team):
    sys.exit("Usage: python scripts/clickup_register_webhook.py https://your-backend-domain  (needs CLICKUP_API_TOKEN and CLICKUP_TEAM_ID in .env)")
endpoint = sys.argv[1].rstrip("/") + "/api/v1/integrations/clickup/webhook"
r = httpx.post(
    f"https://api.clickup.com/api/v2/team/{team}/webhook",
    headers={"Authorization": token},
    json={"endpoint": endpoint, "events": ["taskStatusUpdated"]},
    timeout=20,
)
print(r.status_code, r.text[:400])
if r.is_success:
    print("\nCLICKUP_WEBHOOK_SECRET =", r.json().get("webhook", {}).get("secret"))
