from enum import StrEnum

from argon2 import PasswordHasher
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from sitepulse.core.constants.time import DAY, HOUR
from sitepulse.core.security import create_password_hasher


class Environment(StrEnum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"


class ServicesMode(StrEnum):
    DATABASE = "database"
    MOCK = "mock"


class BaseConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )


class SecuritySettings(BaseConfig):
    secret_key: SecretStr
    password_hasher: PasswordHasher = Field(
        default_factory=create_password_hasher,
        exclude=True,
    )

    moderator_session_max_age: int = 8 * HOUR
    guest_cookie_max_age: int = 30 * DAY


class DatabaseSettings(BaseConfig):
    url: str


class Settings(BaseConfig):
    app_environment: Environment = Environment.DEVELOPMENT
    services_mode: ServicesMode = ServicesMode.MOCK

    security: SecuritySettings
    database: DatabaseSettings


def load_settings(env_file: str = ".env") -> Settings:
    return Settings(_env_file=env_file)
