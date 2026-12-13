from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, cast

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sitepulse.infrastructure.database.base_model import BaseORM

if TYPE_CHECKING:
    from sitepulse.modules.comments.models import CommentORM  # noqa: TC004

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
    comments: Mapped[list[CommentORM]] = cast(
        Mapped[list[CommentORM]],
        relationship(back_populates="website", cascade="all, delete-orphan"),
    )
