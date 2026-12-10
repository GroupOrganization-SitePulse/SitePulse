from fastapi import APIRouter, status
from pydantic import BaseModel

from sitepulse.modules.comments.schemas import CommentCreate, CommentDTO
from sitepulse.presentation.dependencies import GuestIdDep, ServicesContainerDep

router = APIRouter(prefix="/websites/{website_id}/comments", tags=["comments"])


class CommentRequest(BaseModel):
    content: str


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_comment(
    website_id: int,
    body: CommentRequest,
    guest_id: GuestIdDep,
    services: ServicesContainerDep,
) -> CommentDTO:
    data = CommentCreate(
        website_id=website_id,
        author_id=guest_id,
        content=body.content,
    )

    return await services.comments.create(data)
