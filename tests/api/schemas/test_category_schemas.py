import pytest
from pydantic import ValidationError

from app.api.schemas.category_schemas import CategoryRequest, CategoryResponse
from app.domain.models.category import Category


class TestCategoryRequest:
    def test_valid_request(self) -> None:
        request = CategoryRequest(name="Work", description="Work tasks")

        assert request.name == "Work"
        assert request.description == "Work tasks"

    def test_name_is_required(self) -> None:
        with pytest.raises(ValidationError):
            CategoryRequest(description="Work tasks")  # type: ignore[call-arg]

    def test_name_must_not_be_empty(self) -> None:
        with pytest.raises(ValidationError):
            CategoryRequest(name="", description="Work tasks")

    def test_name_must_not_exceed_100_chars(self) -> None:
        with pytest.raises(ValidationError):
            CategoryRequest(name="a" * 101)

    def test_description_is_optional(self) -> None:
        request = CategoryRequest(name="Work")

        assert request.description is None

    def test_description_must_not_exceed_500_chars(self) -> None:
        with pytest.raises(ValidationError):
            CategoryRequest(name="Work", description="a" * 501)

    def test_to_domain(self) -> None:
        request = CategoryRequest(name="Work", description="Work tasks")

        domain = request.to_domain()

        assert domain == Category(id=None, name="Work", description="Work tasks")


class TestCategoryResponse:
    def test_from_domain(self) -> None:
        category = Category(id=1, name="Work", description="Work tasks")

        response = CategoryResponse.from_domain(category)

        assert response.id == 1
        assert response.name == "Work"
        assert response.description == "Work tasks"
