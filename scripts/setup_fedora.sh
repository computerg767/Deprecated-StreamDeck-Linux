#!/usr/bin/env bash
set -euo pipefail

echo "==> Installing Fedora Linux desktop build dependencies for Flutter..."
sudo dnf install -y clang cmake ninja-build pkg-config gtk3-devel xz-devel unzip curl git

echo "==> Enabling Linux desktop and Web targets in Flutter..."
flutter config --enable-linux-desktop --enable-web

echo "==> Running Flutter doctor..."
flutter doctor -v
