#!/bin/bash
# Helper script to launch hsclient using uv or standard python environment

# Add local bin to PATH if uv was installed in ~/.local/bin
export PATH="$HOME/.local/bin:$PATH"

if command -v uv >/dev/null 2>&1; then
    echo "Starting hsclient with uv..."
    exec uv run hsclient "$@"
elif command -v python3 >/dev/null 2>&1; then
    if [ ! -d ".venv" ]; then
        echo "Creating Python virtual environment..."
        python3 -m venv .venv
        .venv/bin/pip install -e .
    fi
    echo "Starting hsclient with python..."
    exec .venv/bin/hsclient "$@"
else
    echo "Error: Neither uv nor python3 is installed on this system."
    exit 1
fi
