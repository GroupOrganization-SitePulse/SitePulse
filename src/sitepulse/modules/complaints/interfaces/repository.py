from abc import ABC, abstractmethod

from sitepulse.modules.complaints.schemas import ComplaintCreate, ComplaintDTO


class IComplaintsRepository(ABC):
    @abstractmethod
    async def create(self, data: ComplaintCreate) -> ComplaintDTO: ...

    @abstractmethod
    async def get_by_id(self, complaint_id: int) -> ComplaintDTO | None: ...

    @abstractmethod
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[ComplaintDTO]: ...

    @abstractmethod
    async def delete(self, complaint_id: int) -> bool: ...
