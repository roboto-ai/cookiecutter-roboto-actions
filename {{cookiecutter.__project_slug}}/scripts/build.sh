#!/usr/bin/env bash

set -euo pipefail

SCRIPTS_ROOT=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd)
PACKAGE_ROOT=$(dirname "${SCRIPTS_ROOT}")

# Parse command line arguments
QUIET=false
while [[ $# -gt 0 ]]; do
    case $1 in
        --quiet)
            QUIET=true
            shift
            ;;
        *)
            echo "Unknown option: $1" >&2
            echo "Usage: $0 [--quiet]" >&2
            exit 1
            ;;
    esac
done

{% if cookiecutter.action_kind == "python" -%}
# A Python action has no image to build: Roboto runs main.py itself, in its Python environment. Check here what
# would make Roboto refuse the file or fail to run it.
MAIN_PY="$PACKAGE_ROOT/src/{{ cookiecutter.__package_name }}/main.py"
MAX_BYTES=1048576
size=$(wc -c < "$MAIN_PY")
if [ "$size" -gt "$MAX_BYTES" ]; then
    echo "Error: $MAIN_PY is $size bytes; Roboto runs Python files of at most 1 MiB. Make it a container action instead." >&2
    exit 1
fi
python3 - "$MAIN_PY" <<'PY'
import ast
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
tree = ast.parse(path.read_text(), filename=str(path))
compile(tree, str(path), "exec")
own = [
    node.lineno
    for node in ast.walk(tree)
    if (isinstance(node, ast.ImportFrom) and (node.level > 0 or (node.module or "").split(".")[0] == "{{ cookiecutter.__package_name }}"))
    or (isinstance(node, ast.Import) and any(alias.name.split(".")[0] == "{{ cookiecutter.__package_name }}" for alias in node.names))
]
if own:
    sys.exit(f"Error: {path} imports its own package on line(s) {own}; Roboto ships only this file.")
PY
if [ "$QUIET" = false ]; then
    echo "main.py is ready: Roboto runs it as is, so there is no image to build."
fi
{%- else -%}
if ! docker buildx version &> /dev/null; then
    echo "Error: docker buildx is not available." >&2
    echo "Please install Docker Engine >= 19.03 to build this image." >&2
    exit 1
fi

build_subcommand=(buildx build --platform linux/amd64 --output type=image)

if [ "$QUIET" = true ]; then
    docker "${build_subcommand[@]}" --quiet -f $PACKAGE_ROOT/Dockerfile -t {{ cookiecutter.__package_name }}:latest $PACKAGE_ROOT &> /dev/null
else
    docker "${build_subcommand[@]}" -f $PACKAGE_ROOT/Dockerfile -t {{ cookiecutter.__package_name }}:latest $PACKAGE_ROOT
fi
{%- endif %}
