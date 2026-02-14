from dataclasses import dataclass
from datetime import datetime

from app.domain.models.category import Category


@dataclass(frozen=True)
class Todo:
    id: int | None
    title: str
    description: str | None
    completed: bool
    created_at: datetime | None
    category: Category
