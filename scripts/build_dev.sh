#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-linux}"
PROJECT_DIR="${2:-.}"
cd "$PROJECT_DIR"

case "$TARGET" in
  linux) flutter build linux --debug ;;
  web) flutter build web --profile ;;
  android) flutter build apk --debug --split-per-abi ;;
  *)
    echo "Usage: ./scripts/build_dev.sh [linux|web|android] [PROJECT_DIR]"
    exit 1
    ;;
esac
