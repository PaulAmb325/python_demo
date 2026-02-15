from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models.category import Category
from app.domain.models.todo import Todo
from app.infrastructure.repositories.sqlalchemy_category_repository import (
    SqlAlchemyCategoryRepository,
)
from app.infrastructure.repositories.sqlalchemy_todo_repository import (
    SqlAlchemyTodoRepository,
)


async def _create_category(
    session: AsyncSession, name: str = "Work", description: str = "Work tasks"
) -> Category:
    repo = SqlAlchemyCategoryRepository(session)
    return await repo.save(Category(id=None, name=name, description=description))


def _todo(category: Category, title: str = "Buy milk", completed: bool = False) -> Todo:
    return Todo(
        id=None,
        title=title,
        description="From the store",
        completed=completed,
        created_at=None,
        category=category,
    )


async def test_save_and_find_by_id(session: AsyncSession) -> None:
    category = await _create_category(session)
    repo = SqlAlchemyTodoRepository(session)

    saved = await repo.save(_todo(category))
    assert saved.id is not None
    found = await repo.find_by_id(saved.id)

    assert found is not None
    assert found.title == "Buy milk"
    assert found.description == "From the store"
    assert found.completed is False
    assert found.category.id == category.id


async def test_created_at_is_set_automatically(session: AsyncSession) -> None:
    category = await _create_category(session)
    repo = SqlAlchemyTodoRepository(session)

    saved = await repo.save(_todo(category))

    assert saved.created_at is not None


async def test_find_by_completed(session: AsyncSession) -> None:
    category = await _create_category(session)
    repo = SqlAlchemyTodoRepository(session)
    await repo.save(_todo(category, title="Done task", completed=True))
    await repo.save(_todo(category, title="Open task", completed=False))

    completed = await repo.find_by_completed(completed=True)
    not_completed = await repo.find_by_completed(completed=False)

    assert len(completed) == 1
    assert completed[0].title == "Done task"
    assert len(not_completed) == 1
    assert not_completed[0].title == "Open task"


async def test_find_by_category_id(session: AsyncSession) -> None:
    work = await _create_category(session, "Work", "Work")
    personal = await _create_category(session, "Personal", "Personal")
    assert work.id is not None
    assert personal.id is not None

    repo = SqlAlchemyTodoRepository(session)
    await repo.save(_todo(work, title="Work task"))
    await repo.save(_todo(personal, title="Personal task"))

    work_todos = await repo.find_by_category_id(work.id)
    personal_todos = await repo.find_by_category_id(personal.id)

    assert len(work_todos) == 1
    assert work_todos[0].title == "Work task"
    assert len(personal_todos) == 1
    assert personal_todos[0].title == "Personal task"


async def test_find_all(session: AsyncSession) -> None:
    category = await _create_category(session)
    repo = SqlAlchemyTodoRepository(session)
    await repo.save(_todo(category, title="Task 1"))
    await repo.save(_todo(category, title="Task 2"))

    todos = await repo.find_all()

    assert len(todos) == 2


async def test_update(session: AsyncSession) -> None:
    category = await _create_category(session)
    repo = SqlAlchemyTodoRepository(session)
    saved = await repo.save(_todo(category))
    assert saved.id is not None

    updated_todo = Todo(
        id=None,
        title="Updated",
        description="New description",
        completed=True,
        created_at=None,
        category=category,
    )
    updated = await repo.update(saved.id, updated_todo)

    assert updated.title == "Updated"
    assert updated.description == "New description"
    assert updated.completed is True


async def test_delete(session: AsyncSession) -> None:
    category = await _create_category(session)
    repo = SqlAlchemyTodoRepository(session)
    saved = await repo.save(_todo(category))
    assert saved.id is not None

    await repo.delete(saved.id)

    assert await repo.find_by_id(saved.id) is None
