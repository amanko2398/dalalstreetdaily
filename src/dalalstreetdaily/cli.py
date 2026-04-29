from __future__ import annotations

import asyncio
from datetime import date, datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import click

from dalalstreetdaily.config import load_sources
from dalalstreetdaily.pipeline import run_daily
from dalalstreetdaily.scheduler import start_scheduler


@click.group()
def cli() -> None:
    """DalalStreetDaily command line."""


@cli.command()
@click.option("--dry", is_flag=True, help="Write files but do not send email.")
@click.option(
    "--live", is_flag=True, help="Fetch configured web sources instead of bundled samples."
)
@click.option("--date", "run_date_text", default=None, help="Run date in YYYY-MM-DD format.")
def run(dry: bool, live: bool, run_date_text: str | None) -> None:
    run_date = (
        datetime.strptime(run_date_text, "%Y-%m-%d").date() if run_date_text else date.today()
    )
    digest = asyncio.run(run_daily(run_date=run_date, dry=dry, sample=not live))
    click.echo(f"Wrote digest for {digest.run_date:%Y-%m-%d}: {len(digest.notes)} notes.")


@cli.command()
@click.argument("run_date")
def backfill(run_date: str) -> None:
    parsed = datetime.strptime(run_date, "%Y-%m-%d").date()
    digest = asyncio.run(run_daily(run_date=parsed, dry=True, sample=True))
    click.echo(f"Backfilled {digest.run_date:%Y-%m-%d}.")


@cli.command()
@click.option("--port", default=8765, show_default=True)
def preview(port: int) -> None:
    outputs = sorted(Path("outputs").glob("*/digest.html"))
    if not outputs:
        raise click.ClickException("No digest.html found. Run `dsd run --dry` first.")
    latest = outputs[-1]
    directory = latest.parent
    click.echo(f"Serving {latest} at http://localhost:{port}/digest.html")

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):  # type: ignore[no-untyped-def]
            super().__init__(*args, directory=str(directory), **kwargs)

    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


@cli.group()
def sources() -> None:
    """Source maintenance commands."""


@sources.command("test")
def sources_test() -> None:
    config = load_sources()
    enabled = [source for source in config.sources if source.enabled]
    click.echo(f"{len(enabled)} enabled sources configured.")
    for source in enabled:
        click.echo(f"OK config: {source.name} -> {source.url}")


@cli.command()
def scheduler() -> None:
    start_scheduler()
