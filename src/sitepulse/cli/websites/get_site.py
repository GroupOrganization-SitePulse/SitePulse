from typing import Annotated

import typer

from sitepulse.cli.context import run_with_services
from sitepulse.cli.error_handlers import handle_errors
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.schemas import WebsiteDTO

app = typer.Typer()


@app.command()
@handle_errors
def get(website_id: Annotated[int, typer.Argument(help="ID сайта")]) -> None:
    """Показать сайт по ID."""

    async def fetch(services: IServicesContainer) -> WebsiteDTO | None:
        return await services.websites.get_by_id(website_id)

    website = run_with_services(fetch)
    if website is None:
        typer.echo(f"Сайт с ID {website_id} не найден.", err=True)
        raise typer.Exit(1)

    typer.echo(f"ID: {website.id}")
    typer.echo(f"Название: {website.name}")
    typer.echo(f"URL: {website.url}")
    if website.description is not None:
        typer.echo(f"Описание: {website.description}")
    if website.favicon_url is not None:
        typer.echo(f"Иконка: {website.favicon_url}")
