PYTHON ?= python3
UV ?= uv

.PHONY: install install-openstack run lint test format typecheck check

install:
	$(UV) sync --extra dev

install-openstack:
	$(UV) sync --extra dev --extra openstack

run:
	$(UV) run uvicorn openstack_vm_api.app:app --factory --host 0.0.0.0 --port 8000

lint:
	$(UV) run ruff check .

format:
	$(UV) run ruff check . --fix

typecheck:
	$(UV) run mypy src

test:
	$(UV) run pytest --cov=src --cov-report=term-missing

check: lint typecheck test

