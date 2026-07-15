# DevPulse CLI

DevPulse CLI analyzes local git history to surface developer productivity metrics — commits, churn, session density, and daily activity — right in your terminal. It operates on the filesystem only and never uploads repository data.

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Install

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -e .
```

Editable dev install with test tooling:

```bash
pip install -e ".[dev]"
```

## Quick Start

```bash
cd /path/to/git/repo
python -m devpulse.cli analyze
```

Example terminal output:

```text
╭──────────────────────────────────────────────╮
│ Total commits: 142                           │
│ Sessions: 18                                 │
│ Churn: +12,451 / -3,108                      │
╰──────────────────────────────────────────────╯

Activity
┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┓
┃ Date               ┃ Commits   ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━┩
│ 2026-01-05         │ 4         │
│ 2026-01-06         │ 7         │
│ 2026-01-07         │ 2         │
└────────────────────┴───────────┘
```

## Commands

```bash
python -m devpulse.cli analyze [--repo PATH]
python -m devpulse.cli sessions  [--repo PATH]
python -m devpulse.cli export    --format json|csv|html [--output PATH] [--repo PATH]
```

### analyze

Render a terminal dashboard with repo summary and per-day activity.

```bash
python -m devpulse.cli analyze --repo /path/to/repo
python -m devpulse.cli analyze --repo /path/to/repo --no-cache
python -m devpulse.cli analyze --repo /path/to/repo -vv
```

### sessions

List detected coding sessions, derived from commit timing gaps.

```bash
python -m devpulse.cli sessions --repo /path/to/repo
```

Example output:

```text
Session 1: 2026-01-05 10:14 -> 2026-01-05 12:42 (148m, 8 commits)
Session 2: 2026-01-06 09:02 -> 2026-01-06 11:35 (153m, 11 commits)
```

### export

Write metrics to a file instead of rendering the dashboard.

```bash
python -m devpulse.cli export --format json --output devpulse.json --repo /path/to/repo
python -m devpulse.cli export --format csv  --output devpulse.csv  --repo /path/to/repo
python -m devpulse.cli export --format html --output devpulse.html --repo /path/to/repo
```

Outputs: `total_commits`, `total_sessions`, `total_insertions`, `total_deletions`, `average_session_duration`, and `commits_per_day`.

## Architecture

```
devpulse/
├── __init__.py
├── cli.py             # Click entry point
├── git_analyzer.py    # Reads git log via subprocess
├── metrics.py         # Computes sessions + aggregated metrics
├── session_tracker.py # Clusters commits into coding sessions
├── models.py          # Commit, Session, Metrics dataclasses
├── dashboard.py       # Rich terminal UI
└── exporters.py       # JSON, CSV, HTML writers
```

Data path: `git log --numstat` → parse to `Commit` objects → cluster into `Session` objects → compute `Metrics` → render dashboard or write export.

Session clustering defaults to a 60-minute gap threshold. Daily activity is derived from commit timestamps.

## Configuration

All configuration is via CLI flags. There is no config file, telemetry, or network module.

## Privacy

DevPulse runs entirely against your local git repository. No commits, messages, file names, or authorship data leave the filesystem. No analytics or telemetry are collected.

## Testing

```bash
pytest                          # run tests
ruff check src/ tests/          # lint
ruff format src/ tests/         # format
mypy src/                       # type check
```

## Packaging

```bash
python -m build
```

## License

MIT — see [LICENSE](LICENSE).
