from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models.category import Category
from app.infrastructure.entities.todo_entity import TodoEntity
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


async def test_save_and_find_by_id(session: AsyncSession) -> None:
    category = await _create_category(session)
    assert category.id is not None
    repo = SqlAlchemyTodoRepository(session)
    entity = TodoEntity(
        title="Buy milk", description="From the store", category_id=category.id
    )

    saved = await repo.save(entity)
    found = await repo.find_by_id(saved.id)

    assert found is not None
    assert found.title == "Buy milk"
    assert found.description == "From the store"
    assert found.completed is False
    assert found.category_id == category.id


async def test_created_at_is_set_automatically(session: AsyncSession) -> None:
    category = await _create_category(session)
    assert category.id is not None
    repo = SqlAlchemyTodoRepository(session)
    entity = TodoEntity(title="Buy milk", category_id=category.id)

    saved = await repo.save(entity)

    assert saved.created_at is not None


async def test_find_by_completed(session: AsyncSession) -> None:
    category = await _create_category(session)
    assert category.id is not None
    repo = SqlAlchemyTodoRepository(session)
    await repo.save(
        TodoEntity(title="Done task", completed=True, category_id=category.id)
    )
    await repo.save(
        TodoEntity(title="Open task", completed=False, category_id=category.id)
    )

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
    await repo.save(TodoEntity(title="Work task", category_id=work.id))
    await repo.save(TodoEntity(title="Personal task", category_id=personal.id))

    work_todos = await repo.find_by_category_id(work.id)
    personal_todos = await repo.find_by_category_id(personal.id)

    assert len(work_todos) == 1
    assert work_todos[0].title == "Work task"
    assert len(personal_todos) == 1
    assert personal_todos[0].title == "Personal task"


async def test_find_all(session: AsyncSession) -> None:
    category = await _create_category(session)
    assert category.id is not None
    repo = SqlAlchemyTodoRepository(session)
    await repo.save(TodoEntity(title="Task 1", category_id=category.id))
    await repo.save(TodoEntity(title="Task 2", category_id=category.id))

    todos = await repo.find_all()

    assert len(todos) == 2


async def test_delete(session: AsyncSession) -> None:
    category = await _create_category(session)
    assert category.id is not None
    repo = SqlAlchemyTodoRepository(session)
    entity = await repo.save(TodoEntity(title="To delete", category_id=category.id))

    await repo.delete(entity)

    assert await repo.find_by_id(entity.id) is None
