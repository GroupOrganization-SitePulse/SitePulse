from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from sitepulse.infrastructure.database.repository import BaseRepository
from sitepulse.modules.complaints.interfaces.repository import IComplaintsRepository
from sitepulse.modules.complaints.models import ComplaintORM
from sitepulse.modules.complaints.schemas import ComplaintCreate, ComplaintDTO


class ComplaintsRepository(BaseRepository, IComplaintsRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def create(self, data: ComplaintCreate) -> ComplaintDTO:
        complaint = ComplaintORM(
            website_id=data.website_id,
            author_id=data.author_id,
            category=data.category,
            content=data.content,
        )

        self._session.add(complaint)
        await self._session.flush()
        await self._session.refresh(complaint)

        return ComplaintDTO.model_validate(complaint)

    @override
    async def get_by_id(self, complaint_id: int) -> ComplaintDTO | None:
        complaint = await self._session.get(ComplaintORM, complaint_id)
        return self._validate(ComplaintDTO, complaint)

    @override
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[ComplaintDTO]:
        result = await self._session.execute(
            select(ComplaintORM)
            .where(ComplaintORM.website_id == website_id)
            .order_by(ComplaintORM.id)
            .limit(limit)
            .offset(offset),
        )

        return [ComplaintDTO.model_validate(complaint) for complaint in result.scalars()]

    @override
    async def delete(self, complaint_id: int) -> bool:
        complaint = await self._session.get(ComplaintORM, complaint_id)

        if complaint is None:
            return False

        await self._session.delete(complaint)
        await self._session.flush()

        return True
