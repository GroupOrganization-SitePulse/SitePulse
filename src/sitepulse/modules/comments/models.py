from typing import Annotated
from uuid import UUID

from sqlalchemy import ForeignKey, Text, UUID as SqlalchemyUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sitepulse.infrastructure.database.base_model import BaseORM

IntPK = Annotated[int, mapped_column(primary_key=True)]
LongText = Annotated[str, mapped_column(Text)]


class CommentORM(BaseORM):
    __tablename__ = "comments"

    id: Mapped[IntPK]
    website_id: Mapped[int] = mapped_column(ForeignKey("websites.id", ondelete="CASCADE"))
    author_id: Mapped[UUID] = mapped_column(SqlalchemyUUID(as_uuid=True))
    content: Mapped[LongText]

    website: Mapped["WebsiteORM"] = relationship(back_populates="comments")
