#!/usr/bin/env bash
# Android emulator startup smoke test for Minefade.
# Keep this as a standalone Bash file: the emulator-runner action may invoke
# its `script` input through /bin/sh and split multiline shell constructs.
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

PACKAGE="com.minefade.nativeengine"
ACTIVITY="$PACKAGE/.MainActivity"
APK="app/build/outputs/apk/debug/app-debug.apk"
DIAGNOSTICS="dist"
mkdir -p "$DIAGNOSTICS"

if [[ ! -s "$APK" ]]; then
  echo "::error::Expected emulator APK is missing: $APK" >&2
  exit 1
fi
if ! command -v adb >/dev/null 2>&1; then
  echo "::error::adb is not available in PATH." >&2
  exit 1
fi

capture_diagnostics() {
  adb logcat -b all -d -t 12000 > "$DIAGNOSTICS/emulator-logcat.txt" 2>&1 || true
  adb logcat -b crash -d > "$DIAGNOSTICS/emulator-crash-buffer.txt" 2>&1 || true
  adb shell dumpsys activity activities > "$DIAGNOSTICS/emulator-activities.txt" 2>&1 || true
  adb shell dumpsys meminfo "$PACKAGE" > "$DIAGNOSTICS/emulator-meminfo.txt" 2>&1 || true
  adb shell dumpsys window windows > "$DIAGNOSTICS/emulator-windows.txt" 2>&1 || true
}

trap capture_diagnostics EXIT

adb logcat -c
adb install -r "$APK" > "$DIAGNOSTICS/emulator-install.txt" 2>&1
adb shell pm path "$PACKAGE" > "$DIAGNOSTICS/emulator-package-path.txt"
adb shell am force-stop "$PACKAGE" || true

# The emulator compositor can stall the fully-drawn response even after
# ActivityManager accepts the launch. Poll the actual resumed activity instead.
timeout 20s adb shell am start -n "$ACTIVITY" > "$DIAGNOSTICS/emulator-start.txt" 2>&1 || true

resumed=false
for attempt in $(seq 1 30); do
  adb shell dumpsys activity activities > "$DIAGNOSTICS/emulator-activities.txt" 2>&1 || true
  if grep -Eq "ResumedActivity: ActivityRecord.*$ACTIVITY|topResumedActivity=ActivityRecord.*$ACTIVITY" \
      "$DIAGNOSTICS/emulator-activities.txt"; then
    resumed=true
    break
  fi
  sleep 2
done

capture_diagnostics
if [[ "$resumed" != "true" ]]; then
  echo "::error::Minefade MainActivity did not reach the resumed state within 60 seconds." >&2
  exit 1
fi

sleep 15
capture_diagnostics
if ! grep -Eq "ResumedActivity: ActivityRecord.*$ACTIVITY|topResumedActivity=ActivityRecord.*$ACTIVITY" \
    "$DIAGNOSTICS/emulator-activities.txt"; then
  echo "::error::Minefade MainActivity stopped being resumed during the stability window." >&2
  exit 1
fi

if grep -E "FATAL EXCEPTION|Fatal signal|ANR in $PACKAGE|Process: $PACKAGE" \
    "$DIAGNOSTICS/emulator-logcat.txt"; then
  echo "::error::Minefade reported a fatal startup error." >&2
  exit 1
fi

echo "Minefade Android emulator startup and 15-second stability check passed."
