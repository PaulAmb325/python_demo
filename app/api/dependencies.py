from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.services.category_service import CategoryService
from app.infrastructure.database import get_session
from app.infrastructure.repositories.sqlalchemy_category_repository import (
    SqlAlchemyCategoryRepository,
)


def get_category_service(
    session: AsyncSession = Depends(get_session),
) -> CategoryService:
    return CategoryService(SqlAlchemyCategoryRepository(session))
