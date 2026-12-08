#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [ "$1" = "test" ]; then
    shift
    exec uv run python -m unittest discover -s tests -t . "$@"
fi

exec uv run python src/start.py "$@"
