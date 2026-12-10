from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sitepulse.presentation.dependencies import ServicesContainerDep

router = APIRouter(tags=["websites"])
templates = Jinja2Templates(
    directory=Path(__file__).parent / "templates",
)


@router.get("/", response_class=HTMLResponse, name="website_list")
async def website_list(
    request: Request,
    services: ServicesContainerDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> HTMLResponse:
    """Render the homepage with a paginated list of websites."""
    websites_with_lookahead = await services.websites.get_all(
        limit=limit + 1,
        offset=offset,
    )
    has_next_page = len(websites_with_lookahead) > limit
    websites = websites_with_lookahead[:limit]

    page_url = request.url_for("website_list")
    previous_page_url = page_url.include_query_params(
        limit=limit,
        offset=max(0, offset - limit),
    )
    next_page_url = page_url.include_query_params(
        limit=limit,
        offset=offset + limit,
    )

    return templates.TemplateResponse(
        request=request,
        name="websites/index.html",
        context={
            "websites": websites,
            "limit": limit,
            "offset": offset,
            "has_previous_page": offset > 0,
            "has_next_page": has_next_page,
            "first_item": offset + 1 if websites else 0,
            "last_item": offset + len(websites),
            "previous_page_url": previous_page_url,
            "next_page_url": next_page_url,
        },
    )
