#!/usr/bin/env bash
# Build the site locally with the venv at ~/repos/venv.
#   ./build.sh           build into _site/
#   ./build.sh --serve   build (including drafts) and preview at http://localhost:8000
set -euo pipefail
cd "$(dirname "$0")"
exec "$HOME/repos/venv/bin/python" build.py "$@"
