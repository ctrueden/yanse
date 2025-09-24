#!/bin/sh

# Runs the unit tests.
#
# Usage examples:
#   bin/test.sh                    # fast uv-based testing
#   bin/test.sh --tox              # comprehensive multi-env testing
#   bin/test.sh tests/test_widget.py
#   bin/test.sh tests/test_completion.py::TestCompletion::test_jedi_available

set -e

dir=$(dirname "$0")
cd "$dir/.."

# Check for --tox flag
use_tox=false
if [ "$1" = "--tox" ]; then
    use_tox=true
    shift  # remove --tox from arguments
fi

if [ "$use_tox" = true ]; then
    echo
    echo "------------------------------"
    echo "| Running tox multi-env test |"
    echo "------------------------------"
    uv run tox "$@"
else
    echo
    echo "----------------------"
    echo "| Running unit tests |"
    echo "----------------------"

    if [ $# -gt 0 ]; then
        uv run python -m pytest -v -p no:faulthandler "$@"
    else
        uv run python -m pytest -v -p no:faulthandler tests/
    fi
fi