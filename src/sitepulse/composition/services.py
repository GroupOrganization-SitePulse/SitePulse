from typing import override

from argon2 import PasswordHasher
from sqlalchemy.ext.asyncio import AsyncSession

from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.comments.interfaces import ICommentsService
from sitepulse.modules.comments.repository import CommentsRepository
from sitepulse.modules.comments.service import CommentsService
from sitepulse.modules.complaints.interfaces import IComplaintsService
from sitepulse.modules.complaints.repository import ComplaintsRepository
from sitepulse.modules.complaints.service import ComplaintsService
from sitepulse.modules.moderators.interfaces import IModeratorsService
from sitepulse.modules.moderators.repository import ModeratorsRepository
from sitepulse.modules.moderators.service import ModeratorsService
from sitepulse.modules.websites.interfaces import IWebsitesService
from sitepulse.modules.websites.repository import WebsitesRepository
from sitepulse.modules.websites.service import WebsitesService


class ServicesContainer(IServicesContainer):
    def __init__(self, session: AsyncSession, password_hasher: PasswordHasher) -> None:
        self.session = session

        self._websites = WebsitesService(WebsitesRepository(session))
        self._moderators = ModeratorsService(ModeratorsRepository(session), password_hasher)
        self._comments = CommentsService(CommentsRepository(session), self._websites)
        self._complaints = ComplaintsService(ComplaintsRepository(session), self._websites)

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
