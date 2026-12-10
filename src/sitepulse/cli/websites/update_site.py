from typing import Annotated

import typer

from sitepulse.cli.context import run_with_services
from sitepulse.cli.error_handlers import handle_errors
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.schemas import WebsiteDTO, WebsiteUpdate

app = typer.Typer()


@app.command()
@handle_errors
def update(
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

    data = WebsiteUpdate.model_validate(payload)

    async def update(services: IServicesContainer) -> WebsiteDTO | None:
        return await services.websites.update(website_id=website_id, data=data)

    website = run_with_services(update)

    if website is None:
        typer.echo(f"Сайт с ID {website_id} не найден.", err=True)
        raise typer.Exit(1)

    typer.echo(f"Сайт {website_id} успешно обновлён.")
