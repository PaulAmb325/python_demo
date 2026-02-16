from httpx import AsyncClient


async def test_create_category(client: AsyncClient) -> None:
    response = await client.post(
        "/api/categories/", json={"name": "Work", "description": "Work tasks"}
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Work"
    assert data["description"] == "Work tasks"
    assert "id" in data


async def test_get_all_categories(client: AsyncClient) -> None:
    await client.post("/api/categories/", json={"name": "Work", "description": None})
    await client.post(
        "/api/categories/", json={"name": "Personal", "description": None}
    )

    response = await client.get("/api/categories/")

    assert response.status_code == 200
    assert len(response.json()) == 2


async def test_get_category_by_id(client: AsyncClient) -> None:
    create = await client.post(
        "/api/categories/", json={"name": "Work", "description": "Work tasks"}
    )
    category_id = create.json()["id"]

    response = await client.get(f"/api/categories/{category_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Work"


async def test_get_category_not_found(client: AsyncClient) -> None:
    response = await client.get("/api/categories/999")

    assert response.status_code == 404


async def test_update_category(client: AsyncClient) -> None:
    create = await client.post(
        "/api/categories/", json={"name": "Work", "description": "Old"}
    )
    category_id = create.json()["id"]

    response = await client.put(
        f"/api/categories/{category_id}",
        json={"name": "Updated", "description": "New"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated"
    assert response.json()["description"] == "New"


async def test_update_category_not_found(client: AsyncClient) -> None:
    response = await client.put(
        "/api/categories/999", json={"name": "X", "description": None}
    )

    assert response.status_code == 404


async def test_delete_category(client: AsyncClient) -> None:
    create = await client.post(
        "/api/categories/", json={"name": "Work", "description": None}
    )
    category_id = create.json()["id"]

    response = await client.delete(f"/api/categories/{category_id}")

    assert response.status_code == 204

    get_response = await client.get(f"/api/categories/{category_id}")
    assert get_response.status_code == 404


async def test_delete_category_not_found(client: AsyncClient) -> None:
    response = await client.delete("/api/categories/999")

    assert response.status_code == 404


async def test_create_category_validation_error(client: AsyncClient) -> None:
    response = await client.post(
        "/api/categories/", json={"name": "", "description": None}
    )

    assert response.status_code == 422
