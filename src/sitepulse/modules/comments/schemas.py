from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator

from sitepulse.core.schemas.base import BaseDTO


class CommentDTO(BaseDTO):
    id: int
    website_id: int
    author_id: UUID
    content: str
    created_at: datetime
    updated_at: datetime


class CommentCreate(BaseModel):
    website_id: int
    author_id: UUID
    content: str

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Текст комментария не может быть пустым.")

        if len(value) > 5000:
            raise ValueError("Текст комментария не может превышать 5000 символов.")

        return value
