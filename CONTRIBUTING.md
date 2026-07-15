# Contributing

Thank you for your interest in contributing to DevPulse CLI!

## Development Setup

```bash
git clone https://github.com/XDR-SAM/devpulse.git
cd devpulse
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

## Code Quality

```bash
make lint      # ruff check
make format    # ruff format
make typecheck # mypy
make test      # pytest
```

## Commit Guidelines

- Use present tense ("Add feature" not "Added feature")
- Reference issue numbers when applicable
- Keep commits focused and atomic

## Reporting Issues

Please include:
- DevPulse version (`devpulse --version`)
- Python version
- Git repository size and OS
- Sample command and output (sanitized)
