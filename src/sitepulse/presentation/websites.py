from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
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
) -> HTMLResponse:
    website = await services.websites.get_by_id(website_id)

    if website is None:
        raise HTTPException(status_code=404, detail="Сайт не найден")

    return templates.TemplateResponse(
        request=request,
        name="website.html",
        context={"website": website},
    )
