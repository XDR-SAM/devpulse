"""Terminal dashboard renderer using Rich."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .models import Metrics


def _fmt_date(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d")


def render_repo_overview(metrics: Metrics) -> None:
    console = Console()
    console.print(
        Panel(
            f"[bold]Total commits:[/bold] {metrics.total_commits}\n"
            f"[bold]Sessions:[/bold] {metrics.total_sessions}\n"
            f"[bold]Churn:[/bold] +{metrics.total_insertions} / -{metrics.total_deletions}",
            title="[bold cyan]DevPulse Summary[/bold cyan]",
        )
    )


def render_metrics(metrics: Metrics) -> None:
    console = Console()

    table = Table(title="Activity", show_header=True, header_style="bold magenta")
    table.add_column("Date", style="cyan")
    table.add_column("Commits", justify="right")
    for day, count in metrics.commits_per_day:
        table.add_row(day, str(count))

    console.print(table)


def render_session_detail(sessions: Sequence[Session]) -> None:  # type: ignore[name-defined]  # noqa: F821
    console = Console()
    table = Table(title="Sessions", show_header=True, header_style="bold green")
    table.add_column("Start", style="cyan")
    table.add_column("End", style="cyan")
    table.add_column("Duration (m)", justify="right")
    table.add_column("Commits", justify="right")
    for s in sessions:
        table.add_row(
            _fmt_date(s.start), _fmt_date(s.end), str(s.duration_minutes), str(s.commit_count)
        )
    console.print(table)


def render_charts(metrics: Metrics) -> None:
    if not metrics.commits_per_day:
        return

    console = Console()
    max_count = max(count for _, count in metrics.commits_per_day) or 1
    bar_strs = []
    for day, count in metrics.commits_per_day:
        bar = "█" * max(1, int((count / max_count) * 30))
        bar_strs.append(f"[cyan]{day}[/cyan] {bar} [magenta]{count}[/magenta]")
    console.print("\n".join(bar_strs))
