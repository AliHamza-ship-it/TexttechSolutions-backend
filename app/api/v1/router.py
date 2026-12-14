from fastapi import APIRouter

from app.api.v1 import admin, auth, blog, catalog, clickup, contact, feedback, genie, newsletter, projects

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(contact.router)
api_router.include_router(projects.router)
api_router.include_router(newsletter.router)
api_router.include_router(blog.router)
api_router.include_router(catalog.router)
api_router.include_router(feedback.router)
api_router.include_router(genie.router)
api_router.include_router(admin.router)
api_router.include_router(clickup.router)
