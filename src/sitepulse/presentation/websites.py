from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sitepulse.presentation.dependencies import ServicesContainerDep

router = APIRouter()

templates = Jinja2Templates(
    directory=Path(__file__).parent / "templates",
)


@router.get("/websites/{website_id}", response_class=HTMLResponse)
async def website_page(
    request: Request,
    website_id: int,
    services: ServicesContainerDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> HTMLResponse:
    website = await services.websites.get_by_id(website_id)

    if website is None:
        raise HTTPException(status_code=404, detail="Сайт не найден")

    comments = await services.comments.get_all_by_website_id(
        website_id,
        limit=limit + 1,
        offset=offset,
    )

    return templates.TemplateResponse(
        request=request,
        name="website.html",
        context={
            "website": website,
            "comments": comments[:limit],
            "limit": limit,
            "previous_offset": max(0, offset - limit) if offset else None,
            "next_offset": offset + limit if len(comments) > limit else None,
        },
    )
