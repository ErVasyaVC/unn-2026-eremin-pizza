PYTHON ?= python3
IMAGE ?= telegram-pizza-bot-async

.PHONY: install run env test format format-fix lint lint-fix typecheck check build
install:
	$(PYTHON) -m pip install -r requirements-dev.txt

run:
	$(PYTHON) -m bot

env:
	cp -n .env.example .env
	chmod 600 .env

test:
	$(PYTHON) -m unittest discover -s tests -v

format:
	$(PYTHON) -m ruff format --check .

format-fix:
	$(PYTHON) -m ruff format .

lint:
	$(PYTHON) -m ruff check .

lint-fix:
	$(PYTHON) -m ruff check --fix .

typecheck:
	$(PYTHON) -m mypy

check: format lint typecheck test

build:
	docker build -t "$(IMAGE)" .
