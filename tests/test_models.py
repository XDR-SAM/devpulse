"""Tests for models."""
from __future__ import annotations

from datetime import datetime, timedelta

from devpulse.models import Commit, Metrics, Session


def test_commit_churn():
    c = Commit(
        hash="a" * 40,
        author="A",
        email="a@e.com",
        date=datetime(2024, 1, 1, 12, 0, 0),
        message="m",
        files_changed=2,
        insertions=10,
        deletions=5,
    )
    assert c.churn == 15


def test_session_properties():
    c1 = Commit(
        hash="a" * 40,
        author="A",
        email="a@e.com",
        date=datetime(2024, 1, 1, 12, 0, 0),
        message="m1",
    )
    c2 = Commit(
        hash="b" * 40,
        author="A",
        email="a@e.com",
        date=datetime(2024, 1, 1, 12, 30, 0),
        message="m2",
    )
    s = Session(start=c1.date, end=c2.date, commits=[c1, c2])
    assert s.duration_minutes == 30
    assert s.commit_count == 2


def test_metrics_total_churn():
    m = Metrics(total_commits=1, total_insertions=50, total_deletions=25)
    assert m.total_churn == 75
