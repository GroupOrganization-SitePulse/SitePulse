from typing import Annotated

import typer

from sitepulse.cli.context import run_with_services
from sitepulse.cli.error_handlers import handle_errors
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.schemas import WebsiteDTO

app = typer.Typer()


@app.command()
@handle_errors
def show(
    limit: Annotated[int, typer.Option(min=1, help="Сколько сайтов показать")] = 20,
    offset: Annotated[int, typer.Option(min=0, help="Сколько сайтов пропустить")] = 0,
) -> None:
    """Показать список сайтов."""

    async def fetch(services: IServicesContainer) -> list[WebsiteDTO]:
        return await services.websites.get_all(limit=limit, offset=offset)

    websites = run_with_services(fetch)
    if not websites:
        typer.echo("Сайтов нет.")
        return

    for website in websites:
        typer.echo(f"{website.id}\t{website.name}\t{website.url}")
