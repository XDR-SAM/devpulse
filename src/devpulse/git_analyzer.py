from __future__ import annotations

import subprocess
from datetime import datetime

from .models import Commit


class GitAnalyzerError(Exception):
    pass


class GitAnalyzer:
    """Analyzes a git repository and returns structured commit data."""

    def __init__(self, repo_path: str) -> None:
        self.repo_path = repo_path

    def _run(self, cmd: list[str]) -> str:
        """Run a git command and return stdout."""
        try:
            result = subprocess.run(
                ["git"] + cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
            )
        except OSError as exc:
            raise GitAnalyzerError(str(exc)) from exc
        if result.returncode != 0:
            raise GitAnalyzerError(result.stderr or f"git {' '.join(cmd)} failed")
        return result.stdout

    def get_commits(self, max_count: int = 1000) -> list[Commit]:
        """Return commit history with change statistics.

        Returns an empty list if the repository has no commits.
        """
        fmt = "%H%n%an%n%ae%n%aI%n%s"
        try:
            raw = self._run(
                [
                    "log",
                    f"--pretty=format:{fmt}",
                    f"-n{max_count}",
                    "--numstat",
                    "--no-merges",
                ]
            )
        except GitAnalyzerError as exc:
            err = str(exc)
            if "does not have any commits yet" in err:
                return []
            raise

        commits: list[Commit] = []
        lines = raw.splitlines()
        idx = 0
        while idx < len(lines):
            # parse header fields
            if idx + 4 >= len(lines):
                break
            hash_ = lines[idx].strip()
            author = lines[idx + 1].strip()
            email = lines[idx + 2].strip()
            date_raw = lines[idx + 3].strip()
            message = lines[idx + 4].strip()

            idx += 5
            files_changed = 0
            insertions = 0
            deletions = 0
            while idx < len(lines) and lines[idx] != "":
                parts = lines[idx].split()
                if len(parts) >= 3:
                    add = parts[0]
                    delete = parts[1]
                    if add != "-":
                        insertions += int(add)
                    if delete != "-":
                        deletions += int(delete)
                    files_changed += 1
                idx += 1
            # skip blank line between entries if present
            if idx < len(lines) and lines[idx] == "":
                idx += 1

            date = datetime.fromisoformat(date_raw)
            commits.append(
                Commit(
                    hash=hash_,
                    author=author,
                    email=email,
                    date=date,
                    message=message,
                    files_changed=files_changed,
                    insertions=insertions,
                    deletions=deletions,
                )
            )
        return commits

    def get_changed_files_since(self, since: datetime) -> list[str]:
        raw = self._run(
            [
                "log",
                "--name-only",
                "--pretty=format:",
                f"--since={since.isoformat()}",
                "--no-merges",
            ]
        )
        seen: set[str] = set()
        files: list[str] = []
        for line in raw.splitlines():
            name = line.strip()
            if not name:
                continue
            if name not in seen:
                seen.add(name)
                files.append(name)
        return files
