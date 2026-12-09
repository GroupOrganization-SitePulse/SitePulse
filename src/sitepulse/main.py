from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from sitepulse.composition import MockServicesContainer
from sitepulse.core.config import ServicesMode, load_settings
from sitepulse.infrastructure.database.session import AsyncDatabaseSessionManager
from sitepulse.presentation.guest_identity import GuestIdentityMiddleware
from sitepulse.presentation.routers import comments_router, complaints_router


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None]:
    settings = load_settings()
    application.state.settings = settings

    session_manager: AsyncDatabaseSessionManager | None = None

    try:
        if settings.services_mode is ServicesMode.MOCK:
            application.state.mock_services_container = MockServicesContainer(
                settings,
            )
        else:
            session_manager = AsyncDatabaseSessionManager(
                database_url=settings.database.url,
            )
            application.state.session_manager = session_manager

        yield
    finally:
        if session_manager is not None:
            await session_manager.shutdown()


app = FastAPI(lifespan=lifespan)
app.add_middleware(GuestIdentityMiddleware)
app.include_router(comments_router)
app.include_router(complaints_router)
