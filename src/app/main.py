import typer
from rich.console import Console

app = typer.Typer()
console = Console()


@app.command()
def hello(name: str = typer.Option("World", help="Who to greet")):
    """Greet someone."""
    console.print(f"Hello, [bold green]{name}[/bold green]!")


if __name__ == "__main__":
    app()
