from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import override

from pydantic import AnyHttpUrl

from sitepulse.modules.websites.exceptions import WebsiteAlreadyExistsError
from sitepulse.modules.websites.interfaces.service import IWebsitesService
from sitepulse.modules.websites.schemas import WebsiteCreate, WebsiteDTO, WebsiteUpdate


class MockWebsitesService(IWebsitesService):
    def __init__(
        self,
        on_delete: Callable[[int], Awaitable[None]] | None = None,
    ) -> None:
        self._websites: dict[int, WebsiteDTO] = {}
        self._next_id = 1
        self._on_delete = on_delete

        # === Тестовые данные (удали потом) ===
        now = datetime.now(UTC)
        self._websites[1] = WebsiteDTO(
            id=1,
            name="Тестовый сайт",
            url=AnyHttpUrl("https://example.com"),
            description="Описание для проверки страницы",
            favicon_url=None,
            created_at=now,
            updated_at=now,
        )
        self._next_id = 2
        # =====================================

    @override
    async def create(self, data: WebsiteCreate) -> WebsiteDTO:
        url = str(data.url)

        if await self.get_by_url(url) is not None:
            raise WebsiteAlreadyExistsError()

        now = datetime.now(UTC)

        website = WebsiteDTO(
            id=self._next_id,
            name=data.name,
            url=data.url,
            description=data.description,
            favicon_url=data.favicon_url,
            created_at=now,
            updated_at=now,
        )

        self._websites[self._next_id] = website
        self._next_id += 1

        return website

    @override
    async def get_by_id(self, website_id: int) -> WebsiteDTO | None:
        return self._websites.get(website_id)

    @override
    async def get_by_url(self, url: str) -> WebsiteDTO | None:
        return next(
            (website for website in self._websites.values() if str(website.url) == url),
            None,
        )

    @override
    async def get_all(self, limit: int, offset: int) -> list[WebsiteDTO]:
        websites = sorted(
            self._websites.values(),
            key=lambda website: website.created_at,
            reverse=True,
        )
        return websites[offset : offset + limit]

    @override
    async def update(
        self,
        website_id: int,
        data: WebsiteUpdate,
    ) -> WebsiteDTO | None:
        website = await self.get_by_id(website_id)

        if website is None:
            return None

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return website

        if "url" in update_data:
            existing_website = await self.get_by_url(str(update_data["url"]))

            if existing_website is not None and existing_website.id != website_id:
                raise WebsiteAlreadyExistsError()

        updated_website = website.model_copy(
            update={
                **update_data,
                "updated_at": datetime.now(UTC),
            },
        )

        self._websites[website_id] = updated_website

        return updated_website

    @override
    async def delete(self, website_id: int) -> bool:
        deleted = self._websites.pop(website_id, None) is not None

        if deleted and self._on_delete is not None:
            await self._on_delete(website_id)

        return deleted
