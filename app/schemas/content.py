from pydantic import BaseModel


class CategoryDTO(BaseModel):
    slug: str
    name: str
    description: str = ""


class BlogPostSummaryDTO(BaseModel):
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
    is_featured: bool
    published_at: str
    categories: list[CategoryDTO]


class BlogPostDetailDTO(BlogPostSummaryDTO):
    body_html: str
    related_posts: list[BlogPostSummaryDTO] = []


class BlogListResponse(BaseModel):
    items: list[BlogPostSummaryDTO]
    total: int
    page: int
    page_size: int
    categories: list[CategoryDTO]


class ServiceDTO(BaseModel):
    slug: str
    number_label: str
    title: str
    summary: str
    bullet_points: list[str]
    cta_label: str
    cta_href: str


class ProductDTO(BaseModel):
    slug: str
    name: str
    category_label: str
    tagline: str
    summary: str
    status_badges: list[str]
    features: list[str]
    image_url: str


class IndustryDTO(BaseModel):
    slug: str
    title: str
    summary: str
    audience: str
    challenges: list[str]
    solutions: list[str]
    tags: list[str]
