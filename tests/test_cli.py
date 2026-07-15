"""Tests for devpulse CLI using Click's CliRunner."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from devpulse.cli import cli


def test_analyze_empty_repo(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    import subprocess
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@e.com"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True, capture_output=True)
    runner = CliRunner()
    result = runner.invoke(cli, ["--repo", str(repo), "analyze"])
    assert result.exit_code == 0
    assert "No commits found" in result.output


def test_sessions_empty_repo(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    import subprocess
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@e.com"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True, capture_output=True)
    runner = CliRunner()
    result = runner.invoke(cli, ["--repo", str(repo), "sessions"])
    assert result.exit_code == 0
    assert "No commits found" in result.output


def test_export_json(populated_repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "out.json"
    runner = CliRunner()
    result = runner.invoke(cli, ["--repo", str(populated_repo), "export", "--format", "json", "--output", str(out)])
    assert result.exit_code == 0
    assert out.exists()
    content = out.read_text()
    assert '"total_commits"' in content
