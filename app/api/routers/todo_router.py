from fastapi import APIRouter, Depends

from app.api.dependencies import get_category_service, get_todo_service
from app.api.schemas.todo_schemas import (
    CreateTodoRequest,
    TodoResponse,
    UpdateTodoRequest,
)
from app.domain.services.category_service import CategoryService
from app.domain.services.todo_service import TodoService

router = APIRouter(prefix="/api/todos", tags=["todos"])


@router.post("/", status_code=201)
async def create(
    request: CreateTodoRequest,
    todo_service: TodoService = Depends(get_todo_service),
    category_service: CategoryService = Depends(get_category_service),
) -> TodoResponse:
    category = await category_service.get_by_id(request.category_id)
    created = await todo_service.create(request.to_domain(category))
    return TodoResponse.from_domain(created)


@router.get("/")
async def get_all(
    completed: bool | None = None,
    category_id: int | None = None,
    service: TodoService = Depends(get_todo_service),
) -> list[TodoResponse]:
    if completed is not None:
        todos = await service.get_by_completed(completed)
    elif category_id is not None:
        todos = await service.get_by_category_id(category_id)
    else:
        todos = await service.get_all()
    return [TodoResponse.from_domain(t) for t in todos]


@router.get("/{todo_id}")
async def get_by_id(
    todo_id: int,
    service: TodoService = Depends(get_todo_service),
) -> TodoResponse:
    todo = await service.get_by_id(todo_id)
    return TodoResponse.from_domain(todo)


@router.put("/{todo_id}")
async def update(
    todo_id: int,
    request: UpdateTodoRequest,
    todo_service: TodoService = Depends(get_todo_service),
    category_service: CategoryService = Depends(get_category_service),
) -> TodoResponse:
    category = await category_service.get_by_id(request.category_id)
    updated = await todo_service.update(todo_id, request.to_domain(category))
    return TodoResponse.from_domain(updated)


@router.delete("/{todo_id}", status_code=204)
async def delete(
    todo_id: int,
    service: TodoService = Depends(get_todo_service),
) -> None:
    await service.delete(todo_id)
