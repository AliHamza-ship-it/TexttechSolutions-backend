from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match.")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    access_token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("Passwords do not match.")
        return v


class VerifyEmailRequest(BaseModel):
    token_hash: str = Field(..., min_length=6)
    type: str = Field(default="signup")


class RefreshRequest(BaseModel):
    refresh_token: str | None = None


class ProfileUpdateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    company_name: str = Field(default="", max_length=160)
    phone: str = Field(default="", max_length=40)


class UserProfileResponse(BaseModel):
    id: str
    email: str
    full_name: str
    company_name: str = ""
    phone: str = ""
    email_verified: bool
    role: str = "user"


class AuthSessionResponse(BaseModel):
    user: UserProfileResponse
    access_token: str | None = None
    refresh_token: str | None = None
    csrf_token: str | None = None
    message: str = "Authenticated"
