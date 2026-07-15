.PHONY: test lint format typecheck clean

test:
	python -m pytest

lint:
	ruff check src/ tests/

format:
	ruff format src/ tests/

typecheck:
	mypy src/

clean:
	rm -rf .mypy_cache .ruff_cache dist build .pytest_cache htmlcov
