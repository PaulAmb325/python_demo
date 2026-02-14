from typing import Self

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.models.category import Category
from app.infrastructure.database import Base


class CategoryEntity(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500))

    def to_domain(self) -> Category:
        return Category(id=self.id, name=self.name, description=self.description)

    @classmethod
    def from_domain(cls, category: Category) -> Self:
        entity = cls(name=category.name, description=category.description)
        if category.id is not None:
            entity.id = category.id
        return entity
