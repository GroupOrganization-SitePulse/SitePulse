from typing import Annotated

import typer
from pydantic import ValidationError
from rich.console import Console
from rich.table import Table
from rich.text import Text

from sitepulse.cli.context import run_with_services
from sitepulse.core.interfaces.services import IServicesContainer
from sitepulse.modules.websites.exceptions import WebsiteAlreadyExistsError
from sitepulse.modules.websites.schemas import WebsiteCreate, WebsiteDTO

app = typer.Typer(
    help="Создание и просмотр сайтов.",
    no_args_is_help=True,
)

console = Console()
error_console = Console(stderr=True)


def print_website(website: WebsiteDTO) -> None:
    table = Table(title="Сайт", show_header=False)
    table.add_column("Поле", style="cyan")
    table.add_column("Значение")

    fields = (
        ("ID", str(website.id)),
        ("Название", website.name),
        ("URL", str(website.url)),
        ("Описание", website.description or "Не указано"),
        (
            "Иконка",
            str(website.favicon_url) if website.favicon_url else "Не указана",
        ),
        ("Создан", website.created_at.isoformat(sep=" ", timespec="seconds")),
        ("Обновлён", website.updated_at.isoformat(sep=" ", timespec="seconds")),
    )

    for label, value in fields:
        table.add_row(label, Text(value))

    console.print(table)


@app.command("create")
def create_website(
    name: Annotated[str, typer.Option("--name", help="Название сайта.")],
    url: Annotated[
        str,
        typer.Option("--url", help="Адрес сайта, например https://example.com."),
    ],
    description: Annotated[
        str | None,
        typer.Option("--description", help="Описание сайта."),
    ] = None,
    favicon_url: Annotated[
        str | None,
        typer.Option(
            "--favicon-url",
            "--favicon_url",
            help="Адрес иконки сайта.",
        ),
    ] = None,
) -> None:
    """Создать запись о сайте."""
    try:
        data = WebsiteCreate.model_validate(
            {
                "name": name,
                "url": url,
                "description": description,
                "favicon_url": favicon_url,
            }
        )
    except ValidationError as exc:
        error_console.print("Проверьте параметры сайта:", style="red")

        for error in exc.errors():
            field = ".".join(str(part) for part in error["loc"])
            error_console.print(Text(f"  {field}: {error['msg']}"))

        raise typer.Exit(code=2) from None

    async def operation(services: IServicesContainer) -> WebsiteDTO:
        return await services.websites.create(data)

    try:
        website = run_with_services(operation)
    except WebsiteAlreadyExistsError:
        error_console.print(
            "Сайт с таким URL уже существует.",
            style="red",
        )
        raise typer.Exit(code=1) from None

    console.print("Сайт успешно создан.", style="green")
    print_website(website)


@app.command("get")
def get_website(
    website_id: Annotated[
        int,
        typer.Argument(min=1, help="Идентификатор сайта."),
    ],
) -> None:
    """Получить сайт по ID."""

    async def operation(services: IServicesContainer) -> WebsiteDTO | None:
        return await services.websites.get_by_id(website_id)

    website = run_with_services(operation)

    if website is None:
        error_console.print(
            f"Сайт с ID {website_id} не найден.",
            style="red",
        )
        raise typer.Exit(code=1)

    print_website(website)


@app.command("list")
def list_websites(
    limit: Annotated[
        int,
        typer.Option("--limit", min=1, help="Количество записей."),
    ] = 20,
    offset: Annotated[
        int,
        typer.Option("--offset", min=0, help="Количество пропускаемых записей."),
    ] = 0,
) -> None:
    """Показать список сайтов."""

    async def operation(services: IServicesContainer) -> list[WebsiteDTO]:
        return await services.websites.get_all(limit=limit, offset=offset)

    websites = run_with_services(operation)

    if not websites:
        console.print("Сайты не найдены.")
        return

    table = Table(title="Список сайтов")
    table.add_column("ID", justify="right")
    table.add_column("Название")
    table.add_column("URL")
    table.add_column("Описание")

    for website in websites:
        table.add_row(
            str(website.id),
            Text(website.name),
            Text(str(website.url)),
            Text(website.description or "Не указано"),
        )

    console.print(table)
    console.print(f"Показано: {len(websites)}. Limit: {limit}, offset: {offset}.")
