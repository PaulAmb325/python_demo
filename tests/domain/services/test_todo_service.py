from datetime import datetime
from unittest.mock import AsyncMock

import pytest

from app.domain.exceptions import ResourceNotFoundException
from app.domain.models.category import Category
from app.domain.models.todo import Todo
from app.domain.ports.category_repository import CategoryRepository
from app.domain.ports.todo_repository import TodoRepository
from app.domain.services.todo_service import TodoService

CATEGORY = Category(id=1, name="Work", description="Work tasks")


def _todo(
    id: int | None = None,
    title: str = "Buy milk",
    completed: bool = False,
) -> Todo:
    return Todo(
        id=id,
        title=title,
        description=None,
        completed=completed,
        created_at=datetime(2024, 1, 1) if id is not None else None,
        category=CATEGORY,
    )


@pytest.fixture
def todo_repo() -> AsyncMock:
    return AsyncMock(spec=TodoRepository)


@pytest.fixture
def category_repo() -> AsyncMock:
    return AsyncMock(spec=CategoryRepository)


@pytest.fixture
def service(todo_repo: AsyncMock, category_repo: AsyncMock) -> TodoService:
    return TodoService(todo_repo, category_repo)


async def test_create(
    service: TodoService, todo_repo: AsyncMock, category_repo: AsyncMock
) -> None:
    category_repo.find_by_id.return_value = CATEGORY
    todo_repo.save.return_value = _todo(id=1)

    result = await service.create(_todo())

    assert result.id == 1
    category_repo.find_by_id.assert_called_once_with(1)
    todo_repo.save.assert_called_once()


async def test_create_category_not_found(
    service: TodoService, category_repo: AsyncMock
) -> None:
    category_repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.create(_todo())


async def test_get_by_id(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_by_id.return_value = _todo(id=1)

    result = await service.get_by_id(1)

    assert result.id == 1
    todo_repo.find_by_id.assert_called_once_with(1)


async def test_get_by_id_not_found(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.get_by_id(999)


async def test_get_all(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_all.return_value = [_todo(id=1), _todo(id=2, title="Task 2")]

    result = await service.get_all()

    assert len(result) == 2


async def test_get_by_completed(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_by_completed.return_value = [_todo(id=1, completed=True)]

    result = await service.get_by_completed(completed=True)

    assert len(result) == 1
    assert result[0].completed is True
    todo_repo.find_by_completed.assert_called_once_with(True)


async def test_get_by_category_id(
    service: TodoService, todo_repo: AsyncMock, category_repo: AsyncMock
) -> None:
    category_repo.find_by_id.return_value = CATEGORY
    todo_repo.find_by_category_id.return_value = [_todo(id=1)]

    result = await service.get_by_category_id(1)

    assert len(result) == 1
    category_repo.find_by_id.assert_called_once_with(1)


async def test_get_by_category_id_not_found(
    service: TodoService, category_repo: AsyncMock
) -> None:
    category_repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.get_by_category_id(999)


async def test_update(
    service: TodoService, todo_repo: AsyncMock, category_repo: AsyncMock
) -> None:
    todo_repo.find_by_id.return_value = _todo(id=1)
    category_repo.find_by_id.return_value = CATEGORY
    todo_repo.update.return_value = _todo(id=1, title="Updated", completed=True)

    result = await service.update(1, _todo(title="Updated", completed=True))

    assert result.title == "Updated"
    assert result.completed is True
    todo_repo.update.assert_called_once()


async def test_update_not_found(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.update(999, _todo())


async def test_update_category_not_found(
    service: TodoService, todo_repo: AsyncMock, category_repo: AsyncMock
) -> None:
    todo_repo.find_by_id.return_value = _todo(id=1)
    category_repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.update(1, _todo())


async def test_delete(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_by_id.return_value = _todo(id=1)

    await service.delete(1)

    todo_repo.delete.assert_called_once_with(1)


async def test_delete_not_found(service: TodoService, todo_repo: AsyncMock) -> None:
    todo_repo.find_by_id.return_value = None

    with pytest.raises(ResourceNotFoundException):
        await service.delete(999)
