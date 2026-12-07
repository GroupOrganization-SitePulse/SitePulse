from typing import override

from sitepulse.modules.comments.exceptions import CommentWebsiteNotFoundError
from sitepulse.modules.comments.interfaces.repository import ICommentsRepository
from sitepulse.modules.comments.interfaces.service import ICommentsService
from sitepulse.modules.comments.schemas import CommentCreate, CommentDTO
from sitepulse.modules.websites.interfaces.service import IWebsitesService


class CommentsService(ICommentsService):
    def __init__(
        self,
        repository: ICommentsRepository,
        websites_service: IWebsitesService,
    ) -> None:
        self._repository = repository
        self._websites_service = websites_service

    @override
    async def create(self, data: CommentCreate) -> CommentDTO:
        website = await self._websites_service.get_by_id(data.website_id)

        if website is None:
            raise CommentWebsiteNotFoundError()

        return await self._repository.create(data)

    @override
    async def get_by_id(self, comment_id: int) -> CommentDTO | None:
        return await self._repository.get_by_id(comment_id)

    @override
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[CommentDTO]:
        return await self._repository.get_all_by_website_id(website_id, limit, offset)

    @override
    async def delete(self, comment_id: int) -> bool:
        return await self._repository.delete(comment_id)
