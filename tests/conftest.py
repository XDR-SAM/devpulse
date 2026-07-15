"""Shared pytest fixtures."""

from __future__ import annotations

import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from devpulse.models import Commit


def _init_repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=path,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test"], cwd=path, check=True, capture_output=True
    )


def _write_file(path: Path, name: str, content: str = "hello") -> None:
    (path / name).write_text(content)


def _commit(path: Path, message: str) -> None:
    subprocess.run(["git", "add", "."], cwd=path, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", message], cwd=path, check=True, capture_output=True)


@pytest.fixture()
def tmp_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    _init_repo(repo)
    return repo


@pytest.fixture()
def populated_repo(tmp_repo: Path) -> Path:
    repo = tmp_repo
    base = datetime(2025, 1, 1)
    for i in range(5):
        dt = base + timedelta(days=i)
        _write_file(repo, f"file_{i}.txt")
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = dt.isoformat()
        env["GIT_COMMITTER_DATE"] = dt.isoformat()
        subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", f"commit {i}"],
            cwd=repo,
            check=True,
            capture_output=True,
            env=env,
        )
    return repo


@pytest.fixture()
def sample_commits() -> list[Commit]:
    return [
        Commit(
            hash="a" * 40,
            author="Alice",
            email="a@e.com",
            date=datetime(2025, 1, 1),
            message="m1",
            files_changed=1,
            insertions=10,
            deletions=2,
        ),
        Commit(
            hash="b" * 40,
            author="Alice",
            email="a@e.com",
            date=datetime(2025, 1, 2),
            message="m2",
            files_changed=2,
            insertions=5,
            deletions=1,
        ),
    ]
