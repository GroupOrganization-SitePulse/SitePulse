from fastapi import APIRouter, HTTPException, Query

from sitepulse.modules.comments.schemas import CommentDTO
from sitepulse.modules.websites.schemas import WebsiteDTO
from sitepulse.presentation.dependencies import ServicesContainerDep

router = APIRouter(prefix="/websites", tags=["websites"])


@router.get("/{website_id}")
async def get_website_page(
    website_id: int,
    services: ServicesContainerDep,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> dict[str, object]:
    website: WebsiteDTO | None = await services.websites.get_by_id(website_id)

    if website is None:
        raise HTTPException(status_code=404, detail="Сайт не найден")

    comments: list[CommentDTO] = await services.comments.get_all_by_website_id(
        website_id=website_id,
        limit=limit,
        offset=offset,
    )

    return {
        "website": website,
        "comments": comments,
        "pagination": {
            "limit": limit,
            "offset": offset,
            "has_more": len(comments) == limit,
        },
        "message": None if comments else "Комментариев пока нет",
    }
