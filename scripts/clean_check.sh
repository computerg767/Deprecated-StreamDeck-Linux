#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${1:-.}"
cd "$PROJECT_DIR"

echo "==> Running flutter clean && flutter pub get && flutter analyze in $(pwd)..."
flutter clean && flutter pub get && flutter analyze
