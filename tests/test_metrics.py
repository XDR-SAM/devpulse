"""Tests for devpulse.metrics."""

from __future__ import annotations

from datetime import datetime, timedelta

from devpulse.metrics import compute_metrics
from devpulse.models import Commit


def test_compute_metrics_aggregates() -> None:
    commits = [
        Commit(
            hash="a" * 40,
            author="A",
            email="a@e.com",
            date=datetime(2025, 1, 1),
            message="m1",
            files_changed=1,
            insertions=10,
            deletions=2,
        ),
        Commit(
            hash="b" * 40,
            author="A",
            email="a@e.com",
            date=datetime(2025, 1, 2),
            message="m2",
            files_changed=2,
            insertions=5,
            deletions=1,
        ),
    ]
    metrics = compute_metrics(commits)
    assert metrics.total_commits == 2
    assert metrics.total_insertions == 15
    assert metrics.total_deletions == 3
    assert metrics.total_file_changes == 3
    assert metrics.total_churn == 18


def test_compute_metrics_clusters_sessions() -> None:
    base = datetime(2025, 1, 1, 10, 0)
    commits = [
        Commit(
            hash="a" * 40,
            author="A",
            email="a@e.com",
            date=base,
            message="m1",
            files_changed=1,
            insertions=10,
            deletions=0,
        ),
        Commit(
            hash="b" * 40,
            author="A",
            email="a@e.com",
            date=base + timedelta(minutes=30),
            message="m2",
            files_changed=1,
            insertions=5,
            deletions=0,
        ),
        Commit(
            hash="c" * 40,
            author="A",
            email="a@e.com",
            date=base + timedelta(hours=3),
            message="m3",
            files_changed=1,
            insertions=3,
            deletions=0,
        ),
    ]
    metrics = compute_metrics(commits, session_threshold_minutes=120)
    assert metrics.total_sessions == 2
    assert metrics.sessions[0].commit_count == 2
    assert metrics.sessions[1].commit_count == 1
