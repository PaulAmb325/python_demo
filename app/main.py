from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routers.category_router import router as category_router
from app.api.routers.todo_router import router as todo_router
from app.domain.exceptions import ResourceNotFoundException

app = FastAPI(title="Python Demo", version="0.1.0")

app.include_router(category_router)
app.include_router(todo_router)


@app.exception_handler(ResourceNotFoundException)
async def resource_not_found_handler(
    _request: Request, exc: ResourceNotFoundException
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
