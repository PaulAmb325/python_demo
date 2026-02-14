from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.entities.category_entity import CategoryEntity


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, entity: CategoryEntity) -> CategoryEntity:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def find_by_id(self, entity_id: int) -> CategoryEntity | None:
        return await self.session.get(CategoryEntity, entity_id)

    async def find_all(self) -> list[CategoryEntity]:
        result = await self.session.execute(select(CategoryEntity))
        return list(result.scalars().all())

    async def find_by_name(self, name: str) -> CategoryEntity | None:
        result = await self.session.execute(
            select(CategoryEntity).where(CategoryEntity.name == name)
        )
        return result.scalar_one_or_none()

    async def exists_by_name(self, name: str) -> bool:
        result = await self.find_by_name(name)
        return result is not None

    async def delete(self, entity: CategoryEntity) -> None:
        await self.session.delete(entity)
        await self.session.flush()
