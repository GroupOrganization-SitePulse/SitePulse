from abc import ABC, abstractmethod

from sitepulse.modules.comments.interfaces import ICommentsService
from sitepulse.modules.complaints.interfaces import IComplaintsService
from sitepulse.modules.moderators.interfaces import IModeratorsService
from sitepulse.modules.websites.interfaces import IWebsitesService


class IServicesContainer(ABC):
    @property
    @abstractmethod
    def websites(self) -> IWebsitesService: ...

    @property
    @abstractmethod
    def comments(self) -> ICommentsService: ...

    @property
    @abstractmethod
    def complaints(self) -> IComplaintsService: ...

    @property
    @abstractmethod
    def moderators(self) -> IModeratorsService: ...
