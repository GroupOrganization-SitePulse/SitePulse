from collections.abc import AsyncGenerator
from typing import Annotated, cast
from uuid import UUID

from fastapi import Depends, Request

from sitepulse.composition import ServicesContainer
from sitepulse.core.config import ServicesMode, Settings
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.infrastructure.database.session import AsyncDatabaseSessionManager
from sitepulse.presentation.guest_identity import GUEST_STATE_KEY


async def get_services_container(
    request: Request,
) -> AsyncGenerator[IServicesContainer]:
    settings = cast(Settings, request.app.state.settings)

    if settings.services_mode is ServicesMode.MOCK:
        container = cast(
            IServicesContainer,
            request.app.state.mock_services_container,
        )
        yield container
        return

    session_manager = cast(
        AsyncDatabaseSessionManager,
        request.app.state.session_manager,
    )

    async with session_manager.session() as session:
        yield ServicesContainer(session, settings.security.password_hasher)


ServicesContainerDep = Annotated[
    IServicesContainer,
    Depends(get_services_container),
]


def get_guest_id(request: Request) -> UUID:
    """UUID анонимного посетителя; его выставляет ``GuestIdentityMiddleware``."""
    guest_id = request.scope.get("state", {}).get(GUEST_STATE_KEY)

    if guest_id is None:
        raise RuntimeError("GuestIdentityMiddleware не подключено к приложению.")

    return cast(UUID, guest_id)


GuestIdDep = Annotated[UUID, Depends(get_guest_id)]
