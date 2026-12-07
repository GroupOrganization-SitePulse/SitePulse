from typing import override

from sitepulse.modules.websites.exceptions import WebsiteAlreadyExistsError
from sitepulse.modules.websites.interfaces.repository import IWebsitesRepository
from sitepulse.modules.websites.interfaces.service import IWebsitesService
from sitepulse.modules.websites.schemas import WebsiteCreate, WebsiteDTO, WebsiteUpdate


class WebsitesService(IWebsitesService):
    def __init__(self, repository: IWebsitesRepository) -> None:
        self._repository = repository

    @override
    async def create(self, data: WebsiteCreate) -> WebsiteDTO:
        existing_website = await self._repository.get_by_url(str(data.url))

        if existing_website is not None:
            raise WebsiteAlreadyExistsError

        return await self._repository.create(data)

    @override
    async def get_by_id(self, website_id: int) -> WebsiteDTO | None:
        return await self._repository.get_by_id(website_id)

    @override
    async def get_by_url(self, url: str) -> WebsiteDTO | None:
        return await self._repository.get_by_url(url)

    @override
    async def get_all(self, limit: int, offset: int) -> list[WebsiteDTO]:
        return await self._repository.get_all(limit, offset)

    @override
    async def update(
        self,
        website_id: int,
        data: WebsiteUpdate,
    ) -> WebsiteDTO | None:
        if "url" in data.model_fields_set and data.url is not None:
            existing_website = await self._repository.get_by_url(str(data.url))

            if existing_website is not None and existing_website.id != website_id:
                raise WebsiteAlreadyExistsError

        return await self._repository.update(website_id, data)

    @override
    async def delete(self, website_id: int) -> bool:
        return await self._repository.delete(website_id)
