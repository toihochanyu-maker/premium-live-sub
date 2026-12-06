#!/usr/bin/env bash
set -euo pipefail
# Supply a simulator-built .app, not a device IPA.
APP="${1:?usage: bash scripts/capture-ios-simulator.sh simulator.app UDID output.png}"
DEVICE="${2:?simulator UDID required}"
OUT="${3:?output PNG required}"
test -d "$APP"
ID=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$APP/Info.plist")
PLATFORM=$(/usr/libexec/PlistBuddy -c 'Print CFBundleSupportedPlatforms:0' "$APP/Info.plist")
test "$PLATFORM" = iPhoneSimulator
# Bound external commands using Python already available on the runner.
bounded() {
  python3 - "$@" <<'PY'
import subprocess, sys
seconds, *cmd = sys.argv[1:]
try:
    sys.exit(subprocess.run(cmd, timeout=int(seconds)).returncode)
except subprocess.TimeoutExpired:
    print("Timed out:", cmd, file=sys.stderr)
    sys.exit(124)
PY
}
bounded 60 xcrun simctl boot "$DEVICE" 2>/dev/null || true
if ! bounded 180 xcrun simctl bootstatus "$DEVICE" -b; then
  bounded 60 xcrun simctl shutdown "$DEVICE" || true
  bounded 60 xcrun simctl boot "$DEVICE"
  bounded 180 xcrun simctl bootstatus "$DEVICE" -b
fi
bounded 30 xcrun simctl status_bar "$DEVICE" override --time '9:41' --dataNetwork wifi --wifiMode active --wifiBars 3 --cellularMode active --cellularBars 4 --batteryState unplugged --batteryLevel 100
trap 'bounded 30 xcrun simctl status_bar "$DEVICE" clear || true' EXIT
bounded 90 xcrun simctl install "$DEVICE" "$APP"
bounded 60 xcrun simctl launch "$DEVICE" "$ID"
sleep 5
mkdir -p "$(dirname "$OUT")"
bounded 30 xcrun simctl io "$DEVICE" screenshot "$OUT"
test -s "$OUT"
# Preserve native dimensions; remove alpha without resizing.
sips -s format jpeg -s formatOptions 100 "$OUT" --out "${OUT%.png}.jpg" >/dev/null
sips -g pixelWidth -g pixelHeight -g hasAlpha "${OUT%.png}.jpg"
