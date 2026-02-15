from unittest.mock import AsyncMock

import pytest

from app.domain.exceptions import ResourceNotFoundException
from app.domain.models.category import Category
from app.domain.ports.category_repository import CategoryRepository
from app.domain.services.category_service import CategoryService


@pytest.fixture
def repo() -> AsyncMock:
    return AsyncMock(spec=CategoryRepository)


@pytest.fixture
def service(repo: AsyncMock) -> CategoryService:
    return CategoryService(repo)


async def test_create(service: CategoryService, repo: AsyncMock) -> None:
    repo.save.return_value = Category(id=1, name="Work", description="Work tasks")

    result = await service.create(
        Category(id=None, name="Work", description="Work tasks")
    )

    assert result == Category(id=1, name="Work", description="Work tasks")
    repo.save.assert_called_once()


async def test_get_by_id(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_by_id.return_value = Category(id=1, name="Work", description="Work tasks")

    result = await service.get_by_id(1)

    assert result == Category(id=1, name="Work", description="Work tasks")
    repo.find_by_id.assert_called_once_with(1)


async def test_get_by_id_not_found(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.get_by_id(999)


async def test_get_all(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_all.return_value = [
        Category(id=1, name="Work", description="Work tasks"),
        Category(id=2, name="Personal", description="Personal tasks"),
    ]

    result = await service.get_all()

    assert len(result) == 2
    assert result[0].name == "Work"
    assert result[1].name == "Personal"


async def test_update(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_by_id.return_value = Category(
        id=1, name="Work", description="Old description"
    )
    repo.update.return_value = Category(
        id=1, name="Updated", description="New description"
    )

    result = await service.update(
        1, Category(id=None, name="Updated", description="New description")
    )

    assert result.name == "Updated"
    assert result.description == "New description"
    repo.update.assert_called_once_with(
        1, Category(id=None, name="Updated", description="New description")
    )


async def test_update_not_found(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.update(999, Category(id=None, name="X", description=None))


async def test_delete(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_by_id.return_value = Category(id=1, name="Work", description="Work tasks")

    await service.delete(1)

    repo.delete.assert_called_once_with(1)


async def test_delete_not_found(service: CategoryService, repo: AsyncMock) -> None:
    repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.delete(999)
