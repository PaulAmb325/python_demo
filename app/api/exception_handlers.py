from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.schemas.error_schemas import ErrorResponse, ValidationErrorResponse
from app.domain.exceptions import ResourceNotFoundException


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ResourceNotFoundException)
    async def resource_not_found_handler(
        _request: Request, exc: ResourceNotFoundException
    ) -> JSONResponse:
        body = ErrorResponse(
            status=404,
            error="Not Found",
            message=str(exc),
        )
        return JSONResponse(status_code=404, content=body.model_dump(mode="json"))

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        field_errors: dict[str, str] = {}
        for error in exc.errors():
            loc = error.get("loc", ())
            field = str(loc[-1]) if loc else "unknown"
            field_errors[field] = error.get("msg", "Invalid value")
        body = ValidationErrorResponse(
            status=422,
            error="Validation Error",
            message="Validation failed",
            field_errors=field_errors,
        )
        return JSONResponse(status_code=422, content=body.model_dump(mode="json"))

    @app.exception_handler(Exception)
    async def generic_exception_handler(
        _request: Request, _exc: Exception
    ) -> JSONResponse:
        body = ErrorResponse(
            status=500,
            error="Internal Server Error",
            message="An unexpected error occurred",
        )
        return JSONResponse(status_code=500, content=body.model_dump(mode="json"))
