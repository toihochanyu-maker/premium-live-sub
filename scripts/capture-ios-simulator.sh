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
print('Running:', *cmd, flush=True, file=sys.stderr)
try:
    sys.exit(subprocess.run(cmd, timeout=int(seconds)).returncode)
except subprocess.TimeoutExpired:
    print("Timed out:", cmd, file=sys.stderr)
    sys.exit(124)
PY
}
# Capture runtime mounts before boot (actions/runner-images#15334).
bounded 30 xcrun simctl runtime list || true
# Resolve device metadata before boot, while CoreSimulator is responsive.
META=$(bounded 120 xcrun simctl list devices available -j)
read -r TYPE RUNTIME <<< "$(printf '%s' "$META" | python3 -c 'import json,sys; d=json.load(sys.stdin)["devices"]; print(next(x["deviceTypeIdentifier"]+" "+k for k,v in d.items() for x in v if x["udid"]==sys.argv[1]))' "$DEVICE")"
DEVICE=$(bounded 90 xcrun simctl create "Premium QA ${GITHUB_RUN_ID:-local}-$$" "$TYPE" "$RUNTIME")
cleanup() {
  local rc=$?
  if [ "$rc" -ne 0 ]; then
    echo "Simulator QA failed (exit $rc); collecting host diagnostics" >&2
    bounded 10 xcodebuild -version || true
    bounded 10 df -h "$HOME" || true
    bounded 10 vm_stat || true
    bounded 30 log show --last 15m --style compact --predicate 'process == "simdiskimaged" OR process == "cryptexd"' || true
    bounded 10 ps -axo pid,pcpu,pmem,comm | sort -k2,2nr | head -25 || true
    bounded 15 xcrun simctl list devices booted || true
  fi
  bounded 30 xcrun simctl shutdown "$DEVICE" || true
  bounded 30 xcrun simctl delete "$DEVICE" || true
  return "$rc"
}
trap cleanup EXIT
bounded 360 xcrun simctl bootstatus "$DEVICE" -b
bounded 180 xcrun simctl install "$DEVICE" "$APP"
# Store screenshots use an ephemeral simulator only. Do not alter production
# permissions or application binaries. AppleSimUtils handles Speech Recognition,
# which is not universally supported by simctl privacy.
if [ "${PREMIUM_STORE_SCREENSHOTS:-0}" = 1 ]; then
  if ! bounded 90 xcrun simctl privacy "$DEVICE" grant microphone "$ID"; then
    echo "simctl microphone grant failed; trying AppleSimUtils" >&2
    command -v applesimutils >/dev/null
    bounded 120 applesimutils --byId "$DEVICE" --bundle "$ID" --setPermissions "microphone=YES"
  fi
  if ! bounded 30 xcrun simctl privacy "$DEVICE" grant speech-recognition "$ID"; then
    command -v applesimutils >/dev/null
    bounded 120 applesimutils --byId "$DEVICE" --bundle "$ID" --setPermissions "speech=YES"
  fi
  bounded 120 xcrun simctl bootstatus "$DEVICE" -b
fi
bounded 60 xcrun simctl launch --terminate-running-process "$DEVICE" "$ID"
sleep 5
mkdir -p "$(dirname "$OUT")"
bounded 30 xcrun simctl io "$DEVICE" screenshot "$OUT"
test -s "$OUT"
# Decode with Pillow rather than compiling Swift on the busy simulator host.
if ! python3 -c 'import PIL' 2>/dev/null; then
  bounded 120 python3 -m venv "${RUNNER_TEMP:-/tmp}/premium-image-qa-$$"
  QA_PY="${RUNNER_TEMP:-/tmp}/premium-image-qa-$$/bin/python"
  bounded 120 "$QA_PY" -m pip install 'Pillow==12.0.0'
else
  QA_PY=python3
fi
bounded 30 "$QA_PY" -c 'import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert("L"); lo,hi=im.getextrema(); print(f"Screenshot luminance range: {lo}..{hi}"); sys.exit(0 if hi-lo>0.03*255 else 1)' "$OUT"
# Preserve native dimensions; remove alpha without resizing.
sips -s format jpeg -s formatOptions 100 "$OUT" --out "${OUT%.png}.jpg" >/dev/null
sips -g pixelWidth -g pixelHeight -g hasAlpha "${OUT%.png}.jpg"
# Validate actual decoded JPEG and preserve original screenshot dimensions.
PNG_WIDTH=$(sips -g pixelWidth "$OUT" | awk '/pixelWidth:/ {print $2}')
PNG_HEIGHT=$(sips -g pixelHeight "$OUT" | awk '/pixelHeight:/ {print $2}')
JPEG_INFO=$(sips -g pixelWidth -g pixelHeight -g hasAlpha -g format "${OUT%.png}.jpg")
test "$PNG_WIDTH" -gt 0
test "$PNG_HEIGHT" -gt 0
test "$(echo "$JPEG_INFO" | awk '/pixelWidth:/ {print $2}')" = "$PNG_WIDTH"
test "$(echo "$JPEG_INFO" | awk '/pixelHeight:/ {print $2}')" = "$PNG_HEIGHT"
test "$(echo "$JPEG_INFO" | awk '/hasAlpha:/ {print $2}')" = no
test "$(echo "$JPEG_INFO" | awk '/format:/ {print $2}')" = jpeg
