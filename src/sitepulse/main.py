from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from sitepulse.composition import MockServicesContainer
from sitepulse.core.config import ServicesMode, load_settings
from sitepulse.infrastructure.database.session import AsyncDatabaseSessionManager
from sitepulse.presentation.guest_identity import GuestIdentityMiddleware
from sitepulse.presentation.routers import comments_router, complaints_router
from sitepulse.presentation.websites import router as websites_router


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None]:
    settings = load_settings()
    application.state.settings = settings

    session_manager: AsyncDatabaseSessionManager | None = None

    try:
        if settings.services_mode is ServicesMode.MOCK:
            mock_container = MockServicesContainer(settings)
            application.state.mock_services_container = mock_container

            from sitepulse.modules.websites.schemas import WebsiteCreate

            for index in range(1, 13):
                await mock_container.websites.create(
                    WebsiteCreate(
                        name=f"Тестовый сайт {index}",
                        url=f"https://example{index}.com",
                        description=f"Описание тестового сайта {index}",
                    )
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
app.include_router(websites_router)
