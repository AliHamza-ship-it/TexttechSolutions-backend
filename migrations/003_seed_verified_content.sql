-- Migration 003: Verified Content Seed Data from texttechsolutions.com
-- Contains only verified company services, products, industries, categories, and articles.

INSERT INTO public.blog_categories (slug, name, description) VALUES ('ai-automation', 'AI Automation', 'Practical WhatsApp automation, chatbots, voicebots, and workflow guides.') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description;
INSERT INTO public.blog_categories (slug, name, description) VALUES ('websites-software', 'Websites & Software', 'Business websites, web development pricing, and custom software engineering.') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description;
INSERT INTO public.blog_categories (slug, name, description) VALUES ('language-ai-nlp', 'Language AI & NLP', 'Sindhi, Urdu, Punjabi, Saraiki, and Dhatki corpus cleaning, tokenizers, and NLP research.') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description;
INSERT INTO public.blog_categories (slug, name, description) VALUES ('business-optimization', 'Business Optimization', 'Operational systems, fuel station management, and margin protection.') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description;
INSERT INTO public.blog_categories (slug, name, description) VALUES ('case-studies-updates', 'Case Studies & Updates', 'Project case studies and company updates from Text Tech Ai innovations.') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description;
INSERT INTO public.blog_categories (slug, name, description) VALUES ('sustainability', 'Sustainability', 'Digital efficiency and sustainable operational workflows.') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description;

INSERT INTO public.services (slug, number_label, title, summary, bullet_points, cta_label, cta_href, sort_order) VALUES ('websites', '01', 'Digital Business Solutions', 'Build a stronger digital presence with professional websites and digital experiences designed around your customers and business goals.', ARRAY['Business websites', 'Landing pages', 'Online catalogues', 'Service and portfolio websites', 'Responsive web applications', 'Basic technical SEO and search visibility setup']::TEXT[], 'Build Your Website', '/services/#websites', 1) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary, bullet_points = EXCLUDED.bullet_points;
INSERT INTO public.services (slug, number_label, title, summary, bullet_points, cta_label, cta_href, sort_order) VALUES ('automation', '02', 'AI & Business Automation', 'Reduce repetitive work, streamline customer communication, and connect everyday business processes with useful automation.', ARRAY['AI-powered chatbots', 'Voicebots and voice-based assistants', 'WhatsApp automation', 'Customer enquiry and lead-capture workflows', 'Appointment and notification workflows', 'Custom business process automation']::TEXT[], 'Explore Automation', '/services/#automation', 2) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary, bullet_points = EXCLUDED.bullet_points;
INSERT INTO public.services (slug, number_label, title, summary, bullet_points, cta_label, cta_href, sort_order) VALUES ('language-ai', '03', 'Language AI & NLP', 'Build and evaluate language technologies for multilingual and under-resourced language environments, with a focus on Dhatki, Sindhi, Urdu, Punjabi and Saraiki.', ARRAY['Local-language datasets and corpora', 'Data annotation and quality control', 'NLP tools and language resources', 'Language-model training and fine-tuning', 'Model evaluation and benchmarking', 'Multilingual text processing', 'Language-specific AI development']::TEXT[], 'Explore Language AI', '/language-ai/', 3) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary, bullet_points = EXCLUDED.bullet_points;
INSERT INTO public.services (slug, number_label, title, summary, bullet_points, cta_label, cta_href, sort_order) VALUES ('software', '04', 'Custom Software & Business Optimization', 'When existing tools do not fit your workflow, we design practical software and technology solutions around the way your business operates.', ARRAY['Internal business software', 'Reporting and management dashboards', 'Workflow analysis and optimization', 'Custom operational systems', 'Database-backed applications', 'SaaS product development and integrations']::TEXT[], 'Discuss Your Requirements', '/services/#software', 4) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary, bullet_points = EXCLUDED.bullet_points;

INSERT INTO public.products (slug, name, category_label, tagline, summary, status_badges, features, image_url, sort_order) VALUES ('petroa', 'PetroA', 'Petrol station management', 'One system for running a fuel station.', 'Fuel station operations software for sales, stock, shift meter readings, customer credit and expenses — with a live browser demo.', ARRAY['Live demo', 'In development']::TEXT[], '["Shift opening and closing nozzle meter readings", "Customer credit (Udhar), recoveries and daily expenses", "Tank dips checked against book stock", "Shift summary, sales and receivable reports"]'::jsonb, '/images/petroa-live-demo.webp', 1) ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, summary = EXCLUDED.summary, status_badges = EXCLUDED.status_badges, features = EXCLUDED.features;
INSERT INTO public.products (slug, name, category_label, tagline, summary, status_badges, features, image_url, sort_order) VALUES ('twinly', 'Twinly', 'Application writing assistant', 'Your facts. Your voice. Never invented.', 'A desktop Chrome extension that drafts personalised answers to application questions from your own CV and profile, right inside supported web forms.', ARRAY['Private beta']::TEXT[], '["CV-based answer drafting", "Inline grey ghost-text suggestions", "Tab to accept and Esc to discard", "Explicit placeholders when information is missing"]'::jsonb, '/images/twinly-mark.png', 2) ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, summary = EXCLUDED.summary, status_badges = EXCLUDED.status_badges, features = EXCLUDED.features;
INSERT INTO public.products (slug, name, category_label, tagline, summary, status_badges, features, image_url, sort_order) VALUES ('extracto', 'Extracto', 'Business lead research', 'The Leads Expert', 'A Chrome extension for extracting business information from Google Maps listings and exporting it to CSV files.', ARRAY['Chrome extension']::TEXT[], '["Collect relevant business listing information", "Organize extracted information", "Export collected information to CSV", "Support lead-research workflows"]'::jsonb, '/images/extracto-logo.jpg', 3) ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, summary = EXCLUDED.summary, status_badges = EXCLUDED.status_badges, features = EXCLUDED.features;
INSERT INTO public.products (slug, name, category_label, tagline, summary, status_badges, features, image_url, sort_order) VALUES ('an1-crm', 'AN1 CRM', 'Customer and sales management', 'Your leads, sales and follow-ups in one place.', 'Manage leads, sales opportunities, customer interactions and follow-ups in one organized workspace.', ARRAY['In development']::TEXT[], '["Lead and contact management", "Sales pipeline with clear deal stages", "Follow-ups, tasks and reminders", "Customer activity history and a sales dashboard"]'::jsonb, '/images/an1-crm-mark.webp', 4) ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, summary = EXCLUDED.summary, status_badges = EXCLUDED.status_badges, features = EXCLUDED.features;
INSERT INTO public.products (slug, name, category_label, tagline, summary, status_badges, features, image_url, sort_order) VALUES ('martbook-ledger', 'MartBook Ledger', 'Retail and grocery POS', 'The counter and the books, on one ledger.', 'Grocery POS, inventory and customer khata with double-entry accounting underneath.', ARRAY['Live demo', 'Early access']::TEXT[], '["POS with barcode and camera scanning", "Stock, margins, reorder alerts and barcode labels", "Customer khata with limits, overdue flags and statements", "Live trial balance, immutable journal and CSV or PDF exports"]'::jsonb, '/images/martbook-owner-dashboard.webp', 5) ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, summary = EXCLUDED.summary, status_badges = EXCLUDED.status_badges, features = EXCLUDED.features;

INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('professional', 'Professional services', 'Websites, enquiry capture and booking for firms and consultancies.', 'Consultancies, law practices, accountants and service businesses.', ARRAY['Enquiries missed after hours', 'Outdated website trust']::TEXT[], ARRAY['Business websites', 'Enquiry capture and booking', 'WhatsApp handoff']::TEXT[], ARRAY['Websites', 'Lead capture']::TEXT[], 1) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('retail', 'Retail and e-commerce', 'Catalogues, WhatsApp ordering and stock dashboards.', 'Shops, brands, grocery marts and multi-category retailers.', ARRAY['Orders scattered in chat', 'Manual stock tracking']::TEXT[], ARRAY['Online catalogues', 'WhatsApp ordering', 'MartBook Ledger POS & khata']::TEXT[], ARRAY['Catalogues', 'WhatsApp orders']::TEXT[], 2) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('real-estate', 'Real estate and construction', 'Listing sites, instant lead replies and project updates.', 'Agencies, developers and property consultants.', ARRAY['Leads spread across portals', 'Slow follow-up on new enquiries']::TEXT[], ARRAY['Listing and project websites', 'Instant lead replies', 'Follow-up automation']::TEXT[], ARRAY['Listings', 'Follow-ups']::TEXT[], 3) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('healthcare', 'Clinics and healthcare', 'Appointment workflows, reminders and FAQ chatbots.', 'Clinics, labs, diagnostic centres and wellness businesses.', ARRAY['Phone-only bookings', 'Missed appointments', 'Repetitive patient questions']::TEXT[], ARRAY['Clinic websites', 'Appointment and reminder workflows', 'FAQ chatbots in English and Urdu']::TEXT[], ARRAY['Bookings', 'Reminders']::TEXT[], 4) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('education', 'Education and training', 'Admission chatbots, notifications and records.', 'Schools, academies, coaching centres and training institutes.', ARRAY['Admission enquiries peak at once', 'Fee reminders sent by hand']::TEXT[], ARRAY['School and academy websites', 'Admission enquiry chatbots', 'WhatsApp notifications']::TEXT[], ARRAY['Admissions', 'Notifications']::TEXT[], 5) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('fuel', 'Fuel stations and energy', 'Station operations with PetroA and reporting dashboards.', 'Petrol pumps, fuel station owners and operators.', ARRAY['Paper registers and spreadsheets', 'Slow shift and stock checks']::TEXT[], ARRAY['PetroA station management software', 'Custom reporting dashboards']::TEXT[], ARRAY['PetroA', 'Reporting']::TEXT[], 6) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('hospitality', 'Restaurants and hospitality', 'Menus, ordering and reservation flows.', 'Restaurants, cafes, caterers, hotels and guest houses.', ARRAY['Calls during peak hours', 'Menus that change often']::TEXT[], ARRAY['Menu and booking websites', 'WhatsApp ordering and reservation flows']::TEXT[], ARRAY['Menus', 'Reservations']::TEXT[], 7) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;
INSERT INTO public.industries (slug, title, summary, audience, challenges, solutions, tags, sort_order) VALUES ('ai-teams', 'Startups and AI teams', 'Language data, evaluation and product development.', 'Startups, product teams and organizations building language AI.', ARRAY['No data for regional languages', 'Model quality untested locally']::TEXT[], ARRAY['Datasets, annotation and evaluation', 'Language AI for Sindhi, Urdu, Punjabi, Saraiki and Dhatki', 'MVP development']::TEXT[], ARRAY['Datasets', 'MVPs']::TEXT[], 8) ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, summary = EXCLUDED.summary;

INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('automate-whatsapp-orders-small-shop-pakistan', 'How to Automate WhatsApp Orders for a Small Shop', 'How to Automate WhatsApp Orders for a Small Shop in Pakistan', 'A step-by-step guide for small shop owners in Pakistan to automate WhatsApp orders: free WhatsApp Business app setup, order forms that fill a Google Sheet, and when to use a WhatsApp order bot.', 'Automate WhatsApp orders for your shop in Pakistan: free WhatsApp Business setup, order forms, Google Sheets and WhatsApp order bots, step by step.', '', 'How to Automate WhatsApp Orders for a Small Shop in Pakistan', '6 min read', '<p>If you run a small shop in Pakistan, your WhatsApp is probably your busiest counter. Customers send a photo of a product and ask &#8220;price?&#8221;, ask whether you deliver to their area, send voice notes with their address, and then ask three times whether the order has been dispatched. All of it lands on one phone, and orders get lost in the scroll.</p>
<p>The good news: you can automate most of your WhatsApp order process step by step, starting for free. This guide shows a small shop owner exactly how to automate WhatsApp orders, from the free WhatsApp Business app to a full order bot connected to a sheet or CRM.</p>
<h2>What a WhatsApp order really involves</h2>
<p>Before automating anything, write down your order flow. For most shops it looks like this:</p>
<ol>
<li>Customer asks about a product, price or stock.</li>
<li>You send the price, photos and delivery charges.</li>
<li>Customer confirms and sends name, phone, address and city.</li>
<li>You confirm the total and payment method (cash on delivery, JazzCash, Easypaisa or bank transfer).</li>
<li>You pack and dispatch, then share the tracking or rider details.</li>
<li>Customer receives the order, and you ask for feedback or a repeat order.</li>
</ol>
<p>Every step that repeats the same message is a candidate for automation.</p>
<h2>Level 1: Automate orders for free with the WhatsApp Business app</h2>
<p>The free WhatsApp Business app already handles a lot if you set it up properly:</p>
<ul>
<li><strong>Catalogue</strong>: add your products with photos, prices and short descriptions. Customers can browse and send you items directly from the catalogue instead of asking &#8220;price?&#8221; one by one.</li>
<li><strong>Greeting message</strong>: an automatic reply when a new customer messages you, for example: &#8220;Assalam o Alaikum! Thanks for contacting [Shop Name]. Browse our catalogue here, or reply 1 for prices, 2 for delivery info, 3 to place an order.&#8221;<sup><a href="#ref-1">[1]</a></sup></li>
<li><strong>Away message</strong>: automatically tells customers your timings when the shop is closed, so nobody feels ignored at night.<sup><a href="#ref-1">[1]</a></sup></li>
<li><strong>Quick replies</strong>: save your most used answers (delivery charges, payment details, return policy) and send them with a shortcut like <code>/delivery</code>.</li>
<li><strong>Labels</strong>: tag chats as New order, Payment pending, Dispatched and Delivered, so you can see every order&#8217;s status at a glance.</li>
</ul>
<p><strong>A ready-made order message template</strong> you can save as a quick reply:</p>
<blockquote>
<p>To confirm your order, please send:<br />1. Full name<br />2. Phone number<br />3. Complete address and city<br />4. Product name and quantity<br />5. Payment: Cash on delivery / JazzCash / Easypaisa / Bank transfer</p>
</blockquote>
<p>For many small shops, this alone cuts reply time in half.</p>
<h2>Level 2: Send orders into a sheet with a simple order form</h2>
<p>When orders grow, typing them from chats into a notebook becomes the bottleneck. A simple improvement is an order form:</p>
<ol>
<li>Create an order form on your website or a free form tool with the fields above.</li>
<li>Share the link in your greeting message and quick replies.</li>
<li>Every submission lands in a Google Sheet automatically, with date and time.</li>
<li>Your team packs from the sheet, not from WhatsApp scrolls.</li>
</ol>
<p>This keeps WhatsApp for conversation and gives you a clean order list you can count at the end of the day.</p>
<h2>Level 3: A WhatsApp order bot with the WhatsApp Business Platform</h2>
<p>When you get dozens of orders a day, or several staff members need to handle one number, it is time for the <strong>WhatsApp Business Platform</strong> (the API). With it, a WhatsApp order bot can:</p>
<ul>
<li>reply instantly with a menu or product list, 24/7,</li>
<li>collect name, address, city, items and payment method step by step,</li>
<li>calculate the total including delivery charges by city,</li>
<li>save every order to a sheet, CRM or your online store,</li>
<li>send automatic confirmations, dispatch updates and delivery messages,</li>
<li>hand the chat to a real person when the customer asks something unusual.</li>
</ul>
<p><strong>Costs to know.</strong> Meta now charges per delivered message on the Business Platform, with rates depending on the message type and country. Messages customers send you are free, each business number gets 1,000 free service messages per month, and replies inside a 24-hour customer service window are cheaper than marketing messages.<sup><a href="#ref-2">[2]</a></sup> Rules and prices change, so check Meta&#8217;s current pricing before you launch.</p>
<h2>What to keep human</h2>
<p>Automation should make your shop faster, not colder. Keep a person involved for:</p>
<ul>
<li>complaints, returns and refunds,</li>
<li>custom or bulk orders,</li>
<li>price negotiation with regular customers,</li>
<li>anything the bot cannot answer clearly.</li>
</ul>
<p>Always include a &#8220;Talk to a person&#8221; option in your menu. Customers in Pakistan value a real reply, and a smooth handoff builds trust.</p>
<h2>A 7-day plan to automate WhatsApp orders</h2>
<ol>
<li><strong>Day 1</strong>: Complete your business profile, address, timings and website link.</li>
<li><strong>Day 2</strong>: Add your top 20 products to the catalogue with clear photos and prices.</li>
<li><strong>Day 3</strong>: Write your greeting message, away message and five quick replies.</li>
<li><strong>Day 4</strong>: Create labels for each order stage and label all open chats.</li>
<li><strong>Day 5</strong>: Create an order form that saves to a Google Sheet.</li>
<li><strong>Day 6</strong>: Add the form link to your greeting message, Instagram bio and Facebook page.</li>
<li><strong>Day 7</strong>: Count how many orders came in and how long replies took. If WhatsApp is still overwhelming, you are ready for a bot.</li>
</ol>
<p>For more ideas on which conversations to automate first, read our guide on <a href="/blog/whatsapp-automation-small-business-what-to-automate-first/">WhatsApp automation for small businesses</a>.</p>
<h2>Get a WhatsApp order bot for your shop</h2>
<p>Text Tech Ai innovations in Karachi builds WhatsApp automation for shops, restaurants, clinics and service businesses across Pakistan: order bots, lead capture, auto-replies in English, Urdu and Roman Urdu, and connections to Google Sheets, CRMs and online stores. We also build <a href="/services/web-development/">websites and online stores</a> that send orders straight to WhatsApp.</p>
<p><a class="tt-btn" href="https://wa.me/923053492108?text=Hi%2C%20I%20want%20to%20automate%20WhatsApp%20orders%20for%20my%20shop" target="_blank" rel="noopener">Get a free WhatsApp automation demo</a></p>
<h2>Frequently asked questions</h2>
<details>
<summary>Can I automate WhatsApp orders for free?</summary>
<p>Yes, partly. The free WhatsApp Business app gives you a catalogue, greeting and away messages, quick replies and labels. Together with a free order form that saves to a Google Sheet, a small shop can automate much of its order process at no cost.</p>
</details>
<details>
<summary>What is the difference between the WhatsApp Business app and the WhatsApp API?</summary>
<p>The Business app is free and designed for one owner on one or a few phones. The WhatsApp Business Platform (API) supports bots, multiple agents on one number and connections to sheets, CRMs and online stores, and Meta charges per message.</p>
</details>
<details>
<summary>Can a WhatsApp bot take orders in Urdu?</summary>
<p>Yes. A bot can be set up to understand and reply in English, Urdu and Roman Urdu, and to pass voice notes or unclear messages to a person.</p>
</details>
<details>
<summary>Will automation make my shop feel robotic?</summary>
<p>Not if you design it well. Automate repeated questions and order details, and always give customers an easy way to talk to a real person.</p>
</details>
<details>
<summary>How long does it take to set up a WhatsApp order bot?</summary>
<p>A basic order bot connected to a sheet can usually be set up in one to two weeks, including Meta verification and testing.</p>
</details>
<h2 id="references">References</h2>
<ol class="tt-refs">
<li id="ref-1">How to use auto-reply messages on WhatsApp Business. <em>Business Insider India</em>. <a href="https://www.businessinsider.in/tech/apps/news/how-to-use-auto-reply-messages-from-whatsapp/articleshow/102900423.cms" target="_blank" rel="noopener noreferrer">businessinsider.in</a></li>
<li id="ref-2">Meta. Pricing on the WhatsApp Business Platform. <em>WhatsApp Business Platform documentation</em>. <a href="https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing" target="_blank" rel="noopener noreferrer">developers.facebook.com</a></li>
</ol>', FALSE, TRUE, '2026-10-28T09:25:27+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'automate-whatsapp-orders-small-shop-pakistan' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'automate-whatsapp-orders-small-shop-pakistan' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'automate-whatsapp-orders-small-shop-pakistan' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('cleaning-sindhi-text-corpus-before-training-tokenizer', 'Cleaning a Sindhi Text Corpus for Tokenizer Training', 'What we learned cleaning a Sindhi text corpus before training a tokenizer', 'Low-resource language models live or die by data quality. Lessons from auditing a large Sindhi corpus, filtering it, and training a 32K Unigram tokenizer on the cleaned data.', 'How we audited a Sindhi web corpus, cleaned it to 528,723 documents and trained a 32K Unigram tokenizer. Practical lessons for low-resource NLP.', '/images/sindhi-corpus-cleaning-tokenizer-1024x576.webp', 'Diagram: 742,379 web documents pass through NFKC normalization and an Arabic-script filter, leaving 528,723 clean Sindhi documents used to train a 32K Unigram tokenizer.', '6 min read', '<p>More than 34 million people in Pakistan reported Sindhi as their first language in the 2023 census, and millions more speak it in India and abroad.<sup><a href="#ref-1">[1]</a></sup> Yet compared with English or Urdu, very little clean, openly available Sindhi text exists for training language models. When data is scarce, every document matters, and so does every document that should not be there.</p>
<p>This article shares what we learned while auditing a large Sindhi text corpus, cleaning it and training a tokenizer on the result. The figures below come from our own datasets, which are public on Hugging Face so anyone can check them.</p>
<h2>The starting point</h2>
<p>Our starting dataset was the <a href="https://huggingface.co/datasets/aakashMeghwar01/sindhi-corpus-505m" target="_blank" rel="noopener noreferrer">Sindhi Corpus 505M</a>, a collection of 742,379 documents gathered from the web.<sup><a href="#ref-8">[8]</a></sup> On paper it looked like a strong foundation for Sindhi language models. Before training anything on it, we audited it.</p>
<h2>What the audit found</h2>
<p>The audit found a large block of documents that were not Sindhi at all. We were not surprised. When Kreutzer and colleagues manually audited 205 language-specific corpora from five major public web datasets, they found that at least 15 contained no usable text, that many were mislabeled, and that a significant share of the lower-resource corpora had less than half of their sentences at acceptable quality.<sup><a href="#ref-2">[2]</a></sup> Web crawls collect pages by domain or keyword, and text in neighbouring languages, boilerplate and mixed-script content comes along with them.</p>
<p>The lesson is simple and easy to skip: <strong>never trust a corpus label without sampling it yourself.</strong> Read random documents, check script statistics and look at the most frequent tokens. Contamination that is obvious to a human reader can stay invisible in a dataset card for a long time.</p>
<h2>How we cleaned it</h2>
<p>We kept the cleaning pipeline deliberately simple and transparent:</p>
<ol>
<li><strong>Unicode normalization (NFKC).</strong> Unicode allows the same visible character to be stored in more than one way, and Arabic-script text is full of such cases. The Unicode Standard defines normalization forms that map these variants to one consistent representation.<sup><a href="#ref-4">[4]</a></sup> Normalizing first means every later step, including the tokenizer, sees the same form.</li>
<li><strong>An Arabic-script ratio filter.</strong> For each document we measured the share of characters in Arabic script and kept documents at or above a 0.80 threshold. This removes Latin-script pages, code and heavily mixed content.</li>
</ol>
<p>The cleaned corpus, <a href="https://huggingface.co/datasets/aakashMeghwar01/sindhi-corpus-clean" target="_blank" rel="noopener noreferrer">sindhi-corpus-clean</a>, contains 528,723 documents.<sup><a href="#ref-9">[9]</a></sup></p>
<p>A script filter has an obvious limit worth stating honestly: Urdu is also written in Arabic script, so a script ratio alone cannot separate Sindhi from Urdu. Signals such as letters that exist in the Sindhi alphabet but not in Urdu are a natural next step for finer filtering.</p>
<h2>A negative result worth sharing</h2>
<p>We also built a version of the corpus filtered with off-the-shelf language identification. In our experiments, tokenizers trained on the language-ID-filtered data performed worse than the one trained on the script-filtered corpus, and we documented this as a negative finding.</p>
<p>This matches published evidence. Caswell and colleagues at Google found that language identification models which looked accurate on clean test sets performed very poorly on real web text: for many lower-resource languages, human-judged accuracy of the resulting web corpora was only around 5%.<sup><a href="#ref-3">[3]</a></sup> For a language like Sindhi, a simple, well-understood filter can be the better choice.</p>
<h2>Training the tokenizer</h2>
<p>On the cleaned data we trained a 32,000-token tokenizer with the Unigram language model method introduced by Kudo, which learns a vocabulary of subword pieces and their probabilities from the training text.<sup><a href="#ref-5">[5]</a></sup> We used 200,000 documents from the cleaned corpus for training.</p>
<p>We measured the result with <strong>fertility</strong>, which Rust and colleagues define as the average number of subwords a tokenizer produces per word.<sup><a href="#ref-6">[6]</a></sup> Lower fertility means words are split into fewer pieces. Their study found that tokenizers which split a language&#8217;s words into many pieces tend to hurt model performance in that language, which is why fertility is a useful first check. Our production tokenizer reached a fertility of 1.3387: on average, each Sindhi word becomes about 1.34 tokens.</p>
<h2>Always test the round trip</h2>
<p>One more lesson came from testing our earlier tokenizer releases with decode tests. In those checks, text that was encoded and then decoded did not always come back intact. A tokenizer can look fine in a demo and still corrupt text in edge cases, especially with combining marks and less common letters.</p>
<blockquote>
<p>Before publishing a tokenizer, encode and decode a large, varied sample of real text and confirm that every document comes back exactly as it went in.</p>
</blockquote>
<h2>Takeaways for low-resource language work</h2>
<ul>
<li>Audit every corpus by sampling it yourself, whatever its label says.</li>
<li>Normalize Unicode before anything else.</li>
<li>Prefer simple, explainable filters, and measure whether fancier ones actually help.</li>
<li>Publish negative results. They save other researchers weeks of work.</li>
<li>Test tokenizers with full encode and decode round trips before release.</li>
</ul>
<h2>Related work</h2>
<p>This work is part of our wider effort to build open NLP infrastructure for Sindhi and related Indo-Aryan languages, including SindhiNLTK, an open-source Python library for Sindhi text processing.<sup><a href="#ref-7">[7]</a></sup> If you need a language dataset, a data-quality audit or an evaluation of an AI model for Sindhi, Urdu or another South Asian language, see our <a href="/language-ai/">Language AI</a> work or <a href="/start-a-project/">get in touch</a>.</p>
<h2 id="references">References</h2>
<ol class="tt-refs">
<li id="ref-1">Sindhi language: speakers by country, citing the 2023 Census of Pakistan. <em>Wikipedia</em>. <a href="https://en.wikipedia.org/wiki/Sindhi_language" target="_blank" rel="noopener noreferrer">en.wikipedia.org/wiki/Sindhi_language</a></li>
<li id="ref-2">Kreutzer, J., Caswell, I., Wang, L., et al. (2022). Quality at a Glance: An Audit of Web-Crawled Multilingual Datasets. <em>Transactions of the Association for Computational Linguistics</em>, 10. <a href="https://arxiv.org/abs/2103.12028" target="_blank" rel="noopener noreferrer">arXiv:2103.12028</a></li>
<li id="ref-3">Caswell, I., Breiner, T., van Esch, D., and Bapna, A. (2020). Language ID in the Wild: Unexpected Challenges on the Path to a Thousand-Language Web Text Corpus. <em>Proceedings of COLING 2020</em>. <a href="https://aclanthology.org/2020.coling-main.579" target="_blank" rel="noopener noreferrer">aclanthology.org/2020.coling-main.579</a></li>
<li id="ref-4">The Unicode Consortium. Unicode Standard Annex #15: Unicode Normalization Forms. <a href="https://unicode.org/reports/tr15/" target="_blank" rel="noopener noreferrer">unicode.org/reports/tr15</a></li>
<li id="ref-5">Kudo, T. (2018). Subword Regularization: Improving Neural Network Translation Models with Multiple Subword Candidates. <em>Proceedings of ACL 2018</em>. <a href="https://aclanthology.org/P18-1007/" target="_blank" rel="noopener noreferrer">aclanthology.org/P18-1007</a></li>
<li id="ref-6">Rust, P., Pfeiffer, J., Vulić, I., Ruder, S., and Gurevych, I. (2021). How Good is Your Tokenizer? On the Monolingual Performance of Multilingual Language Models. <em>Proceedings of ACL-IJCNLP 2021</em>. <a href="https://aclanthology.org/2021.acl-long.243" target="_blank" rel="noopener noreferrer">aclanthology.org/2021.acl-long.243</a></li>
<li id="ref-7">Missrani, A. K. Sindhi models, datasets and tools. <em>Hugging Face</em>. <a href="https://huggingface.co/aakashMeghwar01" target="_blank" rel="noopener noreferrer">huggingface.co/aakashMeghwar01</a></li>
<li id="ref-8">Sindhi Corpus 505M (dataset). <a href="https://huggingface.co/datasets/aakashMeghwar01/sindhi-corpus-505m" target="_blank" rel="noopener noreferrer">huggingface.co/datasets/aakashMeghwar01/sindhi-corpus-505m</a></li>
<li id="ref-9">Sindhi Corpus Clean (dataset). <a href="https://huggingface.co/datasets/aakashMeghwar01/sindhi-corpus-clean" target="_blank" rel="noopener noreferrer">huggingface.co/datasets/aakashMeghwar01/sindhi-corpus-clean</a></li>
</ol>', FALSE, TRUE, '2026-10-20T15:07:36+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'cleaning-sindhi-text-corpus-before-training-tokenizer' AND bc.slug = 'language-ai-nlp' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'cleaning-sindhi-text-corpus-before-training-tokenizer' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'cleaning-sindhi-text-corpus-before-training-tokenizer' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'cleaning-sindhi-text-corpus-before-training-tokenizer' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('daily-petrol-price-pakistan-petrol-pump-profit-margin', 'Daily Petrol Prices: Protect Your Petrol Pump Margin', 'Daily Petrol Prices in Pakistan: How Pump Owners Can Protect Their Profit Margin', 'Petrol and diesel prices in Pakistan now change almost every day. Here is what daily pricing does to a petrol pump''s stock value, shift accounts and profit margin, and how PetroA is being built to fix it.', 'Daily fuel pricing in Pakistan revalues your stock every night. Learn how it hits petrol pump margins and accounting, and how PetroA software helps.', '', 'Daily Petrol Prices in Pakistan: How Pump Owners Can Protect Their Profit Margin', '8 min read', '<p>On Monday, 19 October 2026, petrol in Pakistan fell by Rs5.16 per litre and diesel by Rs7.69. On Tuesday it went up again by Rs0.88 and Rs0.53.<sup><a href="#ref-1">[1]</a></sup> In the same week, the petrol price changed on almost every working day. For customers, that is a headline. For a petrol pump owner, it is a new accounting problem every single morning.</p>
<p>Since July 2026, the government has moved fuel pricing to a <strong>daily mechanism</strong>. OGRA now calculates and publishes ex-depot prices every day, based on a rolling seven working day average of international prices, and the prices announced on Friday stay in force through the weekend.<sup><a href="#ref-2">[2]</a></sup> New rates usually take effect at midnight.<sup><a href="#ref-3">[3]</a></sup></p>
<p>This article explains what daily petrol prices really do to a fuel station&#8217;s profit margin, stock value and books, why paper registers and spreadsheets struggle to keep up, and how we are building <a href="/products/petroa/"><strong>PetroA</strong></a>, our petrol pump management software, to solve exactly this problem.</p>
<h2>What changed: from fortnightly to daily fuel prices</h2>
<p>For years, petrol pump owners in Pakistan planned around a price review roughly every two weeks. You knew when the change was coming, you could adjust stock orders around it, and you only had to revalue your tanks a couple of times a month.</p>
<p>Daily pricing removes that rhythm. Prices can move up or down any night, by a few paisas or by several rupees. Each change affects:</p>
<ul>
<li>the price on every nozzle and the rate your cashiers charge,</li>
<li>the value of every litre sitting in your underground tanks,</li>
<li>the totals for each shift that crosses midnight,</li>
<li>your profit calculation for the day, the week and the month.</li>
</ul>
<p>The oil marketing industry raised these concerns when the policy was announced. The Oil Marketing Association of Pakistan warned that dealers must sell at the daily notified price regardless of the price they paid for their stock, which exposes them to daily inventory gains and losses, and that fuel in transit can pass through several price revisions before it reaches the pump.<sup><a href="#ref-4">[4]</a></sup></p>
<h2>The hidden cost: your stock is revalued overnight</h2>
<p>The dealer margin on petrol and diesel was raised in August 2026 from Rs8.64 to Rs9.98 per litre.<sup><a href="#ref-5">[5]</a></sup> That is what you earn on a litre you sell. Now look at what one overnight price cut can do to the stock you already paid for.</p>
<p><strong>A simple example.</strong> Suppose your station is holding 20,000 litres of petrol and 15,000 litres of diesel on the night of 18 October:</p>
<ul>
<li>Petrol: 20,000 litres × Rs5.16 = <strong>Rs103,200</strong> lower stock value</li>
<li>Diesel: 15,000 litres × Rs7.69 = <strong>Rs115,350</strong> lower stock value</li>
<li>Total: <strong>Rs218,550</strong> in one night</li>
</ul>
<p>At a margin of Rs9.98 per litre, you would need to sell about 21,900 litres just to earn that amount back. When prices rise, the opposite happens and you gain on your stock. Either way, your real profit for the day is no longer simply <em>litres sold × margin</em>. It depends on how much stock you held at each price, and on exactly when each change happened.</p>
<p>If you do not track this, the books will tell you that you made money while the cash tells a different story, or the other way round.</p>
<h2>Why registers and spreadsheets break under daily pricing</h2>
<p>Most stations in Pakistan still run on a combination of nozzle registers, dip books, credit diaries and a calculator at the end of every shift. That system was already hard work with fortnightly prices. With daily prices, it starts to fail in predictable places:</p>
<h3>1. Midnight shifts get two prices</h3>
<p>The night shift starts at one rate and finishes at another. Unless meter readings are taken at exactly 12:00 am, sales get booked at the wrong price and the cash never matches the meters.</p>
<h3>2. Nobody revalues the tanks every day</h3>
<p>To know your true profit, you need opening stock, purchases, sales and closing stock at the correct price for each day. On paper, almost no one has time to do this, so stock gains and losses disappear into a single monthly number.</p>
<h3>3. Credit customers are billed at the wrong rate</h3>
<p>Fleet and credit customers fill up throughout the month. If the rate on each slip is not recorded at the time of sale, monthly bills and disputes multiply.</p>
<h3>4. Staff fraud and shortages are easier to hide</h3>
<p>When the price changes often, a cashier can quietly use an old rate, and a small stock shortage can be explained away as &#8220;price difference&#8221;. Missing litres and missing rupees blend together.</p>
<h3>5. The owner gets the numbers too late</h3>
<p>By the time the accountant has added up the registers, the month is over. You cannot decide how much to order tomorrow if you only know your margin from last month.</p>
<h2>What petrol pump owners need now</h2>
<p>Daily pricing does not have to destroy your margin, but it does demand a new way of keeping records. A modern station needs to:</p>
<ol>
<li><strong>Record every price change with its exact date and time</strong>, so every sale is valued at the right rate.</li>
<li><strong>Close shifts by meter reading</strong> and split any shift that crosses a price change.</li>
<li><strong>Value stock daily</strong>, with opening and closing dips at each price, so stock gains and losses are visible.</li>
<li><strong>Show real profit per day</strong>: sales margin plus or minus stock revaluation, not just litres × margin.</li>
<li><strong>Plan purchases</strong> using days of stock on hand, so you carry what you need and limit the stock exposed to the next price move.</li>
<li><strong>Keep credit ledgers accurate</strong>, with the rate fixed at the moment of each sale.</li>
<li><strong>Work offline</strong>, because connectivity at many stations is unreliable, and keep a cloud backup when the internet returns.</li>
</ol>
<h2>PetroA: petrol pump management software built for daily prices</h2>
<p><a href="/products/petroa/">PetroA</a> is petrol station management software we are developing at Text Tech Ai innovations in Karachi, with the realities of Pakistani fuel stations in mind. Daily pricing is the problem it is being built to solve. Our goal is a single system where you can:</p>
<ul>
<li><strong>Enter or update the new rate once</strong> and have it apply to every nozzle and every sale from that moment, with a full history of past rates.</li>
<li><strong>Close each shift from meter readings</strong>, with automatic splitting when a price change happens mid-shift.</li>
<li><strong>See stock value and stock gain or loss every day</strong>, for each tank, at the right price.</li>
<li><strong>See today&#8217;s real margin</strong> on your phone, instead of waiting for the month-end register count.</li>
<li><strong>Track credit customers, expenses and cash</strong> in the same place.</li>
<li><strong>Use it on Windows, Mac and Android</strong>, with offline work and cloud backup when connected.</li>
</ul>
<p>PetroA is currently in development and we are opening <strong>early access</strong> for a limited number of stations. The features above describe what we are building, and early access stations will help us decide what ships first. If you run a petrol pump, this is the best moment to tell us how your station works today, so the product fits your reality.</p>
<p><a class="tt-btn" href="https://wa.me/923053492108?text=Hi%2C%20I%20run%20a%20petrol%20pump%20and%20want%20early%20access%20to%20PetroA" target="_blank" rel="noopener">Join PetroA early access on WhatsApp</a></p>
<h2>What you can do this week, even before software</h2>
<ol>
<li>Take meter readings and dip readings at exactly midnight whenever the price changes.</li>
<li>Keep a simple rate log: date, time, petrol rate, diesel rate.</li>
<li>Record the rate on every credit slip.</li>
<li>Once a week, calculate your stock gain or loss separately from your sales margin.</li>
<li>Read our <a href="/blog/petrol-station-paper-registers-to-software-checklist/">checklist for moving a petrol station from paper registers to software</a>.</li>
</ol>
<h2>Frequently asked questions</h2>
<details>
<summary>How often do petrol prices change in Pakistan now?</summary>
<p>Under the daily pricing mechanism approved in July 2026, OGRA determines and publishes ex-depot prices every day. Prices announced on Friday remain in force on Saturday and Sunday. In practice, prices have changed on most working days.</p>
</details>
<details>
<summary>What is the dealer margin on petrol in Pakistan?</summary>
<p>In August 2026 the government raised the dealer margin on petrol and diesel from Rs8.64 to Rs9.98 per litre. Check the latest OGRA notification, as margins can be revised.</p>
</details>
<details>
<summary>How does a daily price change affect my petrol pump&#8217;s profit?</summary>
<p>Every change revalues the fuel already in your tanks. A price cut lowers the value of your stock and a price rise increases it. Your true daily profit is your sales margin plus or minus this stock revaluation.</p>
</details>
<details>
<summary>Is there petrol pump accounting software in Pakistan that handles daily rates?</summary>
<p>PetroA by Text Tech Ai innovations is being built specifically for daily rate changes, shift closing, stock valuation and real-time margins. It is in development with early access open for petrol pump owners.</p>
</details>
<details>
<summary>Will PetroA work without internet?</summary>
<p>Offline use with automatic cloud backup when connected is one of the core goals of PetroA, because many stations have unreliable connectivity.</p>
</details>
<p>Running a petrol pump in Pakistan just got more complex. The stations that track every rate change, every shift and every litre will protect their margins. <a href="/products/petroa/">Learn more about PetroA</a> or <a href="/contact/">contact Text Tech Ai innovations</a> to join early access.</p>
<h2 id="references">References</h2>
<ol class="tt-refs">
<li id="ref-1">Petrol price increased again after one day. <em>ProPakistani</em>, 20 October 2026. <a href="https://propakistani.pk/2026/10/20/petrol-price-increased-again-after-one-day-surprise/amp/" target="_blank" rel="noopener noreferrer">propakistani.pk</a></li>
<li id="ref-2">Pakistan overhauls fuel pricing: how the revised mechanism will work. <em>Profit by Pakistan Today</em>, 20 July 2026. <a href="https://profit.pakistantoday.com.pk/2026/07/20/pakistan-overhauls-fuel-pricing-how-the-revised-mechanism-will-work" target="_blank" rel="noopener noreferrer">profit.pakistantoday.com.pk</a></li>
<li id="ref-3">Petrol up Rs4.45, diesel down Rs2 under daily fuel pricing. <em>Aaj News</em>, 6 August 2026. <a href="https://english.aaj.tv/news/330466659/petrol-up-rs445-diesel-down-rs2-under-daily-fuel-pricing" target="_blank" rel="noopener noreferrer">english.aaj.tv</a></li>
<li id="ref-4">Petroleum industry divided over daily fuel pricing as dealers back reform, pump owners oppose it. <em>Profit by Pakistan Today</em>, 21 July 2026. <a href="https://profit.pakistantoday.com.pk/2026/07/21/petroleum-industry-divided-over-daily-fuel-pricing-as-dealers-back-reform-pump-owners-oppose-it" target="_blank" rel="noopener noreferrer">profit.pakistantoday.com.pk</a></li>
<li id="ref-5">Petrol dealers call off nationwide strike after govt offers margin hike. <em>ARY News</em>, 14 August 2026. <a href="https://arynews.tv/petrol-dealers-call-off-nationwide-strike-after-govt-offers-margin-hike" target="_blank" rel="noopener noreferrer">arynews.tv</a></li>
</ol>', FALSE, TRUE, '2026-10-28T09:25:25+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'daily-petrol-price-pakistan-petrol-pump-profit-margin' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'daily-petrol-price-pakistan-petrol-pump-profit-margin' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'daily-petrol-price-pakistan-petrol-pump-profit-margin' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('petrol-pump-management-software-pakistan', 'Petrol Pump Management Software in Pakistan | PetroA', 'Petrol Pump Management Software in Pakistan: Features, Screenshots and a Live Demo', 'What petrol pump management software does, the features that matter for stations in Pakistan, comparison tables, real PetroA screenshots and a live demo.', 'Petrol pump management software for Pakistan: nozzle meter readings, tank dips, udhar, expenses and shift reports. Features, screenshots and a live demo.', '/images/petroa-petrol-pump-management-software-pakistan-1024x576.jpg', 'PetroA — petrol pump management software in Pakistan', '13 min read', '<p>Petrol pump management software is what turns a station from a pile of registers into a business you can actually see: every litre sold, every rupee received, every dip taken and every shift closed, in one place. In Pakistan, where pump prices can change overnight and much of the trade runs on credit, that visibility is often the difference between a station that knows its margin and one that finds out at the end of the month.</p>
<p>This guide explains what petrol pump management software does, which features matter for a petrol pump or filling station in Pakistan, and how to compare options before you commit. It also shows real screenshots from <a href="/products/petroa/">PetroA</a>, the fuel station management system we are building at Text Tech Ai innovations, which you can open today in the <a href="https://petroa-fsm.vercel.app/" target="_blank" rel="noopener">live browser demo</a>.</p>
<p><strong>Short answer:</strong> petrol pump management software records nozzle meter readings, tank dips, sales, credit (udhar) sales, recoveries, expenses and cash handovers for every shift, then produces the reports an owner needs to check stock, cash and profit. PetroA is our build of that system for Pakistani conditions: offline-first, with English, Urdu and Sindhi interfaces.</p>
<h2>What is petrol pump management software?</h2>
<p>Petrol pump management software is a system that runs the daily record-keeping of a fuel station: what came in, what went out, what was sold for cash, what went out on credit, and what is left in the tanks and the drawer. It replaces the shift register, the dip book, the udhar diary and the month-end calculator with one set of numbers that always agree with each other.</p>
<p>In Pakistan, the term is used loosely, so it helps to know what a complete system should cover:</p>
<ul>
<li><strong>Forecourt operations:</strong> dispenser units, nozzles, meter readings at the start and end of each shift, and the litres sold per fuel grade.</li>
<li><strong>Fuel stock:</strong> underground tank capacity, dip chart calibration, physical dip readings and the variance against book stock.</li>
<li><strong>Sales and credit:</strong> cash sales, fleet and regular customers buying on account (udhar), advance payments, and recoveries (wasooli).</li>
<li><strong>Cash control:</strong> opening float, handover cash, petty cash, bank and wallet deposits, and expected versus counted closing cash.</li>
<li><strong>Reporting:</strong> shift summaries, Z-reports, sales and nozzle totals, receivables, payables and stock variance.</li>
</ul>
<p>If a product only prints receipts or only tracks stock, it is not petrol pump management software in the full sense. It is a POS, or an inventory tool, and you will still be doing reconciliation by hand.</p>
<h2>Why petrol pumps in Pakistan need it now</h2>
<h3>1. Prices change almost daily</h3>
<p>When the ex-depot price moves, every litre in the tanks is revalued and every margin in the register has to be recalculated. A station that re-prices late, or mixes old and new rate stock, quietly loses money on every litre until someone notices. Software applies the new rate at a set time and keeps the history of every rate change, so margin questions have a definite answer.</p>
<h3>2. Udhar and wasooli live in diaries</h3>
<p>Fleet customers, taxis, tractors and regulars often pay later. In a paper system their balance is a page in a diary, and when it is not updated cleanly, dues are forgotten or chased twice. A proper khata ledger keeps every credit sale, advance and recovery against a named account, with limits and balances you can pull up before the next sale.</p>
<h3>3. Cash handovers between shifts</h3>
<p>Three shifts a day means three handovers. Without a structured opening and closing, a small shortage in the morning shift can be absorbed by the evening shift, and nobody can tell which it was. Shift-based cash reconciliation compares expected cash (opening float plus sales minus credit and expenses) with the physical count, and records the variance against a specific person.</p>
<h3>4. Wet-stock losses are invisible day to day</h3>
<p>The daily calculation that matters most in fuel retail is wetstock reconciliation: for each tank, opening stock plus deliveries minus litres sold through the meters, compared with the closing dip. A few litres either way is normal; a trend is not. Dip chart calibration and automatic variance flags turn a loss that would only surface at month end into something you see the same day. Our <a href="/blog/petrol-station-paper-registers-to-software-checklist/">checklist for moving a stations off paper</a> covers this in more depth.</p>
<h3>5. Digital receipts and FBR fiscal POS</h3>
<p>Retail expectations are shifting towards fiscal receipts and digital trails. A modern station system should be built with fiscal POS readiness in mind, so that when a compliance requirement lands, the software is already able to produce the required receipt and record rather than starting a migration under pressure. The PetroA preview build already carries FBR fiscal POS readiness.</p>
<h2>What PetroA does: the full feature list</h2>
<p>PetroA is a fuel station accounting and forecourt management system: a Windows desktop application with an offline-first database, plus a browser demo for evaluation. It is in active development, and the preview build already covers the full daily cycle of a station. Here is the feature set, grouped the way an operator actually uses it.</p>
<h3>Shifts and nozzle readings</h3>
<ul>
<li>Open a shift with dispenser and nozzle opening meter readings, with a variance reason when a reading does not continue the previous shift.</li>
<li>Assign attendants and a supervisor, with shift session and duration.</li>
<li>Close the shift with closing meter readings, including calibration test returns, to get the net litres sold per nozzle.</li>
<li>Lock closed shifts to preserve the record, and generate a Z-report for the shift.</li>
</ul>
<h3>Fuel stock, tanks and dip charts</h3>
<ul>
<li>Configure each underground tank with fuel grade, capacity and diameter, and each dispenser unit with its islands and nozzles.</li>
<li>Maintain dip chart calibration per tank so a stick reading in millimetres becomes litres.</li>
<li>Record physical dip readings and compare them with book stock automatically.</li>
<li>Flag abnormal losses, evaporation-range differences and normal variance across all tanks on one screen.</li>
</ul>
<h3>Sales, credit (udhar) and recoveries (wasooli)</h3>
<ul>
<li>Cash sales through the shift, with litres and rupees kept consistent to the paisa.</li>
<li>Manual credit sales against customer or fleet accounts, by litres or by amount, with vehicle numbers and slip references.</li>
<li>Customer advances, partial recoveries and running balances in a single khata ledger.</li>
<li>Credit limits per account, so a driver cannot quietly exceed the agreed cap.</li>
</ul>
<h3>Expenses and supplier bills</h3>
<ul>
<li>Cash expenses paid from the shift drawer, credit expenses paid later, and station vehicle or generator fuel, each in its own category.</li>
<li>Attach a photo of the physical bill, with the vendor, asset and department recorded.</li>
<li>Recurring expense templates (shop rent, utilities, staff meals) so monthly items are not forgotten.</li>
<li>Supplier bills and payments, with reversal guards so a correction cannot corrupt the ledger.</li>
</ul>
<h3>Cash, bank and wallet settlement</h3>
<ul>
<li>Opening float, handover cash and separate petty cash recorded independently.</li>
<li>Expected closing cash compared with the counted physical cash, with the variance stored against the shift.</li>
<li>Cash deposits to bank or digital wallet, with reference numbers.</li>
</ul>
<h3>Reports and audit trail</h3>
<ul>
<li>Shift summary and reconciliation, fuel sales and nozzle totalizers, customer receivables, supplier payables, expenses, and tank stock with dip variance.</li>
<li>Z-reports and a station roznamcha, exportable as PDF or CSV for your accountant.</li>
<li>Monthly profit trends: sales, operating expenses, net operating profit and daily run rate.</li>
</ul>
<h3>Setup, users and the way it runs</h3>
<ul>
<li>Station setup for fuels, rates, tanks, dispensers, nozzles and personnel, matching your actual forecourt.</li>
<li>Owner, manager and staff access with a clear audit trail.</li>
<li>Offline-first: the desktop app keeps working without internet and syncs a cloud backup when the connection returns.</li>
<li>English, Urdu and Sindhi interfaces, with Bluetooth receipt printing on supported setups.</li>
</ul>
<h2>PetroA in screenshots</h2>
<p>The fastest way to judge petrol pump software is to look at the screens your staff will use every day. These are real screens from the current build, with sample station data.</p>
<figure class="tt-afig"><img loading="lazy" decoding="async" src="/images/petroa-dashboard-shift-sales-udhar.webp" alt="PetroA dashboard showing current-shift fuel sales, udhar receivables, outstanding payables and expected versus counted cash" width="1400" height="875" loading="lazy"><figcaption style="font-size:13.5px;color:#64748B;margin-top:8px">The dashboard: shift sales, udhar receivables, petty cash and the cash reconciliation summary on one screen.</figcaption></figure>
<figure class="tt-afig"><img loading="lazy" decoding="async" src="/images/petroa-shift-nozzle-readings.webp" alt="PetroA opening shift screen with dispenser nozzle meter readings, previous closing readings and continuity checks" width="1400" height="875" loading="lazy"><figcaption style="font-size:13.5px;color:#64748B;margin-top:8px">Opening a shift: each nozzle’s previous closing reading is carried forward, and any break in continuity needs a reason.</figcaption></figure>
<figure class="tt-afig"><img loading="lazy" decoding="async" src="/images/petroa-tank-dip-vs-book-stock.webp" alt="PetroA tank dip entry showing book stock of 27,450 litres against a calibrated dip of 27,410 litres, a 40 litre loss" width="1400" height="875" loading="lazy"><figcaption style="font-size:13.5px;color:#64748B;margin-top:8px">Wet-stock reconciliation: a stick reading is converted through the dip chart and compared with book stock, with losses outside the normal band flagged.</figcaption></figure>
<figure class="tt-afig"><img loading="lazy" decoding="async" src="/images/petroa-udhar-credit-and-expenses.webp" alt="PetroA credit sale entry for a fleet account with vehicle number, litres and amount, beside a station expense form with bill photo" width="1400" height="875" loading="lazy"><figcaption style="font-size:13.5px;color:#64748B;margin-top:8px">Udhar and expenses: credit sales are tied to a customer account and checked against its limit, while expenses carry a photo of the bill.</figcaption></figure>
<figure class="tt-afig"><img loading="lazy" decoding="async" src="/images/petroa-tanks-dispensers-nozzles-setup.webp" alt="PetroA setup screen for underground tanks, dispenser units and nozzles with fuel grades and capacities" width="1400" height="875" loading="lazy"><figcaption style="font-size:13.5px;color:#64748B;margin-top:8px">Setup mirrors the forecourt: tanks with capacity and diameter, dispenser units by island, and each nozzle mapped to a tank.</figcaption></figure>
<h2>Paper registers, spreadsheets or software?</h2>
<p>Most stations in Pakistan sit somewhere between a paper register and a spreadsheet. Both can record numbers; neither can reconcile them reliably. The table below compares the same jobs across the three options.</p>
<table style="width:100%;border-collapse:collapse;font-size:15px;margin:0 0 1.6em;line-height:1.5">
<thead>
<tr>
<th style="text-align:left;padding:12px;border-bottom:2px solid #CBD5E1;color:#0B1220">Job</th>
<th style="text-align:left;padding:12px;border-bottom:2px solid #CBD5E1;color:#0B1220">Paper registers</th>
<th style="text-align:left;padding:12px;border-bottom:2px solid #CBD5E1;color:#0B1220">Spreadsheets</th>
<th style="text-align:left;padding:12px;border-bottom:2px solid #CBD5E1;color:#0B1220">PetroA</th>
</tr>
</thead>
<tbody>
<tr>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Nozzle meter readings per shift</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Handwritten, continuity checked by eye</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Entered later, typos common</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Carried forward per nozzle, variance needs a reason</td>
</tr>
<tr>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Tank dips vs book stock</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Separate dip book, conversion by hand</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Formulas break, no loss flags</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Dip chart converts mm to litres, variance flagged automatically</td>
</tr>
<tr>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Udhar and wasooli</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">One diary, balances unclear</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">One sheet per customer, easy to overwrite</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Ledger per account, limits enforced, balance always current</td>
</tr>
<tr>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Cash handover</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Counted and written on a slip</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Summary sheet, not tied to the shift</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Expected vs counted per shift, variance recorded against a person</td>
</tr>
<tr>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Price changes</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Noted when someone remembers</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Rate cell edited, history lost</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Rates dated and kept, sales use the rate in force</td>
</tr>
<tr>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Shift reports</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">None, or a page of totals</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Manual, takes an evening</td>
<td style="padding:11px 12px;border-bottom:1px solid #E2E8F0;vertical-align:top">Z-report and summary generated when the shift closes</td>
</tr>
<tr>
<td style="padding:11px 12px;vertical-align:top">Backup and multi-station</td>
<td style="padding:11px 12px;vertical-align:top">Photocopies, if any</td>
<td style="padding:11px 12px;vertical-align:top">One file per station, merges by hand</td>
<td style="padding:11px 12px;vertical-align:top">Local database with cloud backup; separate stations, one owner view</td>
</tr>
</tbody>
</table>
<h2>What to check before you buy petrol pump software in Pakistan</h2>
<p>Feature lists all look similar on a sales page. These are the checks that separate a system your staff will actually use from one that becomes another register.</p>
<ol>
<li><strong>Nozzle-level readings, not just totals.</strong> If the system cannot carry a closing reading forward to the next opening reading per nozzle, it cannot prove where litres went.</li>
<li><strong>Dip chart calibration.</strong> Every tank has its own chart. A system that only accepts litres will drift away from reality in weeks.</li>
<li><strong>A real udhar ledger.</strong> Credit limits, advances, partial payments and a printable statement per customer. If balances are free text, disputes are unresolvable.</li>
<li><strong>Locked shifts.</strong> Once a shift is closed and reconciled, it should not be editable without a trace. Otherwise the numbers mean nothing.</li>
<li><strong>Offline operation.</strong> Load-shedding and weak connectivity are normal. The system must keep recording sales and dips, then sync.</li>
<li><strong>Language fit.</strong> Your attendants and accountant should be able to work in the language they think in. Look for Urdu and, in Sindh, Sindhi support.</li>
<li><strong>Fiscal POS readiness.</strong> Ask how receipts and fiscal integration are handled, and whether the vendor tracks FBR requirements.</li>
<li><strong>Exports your accountant accepts.</strong> PDF and CSV for shift summaries, ledgers and stock reports, without a copy-paste exercise.</li>
<li><strong>Recovery and support.</strong> Where is the data stored, what happens if a PC dies, and who answers when a shift cannot be closed at 11pm.</li>
</ol>
<h2>What does petrol pump software cost in Pakistan?</h2>
<p>There is no single market price. Station software is usually priced by how many dispensers and nozzles you have, how many stations you run, whether you need desktop installation, cloud backup, user roles and fiscal integration, and what support you expect after installation. A single-nozzle site and a six-nozzle station with two shifts and fleet credit are different products in practice.</p>
<p>Two rules keep the decision simple. First, compare against the cost of the problem, not the cost of the licence: a one-litre-per-nozzle daily loss across four nozzles is thousands of litres a year. Second, insist on a trial with your own numbers — not a slide deck. PetroA runs on sample data in the <a href="https://petroa-fsm.vercel.app/" target="_blank" rel="noopener">live demo</a>, and we take early-access requests through the <a href="/start-a-project/">project form</a> or <a href="/contact/">contact page</a> to scope pricing for your station.</p>
<h2>How to move from registers to software in five steps</h2>
<ol>
<li><strong>Map the forecourt first.</strong> List tanks with capacity and diameter, dispenser units, nozzles and fuel grades. This becomes the setup screen.</li>
<li><strong>Run the last shift twice.</strong> Enter one shift from your register into the software while it is fresh, and compare every total.</li>
<li><strong>Start with one shift, not the whole station.</strong> Run parallel for a week; keep the register as a check, not the source.</li>
<li><strong>Move udhar balances in with a cutoff date.</strong> Record the closing balance per customer, then post only new activity.</li>
<li><strong>Lock the first month.</strong> Once a full month reconciles, stop the parallel register and let the software be the record of truth.</li>
</ol>
<h2>Frequently asked questions</h2>
<div class="tt-faq">
<details>
<summary>What is petrol pump management software?</summary>
<p>It is software that records and reconciles a fuel station’s daily operations &#8211; nozzle meter readings, tank dips, cash and credit sales, expenses and cash handover, shift by shift &#8211; and produces the reports owners and accountants need.</p>
</details>
<details>
<summary>Does PetroA work without internet?</summary>
<p>Yes. The desktop application is built offline-first: sales, dips and shift records are stored locally, and a cloud backup syncs when the connection returns.</p>
</details>
<details>
<summary>Can it manage udhar (credit) customers and wasooli?</summary>
<p>Yes. Each customer or fleet account has a ledger with credit limit, advances, recoveries and a running balance, so dues can be checked before the next credit sale.</p>
</details>
<details>
<summary>Does it handle daily petrol and diesel price changes?</summary>
<p>Yes. Fuels carry dated rates, and sales use the rate in force at the time, so margin calculations stay correct across price revisions.</p>
</details>
<details>
<summary>Can PetroA track tank dips and detect fuel losses?</summary>
<p>Yes. Dip readings in millimetres are converted through each tank’s dip chart and compared with book stock; abnormal losses outside the normal band are flagged for inspection.</p>
</details>
<details>
<summary>Is there Urdu or Sindhi support?</summary>
<p>Yes. The interface can be switched between English, Urdu and Sindhi, so attendants and accounts staff can work in the language they are comfortable with.</p>
</details>
<details>
<summary>Does it print shift reports, Z-reports and Roznamcha?</summary>
<p>Yes. Closed shifts produce a Z-report and summary, and station reports can be exported as PDF or CSV, including a Roznamcha-style station report.</p>
</details>
<details>
<summary>Does PetroA support FBR fiscal POS?</summary>
<p>The preview build is built with FBR fiscal POS readiness. Fiscal requirements evolve, so confirm the current scope with us before purchase.</p>
</details>
<details>
<summary>Can one owner run more than one petrol pump?</summary>
<p>The system separates stations, so each site keeps its own tanks, nozzles, shifts and ledgers while the owner can review results across sites.</p>
</details>
<details>
<summary>How can I try petrol pump management software before buying?</summary>
<p>Open the live PetroA demo in your browser &#8211; it runs on a sample station with no sign-up &#8211; or send us your station details and we will walk through your own numbers.</p>
</details>
</div>
<h2>Try PetroA on your own station</h2>
<p>PetroA is developed by Text Tech Ai innovations for petrol pumps and filling stations in Pakistan, and it is in active development. The <a href="https://petroa-fsm.vercel.app/" target="_blank" rel="noopener">live demo</a> lets you open a shift, record dips, post udhar and close the day on sample data, so you can judge the workflow before a single rupee is spent.</p>
<p>If you run a station and want to see it with your own tanks, nozzles and rates, <a href="/products/petroa/">read more about PetroA</a> or <a href="/contact/">talk to us</a>. For the wider picture on fuel-station operations, see our guides on <a href="/blog/daily-petrol-price-pakistan-petrol-pump-profit-margin/">daily petrol prices and margins</a> and <a href="/blog/petrol-station-paper-registers-to-software-checklist/">moving a station off paper</a>.</p>', TRUE, TRUE, '2026-12-07T11:50:25+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'petrol-pump-management-software-pakistan' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'petrol-pump-management-software-pakistan' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'petrol-pump-management-software-pakistan' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('petrol-station-paper-registers-to-software-checklist', 'Petrol Station Management Software: A Switching Checklist', 'Moving a petrol station from paper registers to software: a practical checklist', 'Where money and fuel go missing in a paper-based petrol station, a step-by-step checklist for moving to software, and how PetroA is being built to make daily reconciliation simple.', 'Where fuel and cash go missing in paper-based petrol stations, a step-by-step checklist for switching to software, and how PetroA is built to help.', '/images/petrol-station-wetstock-reconciliation-1024x576.webp', 'Illustration: a fuel dispenser and underground tank next to an example daily wetstock reconciliation showing book stock, closing dip and variance.', '8 min read', '<p>Many petrol stations still run on registers: a book for nozzle readings, a book for tank dips, a diary for credit customers and a calculator at the end of every shift. It works, until the owner asks a simple question such as <em>how much diesel did we actually lose last month?</em> and nobody can answer it without a weekend of adding up pages.</p>
<p>Getting the numbers right matters to customers and regulators too. When the Oil and Gas Regulatory Authority inspected 220 petrol pumps in 2018, it found 59 violating standards, mainly by dispensing less fuel than customers paid for.<sup><a href="#ref-4">[4]</a></sup> Accurate daily records protect an honest station as much as they expose problems.</p>
<p>At Text Tech Ai innovations we are building <a href="/products/petroa/"><strong>PetroA</strong></a>, a petrol station management system designed around exactly these daily checks. The checklist below is what we recommend to every station owner, and at the end we explain how PetroA is being built to make each step easier.</p>
<p>This article is for owners and managers who are thinking about moving to software. It explains where problems usually hide in a paper system, how fuel regulators and safety bodies recommend reconciling stock, and gives a practical checklist for making the switch without disrupting daily sales.</p>
<h2>The one calculation that matters most</h2>
<p>Fuel safety and environmental guidance around the world centres on the same daily calculation, usually called <strong>wetstock reconciliation</strong>.<sup><a href="#ref-1">[1]</a><a href="#ref-2">[2]</a></sup> For each tank, every day:</p>
<ul>
<li><strong>Book stock</strong> = opening stock + deliveries received − litres sold through the meters</li>
<li><strong>Variance</strong> = closing dip − book stock</li>
</ul>
<p>A small variance every day is normal, because of temperature changes and measurement limits. What matters is the <strong>trend</strong>. Ireland&#8217;s Health and Safety Authority advises owners to review losses and gains every day and to keep cumulative figures, because a slow leak that is invisible in any single day shows up clearly over weeks.<sup><a href="#ref-1">[1]</a></sup> In the United States, operators who rely on inventory control must record measurements every operating day and reconcile at least every 30 days, investigating when losses go beyond a set limit.<sup><a href="#ref-3">[3]</a></sup></p>
<h2>Where paper systems leak</h2>
<p>Paper registers are not the problem on their own. The problem is that each register is checked separately, often days later, so small mismatches never meet each other. These are the places we look first:</p>
<ul>
<li><strong>Shift handover.</strong> Opening and closing meter readings are written by hand. One wrong digit changes the litres sold for the whole shift, and the cash short or excess is then blamed on the wrong person.</li>
<li><strong>Meter sales against tank stock.</strong> When the reconciliation above is done monthly instead of daily, a leak, a calibration problem or theft can run for weeks.</li>
<li><strong>Deliveries.</strong> Guidance recommends recording the quantity on the delivery ticket, not the quantity you expected, and taking dips before and after unloading once the fuel has settled for a few minutes.<sup><a href="#ref-1">[1]</a></sup> On paper, these readings often end up in different books, so short deliveries are hard to prove later.</li>
<li><strong>Credit customers.</strong> Fleet and regular customers who pay later are tracked in a diary. Balances drift, slips go missing and month-end statements turn into arguments.</li>
<li><strong>Cash, card and digital payments.</strong> When payment methods are not separated per shift, a card settlement that arrives late looks like a cash shortage.</li>
</ul>
<h2>What good software should give you</h2>
<p>Before comparing products, decide what you need to see every day. For most stations it is a short list:</p>
<ol>
<li>A shift report that shows litres sold per nozzle, expected cash and actual cash, side by side.</li>
<li>A daily wetstock view per tank: opening stock, deliveries, meter sales, book stock, closing dip, variance and the running cumulative variance.</li>
<li>Credit customer accounts with every slip recorded and a balance that is always current.</li>
<li>Simple entry screens that a pump attendant or shift manager can use without long training sessions.</li>
<li>Reliable records when the internet is down. Many stations have weak connections, so software that keeps working offline and syncs later is far safer than a system that stops at the counter.</li>
</ol>
<h2>A checklist for the switch</h2>
<h3>1. Clean up your starting numbers</h3>
<p>Pick a start date, ideally the first day of a month. Take physical dips of every tank, record every nozzle totalizer and write down every credit customer balance. These become your opening figures. If the opening numbers are wrong, every report after them will be wrong too.</p>
<h3>2. Set up the station exactly as it is</h3>
<p>Enter every tank, its product and capacity, every dispenser and nozzle and which tank it draws from, and your current prices. Name things the way your staff already talk about them, so a shift manager recognizes Nozzle 3 immediately.</p>
<h3>3. Run paper and software together for two to four weeks</h3>
<p>Keep the registers going while staff enter the same readings into the software. Compare the two every day. Differences in this period are useful: they show you where the old process was unclear, and they build trust that the new numbers are right.</p>
<h3>4. Decide who enters what, and when</h3>
<p>Write down a short routine: who records readings at shift change, who records dips and deliveries, who approves a credit sale. For 24-hour stations, fix one closing time for the daily figures. Software only helps when the same person does the same step at the same time every day.</p>
<h3>5. Review one report every day</h3>
<p>Owners do not need twenty dashboards. Pick the daily variance per tank and the cash difference per shift, and look at them every morning. Investigate anything unusual the same day, while people still remember what happened.</p>
<h3>6. Keep up the physical checks</h3>
<p>Software does not replace good housekeeping. Safety guidance recommends checking tanks for water regularly, ideally daily and at least weekly, and having pump meters checked for accuracy at least once a year.<sup><a href="#ref-1">[1]</a></sup></p>
<h3>7. Retire the registers</h3>
<p>Once the software and the registers agree for a few weeks in a row, stop the duplicate paperwork. Keep the old books safely for your records, but make the software the single place where the day is closed.</p>
<h2>Common mistakes to avoid</h2>
<ul>
<li>Starting in the middle of a month with estimated opening stock.</li>
<li>Recording the expected delivery quantity instead of the ticketed one.</li>
<li>Letting several people share one login, so nobody knows who entered a reading.</li>
<li>Looking only at daily variance and ignoring the cumulative trend.</li>
<li>Skipping the parallel period because the first week looked fine.</li>
<li>Choosing software that only works with a stable internet connection.</li>
</ul>
<h2>Where to start</h2>
<p>If your station still closes the day on paper, start with two comparisons every single day: book stock against the closing dip for each tank, and expected cash against actual cash for each shift. Even before you choose software, doing these two checks daily will show you where your losses are.</p>
<h2>How PetroA supports your station</h2>
<p>PetroA is our petrol station operations software, built for the realities of local fuel stations: owners who want clear numbers every morning, staff who need simple screens, and internet connections that cannot always be trusted. Its purpose is to bring the separate registers, spreadsheets and phone messages described in this article into one system.</p>
<ul>
<li><strong>One place for daily operations.</strong> Sales, stock and shift records together, so the two daily comparisons in this article come from one source instead of three different books.</li>
<li><strong>Keeps working offline.</strong> Records continue to be captured when the connection drops, with a cloud backup once the station is back online, so a weak signal never stops the counter.</li>
<li><strong>Runs on the devices you already have.</strong> Designed for Windows, Mac and Android, so owners can check the day&#8217;s numbers from the office computer or a phone.</li>
<li><strong>Clear records for owners and managers.</strong> Numbers that are easy to check and hard to dispute, so a shortage is found the same day rather than at month end.</li>
</ul>
<p>PetroA is currently in development, and we are shaping it together with station owners. That is an advantage for early users: the way your station works today can directly influence how the software works tomorrow.</p>
<div style="background:#0B1220;border-radius:18px;padding:28px 28px 30px;margin:2em 0;color:#A5B4CC">
<p style="margin:0 0 6px;font:600 12px/16px Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#22D3EE">PetroA early access</p>
<p style="margin:0 0 10px;font:800 24px/1.25 Manrope,Inter,sans-serif;color:#fff">Run a fuel station? Help shape the software built for it.</p>
<p style="margin:0 0 18px;font-size:16px;line-height:1.6;color:#A5B4CC">Tell us how your station records sales, stock and shifts today. We will show you where PetroA fits and let you know as soon as early access opens.</p>
<p style="margin:0;display:flex;flex-wrap:wrap;gap:12px"><a class="tt-b" href="/products/petroa/" style="text-decoration:none;color:#fff">See PetroA</a> <a href="https://wa.me/923053492108?text=Hello%20Text%20Tech%20Solutions%2C%20I%20run%20a%20fuel%20station%20and%20would%20like%20to%20know%20more%20about%20PetroA%20early%20access." target="_blank" rel="noopener noreferrer" style="display:inline-flex;align-items:center;padding:14px 22px;border-radius:12px;border:1px solid rgba(255,255,255,.3);color:#fff;font-weight:600;text-decoration:none">Ask about early access on WhatsApp</a></p>
</div>
<p>Prefer a form? <a href="/start-a-project/">Send us your station&#8217;s details</a> and choose &#8220;Ask about a product&#8221;.</p>
<h2 id="references">References</h2>
<ol class="tt-refs">
<li id="ref-1">Health and Safety Authority, Ireland (2013). <em>Wetstock Reconciliation at Fuel Storage Facilities: An Operator&#8217;s Guide</em>. <a href="https://hsa.ie/eng/your_industry/flammable_liquids_and_fuels_retail_stores_-_new/information_and_guidance/wetstock_reconcilliation.pdf" target="_blank" rel="noopener noreferrer">hsa.ie (PDF)</a></li>
<li id="ref-2">US Environmental Protection Agency. <em>Doing Inventory Control Right: For Underground Storage Tanks</em>. <a href="https://archive.epa.gov/region4/usttoolkit/web/pdf/doinginventorycontrolrightnov1993.pdf" target="_blank" rel="noopener noreferrer">archive.epa.gov (PDF)</a></li>
<li id="ref-3">Texas Commission on Environmental Quality. Inventory Control for Petroleum Storage Tanks. <a href="https://www.tceq.texas.gov/assistance/industry/pst/inventory-control-for-psts" target="_blank" rel="noopener noreferrer">tceq.texas.gov</a></li>
<li id="ref-4">Associated Press of Pakistan (2018). OGRA inspects 220 petrol pumps, 59 detected compromising standards. <a href="https://www.app.com.pk/?p=116677" target="_blank" rel="noopener noreferrer">app.com.pk</a></li>
</ol>', FALSE, TRUE, '2026-10-20T15:07:32+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'petrol-station-paper-registers-to-software-checklist' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'petrol-station-paper-registers-to-software-checklist' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'petrol-station-paper-registers-to-software-checklist' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('website-cost-in-pakistan', 'Website Cost in Pakistan 2026: Price Guide (PKR)', 'How Much Does a Website Cost in Pakistan? (2026 Price Guide)', 'Website prices in Pakistan range from about Rs15,000 to over Rs350,000. Here is a clear 2026 breakdown by type of website, yearly costs, what drives the price and what to ask before you hire a developer.', 'How much does a website cost in Pakistan? 2026 price ranges in PKR for business websites, online stores and web apps, plus yearly costs and tips.', '', 'How Much Does a Website Cost in Pakistan? (2026 Price Guide)', '6 min read', '<p>&#8220;How much does a website cost?&#8221; is the first question almost every business owner in Pakistan asks us. The honest answer is that it depends on what the website needs to do. A five-page site for a clinic and an online store with 500 products are very different projects, and prices in the market range from about Rs15,000 to well over Rs350,000.<sup><a href="#ref-1">[1]</a></sup></p>
<p>This guide breaks down website development cost in Pakistan in 2026: typical price ranges by type of website, the yearly running costs most people forget, what pushes the price up, and how to make sure you get a website that actually brings in business.</p>
<h2>Quick answer: website prices in Pakistan in 2026</h2>
<p>These are typical market ranges reported for Pakistan.<sup><a href="#ref-1">[1]</a></sup> They are a guide, not a quote, and the final price always depends on your requirements.</p>
<table>
<thead>
<tr>
<th>Type of website</th>
<th>Typical price range (PKR)</th>
<th>Good for</th>
</tr>
</thead>
<tbody>
<tr>
<td>Basic business website</td>
<td>15,000 to 50,000</td>
<td>Small shops, freelancers, a simple online presence</td>
</tr>
<tr>
<td>Professional business website</td>
<td>30,000 to 100,000</td>
<td>Clinics, schools, restaurants, service companies</td>
</tr>
<tr>
<td>Small to medium online store (e-commerce)</td>
<td>50,000 to 300,000</td>
<td>Brands selling products online with payments and delivery</td>
</tr>
<tr>
<td>Advanced or custom website / web app</td>
<td>100,000 to 350,000+</td>
<td>Booking systems, portals, dashboards, SaaS products</td>
</tr>
<tr>
<td>Large custom or corporate platform</td>
<td>350,000 and above</td>
<td>Large companies, complex integrations</td>
</tr>
</tbody>
</table>
<h2>Yearly costs most people forget</h2>
<p>The design and development fee is usually a one-time cost. A website also has running costs every year:</p>
<ul>
<li><strong>Domain name</strong> (for example yourbusiness.com or .pk): roughly Rs1,800 and up per year, depending on the extension.<sup><a href="#ref-1">[1]</a></sup></li>
<li><strong>Hosting</strong>: shared hosting for a small business site commonly costs a few thousand to around Rs10,000 per year. Online stores with more traffic need more.<sup><a href="#ref-1">[1]</a></sup></li>
<li><strong>Maintenance and updates</strong>: WordPress, plugins and security updates, backups and small content changes. Professional maintenance is often quoted at Rs12,000 to Rs30,000 per year for advanced sites.<sup><a href="#ref-1">[1]</a></sup></li>
<li><strong>Premium themes or plugins</strong>, if your site uses paid tools.<sup><a href="#ref-2">[2]</a></sup></li>
</ul>
<p>Always ask your developer which of these are included in the quote, and who owns the domain and hosting account.</p>
<h2>What affects the cost of a website?</h2>
<h3>1. Number of pages and content</h3>
<p>A one-page site is cheaper than a ten-page site with service pages, a blog and a portfolio. If the developer also writes the content and sources images, that adds cost but often improves results.</p>
<h3>2. Custom design or a template</h3>
<p>A ready-made template is cheaper. A custom design built around your brand looks more premium and helps you stand out from competitors using the same theme.</p>
<h3>3. E-commerce features</h3>
<p>Product catalogues, cart, checkout, cash on delivery, online payments (JazzCash, Easypaisa, bank cards), delivery charges by city and order management all add development and testing time.</p>
<h3>4. Integrations and automation</h3>
<p>WhatsApp chat buttons, booking forms, CRM connections, email alerts and <a href="/blog/automate-whatsapp-orders-small-shop-pakistan/">WhatsApp order automation</a> save you hours every week, but each integration needs setup.</p>
<h3>5. SEO, speed and mobile design</h3>
<p>Most of your visitors will use a phone. A site built mobile-first, with fast loading, proper titles, schema and Google Search Console setup, ranks better and converts more visitors into enquiries. Cheap sites often skip this.</p>
<h3>6. Who builds it</h3>
<p>A freelancer, a website builder platform and an agency all price differently. The cheapest option can become expensive if the site is slow, not secure, or you cannot edit it without the original developer.</p>
<h2>Cheap website vs a website that brings business</h2>
<p>A website is not a business card anymore. In Pakistan, customers search Google for &#8220;dentist near me&#8221; or &#8220;website developer in Karachi&#8221;, compare a few options on their phone and contact the one that looks most trustworthy. A good website should:</p>
<ul>
<li>load quickly on mobile data,</li>
<li>explain clearly what you do and where you serve,</li>
<li>show prices, work samples or reviews that are real,</li>
<li>make it easy to call, WhatsApp or book in one tap,</li>
<li>be set up to appear in Google search.</li>
</ul>
<p>If a Rs20,000 website brings no enquiries, it is expensive. If a Rs80,000 website brings two new clients a month, it pays for itself quickly.</p>
<h2>Questions to ask before you hire a web developer in Pakistan</h2>
<ol>
<li>Will I own the domain, hosting and admin login?</li>
<li>Is the design mobile-first, and can I see live examples?</li>
<li>Is basic SEO included (titles, descriptions, sitemap, Search Console)?</li>
<li>How many revisions are included?</li>
<li>What are the yearly costs after launch?</li>
<li>Will you train me to update text and images myself?</li>
<li>How long will the project take?</li>
</ol>
<h2>How Text Tech Ai innovations prices websites</h2>
<p>At Text Tech Ai innovations in Karachi, we design and build fast, mobile-first websites, online stores and web apps for businesses across Pakistan and abroad. Every project is quoted after a short conversation about your goals, so you only pay for what your business needs. You own your domain, content and admin access, and every site is set up for Google search from day one.</p>
<p>See examples on our <a href="/services/web-development/">website development page</a>, or <a href="/start-a-project/">tell us about your project</a> for a free quote.</p>
<p><a class="tt-btn" href="https://wa.me/923053492108?text=Hi%2C%20I%20want%20a%20quote%20for%20a%20website" target="_blank" rel="noopener">Get a free website quote on WhatsApp</a></p>
<h2>Frequently asked questions</h2>
<details>
<summary>How much does a website cost in Pakistan?</summary>
<p>Typical market prices range from about Rs15,000 for a basic site to Rs30,000 to 100,000 for a professional business website, and Rs50,000 to 300,000 or more for an online store. Custom web apps and large platforms cost more.</p>
</details>
<details>
<summary>How much does an e-commerce website cost in Pakistan?</summary>
<p>A small to medium online store commonly costs Rs50,000 to Rs300,000, depending on the number of products, payment methods, delivery rules and custom design.</p>
</details>
<details>
<summary>Are there yearly charges after the website is built?</summary>
<p>Yes. You will usually pay yearly for the domain name and hosting, and optionally for maintenance, backups and updates.</p>
</details>
<details>
<summary>How long does it take to build a website?</summary>
<p>A simple business website can take one to two weeks. Online stores and custom web apps usually take several weeks, depending on content and features.</p>
</details>
<details>
<summary>Do you build websites outside Karachi?</summary>
<p>Yes. Text Tech Ai innovations is based in Karachi and builds websites for businesses across Pakistan and abroad, working online.</p>
</details>
<h2 id="references">References</h2>
<ol class="tt-refs">
<li id="ref-1">How much does a website cost in Pakistan? <em>GoDaddy Resources</em>, updated 19 December 2025. <a href="https://www.godaddy.com/resources/asia/skills/website-cost-in-pakistan" target="_blank" rel="noopener noreferrer">godaddy.com</a></li>
<li id="ref-2">WordPress website price in Pakistan. <em>HosterPK Blog</em>. <a href="https://blog.hosterpk.com/wordpress-website-price-in-pakistan/" target="_blank" rel="noopener noreferrer">blog.hosterpk.com</a></li>
</ol>', FALSE, TRUE, '2026-10-28T09:25:26+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'website-cost-in-pakistan' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'website-cost-in-pakistan' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'website-cost-in-pakistan' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_posts (slug, title, h1, excerpt, meta_description, cover_image, cover_alt, read_time, body_html, is_featured, is_published, published_at) VALUES ('whatsapp-automation-small-business-what-to-automate-first', 'WhatsApp Automation for Small Businesses: Where to Start', 'WhatsApp automation for small businesses: what to automate first', 'A practical guide to automating customer conversations on WhatsApp: the replies worth automating first, when you need the Business Platform, and how to keep a human in the loop.', 'Which WhatsApp replies to automate first, when you need the Business Platform API, and how to keep a person in the loop. A guide for small businesses.', '/images/whatsapp-automation-workflow-1024x576.webp', 'Diagram: a WhatsApp chat with an automated menu feeds a bot that saves leads, confirms orders, sends template reminders and hands over to a person.', '5 min read', '<p>Pakistan had about 117 million internet users and 194 million mobile connections in late 2025.<sup><a href="#ref-1">[1]</a></sup> For many small businesses, the conversation with those customers happens on WhatsApp. Customers ask for prices, send their location, confirm orders and complain, all in the same chat. When the business grows, the owner&#8217;s phone becomes the bottleneck: messages wait for hours, the same questions are answered again and again, and orders get lost between chats.</p>
<p>Automation can help, but only if you automate the right things first. This guide explains where to start, which WhatsApp tools you need, and what should stay with a person.</p>
<h2>Start with the questions you answer every day</h2>
<p>Open your chats from the last two weeks and count the questions that repeat. For most businesses the same handful come up constantly:</p>
<ul>
<li>What is the price of this item or service?</li>
<li>Where are you located and what are your timings?</li>
<li>Do you deliver to my area, and how long does it take?</li>
<li>Is this item available in another size or colour?</li>
<li>What is the status of my order?</li>
</ul>
<p>These are your first automation candidates. They have clear answers, they do not need judgement, and answering them instantly makes a visible difference to customers.</p>
<h2>Five workflows worth automating first</h2>
<h3>1. Instant first reply with a menu</h3>
<p>Greet every new message immediately and offer a short menu: prices, location and timings, place an order, track an order, talk to a person. Even this alone tells the customer they have been heard.</p>
<h3>2. Lead capture</h3>
<p>When someone asks about a service, collect the basics in the chat: name, city, what they need and a good time to call. Save it to a sheet or CRM so no enquiry depends on someone scrolling back through messages.</p>
<h3>3. Order and booking confirmation</h3>
<p>Send a confirmation with the order details, total and expected delivery or appointment time. Fewer customers message again to ask whether their order was received.</p>
<h3>4. Status updates and reminders</h3>
<p>Notify customers when an order is dispatched or when an appointment is tomorrow. Proactive updates reduce the number of where-is-my-order messages.</p>
<h3>5. Follow-up after a quote</h3>
<p>Many sales are lost simply because nobody followed up. A polite reminder a day or two after sending a quote, with an easy way to reply, recovers conversations that would otherwise go silent.</p>
<h2>Business app or Business Platform?</h2>
<p>The free <strong>WhatsApp Business app</strong> already includes automated messaging basics. You can set a greeting message that goes out automatically when a customer writes to you for the first time or after a long gap, and an away message that tells customers when you are unavailable, on a schedule you choose.<sup><a href="#ref-3">[3]</a></sup> Add a clear business profile, a catalogue and saved quick replies, and a single owner can handle a modest volume of chats well before paying for anything.</p>
<p>You need the <strong>WhatsApp Business Platform</strong> (the API) when you want several team members on one number, integration with your website, sheets, CRM or order system, chatbots that handle multi-step conversations, or messages triggered automatically by events such as a new order. The Platform has rules you must design around:<sup><a href="#ref-2">[2]</a></sup></p>
<ul>
<li><strong>The customer service window.</strong> When a customer messages you, a 24-hour window opens, and each new message from them resets it. Inside the window you can reply freely.</li>
<li><strong>Templates outside the window.</strong> Once the window closes, you can only send message templates that Meta has approved in advance. Reminders and follow-ups usually fall into this category, so write and submit those templates early.</li>
<li><strong>Opt-in.</strong> You may only message people who have agreed to receive messages from your business.</li>
</ul>
<h2>Speak your customers&#8217; language</h2>
<p>Customers write in Urdu, Roman Urdu, English, Sindhi and mixtures of all of them, often in the same sentence. A bot that only understands formal English will frustrate people quickly. Keep menus short and clear, accept simple replies such as numbers, and test your bot with real messages from your own chat history rather than imagined ones.</p>
<h2>Keep a person in the loop</h2>
<p>Automation should make your team faster, not hide them. Always offer a clear way to reach a person, and hand over automatically when:</p>
<ul>
<li>the customer is unhappy or reports a problem with an order,</li>
<li>the question involves money, refunds or exceptions to your policy,</li>
<li>the bot has misunderstood the customer twice.</li>
</ul>
<p>When the handover happens, the team member should see the whole conversation, so the customer never has to repeat themselves.</p>
<h2>Measure before and after</h2>
<p>Before you switch anything on, note a few simple numbers for a typical week: how many chats you receive, how long the first reply takes, and how many enquiries turn into orders. Check the same numbers a month after launch. This tells you honestly whether the automation is helping, and which step to improve next.</p>
<h2>A sensible order to work in</h2>
<ol>
<li>Set up your profile, catalogue, greeting, away messages and quick replies in the Business app.</li>
<li>List your repeated questions and write clear, short answers for each.</li>
<li>Automate the first reply, lead capture and order confirmation.</li>
<li>Write and get approval for templates for reminders and follow-ups, then add them.</li>
<li>Connect to your sheets, CRM or order system when the volume justifies it.</li>
</ol>
<p>Text Tech Ai innovations builds WhatsApp workflows, chatbots and voicebots for small businesses, including support for local languages. If you would like help deciding what to automate first, <a href="/start-a-project/">tell us about your business</a> or see our <a href="/services/">services</a>.</p>
<h2 id="references">References</h2>
<ol class="tt-refs">
<li id="ref-1">Kemp, S. Digital 2026: Pakistan. <em>DataReportal</em> (figures for October and December 2025, from Kepios and GSMA Intelligence). <a href="https://datareportal.com/reports/digital-2026-pakistan" target="_blank" rel="noopener noreferrer">datareportal.com/reports/digital-2026-pakistan</a></li>
<li id="ref-2">Meta. Send messages: customer service windows and template messages. <em>WhatsApp Business Platform documentation</em>. <a href="https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages" target="_blank" rel="noopener noreferrer">developers.facebook.com</a></li>
<li id="ref-3">How to use auto-reply messages on WhatsApp Business. <em>Business Insider India</em>. <a href="https://www.businessinsider.in/tech/apps/news/how-to-use-auto-reply-messages-from-whatsapp/articleshow/102900423.cms" target="_blank" rel="noopener noreferrer">businessinsider.in</a></li>
</ol>', FALSE, TRUE, '2026-10-20T15:07:34+00:00') ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, h1 = EXCLUDED.h1, body_html = EXCLUDED.body_html, cover_image = EXCLUDED.cover_image;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'whatsapp-automation-small-business-what-to-automate-first' AND bc.slug = 'ai-automation' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'whatsapp-automation-small-business-what-to-automate-first' AND bc.slug = 'business-optimization' ON CONFLICT DO NOTHING;
INSERT INTO public.blog_post_categories (post_id, category_id) SELECT bp.id, bc.id FROM public.blog_posts bp, public.blog_categories bc WHERE bp.slug = 'whatsapp-automation-small-business-what-to-automate-first' AND bc.slug = 'websites-software' ON CONFLICT DO NOTHING;
