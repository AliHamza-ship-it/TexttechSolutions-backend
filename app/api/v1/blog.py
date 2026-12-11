from fastapi import APIRouter, Query

from app.database.repositories import repository
from app.schemas.content import BlogListResponse, BlogPostDetailDTO

router = APIRouter(prefix="/blog", tags=["Blog"])


@router.get("", response_model=BlogListResponse)
async def list_blog_posts(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
):
    return await repository.list_blog(category=category, search=search, page=page, page_size=page_size)


@router.get("/{slug}", response_model=BlogPostDetailDTO)
async def get_blog_post(slug: str):
    return await repository.get_blog_post(slug)
