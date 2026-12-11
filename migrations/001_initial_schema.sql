-- Migration 001: Normalized PostgreSQL Schema for Text Tech Ai innovations
-- Compatible with Supabase PostgreSQL (auth.users identity source)

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. User Profiles (1-to-1 with auth.users)
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    full_name TEXT NOT NULL CHECK (char_length(full_name) BETWEEN 2 AND 120),
    email TEXT NOT NULL UNIQUE,
    company_name TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_profiles_email ON public.profiles(email);

-- 2. User Roles (Strict RBAC - never editable by regular users)
CREATE TABLE IF NOT EXISTS public.user_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'admin')) DEFAULT 'user',
    granted_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, role)
);

CREATE INDEX IF NOT EXISTS idx_user_roles_user_id ON public.user_roles(user_id);

-- 3. Contact Enquiries
CREATE TABLE IF NOT EXISTS public.contact_enquiries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    full_name TEXT NOT NULL CHECK (char_length(full_name) BETWEEN 2 AND 120),
    business TEXT DEFAULT '',
    service TEXT NOT NULL,
    message TEXT NOT NULL CHECK (char_length(message) >= 5),
    phone TEXT NOT NULL,
    email TEXT DEFAULT '',
    source_page TEXT DEFAULT '/contact/',
    status TEXT NOT NULL CHECK (status IN ('new', 'reviewed', 'replied', 'archived')) DEFAULT 'new',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_contact_enquiries_user_id ON public.contact_enquiries(user_id);
CREATE INDEX IF NOT EXISTS idx_contact_enquiries_status ON public.contact_enquiries(status);
CREATE INDEX IF NOT EXISTS idx_contact_enquiries_created_at ON public.contact_enquiries(created_at DESC);

-- 4. Project Enquiries (/start-a-project/)
CREATE TABLE IF NOT EXISTS public.project_enquiries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    enquiry_type TEXT NOT NULL,
    services TEXT[] NOT NULL DEFAULT '{}',
    order_ref TEXT DEFAULT '',
    project_details TEXT NOT NULL CHECK (char_length(project_details) >= 10),
    budget TEXT DEFAULT '',
    timeline TEXT DEFAULT '',
    files_link TEXT DEFAULT '',
    full_name TEXT NOT NULL CHECK (char_length(full_name) BETWEEN 2 AND 120),
    business TEXT DEFAULT '',
    phone TEXT NOT NULL,
    email TEXT DEFAULT '',
    city TEXT DEFAULT '',
    contact_pref TEXT NOT NULL DEFAULT 'WhatsApp',
    consent_accepted BOOLEAN NOT NULL DEFAULT TRUE,
    status TEXT NOT NULL CHECK (status IN ('new', 'qualified', 'quoted', 'archived')) DEFAULT 'new',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_project_enquiries_user_id ON public.project_enquiries(user_id);
CREATE INDEX IF NOT EXISTS idx_project_enquiries_status ON public.project_enquiries(status);
CREATE INDEX IF NOT EXISTS idx_project_enquiries_created_at ON public.project_enquiries(created_at DESC);

-- 5. Product Early Access / Beta Requests (AN1 CRM, Twinly, PetroA, MartBook)
CREATE TABLE IF NOT EXISTS public.product_waitlist_enquiries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    product_slug TEXT NOT NULL,
    full_name TEXT NOT NULL,
    business TEXT DEFAULT '',
    email TEXT NOT NULL,
    phone TEXT DEFAULT '',
    lead_tracking TEXT DEFAULT '',
    team_size TEXT DEFAULT '',
    use_case TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_product_waitlist_product_slug ON public.product_waitlist_enquiries(product_slug);

-- 6. Client Feedback Submissions (/feedback/)
CREATE TABLE IF NOT EXISTS public.feedback_submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    full_name TEXT NOT NULL,
    business TEXT DEFAULT '',
    website TEXT DEFAULT '',
    service TEXT NOT NULL,
    rating TEXT NOT NULL,
    feedback TEXT NOT NULL,
    publish_ok TEXT NOT NULL,
    email TEXT NOT NULL,
    approved_for_display BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 7. Newsletter Subscribers
CREATE TABLE IF NOT EXISTS public.newsletter_subscribers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT NOT NULL UNIQUE,
    first_name TEXT DEFAULT '',
    status TEXT NOT NULL CHECK (status IN ('pending', 'confirmed', 'unsubscribed')) DEFAULT 'pending',
    confirmation_token UUID NOT NULL DEFAULT gen_random_uuid(),
    unsubscribe_token UUID NOT NULL DEFAULT gen_random_uuid(),
    confirmed_at TIMESTAMPTZ,
    unsubscribed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_newsletter_email ON public.newsletter_subscribers(email);
CREATE INDEX IF NOT EXISTS idx_newsletter_confirm_token ON public.newsletter_subscribers(confirmation_token);
CREATE INDEX IF NOT EXISTS idx_newsletter_unsub_token ON public.newsletter_subscribers(unsubscribe_token);

-- 8. Blog Categories & Posts
CREATE TABLE IF NOT EXISTS public.blog_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.blog_posts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    h1 TEXT NOT NULL,
    excerpt TEXT NOT NULL,
    meta_description TEXT NOT NULL,
    cover_image TEXT DEFAULT '',
    cover_alt TEXT DEFAULT '',
    read_time TEXT NOT NULL DEFAULT '5 min read',
    author_name TEXT NOT NULL DEFAULT 'Text Tech Ai innovations',
    body_html TEXT NOT NULL,
    is_featured BOOLEAN NOT NULL DEFAULT FALSE,
    is_published BOOLEAN NOT NULL DEFAULT TRUE,
    published_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_blog_posts_slug ON public.blog_posts(slug);
CREATE INDEX IF NOT EXISTS idx_blog_posts_published_at ON public.blog_posts(published_at DESC);

CREATE TABLE IF NOT EXISTS public.blog_post_categories (
    post_id UUID NOT NULL REFERENCES public.blog_posts(id) ON DELETE CASCADE,
    category_id UUID NOT NULL REFERENCES public.blog_categories(id) ON DELETE CASCADE,
    PRIMARY KEY (post_id, category_id)
);

-- 9. Products, Services, Industries & Site Content
CREATE TABLE IF NOT EXISTS public.products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category_label TEXT NOT NULL,
    tagline TEXT DEFAULT '',
    summary TEXT NOT NULL,
    status_badges TEXT[] NOT NULL DEFAULT '{}',
    features JSONB NOT NULL DEFAULT '[]'::jsonb,
    image_url TEXT DEFAULT '',
    sort_order INT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.services (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    number_label TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    bullet_points TEXT[] NOT NULL DEFAULT '{}',
    cta_label TEXT NOT NULL,
    cta_href TEXT NOT NULL,
    sort_order INT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.industries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    audience TEXT DEFAULT '',
    challenges TEXT[] NOT NULL DEFAULT '{}',
    solutions TEXT[] NOT NULL DEFAULT '{}',
    tags TEXT[] NOT NULL DEFAULT '{}',
    sort_order INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS public.site_content (
    key TEXT PRIMARY KEY,
    value JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 10. Outgoing SMTP Email Logs
CREATE TABLE IF NOT EXISTS public.email_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    recipient_email TEXT NOT NULL,
    subject TEXT NOT NULL,
    template_name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('sent', 'failed', 'queued')) DEFAULT 'queued',
    error_message TEXT DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Automatic updated_at trigger
CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_profiles_updated_at ON public.profiles;
CREATE TRIGGER trg_profiles_updated_at BEFORE UPDATE ON public.profiles FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_contact_updated_at ON public.contact_enquiries;
CREATE TRIGGER trg_contact_updated_at BEFORE UPDATE ON public.contact_enquiries FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_project_updated_at ON public.project_enquiries;
CREATE TRIGGER trg_project_updated_at BEFORE UPDATE ON public.project_enquiries FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_newsletter_updated_at ON public.newsletter_subscribers;
CREATE TRIGGER trg_newsletter_updated_at BEFORE UPDATE ON public.newsletter_subscribers FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_blog_posts_updated_at ON public.blog_posts;
CREATE TRIGGER trg_blog_posts_updated_at BEFORE UPDATE ON public.blog_posts FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
