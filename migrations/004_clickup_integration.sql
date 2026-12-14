-- Migration 004: link website records to ClickUp tasks
-- Run in Supabase -> SQL Editor after 001, 002 and 003.

ALTER TABLE public.contact_enquiries          ADD COLUMN IF NOT EXISTS clickup_task_id TEXT, ADD COLUMN IF NOT EXISTS clickup_task_url TEXT;
ALTER TABLE public.project_enquiries          ADD COLUMN IF NOT EXISTS clickup_task_id TEXT, ADD COLUMN IF NOT EXISTS clickup_task_url TEXT;
ALTER TABLE public.product_waitlist_enquiries ADD COLUMN IF NOT EXISTS clickup_task_id TEXT, ADD COLUMN IF NOT EXISTS clickup_task_url TEXT;
ALTER TABLE public.feedback_submissions       ADD COLUMN IF NOT EXISTS clickup_task_id TEXT, ADD COLUMN IF NOT EXISTS clickup_task_url TEXT;
ALTER TABLE public.profiles                   ADD COLUMN IF NOT EXISTS clickup_task_id TEXT, ADD COLUMN IF NOT EXISTS clickup_task_url TEXT;

CREATE INDEX IF NOT EXISTS idx_contact_clickup ON public.contact_enquiries(clickup_task_id);
CREATE INDEX IF NOT EXISTS idx_project_clickup ON public.project_enquiries(clickup_task_id);
