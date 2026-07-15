# DevPulse CLI Architecture Document

## 1. Project Overview

**DevPulse CLI** is a Python CLI tool that analyzes local git history to produce developer productivity insights. It parses commit data, clusters commits into coding sessions, computes productivity metrics, and presents results through a rich terminal dashboard or exports them to JSON/CSV/HTML.

**Tech Stack**
- Python 3.11+
- Click (CLI command framework)
- Rich (terminal UI / tables / panels)
- GitPython or subprocess (git interaction)
- pytest (testing)
- SQLite (optional caching)

## 2. Module Structure

```
devpulse/
├── __init__.py
├── cli.py                 # Click entry point and command definitions
├── git_analyzer.py        # GitAnalyzer: reads git log, parses commits
├── metrics.py             # MetricsCalculator: computes productivity stats
├── sessions.py            # SessionTracker: clusters commits into sessions
├── dashboard.py           # TerminalDashboard: renders Rich UI
├── exporters.py           # JSON, CSV, HTML exporters
├── cache.py               # SQLite caching layer
├── models.py              # Data models / dataclasses
└── utils.py               # Shared helpers (time formatting, path helpers)

tests/
├── __init__.py
├── conftest.py            # Shared fixtures
├── test_git_analyzer.py
├── test_metrics.py
├── test_sessions.py
├── test_dashboard.py
├── test_exporters.py
├── test_cli.py
└── test_integration.py
```

## 3. Data Models

All data transfer objects live in `devpulse/models.py`.

```python
@dataclass(frozen=True)
class Commit:
    sha: str
    author_name: str
    author_email: str
    date: datetime
    message: str
    files_changed: list[str]
    insertions: int
    deletions: int

@dataclass(frozen=True)
class CodingSession:
    start: datetime
    end: datetime
    commits: list[Commit]
    duration_minutes: int
    languages: dict[str, int]  # derived

@dataclass(frozen=True)
class DeveloperMetrics:
    author_name: str
    author_email: str
    total_commits: int
    active_days: int
    total_churn: int
    avg_session_length_minutes: float
    focused_commit_pct: float
    top_languages: dict[str, int]
    sessions: list[CodingSession]
    earliest_commit: datetime
    latest_commit: datetime

@dataclass(frozen=True)
class RepoInsights:
    repo_path: str
    authors: dict[str, DeveloperMetrics]
    global_languages: dict[str, int]
    total_commits: int
    date_range_start: datetime
    date_range_end: datetime
```

## 4. Module Contracts

### 4.1 GitAnalyzer (`git_analyzer.py`)
Responsible for interacting with the local git repository and producing structured commit data.

**Key Methods**
- `get_repo_root(path: str) -> str`: Returns repo root using git or raises.
- `get_default_branch(path: str) -> str`: Detects default branch.
- `get_log(path: str, since: datetime | None, until: datetime | None, author: str | None) -> list[Commit]`
  - Reads git log via GitPython or falls back to subprocess.
  - Optionally filters by author, date range.
  - Returns ordered list of commits newest-first.

**Notes**
- Prefer GitPython for readability; fallback to `git log --numstat --format=... --date=iso-strict` parsing if GitPython is unavailable.
- All datetime parsing should be timezone-aware or normalized to UTC.

---

### 4.2 SessionTracker (`sessions.py`)
Groups sequential commits by the same author into coding sessions.

**Key Methods**
- `cluster(commits: list[Commit], gap_minutes: int = 120) -> list[CodingSession]`
  - Groups author’s commits into sessions where gap between commits <= `gap_minutes`.
  - Generates language distribution per session based on file extensions.
  - Returns session list sorted by start time.

**Heuristics**
- Default session gap: 120 minutes.
- Session must contain at least one commit.
- If multiple authors interleave, treat each author separately for session clustering.

---

### 4.3 MetricsCalculator (`metrics.py`)
Transforms raw commits and sessions into high-level developer metrics.

**Key Methods**
- `compute_for_author(commits: list[Commit], sessions: list[CodingSession]) -> DeveloperMetrics`
  - Aggregates commit count, churn, active days, focused commit %.
  - Computes average session length.
  - Calculates language distribution across committed files.
- `compute_repo_level(metrics_by_author: dict[str, DeveloperMetrics], commits: list[Commit]) -> RepoInsights`
  - Rolls up author-level metrics into repository-level insights.

**Definitions**
- *Focused commit*: commit touching <= 3 files.
- *Active day*: day with at least one commit.
- *Churn*: total insertions + deletions.

---

### 4.4 TerminalDashboard (`dashboard.py`)
Renders metrics using Rich layouts.

**Key Methods**
- `render_repo_overview(insights: RepoInsights) -> None`
  - Renders repository summary table: total commits, date range, top languages.
- `render_author_table(metrics: dict[str, DeveloperMetrics], top_n: int = 10) -> None`
  - Renders rich table: author, commits, active days, avg session length, top language.
- `render_session_detail(sessions: list[CodingSession], author: str) -> None`
  - Renders session timeline with churn and language breakdown.
- `render_charts(insights: RepoInsights) -> None`
  - Optional bar chart for commits per day or language distribution using Rich.

**UI Notes**
- Provide `--top-n`, `--no-charts` flags.
- Colorize by activity intensity.

---

### 4.5 Exporters (`exporters.py`)
Converts insights into file formats.

**Key Methods**
- `to_json(insights: RepoInsights, path: str) -> None`
- `to_csv(insights: RepoInsights, path: str) -> None`
  - Emit one row per commit with author/session metadata, or agg per author.
- `to_html(insights: RepoInsights, path: str, template: str | None = None) -> None`
  - Use Jinja2 if available, otherwise simple string formatting.

---

### 4.6 Cache Layer (`cache.py`)
Optional SQLite cache to speed repeated runs.

**Key Concepts**
- Cache key: `(author, since, until)` normalized.
- Store raw commit rows and computed metrics.
- Provide `get(key) -> RepoInsights | None` and `put(RepoInsights)`.
- TTL / manual invalidation via `--no-cache`.

---

### 4.7 CLI Entry (`cli.py`)
Exposes the command interface with Click.

**Primary Commands**
- `devpulse analyze [GIT_DIR]`
  - Analyze git history and show terminal dashboard by default.
- `devpulse analyze --export json --output insights.json`
- `devpulse analyze --author alice --since 2025-01-01 --until 2025-12-31`
- `devpulse history`
  - Show last cached run summary.
- `devpulse cache clear`

**Global Options**
- `--repo PATH`: explicit repo path.
- `--config PATH`: optional TOML/YAML config file.
- `--no-cache`: bypass cache.
- `--verbose` / `-v`: debug logging.

**Command Flow**
1. Parse args.
2. Load config + env overrides.
3. Initialize `GitAnalyzer`.
4. Fetch `list[Commit]` respecting author/date filter.
5. Run `SessionTracker.cluster`.
6. Compute `MetricsCalculator.compute_repo_level`.
7. If `--export`, write file.
8. Else render `TerminalDashboard`.

---

### 4.8 Utils (`utils.py`)
- Date/normalization helpers.
- Pluralization helpers.
- CLI-safe truncation helpers.

## 5. Data Flow

```
User Input (CLI)
    │
    ▼
cli.py  ──── config/cache/env
    │
    ▼
GitAnalyzer.get_log() ── git subprocess/GitPython
    │
    ▼
list[Commit]
    │
    ├──► SessionTracker.cluster() ──► list[CodingSession]
    │
    ├──► MetricsCalculator.compute_repo_level() ──► RepoInsights
    │
    └──► Cache.put()
            │
            ▼
    if export:
        Exporters.write(...)
    else:
        TerminalDashboard.render(RepoInsights)
```

## 6. Error Handling Strategy

- **GitErrors**: Wrap git failures into `DevPulseGitError` with actionable suggestions.
- **ParseErrors**: Malformed git log output triggers `DevPulseDataError`.
- **EmptyRepo**: Emit user-friendly message and exit 0.
- **IOErrors**: Catch file write/read issues and surface concise terminal messages.

## 7. Testing Strategy

### Unit Tests
- `GitAnalyzer`: mock subprocess / GitPython responses; assert parsed `Commit` correctness.
- `SessionTracker`: use fixed commit lists; assert session boundaries.
- `MetricsCalculator`: deterministic assertions on counts, averages, percentages.
- `Exporters`: compare generated files against known fixtures.

### Integration Tests
- `test_cli.py`: invoke Click commands via `CliRunner`.
- Spin up temp git repo with commits, branches, merges.
- Run `devpulse analyze` and assert dashboard output or exported files.

### Fixtures
- `conftest.py` provides:
  - `tmp_repo`: `git init`, config user, commit fixtures.
  - `sample_commits`: Fixed `list[Commit]`.
  - `sample_sessions`: Pre-clustered sessions.

### Coverage Target
- Aim for >= 85% unit coverage.
- Integration tests cover happy path and edge cases (empty repo, single commit, large dates).

## 8. Configuration & Extensibility

**Recommended Config File** (`devpulse.toml` or `.devpulse/config.toml`):
- `repo_path`
- `default_author`
- `session_gap_minutes`
- `cache_enabled`
- `top_n_authors`
- `export_format`

**Extension Points**
- `SessionTracker` uses strategy pattern for gap detection.
- Exporter registry accepts custom exporters via `entry_points`.
- MetricsCalculator exposes hookable post-processors.

## 9. Non-Functional Concerns

- **Performance**: Cache computed metrics; stream git log instead of loading everything into memory if repo is huge.
- **Observability**: Structured logging via `logging` module; `--verbose` shows DEBUG.
- **Determinism**: Sort commits by date; write output in stable order.

## 10. Milestones

1. Models + GitAnalyzer + tests.
2. SessionTracker + MetricsCalculator + tests.
3. CLI wiring + terminal dashboard.
4. Exporters + cache layer.
5. Integration tests + docs + packaging.
6. README, License, CHANGELOG, Contributing.
