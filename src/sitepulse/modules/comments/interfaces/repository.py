from abc import ABC, abstractmethod

from sitepulse.modules.comments.schemas import CommentCreate, CommentDTO


class ICommentsRepository(ABC):
    @abstractmethod
    async def create(self, data: CommentCreate) -> CommentDTO: ...

    @abstractmethod
    async def get_by_id(self, comment_id: int) -> CommentDTO | None: ...

    @abstractmethod
    async def get_all_by_website_id(
        self,
        website_id: int,
        limit: int,
        offset: int,
    ) -> list[CommentDTO]: ...

    @abstractmethod
    async def delete(self, comment_id: int) -> bool: ...
