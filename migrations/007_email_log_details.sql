-- Email log details: which provider delivered each email, whether the fallback was used, and every attempt.
-- Safe to run more than once. Run it in Supabase > SQL Editor.
-- The backend keeps working (with the older columns only) until this is applied.

ALTER TABLE public.email_logs
    ADD COLUMN IF NOT EXISTS provider      TEXT    NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS fallback_used BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS attempts      JSONB   NOT NULL DEFAULT '[]'::jsonb;

CREATE INDEX IF NOT EXISTS idx_email_logs_created_at ON public.email_logs (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_email_logs_status     ON public.email_logs (status);

-- make Supabase's API see the new columns immediately
NOTIFY pgrst, 'reload schema';
