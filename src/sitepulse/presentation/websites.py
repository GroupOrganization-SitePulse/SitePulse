from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sitepulse.presentation.dependencies import ServicesContainerDep

router = APIRouter(tags=["websites"])
templates = Jinja2Templates(
    directory=Path(__file__).parent / "templates",
)


@router.get("/websites/{website_id}", response_class=HTMLResponse, name="website_detail")
async def website_detail(
    request: Request,
    website_id: int,
    services: ServicesContainerDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> HTMLResponse:
    website = await services.websites.get_by_id(website_id)
    if website is None:
        raise HTTPException(status_code=404, detail="Сайт не найден")

    comments = await services.comments.get_all_by_website_id(
        website_id=website_id,
        limit=limit,
        offset=offset,
    )

    return templates.TemplateResponse(
        request=request,
        name="websites/detail.html",
        context={
            "website": website,
            "comments": comments,
            "limit": limit,
            "offset": offset,
            "has_more": len(comments) == limit,
            "message": None if comments else "Комментариев пока нет",
        },
    )
