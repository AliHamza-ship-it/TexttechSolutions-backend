# `texttech-backend` — Plain-English Function Guide

This document explains what every key function and method in `texttech-backend` does in simple, non-technical language.

## Configuration & Security (`app/core/`)

- **`Settings.is_production` (`app/core/config.py`)**: Checks whether the server is running in live production mode so security cookies can turn on strict HTTPS enforcement.
- **`Settings.resolved_jwks_url` & `resolved_jwt_issuer` (`app/core/config.py`)**: Builds the exact Supabase public key and token issuer URLs automatically from `SUPABASE_URL`.
- **`Settings.allowed_origins` (`app/core/config.py`)**: Splits `FRONTEND_URL` into a clean list of approved website origins allowed to call the API.
- **`get_settings()` (`app/core/config.py`)**: Cached helper returning the active settings object without re-reading `.env` on every request.
- **`SupabaseJWTVerifier._get_jwk_client()` (`app/core/security.py`)**: Fetches and caches Supabase's public verification keys, refreshing them hourly.
- **`SupabaseJWTVerifier.verify_access_token()` (`app/core/security.py`)**: Decodes a user's JWT login token, verifies its cryptographic signature, checks expiration and issuer, rejects insecure algorithms (`HS256`), and returns the authenticated user's ID, email, and role.
- **`set_auth_cookies()` & `clear_auth_cookies()` (`app/core/cookies.py`)**: Attaches secure `HttpOnly` access/refresh cookies plus a readable CSRF cookie on login, and deletes them all on sign-out.
- **`verify_csrf_if_cookie_auth()` (`app/core/csrf.py`)**: Stops cross-site forged requests by comparing the `X-CSRF-Token` request header against the `tt_csrf_token` cookie and verifying the browser origin.

## Request Guards (`app/api/deps.py`)

- **`extract_access_token()`**: Looks for an authentication token first in the `Authorization: Bearer ...` header, and otherwise falls back to the `tt_access_token` cookie.
- **`get_current_user()`**: Requires a valid login token, verifies CSRF rules, looks up the user's profile and role, and rejects unauthenticated callers with HTTP 401.
- **`get_optional_user()`**: Checks if a visitor happens to be logged in (for example, to link their enquiry to their account) without blocking guest visitors.
- **`get_current_admin()`**: Ensures the signed-in account holds the `admin` role in `user_roles`; otherwise rejects the request with HTTP 403.

## Database & Repository (`app/database/`)

- **`SupabaseRestClient.select / insert / update / upsert` (`app/database/client.py`)**: Executes authenticated PostgreSQL operations against Supabase's REST API, forwarding the user's JWT when Row-Level Security should apply.
- **`ContentRepository.upsert_profile()` & `get_profile_and_role()` (`app/database/repositories.py`)**: Keeps a user's `profiles` row in sync with Supabase Auth and checks whether they have an `admin` role.
- **`ContentRepository.update_own_profile()` (`app/database/repositories.py`)**: Updates a user's full name, company name, or phone number while respecting user-level database ownership.
- **`ContentRepository.create_contact_enquiry / create_project_enquiry / create_waitlist_request / create_feedback()` (`app/database/repositories.py`)**: Validates and saves visitor form submissions to PostgreSQL (or the local test store during unit tests).
- **`ContentRepository.list_user_enquiries()` (`app/database/repositories.py`)**: Retrieves a logged-in customer's own previously submitted contact and project enquiries.
- **`ContentRepository.subscribe_newsletter / confirm_newsletter / unsubscribe_newsletter()` (`app/database/repositories.py`)**: Manages pending, confirmed, and unsubscribed states along with secure confirmation and unsubscribe tokens.
- **`ContentRepository.log_email()` (`app/database/repositories.py`)**: Records whether outgoing SMTP emails succeeded, were skipped in dev mode, or failed.
- **`ContentRepository.list_services / list_products / get_product / list_industries()` (`app/database/repositories.py`)**: Returns verified company offerings, resolving the legacy `petroos` alias directly to `petroa`.
- **`ContentRepository.list_blog()` & `get_blog_post()` (`app/database/repositories.py`)**: Filters published articles by category slug or search text and returns full article prose alongside related posts.
- **`ContentRepository.admin_*` methods (`app/database/repositories.py`)**: Allow administrators to review all enquiries, change enquiry statuses, inspect subscribers, view users, promote roles, publish blog posts, edit service/product descriptions, and view SMTP delivery logs.

## External Services (`app/services/`)

- **`render_email_template()` (`app/services/email_templates.py`)**: Produces clean plain-text and HTML email layouts using escaped user input and optional primary action buttons.
- **`SMTPEmailService.send_email()` (`app/services/smtp_service.py`)**: Connects to the configured SMTP server via TLS/SSL using `aiosmtplib` and delivers messages without relying on any third-party proprietary email SDK.
- **`SMTPEmailService.send_contact_notification / send_project_notification / send_newsletter_confirmation / send_newsletter_confirmed_notice()` (`app/services/smtp_service.py`)**: Formats and sends specific operational and user confirmation emails over SMTP.
- **`SupabaseAuthClient.sign_up / sign_in_with_password / refresh_session / sign_out / send_password_reset / update_password / verify_otp_token_hash / get_user_by_token()` (`app/services/supabase_service.py`)**: Calls Supabase Auth endpoints cleanly to manage accounts, enforce email confirmation before login, refresh tokens, and complete password resets.
- **`answer_genie_question()` (`app/services/genie_service.py`)**: Answers Text Tech Genie questions deterministically from verified company knowledge base entries, optionally calling Gemini with safe HTML escaping when `AI_PROVIDER=gemini` is enabled.

## API Endpoints (`app/api/v1/` & `app/app.py`)

- **`create_app()` (`app/app.py`)**: Configures FastAPI, CORS, `/health`, and the `/api/v1` router.
- **`register / login / logout / refresh_session / get_me / update_me / get_my_enquiries / forgot_password / reset_password / verify_email` (`app/api/v1/auth.py`)**: Handles every account lifecycle action and issues/clears `HttpOnly` cookies.
- **`submit_contact_enquiry` (`app/api/v1/contact.py`)**: Saves contact messages (filtering honeypot bots) and dispatches SMTP alerts.
- **`submit_project_enquiry` & `submit_product_waitlist` (`app/api/v1/projects.py`)**: Records project briefs and early-access requests and notifies admins (plus optional client receipt) via SMTP.
- **`subscribe_newsletter / confirm_newsletter / unsubscribe_newsletter` (`app/api/v1/newsletter.py`)**: Executes double opt-in newsletter subscription links end-to-end.
- **`list_blog_posts` & `get_blog_post` (`app/api/v1/blog.py`)**: Public endpoints powering blog filtering, search, and reader pages.
- **`list_services / list_products / get_product / list_industries` (`app/api/v1/catalog.py`)**: Public endpoints serving verified catalog offerings.
- **`submit_feedback` (`app/api/v1/feedback.py`)**: Saves client reviews and permission preferences and sends an SMTP notice.
- **`chat_with_genie` (`app/api/v1/genie.py`)**: Returns grounded answers, suggestion chips, and WhatsApp prompt flags for the floating chat assistant.
- **`get_admin_overview / list_all_enquiries / update_enquiry_status / list_subscribers / list_users / update_user_role / create_blog_post / update_product / update_service / list_email_logs` (`app/api/v1/admin.py`)**: Administrator-only operations protected by RBAC verification.
