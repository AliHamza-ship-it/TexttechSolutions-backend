from fastapi import APIRouter

from app.database.repositories import repository
from app.schemas.content import IndustryDTO, ProductDTO, ServiceDTO

router = APIRouter(tags=["Catalog"])


@router.get("/services", response_model=list[ServiceDTO])
async def list_services():
    return await repository.list_services()


@router.get("/products", response_model=list[ProductDTO])
async def list_products():
    return await repository.list_products()


@router.get("/products/{slug}", response_model=ProductDTO)
async def get_product(slug: str):
    return await repository.get_product(slug)


@router.get("/industries", response_model=list[IndustryDTO])
async def list_industries():
    return await repository.list_industries()
