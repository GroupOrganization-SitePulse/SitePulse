from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from sitepulse.modules.complaints.enums import ComplaintCategory
from sitepulse.modules.complaints.exceptions import ComplaintWebsiteNotFoundError
from sitepulse.modules.complaints.schemas import ComplaintCreate, ComplaintDTO
from sitepulse.presentation.dependencies import GuestIdDep, ServicesContainerDep

router = APIRouter(prefix="/websites/{website_id}/complaints", tags=["complaints"])


class ComplaintRequest(BaseModel):
    category: ComplaintCategory
    content: str


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_complaint(
    website_id: int,
    body: ComplaintRequest,
    guest_id: GuestIdDep,
    services: ServicesContainerDep,
) -> ComplaintDTO:
    data = ComplaintCreate(
        website_id=website_id,
        author_id=guest_id,
        category=body.category,
        content=body.content,
    )
    try:
        result = await services.complaints.create(data)
    except ComplaintWebsiteNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Website not found",
        ) from error
    return result
