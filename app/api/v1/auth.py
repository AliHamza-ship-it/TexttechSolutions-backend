from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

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
from app.services.supabase_service import supabase_auth_client

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest):
    data = await supabase_auth_client.sign_up(
        full_name=payload.full_name.strip(),
        email=str(payload.email).lower(),
        password=payload.password,
    )
    user = data.get("user") or data
    user_id = str(user.get("id") or "")
    if user_id:
        await repository.upsert_profile(
            user_id=user_id,
            full_name=payload.full_name.strip(),
            email=str(payload.email).lower(),
            email_verified=bool(user.get("email_confirmed_at") or user.get("confirmed_at")),
        )
    return {
        "message": "Account created. Please check your inbox and verify your email address before signing in.",
        "email": str(payload.email).lower(),
    }


@router.post("/login", response_model=AuthSessionResponse)
async def login(payload: LoginRequest, response: Response):
    session = await supabase_auth_client.sign_in_with_password(
        email=str(payload.email).lower(),
        password=payload.password,
    )
    access_token = session.get("access_token") or ""
    refresh_token = session.get("refresh_token") or ""
    user = session.get("user") or {}
    user_id = str(user.get("id") or "")
    meta = user.get("user_metadata") or {}
    full_name = str(meta.get("full_name") or user.get("email") or "").strip()
    email = str(user.get("email") or payload.email).lower()

    profile = await repository.upsert_profile(
        user_id=user_id,
        full_name=full_name,
        email=email,
        email_verified=True,
    )
    _, role = await repository.get_profile_and_role(user_id, user_jwt=access_token)
    csrf_token = set_auth_cookies(response, access_token=access_token, refresh_token=refresh_token)

    return AuthSessionResponse(
        user=UserProfileResponse(
            id=user_id,
            email=email,
            full_name=profile.get("full_name", full_name),
            company_name=profile.get("company_name", ""),
            phone=profile.get("phone", ""),
            email_verified=True,
            role=role,
        ),
        access_token=access_token,
        refresh_token=refresh_token,
        csrf_token=csrf_token,
        message="Signed in successfully.",
    )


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
async def verify_email(payload: VerifyEmailRequest):
    data = await supabase_auth_client.verify_otp_token_hash(payload.token_hash, payload.type)
    user = data.get("user") or {}
    user_id = str(user.get("id") or "")
    email = str(user.get("email") or "").lower()
    if user_id and email:
        meta = user.get("user_metadata") or {}
        await repository.upsert_profile(
            user_id=user_id,
            full_name=str(meta.get("full_name") or email),
            email=email,
            email_verified=True,
        )
    return {"verified": True, "message": "Email verified successfully. You can now sign in."}
