from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ProfileRecord:
    id: str
    full_name: str
    email: str
    company_name: str = ""
    phone: str = ""
    email_verified: bool = False
    role: str = "user"
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class BlogPostRecord:
    id: str
    slug: str
    title: str
    h1: str
    excerpt: str
    meta_description: str
    cover_image: str
    cover_alt: str
    read_time: str
    author_name: str
    body_html: str
    is_featured: bool
    is_published: bool
    published_at: str
    categories: list[dict[str, str]] = field(default_factory=list)


@dataclass
class ServiceRecord:
    slug: str
    number_label: str
    title: str
    summary: str
    bullet_points: list[str]
    cta_label: str
    cta_href: str
    sort_order: int = 0


@dataclass
class ProductRecord:
    slug: str
    name: str
    category_label: str
    tagline: str
    summary: str
    status_badges: list[str]
    features: list[str]
    image_url: str
    sort_order: int = 0


@dataclass
class IndustryRecord:
    slug: str
    title: str
    summary: str
    audience: str
    challenges: list[str]
    solutions: list[str]
    tags: list[str]
    sort_order: int = 0
    extra: dict[str, Any] = field(default_factory=dict)
