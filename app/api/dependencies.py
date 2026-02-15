from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.services.category_service import CategoryService
from app.domain.services.todo_service import TodoService
from app.infrastructure.database import get_session
from app.infrastructure.repositories.sqlalchemy_category_repository import (
    SqlAlchemyCategoryRepository,
)
from app.infrastructure.repositories.sqlalchemy_todo_repository import (
    SqlAlchemyTodoRepository,
)


def get_category_service(
    session: AsyncSession = Depends(get_session),
) -> CategoryService:
    return CategoryService(SqlAlchemyCategoryRepository(session))


def get_todo_service(
    session: AsyncSession = Depends(get_session),
) -> TodoService:
    return TodoService(
        SqlAlchemyTodoRepository(session),
        SqlAlchemyCategoryRepository(session),
    )
