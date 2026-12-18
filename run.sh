#!/bin/sh
set -eu

if ! command -v uv >/dev/null 2>&1; then
    echo "Không tìm thấy uv. Xem https://docs.astral.sh/uv/getting-started/installation/" >&2
    exit 127
fi

# Keep relative --config paths and JSON exports in the caller's directory.
project_dir=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$project_dir${PYTHONPATH:+:$PYTHONPATH}"
exec uv run --project "$project_dir" --locked --no-dev python -P -m yi_jing.interfaces.cli "$@"
