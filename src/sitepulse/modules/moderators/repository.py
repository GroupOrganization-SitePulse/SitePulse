from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from sitepulse.infrastructure.database.repository import BaseRepository
from sitepulse.modules.moderators.interfaces.repository import IModeratorsRepository
from sitepulse.modules.moderators.models import ModeratorORM
from sitepulse.modules.moderators.schemas import (
    ModeratorCredentialsDTO,
    ModeratorDTO,
)


class ModeratorsRepository(BaseRepository, IModeratorsRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def create(
        self,
        username: str,
        password_hash: str,
    ) -> ModeratorDTO:

        moderator = ModeratorORM(
            username=username,
            password_hash=password_hash,
        )

        self._session.add(moderator)
        await self._session.flush()
        await self._session.refresh(moderator)

        return ModeratorDTO.model_validate(moderator)

    @override
    async def get_by_id(
        self,
        moderator_id: int,
    ) -> ModeratorDTO | None:

        moderator = await self._session.get(
            ModeratorORM,
            moderator_id,
        )

        return self._validate(ModeratorDTO, moderator)

    @override
    async def get_by_username(
        self,
        username: str,
    ) -> ModeratorCredentialsDTO | None:

        result = await self._session.execute(
            select(ModeratorORM).where(ModeratorORM.username == username)
        )

        moderator = result.scalar_one_or_none()

        return self._validate(
            ModeratorCredentialsDTO,
            moderator,
        )

    @override
    async def get_all(
        self,
        limit: int,
        offset: int,
    ) -> list[ModeratorDTO]:

        result = await self._session.execute(
            select(ModeratorORM).order_by(ModeratorORM.id).limit(limit).offset(offset)
        )

        return [ModeratorDTO.model_validate(moderator) for moderator in result.scalars()]

    @override
    async def delete(
        self,
        moderator_id: int,
    ) -> bool:

        moderator = await self._session.get(
            ModeratorORM,
            moderator_id,
        )

        if moderator is None:
            return False

        await self._session.delete(moderator)
        await self._session.flush()

        return True
