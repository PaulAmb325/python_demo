from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from app.api.schemas.category_schemas import CategoryResponse
from app.domain.models.category import Category
from app.domain.models.todo import Todo


class CreateTodoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    category_id: int

    def to_domain(self, category: Category) -> Todo:
        return Todo(
            id=None,
            title=self.title,
            description=self.description,
            completed=False,
            created_at=None,
            category=category,
        )


class UpdateTodoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    completed: bool
    category_id: int

    def to_domain(self, category: Category) -> Todo:
        return Todo(
            id=None,
            title=self.title,
            description=self.description,
            completed=self.completed,
            created_at=None,
            category=category,
        )


class TodoResponse(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool
    created_at: datetime
    category: CategoryResponse

    @classmethod
    def from_domain(cls, todo: Todo) -> Self:
        if todo.id is None:
            raise ValueError("Cannot create response from unsaved Todo")
        if todo.created_at is None:
            raise ValueError("Cannot create response from Todo without created_at")
        return cls(
            id=todo.id,
            title=todo.title,
            description=todo.description,
            completed=todo.completed,
            created_at=todo.created_at,
            category=CategoryResponse.from_domain(todo.category),
        )
