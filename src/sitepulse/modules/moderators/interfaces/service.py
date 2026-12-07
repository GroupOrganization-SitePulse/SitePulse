from abc import ABC, abstractmethod

from sitepulse.modules.moderators.schemas import ModeratorCreate, ModeratorDTO


class IModeratorsService(ABC):
    @abstractmethod
    async def create(self, data: ModeratorCreate) -> ModeratorDTO: ...

    @abstractmethod
    async def authenticate(
        self,
        username: str,
        password: str,
    ) -> ModeratorDTO: ...

    @abstractmethod
    async def get_by_id(self, moderator_id: int) -> ModeratorDTO | None: ...

    @abstractmethod
    async def get_all(self, limit: int, offset: int) -> list[ModeratorDTO]: ...

    @abstractmethod
    async def delete(self, moderator_id: int) -> bool: ...
