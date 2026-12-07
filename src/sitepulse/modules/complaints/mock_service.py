from datetime import UTC, datetime
from typing import override

from sitepulse.modules.complaints.exceptions import ComplaintWebsiteNotFoundError
from sitepulse.modules.complaints.interfaces.service import IComplaintsService
from sitepulse.modules.complaints.schemas import ComplaintCreate, ComplaintDTO
from sitepulse.modules.websites.interfaces.service import IWebsitesService


class MockComplaintsService(IComplaintsService):
    def __init__(self, websites_service: IWebsitesService) -> None:
        self._websites_service = websites_service
        self._complaints: dict[int, ComplaintDTO] = {}
        self._next_id = 1

    @override
    async def create(self, data: ComplaintCreate) -> ComplaintDTO:
        website = await self._websites_service.get_by_id(data.website_id)

        if website is None:
            raise ComplaintWebsiteNotFoundError()

        now = datetime.now(UTC)

        complaint = ComplaintDTO(
            id=self._next_id,
            website_id=data.website_id,
            author_id=data.author_id,
            category=data.category,
            content=data.content,
            created_at=now,
            updated_at=now,
        )

        self._complaints[self._next_id] = complaint
        self._next_id += 1

        return complaint

    @override
    async def get_by_id(self, complaint_id: int) -> ComplaintDTO | None:
        return self._complaints.get(complaint_id)

    @override
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[ComplaintDTO]:
        complaints = sorted(
            (
                complaint
                for complaint in self._complaints.values()
                if complaint.website_id == website_id
            ),
            key=lambda complaint: complaint.created_at,
            reverse=True,
        )

        return complaints[offset : offset + limit]

    @override
    async def delete(self, complaint_id: int) -> bool:
        return self._complaints.pop(complaint_id, None) is not None

    async def delete_all_by_website_id(self, website_id: int) -> None:
        complaint_ids = [
            complaint.id
            for complaint in await self.get_all_by_website_id(
                website_id,
                limit=len(self._complaints),
                offset=0,
            )
        ]

        for complaint_id in complaint_ids:
            await self.delete(complaint_id)
