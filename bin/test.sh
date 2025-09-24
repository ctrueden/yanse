#!/bin/sh

# Runs the unit tests.
#
# Usage examples:
#   bin/test.sh                    # fast uv-based testing
#   bin/test.sh tests/test_widget.py
#   bin/test.sh tests/test_completion.py::TestCompletion::test_jedi_available

set -e

dir=$(dirname "$0")
cd "$dir/.."

echo
echo "----------------------"
echo "| Running unit tests |"
echo "----------------------"

if [ $# -gt 0 ]; then
    uv run python -m pytest -v -p no:faulthandler "$@"
else
    uv run python -m pytest -v -p no:faulthandler tests/
fi
