# DevPulse CLI

> Your local development pulse — actionable insights from your git history.

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

DevPulse analyzes your local git history to help you understand and improve your development patterns. No cloud, no telemetry — just your data and actionable metrics.

## Features

- **Commit Analytics** — frequency, churn, and time patterns
- **Coding Sessions** — auto-detected work blocks from commit clusters
- **Language Distribution** — which languages you touched and when
- **Terminal Dashboard** — beautiful Rich-based tables and charts
- **Multiple Exports** — JSON, CSV, HTML reports for further analysis
- **Local-First** — all processing happens on your machine

## Installation

```bash
pip install devpulse
```

## Quick Start

```bash
# Show summary for current repo
devpulse

# Show detailed metrics
devpulse summary

# Show coding sessions
devpulse sessions

# Export to HTML
devpulse export --format html --output report.html
```

## Development

```bash
git clone https://github.com/XDR-SAM/devpulse.git
cd devpulse
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## License

MIT — see [LICENSE](LICENSE) for details.
