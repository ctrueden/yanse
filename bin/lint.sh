#!/bin/sh

dir=$(dirname "$0")
cd "$dir/.."

exitCode=0

# Check for errors and capture non-zero exit codes.
# Note: validate-pyproject not available - could add to dev deps if desired
uv run ruff check src/ >/dev/null 2>&1
code=$?; test $code -eq 0 || exitCode=$code
uv run ruff format --check src/ >/dev/null 2>&1
code=$?; test $code -eq 0 || exitCode=$code

# Do actual code reformatting.
uv run ruff check --fix src/
code=$?; test $code -eq 0 || exitCode=$code
uv run ruff format src/
code=$?; test $code -eq 0 || exitCode=$code

exit $exitCode