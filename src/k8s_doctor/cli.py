"""Command-line interface for offline Pod diagnostics."""

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from k8s_doctor import __version__
from k8s_doctor.engine import diagnose as run_diagnosis
from k8s_doctor.loader import PodLoadError, load_pod
from k8s_doctor.reporter import render

app = typer.Typer(help="Evidence-based Kubernetes Pod diagnostics (offline).", no_args_is_help=True)
console = Console()


@app.command()
def diagnose(
    file: Annotated[Path, typer.Argument(help="Kubernetes Pod JSON snapshot")],
    output: Annotated[str, typer.Option("--output", "-o", help="terminal or json")] = "terminal",
) -> None:
    """Analyze a Pod JSON snapshot without connecting to a cluster."""
    if output not in {"terminal", "json"}:
        console.print("[red]--output must be terminal or json[/red]", highlight=False)
        raise typer.Exit(code=2)
    try:
        report = run_diagnosis(load_pod(file))
    except PodLoadError as exc:
        console.print(f"[red]Input error:[/red] {exc}", highlight=False)
        raise typer.Exit(code=2) from exc
    if output == "json":
        typer.echo(json.dumps(report.to_dict(), indent=2))
    else:
        render(report, console)


@app.command()
def version() -> None:
    """Show the installed version."""
    console.print(f"k8s-doctor v{__version__}")


if __name__ == "__main__":
    app()
