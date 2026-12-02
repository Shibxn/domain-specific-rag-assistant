#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

PYTHON=""
for candidate in python3.11 python3.12 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    version=$("$candidate" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    case "$version" in
      3.10|3.11|3.12) PYTHON="$candidate"; break ;;
    esac
  fi
done

if [[ -z "$PYTHON" ]]; then
  echo "Python 3.10, 3.11, or 3.12 is required."
  echo "Install Python from https://www.python.org/downloads/macos/ and reopen this file."
  read -r -p "Press Return to close..." _
  exit 1
fi

if [[ ! -d .venv ]]; then
  echo "Creating the project virtual environment..."
  "$PYTHON" -m venv .venv
fi
source .venv/bin/activate
echo "Installing project dependencies (first run may take a few minutes)..."
python -m pip install --upgrade pip
pip install -r requirements.txt
echo "Starting the RAG assistant..."
streamlit run app.py
