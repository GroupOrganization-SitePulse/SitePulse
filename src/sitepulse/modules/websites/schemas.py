from datetime import datetime
from typing import Self

from pydantic import (
    AnyHttpUrl,
    BaseModel,
    field_validator,
    model_validator,
)

from sitepulse.core.schemas.base import BaseDTO


class WebsiteDTO(BaseDTO):
    id: int
    name: str
    url: AnyHttpUrl
    description: str | None
    favicon_url: AnyHttpUrl | None
    created_at: datetime
    updated_at: datetime


class WebsiteCreate(BaseModel):
    name: str
    url: AnyHttpUrl
    description: str | None = None
    favicon_url: AnyHttpUrl | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Название сайта не может быть пустым.")
        return value

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: AnyHttpUrl) -> AnyHttpUrl:
        if value.path not in ("", "/") or value.query or value.fragment:
            raise ValueError("Необходимо указать адрес сайта без пути.")
        return value


class WebsiteUpdate(BaseModel):
    name: str | None = None
    url: AnyHttpUrl | None = None
    description: str | None = None
    favicon_url: AnyHttpUrl | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()
        if not value:
            raise ValueError("Название сайта не может быть пустым.")
        return value

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: AnyHttpUrl | None) -> AnyHttpUrl | None:
        if value is None:
            return value

        if value.path not in ("", "/") or value.query or value.fragment:
            raise ValueError("Необходимо указать адрес сайта без пути.")
        return value

    @model_validator(mode="after")
    def validate_required_fields(self) -> Self:
        for field in ("name", "url"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"Поле {field} не может быть null.")

        return self
