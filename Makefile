PYTHON ?= $(shell command -v python3 2>/dev/null || echo python)

.PHONY: setup demo test lint typecheck

setup:
	$(PYTHON) -m pip install -e ".[dev]"

demo:
	$(PYTHON) -m scripts.demo

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check src tests scripts

typecheck:
	$(PYTHON) -m mypy src

load-test:
	$(PYTHON) -m scripts.load_test

serve:
	$(PYTHON) -m scripts.serve

ui:
	$(PYTHON) -m scripts.ui