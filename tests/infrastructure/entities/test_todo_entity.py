from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models.category import Category
from app.domain.models.todo import Todo
from app.infrastructure.entities.category_entity import CategoryEntity
from app.infrastructure.entities.todo_entity import TodoEntity


async def test_to_domain(session: AsyncSession) -> None:
    category_entity = CategoryEntity(name="Work", description="Work tasks")
    session.add(category_entity)
    await session.flush()
    await session.refresh(category_entity)

    todo_entity = TodoEntity(
        title="Buy milk",
        description="From the store",
        category_id=category_entity.id,
    )
    session.add(todo_entity)
    await session.flush()

    result = await session.execute(
        select(TodoEntity).where(TodoEntity.id == todo_entity.id)
    )
    loaded = result.scalar_one()

    domain = loaded.to_domain()

    assert domain.title == "Buy milk"
    assert domain.description == "From the store"
    assert domain.completed is False
    assert domain.created_at is not None
    assert domain.category == Category(
        id=category_entity.id, name="Work", description="Work tasks"
    )


def test_from_domain() -> None:
    category = Category(id=1, name="Work", description="Work tasks")
    category_entity = CategoryEntity(name="Work", description="Work tasks")
    category_entity.id = 1

    todo = Todo(
        id=5,
        title="Buy milk",
        description="From the store",
        completed=True,
        created_at=None,
        category=category,
    )

    entity = TodoEntity.from_domain(todo, category_entity)

    assert entity.id == 5
    assert entity.title == "Buy milk"
    assert entity.description == "From the store"
    assert entity.completed is True
    assert entity.category_id == 1


def test_from_domain_without_id() -> None:
    category = Category(id=1, name="Work", description="Work tasks")
    category_entity = CategoryEntity(name="Work", description="Work tasks")
    category_entity.id = 1

    todo = Todo(
        id=None,
        title="Buy milk",
        description=None,
        completed=False,
        created_at=None,
        category=category,
    )

    entity = TodoEntity.from_domain(todo, category_entity)

    assert entity.title == "Buy milk"
    assert entity.description is None
    assert entity.completed is False
    assert entity.category_id == 1
