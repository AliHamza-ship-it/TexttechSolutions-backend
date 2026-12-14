import html
import re
from typing import Any

import httpx

from app.core.config import get_settings

VERIFIED_KB: list[dict[str, Any]] = [
    {
        "id": "hello",
        "keywords": ["hi", "hello", "hey", "salam", "salaam", "assalam", "aoa"],
        "reply_html": "<p>Hello, and welcome to Text Tech Ai innovations. I can answer questions about our services, products, prices and how to start a project. What would you like to know?</p>",
        "chips": ["Our services", "Website development", "Products", "Contact us"],
        "wa": False,
    },
    {
        "id": "about",
        "keywords": ["about", "text tech", "company", "what do you do", "your business"],
        "reply_html": "<p><b>Text Tech Ai innovations</b> is a technology company based in Karachi, Pakistan. We help businesses grow, scale and go digital through four service areas:</p><ul><li>Websites and digital solutions</li><li>AI and business automation</li><li>Language AI and NLP for regional languages</li><li>Custom software, plus our own products</li></ul><p>We have delivered <b>200+ successful projects</b>. <a href='/about/'>Read more about us</a>.</p>",
        "chips": ["Our services", "Products", "Who founded it?"],
        "wa": False,
    },
    {
        "id": "founder",
        "keywords": ["founder", "owner", "ceo", "aakash", "missrani", "who started", "who runs"],
        "reply_html": "<p>Text Tech Ai innovations was founded by <b>Aakash Kumar Missrani</b>, a computational linguist and NLP researcher from Mithi, Tharparkar, now based in Karachi. He holds an MSc in Applied Linguistics and Text Analytics from HSE University and builds open language technology for Sindhi and related languages.</p><p><a href='/about/'>More about our story</a></p>",
        "chips": ["Language AI", "Our services"],
        "wa": False,
    },
    {
        "id": "services",
        "keywords": ["service", "services", "websites", "automation", "custom software", "offer"],
        "reply_html": "<p>We focus on four core areas:</p><ul><li><b>Digital Business Solutions:</b> Websites, online stores, landing pages and SEO setup</li><li><b>AI &amp; Business Automation:</b> WhatsApp automation, chatbots, voicebots and lead workflows</li><li><b>Language AI &amp; NLP:</b> Datasets, annotation, tokenizers and models for Sindhi, Urdu, Punjabi, Saraiki and Dhatki</li><li><b>Custom Software:</b> Operational tools and dashboards tailored to your workflow</li></ul><p><a href='/services/'>Explore all services</a></p>",
        "chips": ["Website development", "WhatsApp automation", "Language AI"],
        "wa": False,
    },
    {
        "id": "web",
        "keywords": ["website", "web development", "portfolio", "ecommerce", "online store", "landing page"],
        "reply_html": "<p>We design and build fast, mobile-first business websites, landing pages, online stores and custom web apps. Every build includes on-page SEO, structured data, Search Console setup, WhatsApp integration and handover training.</p><p><a href='/services/web-development/'>View portfolio &amp; packages</a></p>",
        "chips": ["Pricing & quotes", "How long does it take?"],
        "wa": True,
    },
    {
        "id": "whatsapp_automation",
        "keywords": ["whatsapp", "chatbot", "voicebot", "bot", "auto reply", "automate"],
        "reply_html": "<p>We build WhatsApp automation, AI chatbots and voicebots that answer common customer questions from your own information, capture leads and route enquiries to your team.</p><p><a href='/services/#automation'>Explore AI &amp; Automation</a></p>",
        "chips": ["Get a quote", "Contact us"],
        "wa": True,
    },
    {
        "id": "language_ai",
        "keywords": ["language", "nlp", "sindhi", "urdu", "punjabi", "saraiki", "dhatki", "dataset", "corpus", "tokenizer", "hugging face"],
        "reply_html": "<p>We build corpora, annotation pipelines, tokenizers, models and evaluation benchmarks for regional languages including <b>Sindhi, Urdu, Punjabi, Saraiki and Dhatki</b>, backed by open research on Hugging Face (10 public datasets, 14 models &amp; tokenizers).</p><p><a href='/language-ai/'>Explore Language AI</a></p>",
        "chips": ["Request a dataset", "Contact us"],
        "wa": True,
    },
    {
        "id": "products",
        "keywords": ["product", "products", "petroa", "petroos", "twinly", "extracto", "an1", "crm", "martbook", "ledger"],
        "reply_html": "<p>Our software products include:</p><ul><li><b>PetroA:</b> Petrol station operations software (Live demo · In development)</li><li><b>MartBook Ledger:</b> Grocery POS, inventory &amp; khata with double-entry accounting (Live demo · Early access)</li><li><b>AN1 CRM:</b> Leads, sales pipeline &amp; follow-ups workspace (In development)</li><li><b>Twinly:</b> Chrome extension for CV-grounded application writing (Private beta)</li><li><b>Extracto:</b> Google Maps business lead research to CSV</li></ul><p><a href='/products/'>Explore all products</a></p>",
        "chips": ["PetroA", "MartBook Ledger", "AN1 CRM", "Twinly"],
        "wa": False,
    },
    {
        "id": "pricing",
        "keywords": ["price", "pricing", "cost", "budget", "quote", "how much", "pkr", "charges", "packages"],
        "reply_html": "<p>Every project is scoped before quoting so you only pay for what you need. Share your requirements on <a href='/start-a-project/'>Start a Project</a> or WhatsApp and we will send a clear scope, timeline and quote — free of charge.</p>",
        "chips": ["Start a project", "Website development"],
        "wa": True,
    },
    {
        "id": "contact",
        "keywords": ["contact", "phone", "email", "call", "reach", "karachi", "location", "address"],
        "reply_html": "<p>You can reach us on WhatsApp at <b>+92 305 3492108</b>, by email at <a href='mailto:admin@texttechsolutions.com'>admin@texttechsolutions.com</a>, or via our <a href='/contact/'>contact page</a>. We are based in Karachi, Pakistan and work globally.</p>",
        "chips": ["Start a project", "Our services"],
        "wa": True,
    },
]


PRODUCT_NAMES = {"petroa", "petroos", "twinly", "extracto", "an1", "martbook"}


async def answer_genie_question(message: str) -> dict[str, Any]:
    """Answer visitor questions strictly from verified company KB, with optional AI provider grounding."""
    normalized = re.sub(r"[^a-z0-9\s]", " ", message.lower()).strip()
    tokens = set(normalized.split())

    best_entry = None
    best_score = 0
    for entry in VERIFIED_KB:
        score = 0
        for kw in entry["keywords"]:
            if " " in kw and kw in normalized:
                score += 3
            elif kw in PRODUCT_NAMES and kw in tokens:
                score += 3  # "tell me about PetroA" is about the product, not the company
            elif kw in tokens or kw in normalized:
                score += 1
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry and best_score > 0:
        return {
            "reply_html": best_entry["reply_html"],
            "chips": best_entry["chips"],
            "show_whatsapp": best_entry["wa"],
            "source": "verified-kb",
        }

    settings = get_settings()
    if settings.AI_PROVIDER == "gemini" and settings.AI_API_KEY:
        try:
            system_prompt = (
                "You are Text Tech Genie, the official assistant for Text Tech Ai innovations (Karachi, Pakistan). "
                "Answer ONLY using verified facts: 200+ delivered projects; 4 services (Digital Business Solutions, "
                "AI & Business Automation, Language AI & NLP for Sindhi/Urdu/Punjabi/Saraiki/Dhatki, Custom Software); "
                "5 products (PetroA petrol station software, MartBook Ledger grocery POS & double-entry accounting, "
                "AN1 CRM in development, Twinly Chrome extension in private beta, Extracto Google Maps CSV extractor); "
                "Founder Aakash Kumar Missrani; Contact +92 305 3492108 / admin@texttechsolutions.com. "
                "Never invent pricing, client names, or unverified claims. Keep reply concise in 2-3 sentences."
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.AI_MODEL}:generateContent"
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.post(
                    url,
                    params={"key": settings.AI_API_KEY},
                    json={
                        "contents": [{"parts": [{"text": f"{system_prompt}\n\nVisitor question: {message}"}]}],
                    },
                )
            if resp.status_code == 200:
                data = resp.json()
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if text:
                    return {
                        "reply_html": f"<p>{html.escape(text)}</p>",
                        "chips": ["Our services", "Products", "Start a project"],
                        "show_whatsapp": True,
                        "source": "gemini-grounded",
                    }
        except Exception:
            pass

    return {
        "reply_html": "<p>I can help with questions about Text Tech Ai innovations' services, software products, regional language AI, or starting a project. For specific project details, please chat with our team on WhatsApp.</p>",
        "chips": ["Our services", "Products", "Language AI", "Contact us"],
        "show_whatsapp": True,
        "source": "verified-kb-fallback",
    }
