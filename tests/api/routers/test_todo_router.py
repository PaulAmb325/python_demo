from httpx import AsyncClient


async def _create_category(client: AsyncClient) -> int:
    response = await client.post(
        "/api/categories/", json={"name": "Work", "description": "Work tasks"}
    )
    result: int = response.json()["id"]
    return result


async def test_create_todo(client: AsyncClient) -> None:
    category_id = await _create_category(client)

    response = await client.post(
        "/api/todos/",
        json={
            "title": "Buy milk",
            "description": "From the store",
            "category_id": category_id,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy milk"
    assert data["description"] == "From the store"
    assert data["completed"] is False
    assert data["category"]["id"] == category_id
    assert "created_at" in data


async def test_create_todo_category_not_found(client: AsyncClient) -> None:
    response = await client.post(
        "/api/todos/",
        json={"title": "Buy milk", "description": None, "category_id": 999},
    )

    assert response.status_code == 404


async def test_get_all_todos(client: AsyncClient) -> None:
    category_id = await _create_category(client)
    await client.post(
        "/api/todos/", json={"title": "Task 1", "category_id": category_id}
    )
    await client.post(
        "/api/todos/", json={"title": "Task 2", "category_id": category_id}
    )

    response = await client.get("/api/todos/")

    assert response.status_code == 200
    assert len(response.json()) == 2


async def test_get_todos_by_completed(client: AsyncClient) -> None:
    category_id = await _create_category(client)
    create = await client.post(
        "/api/todos/", json={"title": "Task", "category_id": category_id}
    )
    todo_id = create.json()["id"]
    await client.put(
        f"/api/todos/{todo_id}",
        json={
            "title": "Task",
            "completed": True,
            "category_id": category_id,
        },
    )

    completed = await client.get("/api/todos/", params={"completed": True})
    not_completed = await client.get("/api/todos/", params={"completed": False})

    assert len(completed.json()) == 1
    assert len(not_completed.json()) == 0


async def test_get_todos_by_category_id(client: AsyncClient) -> None:
    category_id = await _create_category(client)
    await client.post("/api/todos/", json={"title": "Task", "category_id": category_id})

    response = await client.get("/api/todos/", params={"category_id": category_id})

    assert response.status_code == 200
    assert len(response.json()) == 1


async def test_get_todo_by_id(client: AsyncClient) -> None:
    category_id = await _create_category(client)
    create = await client.post(
        "/api/todos/", json={"title": "Buy milk", "category_id": category_id}
    )
    todo_id = create.json()["id"]

    response = await client.get(f"/api/todos/{todo_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Buy milk"


async def test_get_todo_not_found(client: AsyncClient) -> None:
    response = await client.get("/api/todos/999")

    assert response.status_code == 404


async def test_update_todo(client: AsyncClient) -> None:
    category_id = await _create_category(client)
    create = await client.post(
        "/api/todos/",
        json={"title": "Buy milk", "description": "Old", "category_id": category_id},
    )
    todo_id = create.json()["id"]

    response = await client.put(
        f"/api/todos/{todo_id}",
        json={
            "title": "Updated",
            "description": "New",
            "completed": True,
            "category_id": category_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated"
    assert response.json()["completed"] is True


async def test_update_todo_not_found(client: AsyncClient) -> None:
    category_id = await _create_category(client)

    response = await client.put(
        "/api/todos/999",
        json={
            "title": "X",
            "completed": False,
            "category_id": category_id,
        },
    )

    assert response.status_code == 404


async def test_delete_todo(client: AsyncClient) -> None:
    category_id = await _create_category(client)
    create = await client.post(
        "/api/todos/", json={"title": "To delete", "category_id": category_id}
    )
    todo_id = create.json()["id"]

    response = await client.delete(f"/api/todos/{todo_id}")

    assert response.status_code == 204

    get_response = await client.get(f"/api/todos/{todo_id}")
    assert get_response.status_code == 404


async def test_delete_todo_not_found(client: AsyncClient) -> None:
    response = await client.delete("/api/todos/999")

    assert response.status_code == 404


async def test_create_todo_validation_error(client: AsyncClient) -> None:
    response = await client.post("/api/todos/", json={"title": "", "category_id": 1})

    assert response.status_code == 422
