"""CLI entry point for DevPulse."""

from __future__ import annotations

import sys
from pathlib import Path

import click

from .dashboard import render_metrics, render_repo_overview
from .git_analyzer import GitAnalyzer
from .metrics import compute_metrics


@click.group()
@click.option("--repo", type=click.Path(exists=True, path_type=Path), default=None)
@click.option("--no-cache", is_flag=True, default=False)
@click.option("-v", "--verbose", count=True)
@click.pass_context
def cli(ctx: click.Context, repo: Path | None, no_cache: bool, verbose: int) -> None:
    """DevPulse: local developer productivity insights from git history."""
    ctx.ensure_object(dict)
    if repo is None:
        repo = Path.cwd()
    ctx.obj["repo_path"] = str(repo)
    ctx.obj["no_cache"] = no_cache
    ctx.obj["verbose"] = verbose


@cli.command("analyze")
@click.pass_context
def analyze(ctx: click.Context) -> None:
    """Analyze git history and show a terminal dashboard."""
    repo_path: str = ctx.obj["repo_path"]
    analyzer = GitAnalyzer(repo_path)
    commits = analyzer.get_commits()
    if not commits:
        click.echo("No commits found.")
        sys.exit(0)

    metrics = compute_metrics(commits)
    render_repo_overview(metrics)
    render_metrics(metrics)


@cli.command("export")
@click.option(
    "--format", type=click.Choice(["json", "csv", "html"], case_sensitive=False), default="json"
)
@click.option("--output", type=click.Path(path_type=Path), default=None)
@click.pass_context
def export(ctx: click.Context, format: str, output: Path | None) -> None:
    """Export metrics to a file."""
    repo_path: str = ctx.obj["repo_path"]
    analyzer = GitAnalyzer(repo_path)
    commits = analyzer.get_commits()
    if not commits:
        click.echo("No commits found.")
        sys.exit(0)
    metrics = compute_metrics(commits)

    if output is None:
        output = Path(f"devpulse.{format}")

    if format == "json":
        from .exporters import to_json

        to_json(metrics, output)
    elif format == "csv":
        from .exporters import to_csv

        to_csv(metrics, output)
    else:
        from .exporters import to_html

        to_html(metrics, output)

    click.echo(f"Exported to {output}")


@cli.command("sessions")
@click.pass_context
def sessions(ctx: click.Context) -> None:
    """List detected coding sessions."""
    repo_path: str = ctx.obj["repo_path"]
    analyzer = GitAnalyzer(repo_path)
    commits = analyzer.get_commits()
    if not commits:
        click.echo("No commits found.")
        sys.exit(0)
    metrics = compute_metrics(commits)
    for i, session in enumerate(metrics.sessions, 1):
        commit_count = session.commit_count
        duration = session.duration_minutes
        click.echo(
            f"Session {i}: {session.start} -> {session.end} ({duration}m, {commit_count} commits)"
        )


def main() -> None:
    cli(obj={})


if __name__ == "__main__":
    main()
