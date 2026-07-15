# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

See main branch for upcoming work.

## [0.1.0] - 2026-07-15

### Added
- Core repository: `devpulse` package with CLI, git analyzer, metrics engine, session tracker, dashboard, and exporters.
- CLI commands: `analyze`, `sessions`, `export`.
- Terminals dashboard using Rich: summary panel, per-day activity table, charts.
- Exports to JSON, CSV, and HTML.
- Default 60-minute session gap threshold with configurable threshold via `session_tracker.SessionTracker`.
- Git log parsing via subprocess using `git log --numstat --no-merges` for commit stats.

### Docs
- README with install, usage, architecture notes, testing commands, and privacy statement.
