from typing import override

from sitepulse.core.config import Settings
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.comments.interfaces import ICommentsService
from sitepulse.modules.comments.mock_service import MockCommentsService
from sitepulse.modules.complaints.interfaces import IComplaintsService
from sitepulse.modules.complaints.mock_service import MockComplaintsService
from sitepulse.modules.moderators.interfaces import IModeratorsService
from sitepulse.modules.moderators.mock_service import MockModeratorsService
from sitepulse.modules.websites.interfaces import IWebsitesService
from sitepulse.modules.websites.mock_service import MockWebsitesService


class MockServicesContainer(IServicesContainer):
    def __init__(self, settings: Settings) -> None:
        self._websites: IWebsitesService = MockWebsitesService(
            on_delete=self._cascade_delete_website,
        )

        self._comments = MockCommentsService(self._websites)
        self._complaints = MockComplaintsService(self._websites)

        self._moderators: IModeratorsService = MockModeratorsService(
            settings.security.password_hasher,
        )

    async def _cascade_delete_website(self, website_id: int) -> None:
        await self._comments.delete_all_by_website_id(website_id)
        await self._complaints.delete_all_by_website_id(website_id)

    @override
    @property
    def websites(self) -> IWebsitesService:
        return self._websites

    @override
    @property
    def comments(self) -> ICommentsService:
        return self._comments

    @override
    @property
    def complaints(self) -> IComplaintsService:
        return self._complaints

    @override
    @property
    def moderators(self) -> IModeratorsService:
        return self._moderators
