"""Tests for devpulse.git_analyzer."""

from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

from devpulse.git_analyzer import GitAnalyzer


def test_get_commits_empty_repo(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "t@e.com"], cwd=repo, check=True, capture_output=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test"], cwd=repo, check=True, capture_output=True
    )
    analyzer = GitAnalyzer(str(repo))
    assert analyzer.get_commits() == []


def test_get_commits_parses_stats(populated_repo: Path) -> None:
    analyzer = GitAnalyzer(str(populated_repo))
    commits = analyzer.get_commits()
    assert len(commits) == 5
    assert all(c.files_changed >= 0 for c in commits)


def test_get_commits_limits_max_count(populated_repo: Path) -> None:
    analyzer = GitAnalyzer(str(populated_repo))
    commits = analyzer.get_commits(max_count=2)
    assert len(commits) == 2


def test_get_changed_files_since(populated_repo: Path) -> None:
    analyzer = GitAnalyzer(str(populated_repo))
    files = analyzer.get_changed_files_since(datetime(2025, 1, 1))
    assert any(path.endswith(".txt") for path in files)
