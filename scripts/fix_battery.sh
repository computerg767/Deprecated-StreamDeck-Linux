#!/usr/bin/env bash
set -euo pipefail

FLATPAK_ID="com.core447.StreamController"
DATA_DIR="$HOME/.var/app/${FLATPAK_ID}/data"
PLUGIN_DIR="${DATA_DIR}/plugins/com_core447_Battery"

echo "==> Checking com_core447_Battery plugin folder..."
ls -la "$PLUGIN_DIR" 2>/dev/null || true

if [ -f "$PLUGIN_DIR/requirements.txt" ]; then
  echo "==> Installing Python requirements for com_core447_Battery..."
  flatpak run --command=pip "$FLATPAK_ID" install --user -r "$PLUGIN_DIR/requirements.txt" || true
fi

echo "==> Granting Flatpak system-bus access for UPower..."
flatpak override --user --system-talk-name=org.freedesktop.UPower "$FLATPAK_ID" || true

echo "==> Checking UPower / power supply devices..."
upower -e 2>/dev/null || ls -la /sys/class/power_supply/ 2>/dev/null || echo "No power supply devices found"

echo "==> Recent com_core447_Battery log lines:"
flatpak run --command=sh "$FLATPAK_ID" -c 'tail -n 100 ~/.var/app/com.core447.StreamController/logs/*.log 2>/dev/null || true' | grep -i -E "com_core447_Battery|battery" | tail -n 30 || true
