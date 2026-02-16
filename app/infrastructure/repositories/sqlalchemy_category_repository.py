from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.exceptions import ResourceNotFoundException
from app.domain.models.category import Category
from app.infrastructure.entities.category_entity import CategoryEntity


class SqlAlchemyCategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, category: Category) -> Category:
        entity = CategoryEntity.from_domain(category)
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity.to_domain()

    async def find_by_id(self, category_id: int) -> Category | None:
        entity = await self.session.get(CategoryEntity, category_id)
        return entity.to_domain() if entity else None

    async def find_all(self) -> list[Category]:
        result = await self.session.execute(select(CategoryEntity))
        return [e.to_domain() for e in result.scalars().all()]

    async def find_by_name(self, name: str) -> Category | None:
        result = await self.session.execute(
            select(CategoryEntity).where(CategoryEntity.name == name)
        )
        entity = result.scalar_one_or_none()
        return entity.to_domain() if entity else None

    async def exists_by_name(self, name: str) -> bool:
        return await self.find_by_name(name) is not None

    async def update(self, category_id: int, category: Category) -> Category:
        entity = await self.session.get(CategoryEntity, category_id)
        if entity is None:
            raise ResourceNotFoundException("Category", "id", category_id)
        entity.name = category.name
        entity.description = category.description
        await self.session.flush()
        await self.session.refresh(entity)
        return entity.to_domain()

    async def delete(self, category_id: int) -> None:
        entity = await self.session.get(CategoryEntity, category_id)
        if entity is None:
            raise ResourceNotFoundException("Category", "id", category_id)
        await self.session.delete(entity)
        await self.session.flush()
