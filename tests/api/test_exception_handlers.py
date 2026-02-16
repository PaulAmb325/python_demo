from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_category_service
from app.main import app


@pytest.fixture
async def failing_client() -> AsyncGenerator[AsyncClient]:
    mock_service = AsyncMock()
    mock_service.get_all.side_effect = RuntimeError("secret internal detail")
    app.dependency_overrides[get_category_service] = lambda: mock_service

    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.pop(get_category_service)


async def test_not_found_response_format(client: AsyncClient) -> None:
    response = await client.get("/api/categories/999")

    assert response.status_code == 404
    data = response.json()
    assert data["status"] == 404
    assert data["error"] == "Not Found"
    assert "Category" in data["message"]
    assert "timestamp" in data


async def test_validation_error_response_format(client: AsyncClient) -> None:
    response = await client.post(
        "/api/categories/", json={"name": "", "description": None}
    )

    assert response.status_code == 422
    data = response.json()
    assert data["status"] == 422
    assert data["error"] == "Validation Error"
    assert data["message"] == "Validation failed"
    assert "field_errors" in data
    assert "name" in data["field_errors"]
    assert "timestamp" in data


async def test_validation_error_extra_field(client: AsyncClient) -> None:
    response = await client.post(
        "/api/categories/", json={"name": "Work", "unknown_field": "x"}
    )

    assert response.status_code == 422
    data = response.json()
    assert "field_errors" in data


async def test_validation_error_missing_required_field(client: AsyncClient) -> None:
    response = await client.post("/api/todos/", json={"title": "Test"})

    assert response.status_code == 422
    data = response.json()
    assert "category_id" in data["field_errors"]


async def test_unexpected_error_returns_500(failing_client: AsyncClient) -> None:
    response = await failing_client.get("/api/categories/")

    assert response.status_code == 500
    data = response.json()
    assert data["status"] == 500
    assert data["error"] == "Internal Server Error"
    assert data["message"] == "An unexpected error occurred"
    assert "timestamp" in data


async def test_unexpected_error_does_not_leak_details(
    failing_client: AsyncClient,
) -> None:
    response = await failing_client.get("/api/categories/")

    data = response.json()
    assert "secret" not in data["message"]
    assert "secret" not in data["error"]
