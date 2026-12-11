from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from app.api.deps import RequestAuthContext, get_current_admin
from app.database.repositories import repository
from app.schemas.admin import (
    BlogPostCreateRequest,
    EnquiryStatusUpdate,
    ProductUpdateRequest,
    ServiceUpdateRequest,
)

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(get_current_admin)])


class UserRoleUpdate(BaseModel):
    role: str


@router.get("/overview")
async def get_admin_overview(ctx: RequestAuthContext = Depends(get_current_admin)):
    enquiries = await repository.admin_list_enquiries()
    subscribers = await repository.admin_list_subscribers()
    users = await repository.admin_list_users()
    blog = await repository.list_blog(page=1, page_size=50)
    return {
        "admin_email": ctx.user.email,
        "counts": {
            "contact_enquiries": len(enquiries["contact_enquiries"]),
            "project_enquiries": len(enquiries["project_enquiries"]),
            "waitlist_enquiries": len(enquiries["waitlist_enquiries"]),
            "feedback_submissions": len(enquiries["feedback_submissions"]),
            "newsletter_subscribers": len(subscribers),
            "users": len(users),
            "blog_posts": blog["total"],
        },
    }


@router.get("/enquiries")
async def list_all_enquiries():
    return await repository.admin_list_enquiries()


@router.patch("/enquiries/{kind}/{enquiry_id}")
async def update_enquiry_status(kind: str, enquiry_id: str, payload: EnquiryStatusUpdate):
    return await repository.admin_update_enquiry_status(kind, enquiry_id, payload.status)


@router.get("/subscribers")
async def list_subscribers():
    return await repository.admin_list_subscribers()


@router.get("/users")
async def list_users():
    return await repository.admin_list_users()


@router.patch("/users/{user_id}/role")
async def update_user_role(user_id: str, payload: UserRoleUpdate):
    return await repository.admin_update_user_role(user_id, payload.role)


@router.post("/blog", status_code=status.HTTP_201_CREATED)
async def create_blog_post(payload: BlogPostCreateRequest):
    return await repository.admin_create_blog_post(payload.model_dump())


@router.patch("/products/{slug}")
async def update_product(slug: str, payload: ProductUpdateRequest):
    return await repository.admin_update_product(slug, payload.model_dump())


@router.patch("/services/{slug}")
async def update_service(slug: str, payload: ServiceUpdateRequest):
    return await repository.admin_update_service(slug, payload.model_dump())


@router.get("/email-logs")
async def list_email_logs():
    return await repository.admin_list_email_logs()
