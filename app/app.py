import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.security import jwt_verifier
from app.database.client import db_client


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # fetch the Supabase signing keys in the background so the first login after a deploy is not the one that waits
    warm = asyncio.create_task(asyncio.to_thread(jwt_verifier.prewarm))
    yield
    warm.cancel()
    await db_client.aclose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        lifespan=lifespan,
        title="Text Tech Ai innovations API",
        version="1.0.0",
        description="FastAPI backend for Text Tech Ai innovations with Supabase Auth, PostgreSQL RLS, and SMTP-only mail delivery.",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
    )

    @app.get("/health", tags=["Health"])
    async def health_check():
        return {
            "status": "ok",
            "service": "texttech-backend",
            "environment": settings.APP_ENV,
            "smtp_configured": bool(settings.SMTP_HOST),
            "supabase_configured": bool(settings.SUPABASE_URL),
            "clickup_configured": settings.clickup_enabled,
        }

    app.include_router(api_router)
    return app


app = create_app()
