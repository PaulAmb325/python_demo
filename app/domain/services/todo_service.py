from app.domain.exceptions import ResourceNotFoundException
from app.domain.models.todo import Todo
from app.domain.ports.category_repository import CategoryRepository
from app.domain.ports.todo_repository import TodoRepository


class TodoService:
    def __init__(
        self, todo_repo: TodoRepository, category_repo: CategoryRepository
    ) -> None:
        self.todo_repo = todo_repo
        self.category_repo = category_repo

    async def create(self, todo: Todo) -> Todo:
        await self._validate_category_exists(todo.category.id)
        return await self.todo_repo.save(todo)

    async def get_by_id(self, todo_id: int) -> Todo:
        todo = await self.todo_repo.find_by_id(todo_id)
        if todo is None:
            raise ResourceNotFoundException("Todo", "id", todo_id)
        return todo

    async def get_all(self) -> list[Todo]:
        return await self.todo_repo.find_all()

    async def get_by_completed(self, completed: bool) -> list[Todo]:
        return await self.todo_repo.find_by_completed(completed)

    async def get_by_category_id(self, category_id: int) -> list[Todo]:
        await self._validate_category_exists(category_id)
        return await self.todo_repo.find_by_category_id(category_id)

    async def update(self, todo_id: int, todo: Todo) -> Todo:
        # Unit of Work: all operations share the same session/transaction.
        # If any step fails, everything is rolled back — nothing is persisted.
        existing = await self.todo_repo.find_by_id(todo_id)
        if existing is None:
            raise ResourceNotFoundException("Todo", "id", todo_id)
        await self._validate_category_exists(todo.category.id)
        return await self.todo_repo.update(todo_id, todo)

    async def delete(self, todo_id: int) -> None:
        todo = await self.todo_repo.find_by_id(todo_id)
        if todo is None:
            raise ResourceNotFoundException("Todo", "id", todo_id)
        await self.todo_repo.delete(todo_id)

    async def _validate_category_exists(self, category_id: int | None) -> None:
        if category_id is None:
            raise ValueError("Category id is required")
        category = await self.category_repo.find_by_id(category_id)
        if category is None:
            raise ResourceNotFoundException("Category", "id", category_id)
