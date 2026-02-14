from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    id: int | None
    name: str
    description: str | None
