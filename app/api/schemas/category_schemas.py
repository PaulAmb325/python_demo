from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.category import Category


class CategoryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)

    def to_domain(self) -> Category:
        return Category(id=None, name=self.name, description=self.description)


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None

    @classmethod
    def from_domain(cls, category: Category) -> Self:
        if category.id is None:
            raise ValueError("Cannot create response from unsaved Category")
        return cls(id=category.id, name=category.name, description=category.description)
