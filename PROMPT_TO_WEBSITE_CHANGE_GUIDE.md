# Prompt → ClickUp ticket → AI changes the website (step by step)

**What you get:** in your website's Admin page (**/admin/ → Website Changes** tab) you type a change in plain words, e.g.
*"On the home page, change the hero button text to 'Book a free call' and make it green."*

```
Admin prompt box (/admin/ → Website Changes)
   │  1. Draft ticket   → Groq rewrites your prompt into a precise ticket (page, what, acceptance criteria). You can edit it.
   │  2. Create ticket  → task appears in ClickUp list "Website Change Requests" (status TO DO)
   ▼
Approve it:  tick "Start the AI now"  OR  press "Start AI" in the table  OR  set status APPROVED FOR AI in ClickUp
   ▼
Backend → GitHub repository_dispatch → frontend repo workflow "AI change request"
   ▼
AI edits src/ (never login, API, admin, CI) → typecheck → branch ai/clickup-<id> → Pull Request
   ▼  ClickUp ticket: AI WORKING → IN REVIEW (+ PR link)
You open the PR, check the Vercel preview, click Merge → Vercel deploys → ClickUp: DEPLOYED
```
Nothing goes live until **you** click Merge.

Do the parts in order. Part 0 is the login/sign-up setup, because the Admin page needs a working admin login.

---

## Part 0 — Make login and sign-up work (Supabase dashboard, 10 minutes)

1. **Run the migrations** (skip any you already ran): Supabase → your project → **SQL Editor** → **New query** → paste and **Run** each file from `texttech-backend/migrations/` in order: `001`, `002`, `003`, `004`, `005`.
2. **Redirect URLs** (this is why the verification link never reached your site before):
   Supabase → **Authentication** → **URL Configuration**
   - **Site URL:** `http://localhost:3000` (later your Vercel URL)
   - **Redirect URLs** → **Add URL**, add both:
     `http://localhost:3000/**` and (later) `https://YOUR-VERCEL-DOMAIN/**`
   - **Save**.
3. **Email confirmation:** Supabase → **Authentication** → **Sign In / Providers** → **Email**.
   Keep **Confirm email** ON for the real site. The default email template works now — no template edits needed.
   Note: Supabase's built-in email sender only sends a few emails per hour. For real use set your own SMTP in
   **Authentication** → **Emails** → **SMTP Settings**.
4. **Keys in `texttech-backend/.env`:** Supabase → **Project Settings** → **API Keys**. Copy:
   `SUPABASE_URL`, `SUPABASE_ANON_KEY` (anon / publishable) and `SUPABASE_SERVICE_ROLE_KEY` (service_role / secret).
   Both the old `eyJ...` keys and the new `sb_publishable_` / `sb_secret_` keys work.
5. **Only if your project is old (HS256 tokens):** Supabase → **Project Settings** → **JWT Keys**. If it shows a
   **Legacy JWT Secret** as the current key, copy it into `SUPABASE_JWT_SECRET=` in `.env`.
   (If you leave it empty the backend asks Supabase to check each token instead — slower, but it works.)
6. Check the setup: in `texttech-backend` run `uv run python scripts/check_supabase.py`. Fix anything marked `[FAIL]`.
7. Start both apps:
   - backend: `uv run uvicorn main:app --reload --port 8000`
   - frontend: `npm run dev`
8. Test: open `http://localhost:3000/register/` → create an account → open the email → click the link.
   You land on **/verify-email/**, see "Email verified. You are signed in" and are taken to **/account/**.
9. **Make yourself admin:** Supabase → **SQL Editor** → run (use your email):
   ```sql
   insert into public.user_roles (user_id, role)
   select id, 'admin' from auth.users where email = 'YOUR@EMAIL.COM'
   on conflict do nothing;
   ```
   Sign out and sign in again. You are now sent to **/admin/** and see the **Website Changes** tab.

---

## Part 1 — ClickUp: the "Website Change Requests" list (5 minutes)

(If you have not set up ClickUp at all yet, do Parts 1 and 2 of `CLICKUP_SETUP.md` first for the API token.)

1. ClickUp left sidebar → hover your Space `Website` → **+** → **List** → name it exactly `Website Change Requests` → **Create**.
2. Set its statuses: open the list → **•••** next to the list name → **Edit statuses** (older UI: **Task statuses**) → choose **Custom** and create, in this order:
   `TO DO`, `APPROVED FOR AI`, `AI WORKING`, `IN REVIEW`, `DEPLOYED`, `AI FAILED`.
   Spelling matters (capital letters don't). **Save**.
3. Get the list id: open the list; the browser address looks like `app.clickup.com/9012345/v/li/901100234567` → the last number is the list id.
   (Or run `uv run python scripts/clickup_discover.py` in the backend folder.)
4. Add to `texttech-backend/.env`:
   ```
   CLICKUP_API_TOKEN=pk_...            (already there if you did CLICKUP_SETUP.md)
   CLICKUP_CHANGE_LIST_ID=901100234567
   CLICKUP_CHANGE_TRIGGER_STATUS=approved for ai
   ```
5. Restart the backend → **/admin/ → Website Changes**. The red "ClickUp is not connected" bar is gone.
6. Test the ClickUp part alone: type a prompt → **1. Draft ticket** → **2. Create ClickUp ticket** (leave "Start the AI now" unticked).
   The ticket appears in ClickUp in **TO DO** with tags `website-change`, `from-prompt` and a `page-...` tag.

## Part 2 — Better drafts with Groq (2 minutes, optional but recommended)

1. Go to **console.groq.com** → **API Keys** → **Create API Key** → copy (it starts with `gsk_`).
2. In `texttech-backend/.env`:
   ```
   AI_PROVIDER=groq
   AI_API_KEY=your-groq-key
   AI_MODEL=openai/gpt-oss-120b
   ```
3. Restart the backend. **1. Draft ticket** now shows "(written by AI, edit freely)" and a structured ticket.
   Without a key you get a plain template draft — still works.

## Part 3 — Put both projects on GitHub and deploy

Follow **Steps 1 and 2** of `AI_PIPELINE_GUIDE.md` (GitHub repos `texttech-frontend` + `texttech-backend`, frontend on Vercel, backend on Railway).
The GitHub AI needs a **public** backend URL to report progress back, so the backend must be deployed (Railway) or exposed (e.g. a tunnel) for the full loop.

After deploying, update Supabase **Authentication → URL Configuration**: Site URL = your Vercel URL, and keep the
`https://YOUR-VERCEL-DOMAIN/**` redirect URL. Set `FRONTEND_URL` on Railway to the Vercel URL too.

## Part 4 — Connect ClickUp, backend and GitHub

1. **ClickUp webhook** (so approving in ClickUp starts the AI): in the backend folder run
   `uv run python scripts/clickup_register_webhook.py https://YOUR-BACKEND` (base address only, the script adds the path)
   → copy the printed secret into `CLICKUP_WEBHOOK_SECRET` (Railway → Variables). If you already made this webhook for the lead forms, skip — it covers all lists.
2. **GitHub token for the backend:** GitHub → profile picture → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token** →
   Repository access: **Only select repositories** → `texttech-frontend` → Permissions → Repository → **Contents: Read and write** → **Generate** → copy.
3. **Railway → backend service → Variables**, add:
   ```
   CLICKUP_CHANGE_LIST_ID=901100234567
   CLICKUP_CHANGE_TRIGGER_STATUS=approved for ai
   GITHUB_DISPATCH_TOKEN=github_pat_...
   GITHUB_FRONTEND_REPO=YOUR_GITHUB_USER/texttech-frontend
   CI_CALLBACK_SECRET=<long random string>
   AI_PROVIDER=groq
   AI_API_KEY=<groq key>
   AI_MODEL=openai/gpt-oss-120b
   ```
   Random string: `python -c "import secrets;print(secrets.token_urlsafe(40))"`
4. **GitHub → texttech-frontend → Settings:**
   - **Secrets and variables → Actions → Secrets → New repository secret:**
     `GROQ_API_KEY` = your Groq key; `BACKEND_CALLBACK_SECRET` = the same string as `CI_CALLBACK_SECRET`.
     (If you used Gemini before: open the secret `GEMINI_API_KEY` → **Remove secret**. Nothing uses it any more.)
   - **Secrets and variables → Actions → Variables → New repository variable:**
     `BACKEND_URL` = `https://YOUR-BACKEND` (no trailing slash). Optional: `GROQ_MODEL` (default `openai/gpt-oss-120b`).
     The old `AI_TOOL` variable is not used any more and can be deleted.
   - **Actions → General → Workflow permissions:** tick **Allow GitHub Actions to create and approve pull requests** → **Save**.
   - **Branches → Add branch protection rule** (or **Rulesets**) for `main`: **Require a pull request before merging** and **Require status checks to pass** → add the check **checks**.
5. Open `https://YOUR-SITE/admin/ → Website Changes`. No yellow "AI can't start" bar = everything is connected.

## Part 5 — Use it

1. **/admin/ → Website Changes** → choose the **Page** → type the change → **1. Draft ticket**.
2. Read the draft. Fix anything (it is exactly what the AI will read). Be specific: page, element, exact new text.
3. Either tick **Start the AI now** → **Create ticket & start AI**, or create it unticked and approve later with **Start AI** in the table (or by setting **APPROVED FOR AI** in ClickUp).
4. The table refreshes every 20 seconds: **AI WORKING** → **IN REVIEW** (the PR link is a comment on the ClickUp ticket).
5. Open the PR on GitHub → **Files changed** to see the diff → the Vercel bot comment has the **Preview** link → check the page.
6. Happy → **Merge pull request**. Vercel deploys, the ticket becomes **DEPLOYED**.
   Not happy → close the PR, edit the ticket in ClickUp, press **Retry AI** / set APPROVED FOR AI again.

## When something goes wrong

| What you see | Cause and fix |
|---|---|
| Red bar "ClickUp is not connected" | `CLICKUP_API_TOKEN` or `CLICKUP_CHANGE_LIST_ID` missing on the backend; restart after editing `.env`. |
| "ClickUp rejected the ticket" | Wrong token or list id. Backend log line starts with `ClickUp POST`: 401 = token, 404 = list id. |
| Ticket stays TO DO after "Start AI" | `GITHUB_DISPATCH_TOKEN` / `GITHUB_FRONTEND_REPO` wrong. The ClickUp ticket gets a comment "GitHub dispatch failed". |
| Ticket goes AI FAILED | Open the run link in the ticket comment (GitHub → Actions). Usually a missing or wrong `GROQ_API_KEY` secret, a Groq rate limit, or a vague ticket. |
| Status never changes to IN REVIEW | `BACKEND_URL` variable or `BACKEND_CALLBACK_SECRET` secret in GitHub doesn't match the backend. |
| "This touches protected code" | The request was about login/API/CI/secrets. The AI is not allowed there; make that change yourself. |

## What the AI may and may not change
Allowed: `src/` and `public/` (page text in `src/data/verified-pages.json`, styles, components).
Blocked (checked twice, before and after the AI runs): `src/app/api/**`, `src/lib/auth*`, `src/lib/bff.ts`, `src/app/admin/**`,
the login / register / verify-email / reset-password / forgot-password / account pages, the Website Changes panel itself, `.github/**`, `package.json`, lock files, env files.

## "GitHub refused to start the AI" (404 Not Found)
Open **/admin/ → Website Changes → Check GitHub**. It tests, in order: the token is set, `GITHUB_FRONTEND_REPO` is spelled `OWNER/REPO`, GitHub accepts the token, the token can see the repo, the token can write, and `.github/workflows/ai-change.yml` exists on the default branch. The first line marked ✗ tells you what to fix.
After fixing, press **Start AI** next to the ticket (or set the ticket to APPROVED FOR AI in ClickUp again).

### The AI run failed with "Permission denied ... exit code 126" on `scripts/check-ai-diff.sh`
The script was committed without the executable flag (Windows never sets it). The workflow now runs it as `bash scripts/check-ai-diff.sh`, which works either way.
To also fix the flag in git: `git update-index --chmod=+x scripts/check-ai-diff.sh`, commit, push.

### The AI run failed in "Run Groq editor"
Open the run → job **edit** → step **Run Groq editor**. The last red line says why:
- `Groq rejected the API key (HTTP 401)` → the `GROQ_API_KEY` secret is wrong or missing (repo → Settings → Secrets and variables → Actions → Secrets).
- `Groq rate limit` → the free Groq plan allows about 8,000 tokens per minute and 200,000 per day for `openai/gpt-oss-120b`. The editor waits and retries by itself; if the daily limit is used up, press **Retry AI** tomorrow or move to a paid plan (then add the variables `GROQ_TPM_LIMIT=0` and `AI_CONTEXT_CHARS=40000`).
- `The model could not produce a valid edit` → the ticket was too vague. Name the page and quote the exact current text, then press **Retry AI**.
- `Blocked` / `No change needed` → the ticket asked for something outside `src/` or the page already looks like that. The ClickUp ticket gets the reason.

### Backend log: `ClickUp PUT /task/... -> 400 ... Status does not exist (ITEM_114)`
Your ClickUp list does not have the status the website tried to set (for example AI WORKING). The backend now looks at the statuses the list really has and uses
the closest one (IN PROGRESS, COMPLETE, ...). Nothing breaks either way. For the full colour-coded flow, add the six statuses in
**list ••• → Edit statuses** (see Part 1).
