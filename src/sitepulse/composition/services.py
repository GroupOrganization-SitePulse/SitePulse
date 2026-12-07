from typing import override

from sqlalchemy.ext.asyncio import AsyncSession

from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.comments.interfaces import ICommentsService
from sitepulse.modules.complaints.interfaces import IComplaintsService
from sitepulse.modules.moderators.interfaces import IModeratorsService
from sitepulse.modules.websites.interfaces import IWebsitesService


class ServicesContainer(IServicesContainer):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @override
    @property
    def websites(self) -> IWebsitesService:
        raise NotImplementedError()

    @override
    @property
    def comments(self) -> ICommentsService:
        raise NotImplementedError()

    @override
    @property
    def complaints(self) -> IComplaintsService:
        raise NotImplementedError()

    @override
    @property
    def moderators(self) -> IModeratorsService:
        raise NotImplementedError()
