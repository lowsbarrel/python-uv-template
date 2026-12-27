#!/bin/sh
set -e

sh scripts/check-secrets.sh
uv run --locked python scripts/check-invariants.py
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyrefly check
uv run --locked lint-imports
uv run --locked vulture
uv run --locked pylint app shared scripts tests
uv run --locked zizmor --offline --quiet .github
uv run --locked pytest

echo "verify: all checks passed"
