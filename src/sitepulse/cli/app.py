import typer


def create_app() -> typer.Typer:
    app = typer.Typer(no_args_is_help=True)

    return app
