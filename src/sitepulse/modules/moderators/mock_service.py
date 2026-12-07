from datetime import UTC, datetime
from typing import override

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from sitepulse.modules.moderators.exceptions import (
    InvalidModeratorCredentialsError,
    ModeratorAlreadyExistsError,
)
from sitepulse.modules.moderators.interfaces.service import IModeratorsService
from sitepulse.modules.moderators.schemas import (
    ModeratorCreate,
    ModeratorCredentialsDTO,
    ModeratorDTO,
)


class MockModeratorsService(IModeratorsService):
    def __init__(self, password_hasher: PasswordHasher) -> None:
        self._password_hasher = password_hasher
        self._moderators: dict[int, ModeratorCredentialsDTO] = {}
        self._next_id = 1

    @staticmethod
    def _to_dto(moderator: ModeratorCredentialsDTO) -> ModeratorDTO:
        return ModeratorDTO(
            id=moderator.id,
            username=moderator.username,
            created_at=moderator.created_at,
            updated_at=moderator.updated_at,
        )

    @override
    async def create(self, data: ModeratorCreate) -> ModeratorDTO:
        if any(moderator.username == data.username for moderator in self._moderators.values()):
            raise ModeratorAlreadyExistsError()

        now = datetime.now(UTC)

        moderator = ModeratorCredentialsDTO(
            id=self._next_id,
            username=data.username,
            password_hash=self._password_hasher.hash(data.password),
            created_at=now,
            updated_at=now,
        )

        self._moderators[self._next_id] = moderator
        self._next_id += 1

        return self._to_dto(moderator)

    @override
    async def authenticate(
        self,
        username: str,
        password: str,
    ) -> ModeratorDTO:
        moderator = next(
            (item for item in self._moderators.values() if item.username == username),
            None,
        )

        if moderator is None:
            raise InvalidModeratorCredentialsError()

        try:
            self._password_hasher.verify(moderator.password_hash, password)
        except VerifyMismatchError as error:
            raise InvalidModeratorCredentialsError() from error

        return self._to_dto(moderator)

    @override
    async def get_by_id(self, moderator_id: int) -> ModeratorDTO | None:
        moderator = self._moderators.get(moderator_id)

        if moderator is None:
            return None

        return self._to_dto(moderator)

    @override
    async def get_all(self, limit: int, offset: int) -> list[ModeratorDTO]:
        moderators = sorted(
            self._moderators.values(),
            key=lambda item: item.created_at,
            reverse=True,
        )

        return [self._to_dto(moderator) for moderator in moderators[offset : offset + limit]]

    @override
    async def delete(self, moderator_id: int) -> bool:
        return self._moderators.pop(moderator_id, None) is not None
