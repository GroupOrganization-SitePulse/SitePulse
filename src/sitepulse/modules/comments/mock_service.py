from datetime import UTC, datetime
from typing import override

from sitepulse.modules.comments.exceptions import CommentWebsiteNotFoundError
from sitepulse.modules.comments.interfaces.service import ICommentsService
from sitepulse.modules.comments.schemas import CommentCreate, CommentDTO
from sitepulse.modules.websites.interfaces.service import IWebsitesService


class MockCommentsService(ICommentsService):
    def __init__(self, websites_service: IWebsitesService) -> None:
        self._websites_service = websites_service
        self._comments: dict[int, CommentDTO] = {}
        self._next_id = 1

    @override
    async def create(self, data: CommentCreate) -> CommentDTO:
        website = await self._websites_service.get_by_id(data.website_id)

        if website is None:
            raise CommentWebsiteNotFoundError()

        now = datetime.now(UTC)

        comment = CommentDTO(
            id=self._next_id,
            website_id=data.website_id,
            author_id=data.author_id,
            content=data.content,
            created_at=now,
            updated_at=now,
        )

        self._comments[self._next_id] = comment
        self._next_id += 1

        return comment

    @override
    async def get_by_id(self, comment_id: int) -> CommentDTO | None:
        return self._comments.get(comment_id)

    @override
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[CommentDTO]:
        comments = sorted(
            (comment for comment in self._comments.values() if comment.website_id == website_id),
            key=lambda comment: comment.created_at,
            reverse=True,
        )

        return comments[offset : offset + limit]

    @override
    async def delete(self, comment_id: int) -> bool:
        return self._comments.pop(comment_id, None) is not None

    async def delete_all_by_website_id(self, website_id: int) -> None:
        comment_ids = [
            comment.id
            for comment in await self.get_all_by_website_id(
                website_id,
                limit=len(self._comments),
                offset=0,
            )
        ]

        for comment_id in comment_ids:
            await self.delete(comment_id)
