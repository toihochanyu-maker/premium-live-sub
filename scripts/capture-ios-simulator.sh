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
xcrun simctl boot "$DEVICE" 2>/dev/null || true
xcrun simctl bootstatus "$DEVICE" -b
xcrun simctl status_bar "$DEVICE" override --time '9:41' --dataNetwork wifi --wifiMode active --wifiBars 3 --cellularMode active --cellularBars 4 --batteryState unplugged --batteryLevel 100
trap 'xcrun simctl status_bar "$DEVICE" clear || true' EXIT
xcrun simctl install "$DEVICE" "$APP"
xcrun simctl launch "$DEVICE" "$ID"
sleep 5
mkdir -p "$(dirname "$OUT")"
xcrun simctl io "$DEVICE" screenshot "$OUT"
test -s "$OUT"
# Preserve native dimensions; remove alpha without resizing.
sips -s format jpeg -s formatOptions 100 "$OUT" --out "${OUT%.png}.jpg" >/dev/null
sips -g pixelWidth -g pixelHeight -g hasAlpha "${OUT%.png}.jpg"
