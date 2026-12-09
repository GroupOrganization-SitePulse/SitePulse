"""CLI-команда для редактирования сайта."""

import asyncio

import typer
from rich.console import Console

from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.schemas import WebsiteUpdate

# Импорты зависят от твоего проекта — замени на реальные.
# from sitepulse.services.websites import WebsitesService
# from sitepulse.exceptions import WebsiteNotFoundError

app = typer.Typer(help="Редактирование сайта по ID.")
console = Console()


@app.command()
def update_site(
    service_container: IServicesContainer,
    website_id: int = typer.Argument(..., help="ID сайта"),
    name: str | None = typer.Option(None, "--name", "-n", help="Новое имя"),
    url: str | None = typer.Option(None, "--url", "-u", help="Новый URL"),
    description: str | None = typer.Option(None, "--description", "-d", help="Новое описание"),
    favicon_url: str | None = typer.Option(None, "--favicon-url", "-f", help="Новый URL фавиконки"),
) -> None:
    """Обновить данные сайта по его ID."""

    # Собираем только переданные поля
    payload: dict[str, str] = {}
    if name is not None:
        payload["name"] = name
    if url is not None:
        payload["url"] = url
    if description is not None:
        payload["description"] = description
    if favicon_url is not None:
        payload["favicon_url"] = favicon_url

    if not payload:
        console.print("[red]❌ Не указаны поля для обновления.[/red]")
        raise typer.Exit(code=1)

    updated = WebsiteUpdate.model_validate(payload)

    if asyncio.run(service_container.websites.update(website_id=website_id, data=updated)):
        console.print(f"[green]✅ Сайт {website_id} успешно обновлён.[/green]")
    else:
        console.print(f"[red]❌ Сайт с ID {website_id} не найден.[/red]")
        raise typer.Exit(code=1)
