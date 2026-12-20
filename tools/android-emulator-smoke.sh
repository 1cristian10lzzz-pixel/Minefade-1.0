#!/usr/bin/env bash
# Android emulator smoke test for Minefade. Keep this in a real Bash script:
# android-emulator-runner executes its inline script using /bin/sh.
set -Eeuo pipefail

mkdir -p dist

capture_diagnostics() {
  adb logcat -b all -d -t 12000 > dist/emulator-logcat.txt 2>&1 || true
  adb logcat -b crash -d > dist/emulator-crash-buffer.txt 2>&1 || true
  adb shell dumpsys activity activities > dist/emulator-activities.txt 2>&1 || true
  adb shell dumpsys meminfo com.minefade.nativeengine > dist/emulator-meminfo.txt 2>&1 || true
  adb shell dumpsys window windows > dist/emulator-windows.txt 2>&1 || true
}

trap capture_diagnostics EXIT

adb logcat -c
adb install -r app/build/outputs/apk/debug/app-debug.apk > dist/emulator-install.txt 2>&1
adb shell am force-stop com.minefade.nativeengine || true

# Avoid waiting for the compositor's fully-drawn signal; poll ActivityManager.
timeout 20s adb shell am start -n com.minefade.nativeengine/.MainActivity > dist/emulator-start.txt 2>&1

resumed=false
for attempt in $(seq 1 30); do
  adb shell dumpsys activity activities > dist/emulator-activities.txt 2>&1 || true
  if grep -Eq "ResumedActivity: ActivityRecord.*com.minefade.nativeengine/.MainActivity|topResumedActivity=ActivityRecord.*com.minefade.nativeengine/.MainActivity" dist/emulator-activities.txt; then
    resumed=true
    break
  fi
  sleep 2
done

capture_diagnostics
if [[ "$resumed" != "true" ]]; then
  echo "Minefade MainActivity did not reach the resumed state within 60 seconds."
  exit 1
fi

sleep 15
capture_diagnostics
if ! grep -Eq "ResumedActivity: ActivityRecord.*com.minefade.nativeengine/.MainActivity|topResumedActivity=ActivityRecord.*com.minefade.nativeengine/.MainActivity" dist/emulator-activities.txt; then
  echo "Minefade MainActivity stopped being resumed during the stability window."
  exit 1
fi

if grep -E "FATAL EXCEPTION|Fatal signal|ANR in com.minefade.nativeengine|Process: com.minefade.nativeengine" dist/emulator-logcat.txt; then
  echo "Minefade reported a fatal startup error."
  exit 1
fi
