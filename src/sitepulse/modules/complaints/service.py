from typing import override

from sitepulse.modules.complaints.exceptions import ComplaintWebsiteNotFoundError
from sitepulse.modules.complaints.interfaces.repository import IComplaintsRepository
from sitepulse.modules.complaints.interfaces.service import IComplaintsService
from sitepulse.modules.complaints.schemas import ComplaintCreate, ComplaintDTO
from sitepulse.modules.websites.interfaces.service import IWebsitesService


class ComplaintsService(IComplaintsService):
    def __init__(
        self,
        repository: IComplaintsRepository,
        websites_service: IWebsitesService,
    ) -> None:
        self._repository = repository
        self._websites_service = websites_service

    @override
    async def create(self, data: ComplaintCreate) -> ComplaintDTO:
        website = await self._websites_service.get_by_id(data.website_id)

        if website is None:
            raise ComplaintWebsiteNotFoundError()

        return await self._repository.create(data)

    @override
    async def get_by_id(self, complaint_id: int) -> ComplaintDTO | None:
        return await self._repository.get_by_id(complaint_id)

    @override
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[ComplaintDTO]:
        return await self._repository.get_all_by_website_id(
            website_id,
            limit,
            offset,
        )

    @override
    async def delete(self, complaint_id: int) -> bool:
        return await self._repository.delete(complaint_id)
