-- Migration 005: table privileges for the Supabase Data API roles.
-- Run in Supabase -> SQL Editor AFTER 001, 002, 003 and 004.
--
-- Why: tables created with plain SQL are not always reachable through the Data API (PostgREST).
-- When the privileges are missing the backend gets "permission denied for table ..." (code 42501)
-- and registration / forms fail with HTTP 502. Row Level Security (migration 002) still decides
-- which rows each user may see, these grants only let the roles reach the tables at all.

GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;

-- The backend uses the service_role key for writes and server-side reads.
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO service_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO service_role;

-- Signed-in users and visitors: only what the RLS policies in 002 describe.
GRANT SELECT, INSERT, UPDATE ON public.profiles TO authenticated;
GRANT SELECT ON public.user_roles TO authenticated;
GRANT SELECT, INSERT ON public.contact_enquiries, public.project_enquiries,
      public.product_waitlist_enquiries, public.feedback_submissions TO anon, authenticated;
GRANT INSERT ON public.newsletter_subscribers TO anon, authenticated;
GRANT SELECT ON public.blog_categories, public.blog_posts, public.blog_post_categories,
      public.products, public.services, public.industries, public.site_content TO anon, authenticated;

-- Future tables created in the SQL editor get the same service_role access automatically.
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO service_role;
