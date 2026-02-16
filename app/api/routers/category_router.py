from fastapi import APIRouter, Depends

from app.api.dependencies import get_category_service
from app.api.schemas.category_schemas import CategoryRequest, CategoryResponse
from app.domain.services.category_service import CategoryService

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.post("/", status_code=201)
async def create(
    request: CategoryRequest,
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    created = await service.create(request.to_domain())
    return CategoryResponse.from_domain(created)


@router.get("/")
async def get_all(
    service: CategoryService = Depends(get_category_service),
) -> list[CategoryResponse]:
    categories = await service.get_all()
    return [CategoryResponse.from_domain(c) for c in categories]


@router.get("/{category_id}")
async def get_by_id(
    category_id: int,
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    category = await service.get_by_id(category_id)
    return CategoryResponse.from_domain(category)


@router.put("/{category_id}")
async def update(
    category_id: int,
    request: CategoryRequest,
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    updated = await service.update(category_id, request.to_domain())
    return CategoryResponse.from_domain(updated)


@router.delete("/{category_id}", status_code=204)
async def delete(
    category_id: int,
    service: CategoryService = Depends(get_category_service),
) -> None:
    await service.delete(category_id)
