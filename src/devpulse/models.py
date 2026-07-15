from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Commit:
    """Represents a single git commit."""

    hash: str
    author: str
    email: str
    date: datetime
    message: str
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0

    @property
    def churn(self) -> int:
        """Total churn for this commit."""
        return self.insertions + self.deletions


@dataclass
class Session:
    """Represents a contiguous development session."""

    start: datetime
    end: datetime
    commits: list[Commit] = field(default_factory=list)
    branches: set[str] = field(default_factory=set)

    @property
    def duration_minutes(self) -> int:
        return max(0, int((self.end - self.start).total_seconds() // 60))

    @property
    def commit_count(self) -> int:
        return len(self.commits)


@dataclass
class Metrics:
    """Aggregated repository metrics."""

    total_commits: int
    total_sessions: int = 0
    total_file_changes: int = 0
    total_insertions: int = 0
    total_deletions: int = 0
    average_session_duration: float = 0.0
    top_files: list[tuple[str, int]] = field(default_factory=list)
    commits_per_day: list[tuple[str, int]] = field(default_factory=list)
    sessions: list[Session] = field(default_factory=list)

    @property
    def total_churn(self) -> int:
        return self.total_insertions + self.total_deletions
