import collections.abc
from functools import wraps

import typer
from pydantic import ValidationError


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
            result = func(*args, **kwargs)
            return result  # <--- ВОТ ЭТО ИСПРАВЛЯЕТ ОШИБКУ ТИПОВ

        except ValidationError as e:
            print_error("Некорректные введенные данные.")
            for error in e.errors():
                field = error["loc"][0] if error["loc"] else "поле"
                msg = error["msg"]
                typer.secho(f"  - {field}: {msg}", fg=typer.colors.YELLOW)
            raise typer.Exit(code=1) from e

        except (LookupError, ValueError) as e:
            print_error(str(e) if str(e) else "Запись не найдена.")
            raise typer.Exit(code=1) from e

        except Exception:  # noqa: BLE001
            print_error("Внутренняя ошибка приложения. Попробуйте позже.")
            raise typer.Exit(code=1) from None

    return wrapper
