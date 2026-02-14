from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.entities.category_entity import CategoryEntity
from app.infrastructure.repositories.category_repository import CategoryRepository


async def test_save_and_find_by_id(session: AsyncSession) -> None:
    repo = CategoryRepository(session)
    entity = CategoryEntity(name="Work", description="Work tasks")

    saved = await repo.save(entity)
    found = await repo.find_by_id(saved.id)

    assert found is not None
    assert found.name == "Work"
    assert found.description == "Work tasks"


async def test_find_by_name(session: AsyncSession) -> None:
    repo = CategoryRepository(session)
    await repo.save(CategoryEntity(name="Work", description="Work tasks"))

    found = await repo.find_by_name("Work")

    assert found is not None
    assert found.name == "Work"


async def test_find_by_name_returns_none_when_not_found(
    session: AsyncSession,
) -> None:
    repo = CategoryRepository(session)

    found = await repo.find_by_name("Nonexistent")

    assert found is None


async def test_exists_by_name(session: AsyncSession) -> None:
    repo = CategoryRepository(session)
    await repo.save(CategoryEntity(name="Work", description="Work tasks"))

    assert await repo.exists_by_name("Work") is True
    assert await repo.exists_by_name("Nonexistent") is False


async def test_find_all(session: AsyncSession) -> None:
    repo = CategoryRepository(session)
    await repo.save(CategoryEntity(name="Work", description="Work tasks"))
    await repo.save(CategoryEntity(name="Personal", description="Personal tasks"))

    categories = await repo.find_all()

    assert len(categories) == 2


async def test_delete(session: AsyncSession) -> None:
    repo = CategoryRepository(session)
    entity = await repo.save(CategoryEntity(name="Work", description="Work tasks"))

    await repo.delete(entity)

    assert await repo.find_by_id(entity.id) is None
