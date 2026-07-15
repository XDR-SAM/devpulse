from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

from .models import Commit, Metrics, Session


def _build_sessions(
    commits: Sequence[Commit],
    threshold_minutes: int = 60,
) -> list[Session]:
    """Group commits into sessions separated by >= threshold_minutes gaps."""
    ordered = sorted(
        list(commits),
        key=lambda c: c.date,
    )
    sessions: list[Session] = []
    cur: list[Commit] = []

    for commit in ordered:
        if not cur:
            cur.append(commit)
            continue

        last = cur[-1]
        gap = (commit.date - last.date).total_seconds() / 60.0
        if gap >= threshold_minutes:
            sessions.append(
                Session(
                    start=cur[0].date,
                    end=cur[-1].date,
                    commits=cur,
                )
            )
            cur = [commit]
        else:
            cur.append(commit)

    if cur:
        sessions.append(
            Session(
                start=cur[0].date,
                end=cur[-1].date,
                commits=cur,
            )
        )
    return sessions


def compute_metrics(
    commits: Sequence[Commit],
    session_threshold_minutes: int = 60,
) -> Metrics:
    """Calculate repository metrics from a list of commits."""
    sessions = _build_sessions(list(commits), session_threshold_minutes)

    total_insertions = sum(c.insertions for c in commits)
    total_deletions = sum(c.deletions for c in commits)
    total_file_changes = sum(c.files_changed for c in commits)

    day_counter: Counter[str] = Counter()
    for c in commits:
        day_counter[c.date.date().isoformat()] += 1

    by_day_ranked = sorted(
        ((day, cnt) for day, cnt in day_counter.items()),
        key=lambda x: x[0],
    )

    avg_duration = 0.0
    if sessions:
        avg_duration = sum(s.duration_minutes for s in sessions) / len(sessions)

    return Metrics(
        total_commits=len(commits),
        total_sessions=len(sessions),
        total_file_changes=total_file_changes,
        total_insertions=total_insertions,
        total_deletions=total_deletions,
        average_session_duration=avg_duration,
        commits_per_day=by_day_ranked,
        sessions=sessions,
    )
