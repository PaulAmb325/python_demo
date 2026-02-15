from app.domain.exceptions import ResourceNotFoundException
from app.domain.models.category import Category
from app.domain.ports.category_repository import CategoryRepository


class CategoryService:
    def __init__(self, repo: CategoryRepository) -> None:
        self.repo = repo

    async def create(self, category: Category) -> Category:
        return await self.repo.save(category)

    async def get_by_id(self, category_id: int) -> Category:
        category = await self.repo.find_by_id(category_id)
        if category is None:
            raise ResourceNotFoundException("Category", "id", category_id)
        return category

    async def get_all(self) -> list[Category]:
        return await self.repo.find_all()

    async def update(self, category_id: int, category: Category) -> Category:
        existing = await self.repo.find_by_id(category_id)
        if existing is None:
            raise ResourceNotFoundException("Category", "id", category_id)
        return await self.repo.update(category_id, category)

    async def delete(self, category_id: int) -> None:
        category = await self.repo.find_by_id(category_id)
        if category is None:
            raise ResourceNotFoundException("Category", "id", category_id)
        await self.repo.delete(category_id)
