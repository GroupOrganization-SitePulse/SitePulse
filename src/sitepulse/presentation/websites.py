from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sitepulse.modules.complaints.enums import ComplaintCategory
from sitepulse.presentation.dependencies import ServicesContainerDep

router = APIRouter(tags=["websites"])

templates = Jinja2Templates(
    directory=Path(__file__).parent / "templates",
)

COMPLAINT_CATEGORY_LABELS = {
    ComplaintCategory.TECHNICAL_ISSUE: "Техническая проблема",
    ComplaintCategory.FRAUD: "Мошенничество",
    ComplaintCategory.SCAM: "Обман",
    ComplaintCategory.INAPPROPRIATE_CONTENT: "Неприемлемый контент",
    ComplaintCategory.SECURITY_ISSUE: "Проблема безопасности",
    ComplaintCategory.OTHER: "Другое",
}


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


@router.get(
    "/websites/{website_id}",
    response_class=HTMLResponse,
    name="website_detail",
)
async def website_detail(
    request: Request,
    website_id: int,
    services: ServicesContainerDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    complaints_limit: Annotated[int, Query(ge=1, le=100)] = 20,
    complaints_offset: Annotated[int, Query(ge=0)] = 0,
) -> HTMLResponse:
    """Render a website page with its comments and complaints."""

    website = await services.websites.get_by_id(website_id)

    if website is None:
        raise HTTPException(
            status_code=404,
            detail="Сайт не найден",
        )

    comments_with_lookahead = await services.comments.get_all_by_website_id(
        website_id=website_id,
        limit=limit + 1,
        offset=offset,
    )

    has_more = len(comments_with_lookahead) > limit
    comments = comments_with_lookahead[:limit]

    complaints_with_lookahead = await services.complaints.get_all_by_website_id(
        website_id=website_id,
        limit=complaints_limit + 1,
        offset=complaints_offset,
    )

    complaints = complaints_with_lookahead[:complaints_limit]
    has_more_complaints = len(complaints_with_lookahead) > complaints_limit

    return templates.TemplateResponse(
        request=request,
        name="websites/detail.html",
        context={
            "website": website,
            "comments": comments,
            "limit": limit,
            "offset": offset,
            "previous_offset": max(0, offset - limit) if offset > 0 else None,
            "has_more": has_more,
            "message": None if comments else "Комментариев пока нет",
            "complaints": complaints,
            "complaint_category_labels": COMPLAINT_CATEGORY_LABELS,
            "complaints_limit": complaints_limit,
            "previous_complaints_offset": (
                max(0, complaints_offset - complaints_limit) if complaints_offset else None
            ),
            "next_complaints_offset": (
                complaints_offset + complaints_limit if has_more_complaints else None
            ),
        },
    )
