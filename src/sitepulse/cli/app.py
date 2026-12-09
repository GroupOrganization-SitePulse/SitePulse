import typer

from sitepulse.cli.websites import app as websites_app


def create_app() -> typer.Typer:
    app = typer.Typer(no_args_is_help=True)

    app.add_typer(websites_app, name="websites")

    return app
