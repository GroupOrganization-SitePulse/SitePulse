import typer

from .add_site import app as add_app
from .delete_site import app as delete_app
from .get_site import app as get_app
from .list_sites import app as show_app
from .update_site import app as update_app

app = typer.Typer()

app.add_typer(add_app)
app.add_typer(delete_app)
app.add_typer(get_app)
app.add_typer(show_app)
app.add_typer(update_app)
