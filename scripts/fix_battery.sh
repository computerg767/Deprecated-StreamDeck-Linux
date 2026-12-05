#!/usr/bin/env bash
set -euo pipefail

FLATPAK_ID="com.core447.StreamController"
DATA_DIR="$HOME/.var/app/${FLATPAK_ID}/data"
PLUGIN_DIR_1="${DATA_DIR}/plugins/com_core447-Battery"
PLUGIN_DIR_2="${DATA_DIR}/plugins/com_core447_battery"

echo "==> Checking installed Battery plugin directories..."
ls -la "${DATA_DIR}/plugins" 2>/dev/null || true

for d in "$PLUGIN_DIR_1" "$PLUGIN_DIR_2"; do
  if [ -d "$d" ]; then
    echo "==> Found plugin folder: $d"
    if [ -f "$d/requirements.txt" ]; then
      echo "==> Installing Python requirements for $(basename "$d")..."
      flatpak run --command=pip "$FLATPAK_ID" install --user -r "$d/requirements.txt" || true
    fi
  fi
done

echo "==> Granting Flatpak system-bus access for UPower / system battery info..."
flatpak override --user --system-talk-name=org.freedesktop.UPower "$FLATPAK_ID" || true

echo "==> Checking local battery / UPower status..."
upower -i "$(upower -e | grep -i BAT | head -n 1)" 2>/dev/null || cat /sys/class/power_supply/BAT*/capacity 2>/dev/null || echo "No battery device detected via upower/sysfs"

echo "==> Recent StreamController Flatpak logs (battery / plugin errors):"
flatpak run --command=sh "$FLATPAK_ID" -c 'tail -n 80 ~/.var/app/com.core447.StreamController/logs/*.log 2>/dev/null || true' | grep -i -E "battery|error|exception|plugin" | tail -n 30 || true
