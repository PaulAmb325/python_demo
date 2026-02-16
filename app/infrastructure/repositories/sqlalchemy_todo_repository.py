from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.exceptions import ResourceNotFoundException
from app.domain.models.todo import Todo
from app.infrastructure.entities.todo_entity import TodoEntity


class SqlAlchemyTodoRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, todo: Todo) -> Todo:
        entity = TodoEntity.from_domain(todo)
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity.to_domain()

    async def find_by_id(self, todo_id: int) -> Todo | None:
        entity = await self.session.get(TodoEntity, todo_id)
        return entity.to_domain() if entity else None

    async def find_all(self) -> list[Todo]:
        result = await self.session.execute(
            select(TodoEntity).order_by(TodoEntity.created_at.desc())
        )
        return [e.to_domain() for e in result.scalars().all()]

    async def find_by_completed(self, completed: bool) -> list[Todo]:
        result = await self.session.execute(
            select(TodoEntity)
            .where(TodoEntity.completed == completed)
            .order_by(TodoEntity.created_at.desc())
        )
        return [e.to_domain() for e in result.scalars().all()]

    async def find_by_category_id(self, category_id: int) -> list[Todo]:
        result = await self.session.execute(
            select(TodoEntity)
            .where(TodoEntity.category_id == category_id)
            .order_by(TodoEntity.created_at.desc())
        )
        return [e.to_domain() for e in result.scalars().all()]

    async def update(self, todo_id: int, todo: Todo) -> Todo:
        entity = await self.session.get(TodoEntity, todo_id)
        if entity is None:
            raise ResourceNotFoundException("Todo", "id", todo_id)
        if todo.category.id is None:
            raise ValueError("Cannot update Todo with unsaved Category")
        entity.title = todo.title
        entity.description = todo.description
        entity.completed = todo.completed
        entity.category_id = todo.category.id
        await self.session.flush()
        await self.session.refresh(entity)
        return entity.to_domain()

    async def delete(self, todo_id: int) -> None:
        entity = await self.session.get(TodoEntity, todo_id)
        if entity is None:
            raise ResourceNotFoundException("Todo", "id", todo_id)
        await self.session.delete(entity)
        await self.session.flush()
