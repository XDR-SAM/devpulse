"""Tests for devpulse.exporters."""

from __future__ import annotations

import json
from pathlib import Path

from devpulse.exporters import to_csv, to_html, to_json
from devpulse.models import Metrics


def test_to_json(tmp_path: Path) -> None:
    m = Metrics(
        total_commits=1,
        total_sessions=1,
        total_insertions=10,
        total_deletions=5,
        commits_per_day=[("2025-01-01", 1)],
    )
    out = tmp_path / "o.json"
    to_json(m, out)
    data = json.loads(out.read_text())
    assert data["total_commits"] == 1
    assert data["total_insertions"] == 10


def test_to_csv(tmp_path: Path) -> None:
    m = Metrics(total_commits=1, total_sessions=0, commits_per_day=[("2025-01-01", 1)])
    out = tmp_path / "o.csv"
    to_csv(m, out)
    text = out.read_text()
    assert "date,commits" in text
    assert "2025-01-01,1" in text


def test_to_html(tmp_path: Path) -> None:
    m = Metrics(total_commits=1, total_sessions=0, commits_per_day=[("2025-01-01", 1)])
    out = tmp_path / "o.html"
    to_html(m, out)
    text = out.read_text()
    assert "<!doctype html>" in text
    assert "DevPulse Report" in text
