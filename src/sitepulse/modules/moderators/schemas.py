import re
from datetime import datetime

from pydantic import BaseModel, field_validator

from sitepulse.core.schemas.base import BaseDTO


class ModeratorDTO(BaseDTO):
    id: int
    username: str
    created_at: datetime
    updated_at: datetime


class ModeratorCredentialsDTO(BaseDTO):
    id: int
    username: str
    password_hash: str
    created_at: datetime
    updated_at: datetime


class ModeratorCreate(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        value = value.strip()

        if not 3 <= len(value) <= 32:
            raise ValueError("Имя пользователя должно содержать от 3 до 32 символов.")

        if re.fullmatch(r"[a-zA-Z0-9_]+", value) is None:
            raise ValueError(
                "Имя пользователя может содержать только латинские буквы, "
                "цифры и символ подчёркивания."
            )

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not 12 <= len(value) <= 128:
            raise ValueError("Пароль должен содержать от 12 до 128 символов.")

        return value
