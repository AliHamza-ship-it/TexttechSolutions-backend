import logging
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response, status

from app.api.deps import RequestAuthContext, extract_access_token, get_current_user
from app.core.config import get_settings
from app.core.cookies import clear_auth_cookies, set_auth_cookies
from app.core.csrf import verify_csrf_if_cookie_auth
from app.database.repositories import repository
from app.schemas.auth import (
    AuthSessionResponse,
    ForgotPasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserProfileResponse,
    VerifyEmailRequest,
)
from app.services import crm_sync
from app.services.supabase_service import supabase_auth_client

logger = logging.getLogger("texttech.auth")

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, background: BackgroundTasks):
    full_name = payload.full_name.strip()
    email = str(payload.email).lower()
    data = await supabase_auth_client.sign_up(full_name=full_name, email=email, password=payload.password)
    user = data.get("user") or data
    user_id = str(user.get("id") or "")
    confirmed = bool(user.get("email_confirmed_at") or user.get("confirmed_at"))
    if user_id:
        try:
            await repository.upsert_profile(user_id=user_id, full_name=full_name, email=email, email_verified=confirmed)
        except HTTPException as exc:
            # The Supabase Auth account already exists at this point. The profile row is created again on first
            # login, so do not show the visitor an error. The real cause is in the log (texttech.db).
            logger.warning("Profile row not created at sign-up for %s (status %s). It will be created at login.", user_id, exc.status_code)
        background.add_task(crm_sync.sync_signup, user_id, full_name, email)
    # "Confirm email" OFF in Supabase -> a session comes back straight away and the user can sign in now.
    needs_verification = not (confirmed or data.get("access_token"))
    return {
        "message": (
            "Account created. Please verify your email: open the link we sent you (check spam too), then sign in."
            if needs_verification
            else "Account created. You can sign in now."
        ),
        "email": email,
        "needs_verification": needs_verification,
    }


async def _session_response(response: Response, session: dict, fallback_email: str = "") -> AuthSessionResponse:
    """Shared by login and email verification: make sure the profile exists, read the role, set cookies."""
    access_token = session.get("access_token") or ""
    refresh_token = session.get("refresh_token") or ""
    user = session.get("user") or {}
    user_id = str(user.get("id") or "")
    meta = user.get("user_metadata") or {}
    email = str(user.get("email") or fallback_email).lower()
    full_name = str(meta.get("full_name") or email).strip()[:120]

    profile: dict = {}
    role = "user"
    try:
        profile = await repository.ensure_profile(user_id=user_id, full_name=full_name, email=email)
        _, role = await repository.get_profile_and_role(user_id, user_jwt=access_token)
    except HTTPException as exc:
        # Sign-in itself succeeded in Supabase. A database problem must not lock people out; it is logged
        # (texttech.db) and `uv run python scripts/check_supabase.py` explains it.
        logger.error("Signed in %s but the profile/role lookup failed (status %s).", user_id, exc.status_code)

    csrf_token = set_auth_cookies(response, access_token=access_token, refresh_token=refresh_token)
    return AuthSessionResponse(
        user=UserProfileResponse(
            id=user_id,
            email=email,
            full_name=profile.get("full_name") or full_name,
            company_name=profile.get("company_name") or "",
            phone=profile.get("phone") or "",
            email_verified=True,
            role=role,
        ),
        access_token=access_token,
        refresh_token=refresh_token,
        csrf_token=csrf_token,
        message="Signed in successfully.",
    )


@router.post("/login", response_model=AuthSessionResponse)
async def login(payload: LoginRequest, response: Response):
    session = await supabase_auth_client.sign_in_with_password(
        email=str(payload.email).lower(),
        password=payload.password,
    )
    return await _session_response(response, session, fallback_email=str(payload.email))


@router.post("/logout")
async def logout(request: Request, response: Response):
    verify_csrf_if_cookie_auth(request)
    token = extract_access_token(request)
    if token:
        try:
            await supabase_auth_client.sign_out(token)
        except Exception:
            pass
    clear_auth_cookies(response)
    return {"message": "Signed out."}


@router.post("/refresh", response_model=AuthSessionResponse)
async def refresh_session(request: Request, response: Response, payload: RefreshRequest | None = None):
    settings = get_settings()
    token = (payload.refresh_token if payload and payload.refresh_token else None) or request.cookies.get(settings.REFRESH_COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token is missing.")
    session = await supabase_auth_client.refresh_session(token)
    access_token = session.get("access_token") or ""
    refresh_token = session.get("refresh_token") or ""
    user = session.get("user") or {}
    user_id = str(user.get("id") or "")
    email = str(user.get("email") or "").lower()
    profile, role = await repository.get_profile_and_role(user_id, user_jwt=access_token)
    csrf_token = set_auth_cookies(response, access_token=access_token, refresh_token=refresh_token)
    return AuthSessionResponse(
        user=UserProfileResponse(
            id=user_id,
            email=email,
            full_name=(profile or {}).get("full_name", email),
            company_name=(profile or {}).get("company_name", ""),
            phone=(profile or {}).get("phone", ""),
            email_verified=True,
            role=role,
        ),
        access_token=access_token,
        refresh_token=refresh_token,
        csrf_token=csrf_token,
        message="Session refreshed.",
    )


@router.get("/me", response_model=UserProfileResponse)
async def get_me(ctx: RequestAuthContext = Depends(get_current_user)):
    profile, role = await repository.get_profile_and_role(ctx.user.user_id, user_jwt=ctx.token)
    return UserProfileResponse(
        id=ctx.user.user_id,
        email=(profile or {}).get("email") or ctx.user.email,
        full_name=(profile or {}).get("full_name") or ctx.user.email,
        company_name=(profile or {}).get("company_name", ""),
        phone=(profile or {}).get("phone", ""),
        email_verified=ctx.user.email_verified or bool((profile or {}).get("email_verified")),
        role=role,
    )


@router.patch("/me", response_model=UserProfileResponse)
async def update_me(payload: ProfileUpdateRequest, ctx: RequestAuthContext = Depends(get_current_user)):
    updated = await repository.update_own_profile(
        user_id=ctx.user.user_id,
        user_jwt=ctx.token,
        payload=payload.model_dump(),
    )
    return UserProfileResponse(
        id=ctx.user.user_id,
        email=updated.get("email") or ctx.user.email,
        full_name=updated.get("full_name") or payload.full_name,
        company_name=updated.get("company_name", ""),
        phone=updated.get("phone", ""),
        email_verified=ctx.user.email_verified or bool(updated.get("email_verified")),
        role=ctx.role,
    )


@router.get("/my-enquiries")
async def get_my_enquiries(ctx: RequestAuthContext = Depends(get_current_user)):
    return await repository.list_user_enquiries(user_id=ctx.user.user_id, user_jwt=ctx.token)


@router.post("/forgot-password")
async def forgot_password(payload: ForgotPasswordRequest):
    try:
        await supabase_auth_client.send_password_reset(str(payload.email).lower())
    except HTTPException:
        pass
    # Always return neutral response to prevent account enumeration
    return {"message": "If an account exists for that email, password reset instructions have been sent."}


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest):
    await supabase_auth_client.update_password(payload.access_token, payload.new_password)
    return {"message": "Your password has been updated. You may now sign in with your new password."}


@router.post("/verify-email")
async def verify_email(payload: VerifyEmailRequest, response: Response):
    # A) Default Supabase email: Supabase already confirmed the address and handed us a session in the URL.
    #    We never trust it blindly: Supabase is asked who the token belongs to.
    if payload.access_token:
        user = await supabase_auth_client.get_user_by_token(payload.access_token)
        if not (user.get("email_confirmed_at") or user.get("confirmed_at")):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This email address is not confirmed yet.")
        session = {"access_token": payload.access_token, "refresh_token": payload.refresh_token or "", "user": user}
        result = await _session_response(response, session)
        result.message = "Email verified. You are now signed in."
        return {"verified": True, "signed_in": True, **result.model_dump()}

    # B) Custom email template with {{ .TokenHash }}: verify it here.
    data = await supabase_auth_client.verify_otp_token_hash(payload.token_hash or "", payload.type)
    if data.get("access_token"):
        result = await _session_response(response, data)
        result.message = "Email verified. You are now signed in."
        return {"verified": True, "signed_in": True, **result.model_dump()}
    user = data.get("user") or {}
    user_id = str(user.get("id") or "")
    email = str(user.get("email") or "").lower()
    if user_id and email:
        meta = user.get("user_metadata") or {}
        try:
            await repository.ensure_profile(user_id=user_id, full_name=str(meta.get("full_name") or email)[:120], email=email)
        except HTTPException:
            logger.error("Email verified for %s but the profile row could not be updated.", user_id)
    return {"verified": True, "signed_in": False, "message": "Email verified successfully. You can now sign in."}
