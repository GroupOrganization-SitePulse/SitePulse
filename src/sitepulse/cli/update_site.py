from typing import Annotated

import typer
from pydantic import ValidationError

from sitepulse.cli.context import run_with_services
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.exceptions import WebsiteAlreadyExistsError
from sitepulse.modules.websites.schemas import WebsiteDTO, WebsiteUpdate

app = typer.Typer()


@app.command()
def update_site(
    website_id: Annotated[int, typer.Argument(help="ID сайта")],
    name: Annotated[str | None, typer.Option("--name", "-n", help="Новое имя")] = None,
    url: Annotated[str | None, typer.Option("--url", "-u", help="Новый URL")] = None,
    description: Annotated[str | None, typer.Option("--description", "-d")] = None,
    favicon_url: Annotated[str | None, typer.Option("--favicon-url", "-f")] = None,
) -> None:
    """Обновить данные сайта по ID."""
    fields = {
        "name": name,
        "url": url,
        "description": description,
        "favicon_url": favicon_url,
    }
    payload = {field: value for field, value in fields.items() if value is not None}
    if not payload:
        typer.echo("Не указаны поля для обновления.", err=True)
        raise typer.Exit(1)

    try:
        data = WebsiteUpdate.model_validate(payload)
    except ValidationError as error:
        raise typer.BadParameter(str(error)) from error

    async def update(services: IServicesContainer) -> WebsiteDTO | None:
        return await services.websites.update(website_id=website_id, data=data)

    try:
        website = run_with_services(update)
    except WebsiteAlreadyExistsError:
        typer.echo("Сайт с таким адресом уже существует.", err=True)
        raise typer.Exit(1) from None

    if website is None:
        typer.echo(f"Сайт с ID {website_id} не найден.", err=True)
        raise typer.Exit(1)

    typer.echo(f"Сайт {website_id} успешно обновлён.")
