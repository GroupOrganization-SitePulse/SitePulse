from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from sitepulse.infrastructure.database.repository import BaseRepository
from sitepulse.modules.websites.interfaces.repository import IWebsitesRepository
from sitepulse.modules.websites.models import WebsiteORM
from sitepulse.modules.websites.schemas import WebsiteCreate, WebsiteDTO, WebsiteUpdate


class WebsitesRepository(BaseRepository, IWebsitesRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def create(self, data: WebsiteCreate) -> WebsiteDTO:
        website = WebsiteORM(
            name=data.name,
            url=str(data.url),
            description=data.description,
            favicon_url=str(data.favicon_url) if data.favicon_url else None,
        )

        self._session.add(website)
        await self._session.flush()
        await self._session.refresh(website)

        return WebsiteDTO.model_validate(website)

    @override
    async def get_by_id(self, website_id: int) -> WebsiteDTO | None:
        website = await self._session.get(WebsiteORM, website_id)
        return self._validate(WebsiteDTO, website)

    @override
    async def get_by_url(self, url: str) -> WebsiteDTO | None:
        result = await self._session.execute(
            select(WebsiteORM).where(WebsiteORM.url == url),
        )
        return self._validate(WebsiteDTO, result.scalar_one_or_none())

    @override
    async def get_all(self, limit: int, offset: int) -> list[WebsiteDTO]:
        result = await self._session.execute(
            select(WebsiteORM).order_by(WebsiteORM.id).limit(limit).offset(offset),
        )
        return [WebsiteDTO.model_validate(website) for website in result.scalars()]

    @override
    async def update(
        self,
        website_id: int,
        data: WebsiteUpdate,
    ) -> WebsiteDTO | None:
        website = await self._session.get(WebsiteORM, website_id)

        if website is None:
            return None

        for field in data.model_fields_set:
            value = getattr(data, field)
            setattr(website, field, str(value) if field.endswith("url") and value else value)

        await self._session.flush()
        await self._session.refresh(website)

        return WebsiteDTO.model_validate(website)

    @override
    async def delete(self, website_id: int) -> bool:
        website = await self._session.get(WebsiteORM, website_id)

        if website is None:
            return False

        await self._session.delete(website)
        await self._session.flush()

        return True
