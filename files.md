# `texttech-backend` — Plain-English File Guide

Every file in `texttech-backend` is explained below so anyone on the team can understand what each file is responsible for.

## Root Files

- **`main.py`**: Entry point used to launch the backend web server locally with Uvicorn on port 8000.
- **`pyproject.toml`**: Python project metadata, dependency list, and Pytest settings.
- **`requirements.txt`**: Exact list of Python packages needed to install and run the backend.
- **`.env.example`**: Safe template showing every environment variable (Supabase keys, SMTP server credentials, frontend URL, and AI settings) without containing any real secrets.
- **`.gitignore`**: Keeps virtual environments, `.env` secrets, compiled Python bytecode, and test caches out of Git.
- **`Dockerfile`**: Recipe for packaging the FastAPI backend into a lightweight container for Railway, Render, Fly.io, or Cloud Run.
- **`railway.json`**: Deployment configuration telling Railway how to run the container and monitor `/health`.
- **`README.md`**: Quick-start instructions for setting up the database, configuring SMTP, running tests, and deploying.
- **`files.md`**: This plain-English guide to every file in the backend repository.
- **`functions.md`**: Plain-English explanation of every backend function and route handler.

## Database Migrations (`migrations/`)

- **`migrations/001_initial_schema.sql`**: Creates all PostgreSQL tables (`profiles`, `user_roles`, `contact_enquiries`, `project_enquiries`, `product_waitlist_enquiries`, `feedback_submissions`, `newsletter_subscribers`, `blog_categories`, `blog_posts`, `blog_post_categories`, `products`, `services`, `industries`, `site_content`, and `email_logs`), indexes, and automatic timestamp triggers.
- **`migrations/002_rls_policies.sql`**: Turns on PostgreSQL Row-Level Security (RLS) on every table and defines who can read or modify each record (`user` vs `admin` vs public read-only content).
- **`migrations/003_seed_verified_content.sql`**: Populates the database with verified services, products, industries, blog categories, and all seven articles from Text Tech Ai innovations.

## Application Core (`app/core/`)

- **`app/core/__init__.py`**: Marks `app/core` as a Python module package.
- **`app/core/config.py`**: Loads and validates all server configuration values from environment variables cleanly using Pydantic Settings.
- **`app/core/security.py`**: Verifies incoming Supabase JWT login tokens against Supabase's public JWKS keys to guarantee users are authentic and their tokens have not expired or been tampered with.
- **`app/core/cookies.py`**: Creates and clears secure `HttpOnly` login cookies and readable CSRF protection cookies so authentication tokens stay safe from browser JavaScript access.
- **`app/core/csrf.py`**: Protects cookie-authenticated POST/PATCH/DELETE requests from cross-site request forgery attacks by checking the request origin and matching CSRF tokens.

## Domain Models & Request Schemas (`app/models/`, `app/schemas/`)

- **`app/models/__init__.py`**: Marks `app/models` as a Python package.
- **`app/models/domain.py`**: Lightweight typed domain structures mirroring database records.
- **`app/schemas/__init__.py`**: Marks `app/schemas` as a Python package.
- **`app/schemas/auth.py`**: Defines validation rules for signup, login, password reset, email verification, and profile updates.
- **`app/schemas/enquiries.py`**: Defines validation rules (plus anti-spam honeypot fields) for contact messages, project scope requests, product waitlists, and client feedback.
- **`app/schemas/newsletter.py`**: Defines request and status response shapes for double opt-in newsletter signups.
- **`app/schemas/content.py`**: Shapes public API responses for blog posts, categories, services, products, and industries.
- **`app/schemas/genie.py`**: Defines request and response fields for the Text Tech Genie Q&A widget.
- **`app/schemas/admin.py`**: Defines validation schemas for administrator edits (updating enquiry statuses, creating blog articles, and editing service or product listings).

## Database Access (`app/database/`)

- **`app/database/__init__.py`**: Marks `app/database` as a Python package.
- **`app/database/client.py`**: Reusable async HTTP client that sends queries, inserts, updates, and upserts to Supabase PostgreSQL over PostgREST using either the logged-in user's token (for strict RLS) or service role permissions.
- **`app/database/seed_data.py`**: Stores verified fallback articles extracted from the live Text Tech Ai innovations site for offline unit tests and fallback resilience.
- **`app/database/repositories.py`**: High-level data repository combining Supabase reads/writes with an isolated in-memory test store so every feature can also be unit-tested offline.

## Business Services (`app/services/`)

- **`app/services/__init__.py`**: Marks `app/services` as a Python package.
- **`app/services/email_templates.py`**: Builds branded plain-text and HTML email notifications with safe HTML escaping.
- **`app/services/smtp_service.py`**: Connects directly to your configured SMTP server using `aiosmtplib` to deliver contact alerts, project receipts, and newsletter confirmation links. Uses SMTP exclusively.
- **`app/services/supabase_service.py`**: Wraps Supabase Auth REST API endpoints for user signup, password login, token refresh, logout, OTP verification, and password recovery.
- **`app/services/genie_service.py`**: Powers Text Tech Genie by matching visitor questions against verified company facts first, with optional Gemini API fallback using strict brand guardrails.

## HTTP Routes & App Factory (`app/api/`, `app/app.py`)

- **`app/app.py`**: Builds the FastAPI application, configures CORS rules for the frontend domain, attaches `/health`, and mounts all `/api/v1` routes.
- **`app/api/__init__.py`**: Marks `app/api` as a Python package.
- **`app/api/deps.py`**: Shared FastAPI request dependencies that check logins, enforce email verification, and block non-admins from admin routes.
- **`app/api/v1/__init__.py`**: Marks `app/api/v1` as a Python package.
- **`app/api/v1/router.py`**: Combines every v1 sub-router under `/api/v1`.
- **`app/api/v1/auth.py`**: User authentication, session refresh, email verification, password reset, profile updates, and personal enquiry history endpoints.
- **`app/api/v1/contact.py`**: Handles `/contact/` form submissions and sends SMTP alerts to administrators.
- **`app/api/v1/projects.py`**: Handles `/start-a-project/` quotes and product waitlist requests with SMTP acknowledgements.
- **`app/api/v1/newsletter.py`**: Implements newsletter signup, email link confirmation, and unsubscribe actions.
- **`app/api/v1/blog.py`**: Serves searchable, category-filtered blog articles and detailed article views.
- **`app/api/v1/catalog.py`**: Serves public lists of services, products (with `/products/petroos` redirecting to `petroa`), and industries.
- **`app/api/v1/feedback.py`**: Saves client feedback submissions and forwards notifications via SMTP.
- **`app/api/v1/genie.py`**: Exposes the `/api/v1/genie/chat` endpoint for the floating assistant widget.
- **`app/api/v1/admin.py`**: Protected administrator dashboard APIs for managing enquiries, newsletter subscribers, users, roles, catalog entries, blog posts, and SMTP email logs.

## Automated Tests (`tests/`)

- **`tests/__init__.py`**: Marks `tests` as a Python package.
- **`tests/conftest.py`**: Test fixtures resetting the in-memory store and providing mock user, admin, and SMTP helpers.
- **`tests/test_health_and_docs.py`**: Verifies `/health` and OpenAPI `/openapi.json` schema generation.
- **`tests/test_jwt_and_security.py`**: Verifies missing tokens and weak `HS256` forged JWTs are rejected.
- **`tests/test_auth_flows.py`**: Tests registration, login `HttpOnly` cookie creation, and authenticated profile updates.
- **`tests/test_enquiries_and_smtp.py`**: Tests contact, project, waitlist, and feedback forms alongside mocked SMTP sends.
- **`tests/test_newsletter_and_content.py`**: Tests double opt-in newsletter confirm/unsubscribe flows, catalog routes, blog search, and Text Tech Genie replies.
- **`tests/test_admin_rbac.py`**: Confirms standard users receive `403 Forbidden` on admin routes while admins can inspect overview stats and publish blog posts.
