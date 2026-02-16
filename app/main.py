from fastapi import FastAPI

from app.api.exception_handlers import register_exception_handlers
from app.api.routers.category_router import router as category_router
from app.api.routers.todo_router import router as todo_router

app = FastAPI(title="Python Demo", version="0.1.0")

app.include_router(category_router)
app.include_router(todo_router)

register_exception_handlers(app)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
