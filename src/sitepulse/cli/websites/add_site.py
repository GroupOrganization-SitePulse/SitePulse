from typing import Annotated

import typer
from pydantic import ValidationError

from sitepulse.cli.context import run_with_services
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.exceptions import WebsiteAlreadyExistsError
from sitepulse.modules.websites.schemas import WebsiteCreate, WebsiteDTO

app = typer.Typer()


@app.command()
def add_site(
    name: Annotated[str, typer.Option("--name", "-n", help="Название сайта")],
    url: Annotated[str, typer.Option("--url", "-u", help="Адрес сайта")],
    description: Annotated[str | None, typer.Option("--description", "-d")] = None,
    favicon_url: Annotated[str | None, typer.Option("--favicon-url", "-f")] = None,
) -> None:
    """Добавить сайт."""
    try:
        data = WebsiteCreate.model_validate(
            {
                "name": name,
                "url": url,
                "description": description,
                "favicon_url": favicon_url,
            }
        )
    except ValidationError as error:
        raise typer.BadParameter(str(error)) from error

    async def create(services: IServicesContainer) -> WebsiteDTO:
        return await services.websites.create(data)

    try:
        website = run_with_services(create)
    except WebsiteAlreadyExistsError:
        typer.echo("Сайт с таким адресом уже существует.", err=True)
        raise typer.Exit(1) from None

    typer.echo(f"Сайт {website.name} добавлен (ID {website.id}).")
