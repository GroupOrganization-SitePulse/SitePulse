from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator

from sitepulse.core.schemas.base import BaseDTO
from sitepulse.modules.complaints.enums import ComplaintCategory


class ComplaintDTO(BaseDTO):
    id: int
    website_id: int
    author_id: UUID
    category: ComplaintCategory
    content: str
    created_at: datetime
    updated_at: datetime


class ComplaintCreate(BaseModel):
    website_id: int
    author_id: UUID
    category: ComplaintCategory
    content: str

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Текст жалобы не может быть пустым.")

        if len(value) > 5000:
            raise ValueError("Текст жалобы не может превышать 5000 символов.")

        return value
