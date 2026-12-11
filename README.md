# Text Tech Ai innovations — Backend API (`texttech-backend`)

Standalone FastAPI backend for **Text Tech Ai innovations**, built with Python 3.11+, FastAPI, Pydantic v2, Supabase Auth (JWT/JWKS verification + HttpOnly cookies), Supabase PostgreSQL with Row-Level Security (RLS), and SMTP-only email delivery.

## Key Capabilities

- **Supabase Auth & JWKS Verification**: Verifies access tokens strictly using asymmetric public keys (`RS256` / `ES256` / `EdDSA`) from `SUPABASE_JWKS_URL`, validates expiry, issuer, and audience, and enforces verified email status.
- **Role-Based Access Control (RBAC)**: Differentiates standard authenticated users (`user`) from administrators (`admin`) backed by the `public.user_roles` table and RLS helper `public.is_admin(uuid)`.
- **HttpOnly Cookie + CSRF Protection**: Sets `tt_access_token` (`HttpOnly`), `tt_refresh_token` (`HttpOnly`), and `tt_csrf_token` cookies while enforcing double-submit CSRF checks and strict origin validation on state-changing cookie requests.
- **SMTP-Only Email Delivery**: Sends contact notifications, project confirmations, newsletter double opt-in verification emails, and waitlist alerts purely via `aiosmtplib` over your configured SMTP server.
- **Verified Company Catalog & Blog**: Serves all services, 5 software products (`PetroA`, `Twinly`, `Extracto`, `AN1 CRM`, `MartBook Ledger`), 8 industries, 7 verified articles, and the grounded Text Tech Genie Q&A service.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase project credentials and SMTP server details
uvicorn main:app --reload --port 8000
```

## Database Setup (Supabase)

Run the three SQL migrations inside your Supabase SQL Editor (in order):

1. `migrations/001_initial_schema.sql`
2. `migrations/002_rls_policies.sql`
3. `migrations/003_seed_verified_content.sql`

To grant administrator access to an account, insert a row into `public.user_roles`:

```sql
INSERT INTO public.user_roles (user_id, role) VALUES ('<USER_UUID>', 'admin');
```

## Running Tests

```bash
pytest -v
```

## Deployment (Railway / Render / Docker)

The repository includes `Dockerfile` and `railway.json`. Build and run via:

```bash
docker build -t texttech-backend .
docker run -p 8000:8000 --env-file .env texttech-backend
```
