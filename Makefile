.PHONY: setup test lint sanity verify figures paper

setup:
	uv sync --extra dev

test:
	uv run pytest -q

lint:
	uv run ruff check src scripts tests

sanity:
	uv run python scripts/00_sanity.py

verify:
	uv run python scripts/03_verify_paper_tables.py

figures:
	uv run python scripts/02_make_assets.py

paper:
	cd paper && tectonic main.tex
