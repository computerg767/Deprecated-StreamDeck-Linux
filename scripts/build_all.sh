#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${1:-.}"
cd "$PROJECT_DIR"

OUT_DIR="dist"
BUILD_LINUX=true
BUILD_WEB=true
BUILD_ANDROID=true
WASM_FLAG=""

shift || true
for arg in "$@"; do
  case "$arg" in
    --no-linux) BUILD_LINUX=false ;;
    --no-web) BUILD_WEB=false ;;
    --no-android) BUILD_ANDROID=false ;;
    --wasm) WASM_FLAG="--wasm" ;;
    --help|-h)
      echo "Usage: ./scripts/build_all.sh [PROJECT_DIR] [--no-linux] [--no-web] [--no-android] [--wasm]"
      exit 0
      ;;
  esac
done

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

if [ "$BUILD_LINUX" = true ]; then
  echo "==> Building Linux release bundle..."
  mkdir -p "$OUT_DIR/linux"
  flutter build linux --release
  cp -r build/linux/x64/release/bundle/* "$OUT_DIR/linux/"
fi

if [ "$BUILD_WEB" = true ]; then
  echo "==> Building Web release..."
  mkdir -p "$OUT_DIR/web"
  flutter build web --release $WASM_FLAG
  cp -r build/web/* "$OUT_DIR/web/"
fi

if [ "$BUILD_ANDROID" = true ]; then
  echo "==> Building Android release APKs (split per ABI)..."
  mkdir -p "$OUT_DIR/android"
  flutter build apk --release --split-per-abi
  cp build/app/outputs/flutter-apk/*.apk "$OUT_DIR/android/"
fi

echo "==> Build complete! Artifacts are in $(pwd)/$OUT_DIR"
