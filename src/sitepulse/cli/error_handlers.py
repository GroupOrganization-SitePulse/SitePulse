import collections.abc
from functools import wraps

import typer
from pydantic import ValidationError


def print_error(message: str) -> None:
    """Выводит сообщение об ошибке красным цветом."""
    typer.secho(f"❌ Ошибка: {message}", fg=typer.colors.RED, bold=True)


# Ruff (UP047) требует использовать новые параметры типов (PEP 695) для Python 3.12+
def handle_errors[**P, T](
    func: collections.abc.Callable[P, T],
) -> collections.abc.Callable[P, T]:
    """
    Декоратор для перехвата и красивой обработки ошибок в CLI.
    Не меняет код сервисов, работает только на уровне вывода.
    """

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        try:
            result = func(*args, **kwargs)

            # ПРОВЕРКА НА NONE (если сервис ничего не нашел)
            if result is None:
                print_error("Запись не найдена. Проверьте введенные данные.")
                raise typer.Exit(code=1) from None

            return result

        # 1. Ошибка валидации данных (Pydantic - неверный ввод)
        except ValidationError as e:
            print_error("Некорректные введенные данные.")
            for error in e.errors():
                field = error["loc"][0] if error["loc"] else "поле"
                msg = error["msg"]
                typer.secho(f"  - {field}: {msg}", fg=typer.colors.YELLOW)
            raise typer.Exit(code=1) from e

        # 2. Ошибка "Не найдено" или неверные аргументы от сервиса
        except (LookupError, ValueError) as e:
            print_error(str(e) if str(e) else "Запись не найдена.")
            raise typer.Exit(code=1) from e

        # 3. Любая другая ошибка (упала БД, ошибка в коде сервиса и т.д.)
        # noinspection PyBroadException
        except Exception:  # noqa: BLE001
            print_error("Внутренняя ошибка приложения. Попробуйте позже.")
            raise typer.Exit(code=1) from None

    return wrapper
