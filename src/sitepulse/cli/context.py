import asyncio
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager

from sitepulse.composition import MockServicesContainer, ServicesContainer
from sitepulse.core.config import ServicesMode, load_settings
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.infrastructure.database.session import AsyncDatabaseSessionManager


@asynccontextmanager
async def services_context() -> AsyncGenerator[IServicesContainer]:
    settings = load_settings()

    if settings.services_mode is ServicesMode.MOCK:
        yield MockServicesContainer(settings)
        return

    session_manager = AsyncDatabaseSessionManager(
        database_url=settings.database.url,
    )

    try:
        async with session_manager.session() as session:
            yield ServicesContainer(session, settings.security.password_hasher)
    finally:
        await session_manager.shutdown()


def run_with_services[T](
    operation: Callable[[IServicesContainer], Awaitable[T]],
) -> T:
    async def execute() -> T:
        async with services_context() as services:
            return await operation(services)

    return asyncio.run(execute())
