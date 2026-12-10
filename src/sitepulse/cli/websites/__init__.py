import typer

from .add_site import app as add_site_app
from .delete_site import app as delete_site_app
from .get_site import app as get_site_app
from .list_sites import app as list_sites_app
from .update_site import app as update_site_app

app = typer.Typer()

app.add_typer(add_site_app)
app.add_typer(delete_site_app)
app.add_typer(get_site_app)
app.add_typer(list_sites_app)
app.add_typer(update_site_app)
