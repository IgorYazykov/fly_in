PYTHON = python
# PYTHON = python3

install:
	uv sync

run:
	uv run $(PYTHON) main.py

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache
	cd src && rm -rf __pycache__ && rm -rf .mypy_cache

clean_all: clean
	rm -rf .venv
	rm -rf uv.lock

lint:
	flake8 src main.py
	mypy src main.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 src main.py
	mypy src main.py --strict

debug:
	uv run $(PYTHON) -m pdb main.py
