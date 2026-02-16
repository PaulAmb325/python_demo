from datetime import datetime

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    status: int
    error: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ValidationErrorResponse(BaseModel):
    status: int
    error: str
    message: str
    field_errors: dict[str, str]
    timestamp: datetime = Field(default_factory=datetime.now)
