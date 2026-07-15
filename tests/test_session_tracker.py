"""Tests for devpulse.session_tracker."""

from __future__ import annotations

from datetime import datetime, timedelta

from devpulse.models import Commit
from devpulse.session_tracker import SessionTracker


def _make_commit(dt: datetime) -> Commit:
    return Commit(
        hash="a" * 40,
        author="A",
        email="a@e.com",
        date=dt,
        message="m",
        files_changed=1,
        insertions=10,
        deletions=0,
    )


def test_track_returns_summary() -> None:
    base = datetime(2025, 1, 1, 10, 0)
    commits = [_make_commit(base), _make_commit(base + timedelta(minutes=30))]
    tracker = SessionTracker(session_threshold_minutes=120)
    result = tracker.track(commits)
    assert result["total_sessions"] == 1
    assert result["sessions"][0]["commit_count"] == 2
    assert result["average_session_duration_minutes"] == 30.0


def test_track_splits_sessions() -> None:
    base = datetime(2025, 1, 1, 10, 0)
    commits = [
        _make_commit(base),
        _make_commit(base + timedelta(minutes=30)),
        _make_commit(base + timedelta(hours=3)),
    ]
    tracker = SessionTracker(session_threshold_minutes=60)
    result = tracker.track(commits)
    assert result["total_sessions"] == 2
    assert result["sessions"][0]["commit_count"] == 2
    assert result["sessions"][1]["commit_count"] == 1
    assert result["average_session_duration_minutes"] >= 0
