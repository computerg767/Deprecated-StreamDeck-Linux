#!/usr/bin/env bash
set -euo pipefail

WEB_DIR="${1:-dist/web}"
PORT="${2:-8080}"

if [ ! -d "$WEB_DIR" ]; then
  echo "Web build directory '$WEB_DIR' not found. Run build_all.sh first."
  exit 1
fi

echo "Serving '$WEB_DIR' at http://localhost:$PORT (Ctrl+C to stop)"
python3 -m http.server "$PORT" --directory "$WEB_DIR"
