from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from sitepulse.infrastructure.database.repository import BaseRepository
from sitepulse.modules.comments.interfaces.repository import ICommentsRepository
from sitepulse.modules.comments.models import CommentORM
from sitepulse.modules.comments.schemas import CommentCreate, CommentDTO


class CommentsRepository(BaseRepository, ICommentsRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def create(self, data: CommentCreate) -> CommentDTO:
        comment = CommentORM(
            website_id=data.website_id,
            author_id=data.author_id,
            content=data.content,
        )
        self._session.add(comment)
        await self._session.flush()
        await self._session.refresh(comment)
        return CommentDTO.model_validate(comment)

    @override
    async def get_by_id(self, comment_id: int) -> CommentDTO | None:
        comment = await self._session.get(CommentORM, comment_id)
        return self._validate(CommentDTO, comment)

    @override
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[CommentDTO]:
        result = await self._session.execute(
            select(CommentORM)
            .where(CommentORM.website_id == website_id)
            .order_by(CommentORM.created_at.desc())
            .limit(limit)
            .offset(offset),
        )
        return [CommentDTO.model_validate(comment) for comment in result.scalars()]

    @override
    async def delete(self, comment_id: int) -> bool:
        comment = await self._session.get(CommentORM, comment_id)
        if comment is None:
            return False

        await self._session.delete(comment)
        await self._session.flush()
        return True
