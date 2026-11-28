PY ?= .venv/bin/python

.PHONY: help venv install hooks seed run test lint format check clean

help:  ## Show targets
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

venv:  ## Create the virtualenv
	python3 -m venv .venv

install: venv  ## Install app + dev tools
	$(PY) -m pip install -e ".[dev]"

hooks:  ## Install pre-commit hooks
	$(PY) -m pre_commit install

seed:  ## Reset the database with sample data
	$(PY) seed.py

run:  ## Start the dev server
	$(PY) -m flask --app wsgi run --debug

test:  ## Run tests
	$(PY) -m pytest -q

lint:  ## Lint and check formatting
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

format:  ## Auto-fix lint and format
	$(PY) -m ruff check --fix .
	$(PY) -m ruff format .

check: lint test  ## Everything CI runs

clean:  ## Remove caches and local DB
	rm -rf .pytest_cache .ruff_cache instance *.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
