run:
	@uv run uvicorn src.main:app --reload

lint:
	@uv run ruff check src

fix-lint:
	@uv run ruff check src --fix

format:
	@uv run ruff format src
