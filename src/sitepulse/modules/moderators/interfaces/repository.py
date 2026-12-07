from abc import ABC, abstractmethod

from sitepulse.modules.moderators.schemas import (
    ModeratorCredentialsDTO,
    ModeratorDTO,
)


class IModeratorsRepository(ABC):
    @abstractmethod
    async def create(self, username: str, password_hash: str) -> ModeratorDTO: ...

    @abstractmethod
    async def get_by_id(self, moderator_id: int) -> ModeratorDTO | None: ...

    @abstractmethod
    async def get_by_username(
        self,
        username: str,
    ) -> ModeratorCredentialsDTO | None: ...

    @abstractmethod
    async def get_all(self, limit: int, offset: int) -> list[ModeratorDTO]: ...

    @abstractmethod
    async def delete(self, moderator_id: int) -> bool: ...
