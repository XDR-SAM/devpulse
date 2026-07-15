"""Exporters for DevPulse metrics."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .models import Metrics


def to_json(metrics: Metrics, path: Path) -> None:
    data = {
        "total_commits": metrics.total_commits,
        "total_sessions": metrics.total_sessions,
        "total_insertions": metrics.total_insertions,
        "total_deletions": metrics.total_deletions,
        "average_session_duration": metrics.average_session_duration,
        "commits_per_day": metrics.commits_per_day,
    }
    path.write_text(json.dumps(data, indent=2))


def to_csv(metrics: Metrics, path: Path) -> None:
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "commits"])
        for day, count in metrics.commits_per_day:
            writer.writerow([day, count])


def to_html(metrics: Metrics, path: Path) -> None:
    rows = "\n".join(
        f"<tr><td>{day}</td><td>{count}</td></tr>" for day, count in metrics.commits_per_day
    )
    html = f"""<!doctype html>
<html>
<head><title>DevPulse Report</title></head>
<body>
<h1>DevPulse Report</h1>
<table border="1" cellspacing="0" cellpadding="4">
<tr><th>Date</th><th>Commits</th></tr>
{rows}
</table>
</body>
</html>"""
    path.write_text(html)
