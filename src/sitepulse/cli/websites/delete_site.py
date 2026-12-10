from typing import Annotated

import typer

from sitepulse.cli.context import run_with_services
from sitepulse.cli.error_handlers import handle_errors
from sitepulse.core.interfaces.services import IServicesContainer

app = typer.Typer()


@app.command()
@handle_errors
def delete(
    website_id: Annotated[int, typer.Argument(help="ID сайта")],
    force: Annotated[bool, typer.Option("--force", "-f", help="Удалить без подтверждения")] = False,
) -> None:
    """Удалить сайт по ID."""
    if not force and not typer.confirm(f"Удалить сайт {website_id}?"):
        typer.echo("Удаление отменено.")
        return

    async def delete(services: IServicesContainer) -> bool:
        return await services.websites.delete(website_id)

    if not run_with_services(delete):
        typer.echo(f"Сайт с ID {website_id} не найден.", err=True)
        raise typer.Exit(1)

    typer.echo(f"Сайт {website_id} удалён.")
