from __future__ import annotations

from typing import Annotated

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from sitepulse.infrastructure.database.base_model import BaseORM

IntPK = Annotated[int, mapped_column(primary_key=True)]
Username = Annotated[str, mapped_column(String(32), unique=True, index=True)]
PasswordHash = Annotated[str, mapped_column(String(255))]


class ModeratorORM(BaseORM):
    __tablename__ = "moderators"

    id: Mapped[IntPK]
    username: Mapped[Username]
    password_hash: Mapped[PasswordHash]
