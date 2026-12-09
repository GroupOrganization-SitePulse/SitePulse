"""CLI-команда для удаления сайта."""

import asyncio

import typer
from rich.console import Console

from sitepulse.core.interfaces.services import IServicesContainer

# from sitepulse.exceptions import WebsiteNotFoundError

app = typer.Typer(help="Удаление сайта по ID.")
console = Console()


@app.command()
def delete_site(
    service_container: IServicesContainer,
    website_id: int = typer.Argument(..., help="ID сайта"),
    force: bool = typer.Option(False, "--force", "-f", help="Удалить без подтверждения"),
) -> None:
    """Удалить сайт по его ID."""

    if not force:
        confirm = typer.confirm(f"Ты точно хочешь удалить сайт {website_id}?")
        if not confirm:
            console.print("[yellow]Отменено.[/yellow]")
            raise typer.Exit()

    if asyncio.run(service_container.websites.delete(website_id)):
        console.print(f"[green]✅ Сайт {website_id} удалён.[/green]")
    else:
        console.print(f"[red]❌ Сайт с ID {website_id} не найден.[/red]")
        raise typer.Exit(code=1)
