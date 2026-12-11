from pydantic import BaseModel, Field


class EnquiryStatusUpdate(BaseModel):
    status: str = Field(..., min_length=2, max_length=40)


class BlogPostCreateRequest(BaseModel):
    slug: str = Field(..., min_length=3, max_length=160)
    title: str = Field(..., min_length=3, max_length=200)
    h1: str = Field(..., min_length=3, max_length=200)
    excerpt: str = Field(..., min_length=10, max_length=600)
    meta_description: str = Field(..., min_length=10, max_length=320)
    cover_image: str = Field(default="", max_length=400)
    cover_alt: str = Field(default="", max_length=300)
    read_time: str = Field(default="5 min read", max_length=40)
    body_html: str = Field(..., min_length=20)
    category_slugs: list[str] = Field(default_factory=list)
    is_featured: bool = False
    is_published: bool = True


class ProductUpdateRequest(BaseModel):
    name: str | None = None
    tagline: str | None = None
    summary: str | None = None
    status_badges: list[str] | None = None
    features: list[str] | None = None


class ServiceUpdateRequest(BaseModel):
    title: str | None = None
    summary: str | None = None
    bullet_points: list[str] | None = None
