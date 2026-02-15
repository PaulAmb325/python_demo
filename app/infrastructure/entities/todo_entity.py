from datetime import datetime
from typing import Self

from sqlalchemy import ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.models.todo import Todo
from app.infrastructure.database import Base
from app.infrastructure.entities.category_entity import CategoryEntity


class TodoEntity(Base):
    __tablename__ = "todo"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000))
    completed: Mapped[bool] = mapped_column(default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"), nullable=False)
    category: Mapped[CategoryEntity] = relationship(lazy="selectin")

    def to_domain(self) -> Todo:
        return Todo(
            id=self.id,
            title=self.title,
            description=self.description,
            completed=self.completed,
            created_at=self.created_at,
            category=self.category.to_domain(),
        )

    @classmethod
    def from_domain(cls, todo: Todo) -> Self:
        if todo.category.id is None:
            raise ValueError("Cannot create TodoEntity from Todo with unsaved Category")
        entity = cls(
            title=todo.title,
            description=todo.description,
            completed=todo.completed,
            category_id=todo.category.id,
        )
        if todo.id is not None:
            entity.id = todo.id
        if todo.created_at is not None:
            entity.created_at = todo.created_at
        return entity
