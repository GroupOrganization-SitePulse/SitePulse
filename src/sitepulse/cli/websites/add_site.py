from typing import Annotated

import typer

from sitepulse.cli.context import run_with_services
from sitepulse.cli.error_handlers import handle_errors
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.schemas import WebsiteCreate, WebsiteDTO

app = typer.Typer()


@app.command()
@handle_errors
def add(
    name: Annotated[str, typer.Option("--name", "-n", help="Название сайта")],
    url: Annotated[str, typer.Option("--url", "-u", help="Адрес сайта")],
    description: Annotated[str | None, typer.Option("--description", "-d")] = None,
    favicon_url: Annotated[str | None, typer.Option("--favicon-url", "-f")] = None,
) -> None:
    """Добавить сайт."""
    data = WebsiteCreate.model_validate(
        {
            "name": name,
            "url": url,
            "description": description,
            "favicon_url": favicon_url,
        }
    )

    async def create(services: IServicesContainer) -> WebsiteDTO:
        return await services.websites.create(data)

    website = run_with_services(create)

    typer.echo(f"Сайт {website.name} добавлен (ID {website.id}).")
