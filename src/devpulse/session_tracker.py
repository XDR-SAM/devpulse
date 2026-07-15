"""Session tracking helpers for DevPulse."""

from __future__ import annotations

from collections.abc import Sequence

from .models import Commit, Session


class SessionTracker:
    """Historic and active session detection from ordered commits."""

    def __init__(self, session_threshold_minutes: int = 60) -> None:
        self.threshold_minutes = session_threshold_minutes

    def _build_sessions(self, commits: Sequence[Commit]) -> list[Session]:
        ordered = sorted(
            list(commits),
            key=lambda c: c.date,
        )
        sessions: list[Session] = []
        current: list[Commit] = []

        for commit in ordered:
            if not current:
                current.append(commit)
                continue

            last = current[-1]
            gap = (commit.date - last.date).total_seconds() / 60.0
            if gap >= self.threshold_minutes:
                sessions.append(
                    Session(
                        start=current[0].date,
                        end=current[-1].date,
                        commits=current,
                    )
                )
                current = [commit]
            else:
                current.append(commit)

        if current:
            sessions.append(
                Session(
                    start=current[0].date,
                    end=current[-1].date,
                    commits=current,
                )
            )

        return sessions

    def track(self, commits: Sequence[Commit]) -> dict[str, object]:
        """Return a plain summary dict for commits/sessions analysis."""
        sessions = self._build_sessions(commits)
        avg_duration = (
            sum(s.duration_minutes for s in sessions) / len(sessions)
            if sessions
            else 0.0
        )
        return {
            "total_sessions": len(sessions),
            "sessions": [
                {
                    "start": s.start.isoformat(),
                    "end": s.end.isoformat(),
                    "duration_minutes": s.duration_minutes,
                    "commit_count": s.commit_count,
                }
                for s in sessions
            ],
            "average_session_duration_minutes": avg_duration,
        }

    def current_session(self, commits: Sequence[Commit]) -> Session | None:
        """If the most recent commits are still in progress."""
        sessions = self._build_sessions(commits)
        if sessions:
            return sessions[-1]
        return None
