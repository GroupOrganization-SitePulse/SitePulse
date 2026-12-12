from typing import Annotated, cast
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sitepulse.infrastructure.database.base_model import BaseORM
from sitepulse.modules.complaints.enums import ComplaintCategory
from sitepulse.modules.websites.models import WebsiteORM

IntPK = Annotated[int, mapped_column(primary_key=True)]

WebsiteID = Annotated[
    int,
    mapped_column(ForeignKey("websites.id")),
]

AuthorUUID = Annotated[
    UUID,
    mapped_column(Uuid(as_uuid=True)),
]

Category = Annotated[
    ComplaintCategory,
    mapped_column(
        Enum(
            ComplaintCategory,
            name="complaint_category",
            values_callable=lambda enum: [item.value for item in enum],
        ),
    ),
]

ComplaintContent = Annotated[
    str,
    mapped_column(String(5000)),
]


class ComplaintORM(BaseORM):
    __tablename__ = "complaints"

    id: Mapped[IntPK]
    website_id: Mapped[WebsiteID]
    author_id: Mapped[AuthorUUID]
    category: Mapped[Category]
    content: Mapped[ComplaintContent]

    website: Mapped[WebsiteORM] = cast(
        Mapped[WebsiteORM],
        relationship(),
    )
