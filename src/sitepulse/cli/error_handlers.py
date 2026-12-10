import collections.abc
from functools import wraps

import typer
from pydantic import ValidationError

from sitepulse.modules.websites.exceptions import WebsiteAlreadyExistsError


def print_error(message: str) -> None:
    """Выводит сообщение об ошибке красным цветом."""
    typer.secho(f"❌ Ошибка: {message}", fg=typer.colors.RED, bold=True)


def handle_errors[**P, T](
    func: collections.abc.Callable[P, T],
) -> collections.abc.Callable[P, T]:
    """
    Декоратор для перехвата и красивой обработки ошибок в CLI.
    """

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        try:
            return func(*args, **kwargs)

        except ValidationError as error:
            raise typer.BadParameter(str(error)) from error

        except WebsiteAlreadyExistsError:
            typer.echo("Сайт с таким адресом уже существует", err=True)
            raise typer.Exit(code=1) from None

    return wrapper
