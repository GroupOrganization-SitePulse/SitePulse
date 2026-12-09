from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ValidationError

from sitepulse.modules.complaints.enums import ComplaintCategory
from sitepulse.modules.complaints.exceptions import ComplaintWebsiteNotFoundError
from sitepulse.modules.complaints.schemas import ComplaintCreate, ComplaintDTO
from sitepulse.presentation.dependencies import GuestIdDep, ServicesContainerDep
from sitepulse.presentation.errors import validation_error_to_http

router = APIRouter(prefix="/websites/{website_id}/complaints", tags=["complaints"])


class ComplaintRequest(BaseModel):
    """Тело запроса. ``website_id`` берётся из пути, ``author_id`` — из cookie гостя."""

    category: ComplaintCategory
    content: str


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_complaint(
    website_id: int,
    body: ComplaintRequest,
    guest_id: GuestIdDep,
    services: ServicesContainerDep,
) -> ComplaintDTO:
    try:
        data = ComplaintCreate(
            website_id=website_id,
            author_id=guest_id,
            category=body.category,
            content=body.content,
        )
    except ValidationError as error:
        raise validation_error_to_http(error) from error

    try:
        return await services.complaints.create(data)
    except ComplaintWebsiteNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сайт не найден.",
        ) from error
