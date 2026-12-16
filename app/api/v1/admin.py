from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.api.deps import RequestAuthContext, get_current_admin
from app.database.repositories import repository
from app.schemas.admin import (
    BlogPostCreateRequest,
    EnquiryStatusUpdate,
    ProductUpdateRequest,
    ServiceUpdateRequest,
)
from app.services.email_templates import render_email_template
from app.services.smtp_service import clean_address, smtp_service

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(get_current_admin)])


class UserRoleUpdate(BaseModel):
    role: str


@router.get("/overview")
async def get_admin_overview(ctx: RequestAuthContext = Depends(get_current_admin)):
    return {"admin_email": ctx.user.email, "counts": await repository.admin_overview_counts()}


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
async def list_email_logs(limit: int = Query(200, ge=1, le=500), status_filter: str = Query("", alias="status")):
    """Newest first. Each row has status, reason (error_message), provider, fallback_used and the per-attempt trail."""
    return await repository.admin_list_email_logs(limit=limit, status_filter=status_filter)


@router.get("/email-status")
async def email_status():
    """Which email transports are configured and in what order they are tried (no secrets)."""
    return smtp_service.status_summary()


class EmailTestRequest(BaseModel):
    provider: str = "auto"  # auto = normal order with fallback | resend | gmail | smtp = test only that transport


@router.post("/email-test")
async def send_test_email(payload: EmailTestRequest, ctx: RequestAuthContext = Depends(get_current_admin)):
    """Send a test email to the signed-in admin only, record it in the email log, and return every attempt."""
    to_email = clean_address(ctx.user.email)
    if not to_email:
        raise HTTPException(status_code=400, detail="Your admin account has no valid email address to send the test to.")
    only = payload.provider if payload.provider in ("resend", "gmail", "smtp") else None
    sent_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    subject = "[Text Tech] Email delivery test"
    plain, html = render_email_template(
        title="Email delivery test",
        intro="This test was sent from Admin > Email Logs. If you are reading it, email delivery works.",
        rows=[("Tested transport", only or "automatic (first choice, then fallback)"), ("Sent at", sent_at)],
    )
    result = await smtp_service.send_email(
        to_email=to_email, subject=subject, plain_text=plain, html_body=html, template_name="admin_test_email", only=only
    )
    await repository.log_email(to_email, subject, "admin_test_email", result)
    return {
        "to": to_email,
        "status": result["status"],
        "reason": result.get("reason", ""),
        "provider": result.get("provider", ""),
        "fallback_used": bool(result.get("fallback_used")),
        "attempts": result.get("attempts", []),
    }
