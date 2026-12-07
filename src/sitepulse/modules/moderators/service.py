from typing import override

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from sitepulse.modules.moderators.exceptions import (
    InvalidModeratorCredentialsError,
    ModeratorAlreadyExistsError,
)
from sitepulse.modules.moderators.interfaces.repository import IModeratorsRepository
from sitepulse.modules.moderators.interfaces.service import IModeratorsService
from sitepulse.modules.moderators.schemas import ModeratorCreate, ModeratorDTO


class ModeratorsService(IModeratorsService):
    def __init__(
        self,
        repository: IModeratorsRepository,
        password_hasher: PasswordHasher,
    ) -> None:
        self._repository = repository
        self._password_hasher = password_hasher

    @override
    async def create(self, data: ModeratorCreate) -> ModeratorDTO:
        existing_moderator = await self._repository.get_by_username(data.username)

        if existing_moderator is not None:
            raise ModeratorAlreadyExistsError()

        password_hash = self._password_hasher.hash(data.password)

        return await self._repository.create(data.username, password_hash)

    @override
    async def authenticate(
        self,
        username: str,
        password: str,
    ) -> ModeratorDTO:
        moderator = await self._repository.get_by_username(username)

        if moderator is None:
            raise InvalidModeratorCredentialsError()

        try:
            self._password_hasher.verify(moderator.password_hash, password)
        except VerifyMismatchError as error:
            raise InvalidModeratorCredentialsError() from error

        return ModeratorDTO(
            id=moderator.id,
            username=moderator.username,
            created_at=moderator.created_at,
            updated_at=moderator.updated_at,
        )

    @override
    async def get_by_id(self, moderator_id: int) -> ModeratorDTO | None:
        return await self._repository.get_by_id(moderator_id)

    @override
    async def get_all(self, limit: int, offset: int) -> list[ModeratorDTO]:
        return await self._repository.get_all(limit, offset)

    @override
    async def delete(self, moderator_id: int) -> bool:
        return await self._repository.delete(moderator_id)
