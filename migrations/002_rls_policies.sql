-- Migration 002: Row Level Security (RLS) Policies & Helper Functions
-- RLS is strictly enabled on every table. No user can escalate their own role.

CREATE OR REPLACE FUNCTION public.is_admin(check_user_id UUID)
RETURNS BOOLEAN
LANGUAGE SQL
STABLE
SECURITY DEFINER
SET search_path = public
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM public.user_roles
        WHERE user_id = check_user_id AND role = 'admin'
    );
$$;

-- Enable RLS on all tables
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.contact_enquiries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_enquiries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.product_waitlist_enquiries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.feedback_submissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.newsletter_subscribers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.blog_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.blog_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.blog_post_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.products ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.services ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.industries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.site_content ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_logs ENABLE ROW LEVEL SECURITY;

-- PROFILES: User reads & updates own profile (permitted fields only); Admin reads all
CREATE POLICY "profiles_select_own_or_admin" ON public.profiles
    FOR SELECT USING (auth.uid() = id OR public.is_admin(auth.uid()));

CREATE POLICY "profiles_insert_own" ON public.profiles
    FOR INSERT WITH CHECK (auth.uid() = id);

CREATE POLICY "profiles_update_own" ON public.profiles
    FOR UPDATE USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- USER ROLES: Users can read their own roles; only admins (or service role) can manage roles
CREATE POLICY "user_roles_select_own_or_admin" ON public.user_roles
    FOR SELECT USING (auth.uid() = user_id OR public.is_admin(auth.uid()));

CREATE POLICY "user_roles_admin_manage" ON public.user_roles
    FOR ALL USING (public.is_admin(auth.uid()))
    WITH CHECK (public.is_admin(auth.uid()));

-- CONTACT ENQUIRIES: Anyone can submit; users read only their own; admins read/update all
CREATE POLICY "contact_enquiries_public_insert" ON public.contact_enquiries
    FOR INSERT WITH CHECK (user_id IS NULL OR user_id = auth.uid());

CREATE POLICY "contact_enquiries_select_own_or_admin" ON public.contact_enquiries
    FOR SELECT USING ((user_id IS NOT NULL AND user_id = auth.uid()) OR public.is_admin(auth.uid()));

CREATE POLICY "contact_enquiries_admin_update" ON public.contact_enquiries
    FOR UPDATE USING (public.is_admin(auth.uid()))
    WITH CHECK (public.is_admin(auth.uid()));

-- PROJECT ENQUIRIES: Anyone can submit; users read only their own; admins read/update all
CREATE POLICY "project_enquiries_public_insert" ON public.project_enquiries
    FOR INSERT WITH CHECK (user_id IS NULL OR user_id = auth.uid());

CREATE POLICY "project_enquiries_select_own_or_admin" ON public.project_enquiries
    FOR SELECT USING ((user_id IS NOT NULL AND user_id = auth.uid()) OR public.is_admin(auth.uid()));

CREATE POLICY "project_enquiries_admin_update" ON public.project_enquiries
    FOR UPDATE USING (public.is_admin(auth.uid()))
    WITH CHECK (public.is_admin(auth.uid()));

-- PRODUCT WAITLIST: Anyone can submit; users read own; admins read all
CREATE POLICY "waitlist_public_insert" ON public.product_waitlist_enquiries
    FOR INSERT WITH CHECK (user_id IS NULL OR user_id = auth.uid());

CREATE POLICY "waitlist_select_own_or_admin" ON public.product_waitlist_enquiries
    FOR SELECT USING ((user_id IS NOT NULL AND user_id = auth.uid()) OR public.is_admin(auth.uid()));

-- FEEDBACK SUBMISSIONS: Public insert; admin read/update; public read only approved
CREATE POLICY "feedback_public_insert" ON public.feedback_submissions
    FOR INSERT WITH CHECK (user_id IS NULL OR user_id = auth.uid());

CREATE POLICY "feedback_select_approved_own_or_admin" ON public.feedback_submissions
    FOR SELECT USING (
        approved_for_display = TRUE
        OR (user_id IS NOT NULL AND user_id = auth.uid())
        OR public.is_admin(auth.uid())
    );

CREATE POLICY "feedback_admin_update" ON public.feedback_submissions
    FOR UPDATE USING (public.is_admin(auth.uid()));

-- NEWSLETTER SUBSCRIBERS: Public insert; admin read/manage
CREATE POLICY "newsletter_public_insert" ON public.newsletter_subscribers
    FOR INSERT WITH CHECK (TRUE);

CREATE POLICY "newsletter_admin_select" ON public.newsletter_subscribers
    FOR SELECT USING (public.is_admin(auth.uid()));

CREATE POLICY "newsletter_admin_update" ON public.newsletter_subscribers
    FOR UPDATE USING (public.is_admin(auth.uid()));

-- PUBLIC CATALOG & BLOG TABLES: Public read published content; admin write
CREATE POLICY "blog_categories_public_read" ON public.blog_categories
    FOR SELECT USING (TRUE);
CREATE POLICY "blog_categories_admin_write" ON public.blog_categories
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

CREATE POLICY "blog_posts_public_read" ON public.blog_posts
    FOR SELECT USING (is_published = TRUE OR public.is_admin(auth.uid()));
CREATE POLICY "blog_posts_admin_write" ON public.blog_posts
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

CREATE POLICY "blog_post_categories_public_read" ON public.blog_post_categories
    FOR SELECT USING (TRUE);
CREATE POLICY "blog_post_categories_admin_write" ON public.blog_post_categories
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

CREATE POLICY "products_public_read" ON public.products
    FOR SELECT USING (TRUE);
CREATE POLICY "products_admin_write" ON public.products
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

CREATE POLICY "services_public_read" ON public.services
    FOR SELECT USING (TRUE);
CREATE POLICY "services_admin_write" ON public.services
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

CREATE POLICY "industries_public_read" ON public.industries
    FOR SELECT USING (TRUE);
CREATE POLICY "industries_admin_write" ON public.industries
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

CREATE POLICY "site_content_public_read" ON public.site_content
    FOR SELECT USING (TRUE);
CREATE POLICY "site_content_admin_write" ON public.site_content
    FOR ALL USING (public.is_admin(auth.uid())) WITH CHECK (public.is_admin(auth.uid()));

-- EMAIL LOGS: Admin only
CREATE POLICY "email_logs_admin_only" ON public.email_logs
    FOR SELECT USING (public.is_admin(auth.uid()));
