from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.entities.todo_entity import TodoEntity


class SqlAlchemyTodoRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, entity: TodoEntity) -> TodoEntity:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def find_by_id(self, entity_id: int) -> TodoEntity | None:
        return await self.session.get(TodoEntity, entity_id)

    async def find_all(self) -> list[TodoEntity]:
        result = await self.session.execute(
            select(TodoEntity).order_by(TodoEntity.created_at.desc())
        )
        return list(result.scalars().all())

    async def find_by_completed(self, completed: bool) -> list[TodoEntity]:
        result = await self.session.execute(
            select(TodoEntity)
            .where(TodoEntity.completed == completed)
            .order_by(TodoEntity.created_at.desc())
        )
        return list(result.scalars().all())

    async def find_by_category_id(self, category_id: int) -> list[TodoEntity]:
        result = await self.session.execute(
            select(TodoEntity)
            .where(TodoEntity.category_id == category_id)
            .order_by(TodoEntity.created_at.desc())
        )
        return list(result.scalars().all())

    async def delete(self, entity: TodoEntity) -> None:
        await self.session.delete(entity)
        await self.session.flush()
