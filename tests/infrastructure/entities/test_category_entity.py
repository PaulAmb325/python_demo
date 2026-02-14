from app.domain.models.category import Category
from app.infrastructure.entities.category_entity import CategoryEntity


def test_to_domain() -> None:
    entity = CategoryEntity(name="Work", description="Work tasks")
    entity.id = 1

    domain = entity.to_domain()

    assert domain == Category(id=1, name="Work", description="Work tasks")


def test_from_domain() -> None:
    category = Category(id=1, name="Work", description="Work tasks")

    entity = CategoryEntity.from_domain(category)

    assert entity.id == 1
    assert entity.name == "Work"
    assert entity.description == "Work tasks"


def test_from_domain_without_id() -> None:
    category = Category(id=None, name="Work", description="Work tasks")

    entity = CategoryEntity.from_domain(category)

    assert entity.name == "Work"
    assert entity.description == "Work tasks"
