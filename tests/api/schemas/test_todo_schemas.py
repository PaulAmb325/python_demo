from datetime import datetime

import pytest
from pydantic import ValidationError

from app.api.schemas.todo_schemas import (
    CreateTodoRequest,
    TodoResponse,
    UpdateTodoRequest,
)
from app.domain.models.category import Category
from app.domain.models.todo import Todo


class TestCreateTodoRequest:
    def test_valid_request(self) -> None:
        request = CreateTodoRequest(
            title="Buy milk", description="From the store", category_id=1
        )

        assert request.title == "Buy milk"
        assert request.description == "From the store"
        assert request.category_id == 1

    def test_title_is_required(self) -> None:
        with pytest.raises(ValidationError):
            CreateTodoRequest(description="From the store", category_id=1)  # type: ignore[call-arg]

    def test_title_must_not_be_empty(self) -> None:
        with pytest.raises(ValidationError):
            CreateTodoRequest(title="", category_id=1)

    def test_title_must_not_exceed_200_chars(self) -> None:
        with pytest.raises(ValidationError):
            CreateTodoRequest(title="a" * 201, category_id=1)

    def test_category_id_is_required(self) -> None:
        with pytest.raises(ValidationError):
            CreateTodoRequest(title="Buy milk")  # type: ignore[call-arg]

    def test_description_is_optional(self) -> None:
        request = CreateTodoRequest(title="Buy milk", category_id=1)

        assert request.description is None

    def test_to_domain(self) -> None:
        request = CreateTodoRequest(
            title="Buy milk", description="From the store", category_id=1
        )
        category = Category(id=1, name="Work", description="Work tasks")

        domain = request.to_domain(category)

        assert domain.title == "Buy milk"
        assert domain.description == "From the store"
        assert domain.completed is False
        assert domain.category == category


class TestUpdateTodoRequest:
    def test_valid_request(self) -> None:
        request = UpdateTodoRequest(
            title="Buy milk",
            description="From the store",
            completed=True,
            category_id=1,
        )

        assert request.title == "Buy milk"
        assert request.completed is True

    def test_completed_is_required(self) -> None:
        with pytest.raises(ValidationError):
            UpdateTodoRequest(title="Buy milk", category_id=1)  # type: ignore[call-arg]

    def test_to_domain(self) -> None:
        request = UpdateTodoRequest(
            title="Buy milk",
            description="Updated",
            completed=True,
            category_id=1,
        )
        category = Category(id=1, name="Work", description="Work tasks")

        domain = request.to_domain(category)

        assert domain.title == "Buy milk"
        assert domain.completed is True
        assert domain.category == category


class TestTodoResponse:
    def test_from_domain(self) -> None:
        now = datetime(2025, 1, 15, 10, 30, 0)
        category = Category(id=1, name="Work", description="Work tasks")
        todo = Todo(
            id=5,
            title="Buy milk",
            description="From the store",
            completed=False,
            created_at=now,
            category=category,
        )

        response = TodoResponse.from_domain(todo)

        assert response.id == 5
        assert response.title == "Buy milk"
        assert response.description == "From the store"
        assert response.completed is False
        assert response.created_at == now
        assert response.category.id == 1
        assert response.category.name == "Work"
