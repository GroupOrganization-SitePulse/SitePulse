from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, cast
from uuid import UUID

from sqlalchemy import UUID as SqlalchemyUUID
from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sitepulse.infrastructure.database.base_model import BaseORM

if TYPE_CHECKING:
    from sitepulse.modules.websites.models import WebsiteORM  # noqa: TC004

IntPK = Annotated[int, mapped_column(primary_key=True)]
LongText = Annotated[str, mapped_column(Text)]
WebsiteId = Annotated[int, mapped_column(ForeignKey("websites.id", ondelete="CASCADE"))]
AuthorId = Annotated[UUID, mapped_column(SqlalchemyUUID(as_uuid=True))]


class CommentORM(BaseORM):
    __tablename__ = "comments"

    id: Mapped[IntPK]
    website_id: Mapped[WebsiteId]
    author_id: Mapped[AuthorId]
    content: Mapped[LongText]
    website: Mapped[WebsiteORM] = cast(
        Mapped[WebsiteORM],
        relationship(back_populates="comments"),
    )
