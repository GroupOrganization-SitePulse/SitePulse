from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ValidationError

from sitepulse.modules.comments.exceptions import CommentWebsiteNotFoundError
from sitepulse.modules.comments.schemas import CommentCreate, CommentDTO
from sitepulse.presentation.dependencies import GuestIdDep, ServicesContainerDep
from sitepulse.presentation.errors import validation_error_to_http

router = APIRouter(prefix="/websites/{website_id}/comments", tags=["comments"])


class CommentRequest(BaseModel):
    """Тело запроса. ``website_id`` берётся из пути, ``author_id`` — из cookie гостя."""

    content: str


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_comment(
    website_id: int,
    body: CommentRequest,
    guest_id: GuestIdDep,
    services: ServicesContainerDep,
) -> CommentDTO:
    try:
        data = CommentCreate(
            website_id=website_id,
            author_id=guest_id,
            content=body.content,
        )
    except ValidationError as error:
        raise validation_error_to_http(error) from error

    try:
        return await services.comments.create(data)
    except CommentWebsiteNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сайт не найден.",
        ) from error
