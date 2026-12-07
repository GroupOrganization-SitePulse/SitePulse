from abc import ABC, abstractmethod

from sitepulse.modules.websites.schemas import (
    WebsiteCreate,
    WebsiteDTO,
    WebsiteUpdate,
)


class IWebsitesRepository(ABC):
    @abstractmethod
    async def create(self, data: WebsiteCreate) -> WebsiteDTO: ...

    @abstractmethod
    async def get_by_id(self, website_id: int) -> WebsiteDTO | None: ...

    @abstractmethod
    async def get_by_url(self, url: str) -> WebsiteDTO | None: ...

    @abstractmethod
    async def get_all(
        self,
        limit: int,
        offset: int,
    ) -> list[WebsiteDTO]: ...

    @abstractmethod
    async def update(
        self,
        website_id: int,
        data: WebsiteUpdate,
    ) -> WebsiteDTO | None: ...

    @abstractmethod
    async def delete(self, website_id: int) -> bool: ...
