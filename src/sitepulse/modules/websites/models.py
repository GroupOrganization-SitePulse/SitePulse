from __future__ import annotations

from typing import Annotated

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from sitepulse.infrastructure.database.base_model import BaseORM

IntPK = Annotated[int, mapped_column(primary_key=True)]
Name = Annotated[str, mapped_column(String(255))]
UniqueUrl = Annotated[str, mapped_column(String(2048), unique=True)]
Url = Annotated[str, mapped_column(String(2048))]
LongText = Annotated[str, mapped_column(Text)]


class WebsiteORM(BaseORM):
    __tablename__ = "websites"

    id: Mapped[IntPK]
    name: Mapped[Name]
    url: Mapped[UniqueUrl]
    description: Mapped[LongText | None]
    favicon_url: Mapped[Url | None]
