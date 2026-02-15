from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models.category import Category
from app.infrastructure.repositories.sqlalchemy_category_repository import (
    SqlAlchemyCategoryRepository,
)


async def test_save_and_find_by_id(session: AsyncSession) -> None:
    repo = SqlAlchemyCategoryRepository(session)

    saved = await repo.save(Category(id=None, name="Work", description="Work tasks"))
    assert saved.id is not None

    found = await repo.find_by_id(saved.id)

    assert found is not None
    assert found.name == "Work"
    assert found.description == "Work tasks"


async def test_find_by_name(session: AsyncSession) -> None:
    repo = SqlAlchemyCategoryRepository(session)
    await repo.save(Category(id=None, name="Work", description="Work tasks"))

    found = await repo.find_by_name("Work")

    assert found is not None
    assert found.name == "Work"


async def test_find_by_name_returns_none_when_not_found(
    session: AsyncSession,
) -> None:
    repo = SqlAlchemyCategoryRepository(session)

    found = await repo.find_by_name("Nonexistent")

    assert found is None


async def test_exists_by_name(session: AsyncSession) -> None:
    repo = SqlAlchemyCategoryRepository(session)
    await repo.save(Category(id=None, name="Work", description="Work tasks"))

    assert await repo.exists_by_name("Work") is True
    assert await repo.exists_by_name("Nonexistent") is False


async def test_find_all(session: AsyncSession) -> None:
    repo = SqlAlchemyCategoryRepository(session)
    await repo.save(Category(id=None, name="Work", description="Work tasks"))
    await repo.save(Category(id=None, name="Personal", description="Personal tasks"))

    categories = await repo.find_all()

    assert len(categories) == 2


async def test_update(session: AsyncSession) -> None:
    repo = SqlAlchemyCategoryRepository(session)
    saved = await repo.save(Category(id=None, name="Work", description="Old"))

    assert saved.id is not None
    updated = await repo.update(
        saved.id, Category(id=None, name="Updated", description="New")
    )

    assert updated.name == "Updated"
    assert updated.description == "New"


async def test_delete(session: AsyncSession) -> None:
    repo = SqlAlchemyCategoryRepository(session)
    saved = await repo.save(Category(id=None, name="Work", description="Work tasks"))
    assert saved.id is not None

    await repo.delete(saved.id)

    assert await repo.find_by_id(saved.id) is None
