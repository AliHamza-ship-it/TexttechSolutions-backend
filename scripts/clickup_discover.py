"""Find your ClickUp Workspace id, Space/Folder/List ids and your own user id.

Usage (from the texttech-backend folder, with .env containing CLICKUP_API_TOKEN):
    python scripts/clickup_discover.py
"""
import os
import sys

import httpx
from dotenv import dotenv_values  # installed with uvicorn[standard]

token = os.environ.get("CLICKUP_API_TOKEN") or dotenv_values(".env").get("CLICKUP_API_TOKEN", "")
if not token:
    sys.exit("Put CLICKUP_API_TOKEN=pk_... in .env first.")
H = {"Authorization": token}
B = "https://api.clickup.com/api/v2"


def get(path):
    r = httpx.get(B + path, headers=H, timeout=20)
    if r.status_code >= 400:
        sys.exit(f"ClickUp said {r.status_code}: {r.text[:200]}")
    return r.json()


me = get("/user")["user"]
print(f"You are: {me['username']}  (user id: {me['id']})   <- CLICKUP_ASSIGNEE_IDS\n")
for team in get("/team")["teams"]:
    print(f"WORKSPACE  {team['name']}   id={team['id']}   <- CLICKUP_TEAM_ID")
    for space in get(f"/team/{team['id']}/space?archived=false")["spaces"]:
        print(f"  SPACE  {space['name']}  id={space['id']}")
        for lst in get(f"/space/{space['id']}/list?archived=false")["lists"]:
            print(f"    LIST (no folder)  {lst['name']}   id={lst['id']}   <- CLICKUP_LIST_ID")
        for folder in get(f"/space/{space['id']}/folder?archived=false")["folders"]:
            print(f"    FOLDER {folder['name']}")
            for lst in folder["lists"]:
                print(f"      LIST  {lst['name']}   id={lst['id']}   <- CLICKUP_LIST_ID")
