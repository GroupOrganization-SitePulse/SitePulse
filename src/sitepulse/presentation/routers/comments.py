from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from sitepulse.modules.comments.exceptions import CommentWebsiteNotFoundError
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

    try:
        result = await services.comments.create(data)
    except CommentWebsiteNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Website not found",
        ) from error

    return result
