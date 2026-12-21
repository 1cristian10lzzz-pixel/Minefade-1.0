#!/usr/bin/env sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$ROOT"

SDK_ROOT="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}"
if [ -z "$SDK_ROOT" ] || [ ! -d "$SDK_ROOT" ]; then
    echo "Android SDK is missing. Set ANDROID_SDK_ROOT or ANDROID_HOME." >&2
    exit 2
fi
if ! command -v java >/dev/null 2>&1; then
    echo "JDK 17 is required." >&2
    exit 2
fi

: "${MINEFADE_RELEASE_KEYSTORE_PATH:?Set the persistent Minefade JKS path}"
: "${MINEFADE_RELEASE_STORE_PASSWORD:?Set the persistent keystore password}"
: "${MINEFADE_RELEASE_KEY_ALIAS:?Set the persistent signing alias}"
: "${MINEFADE_RELEASE_KEY_PASSWORD:?Set the persistent key password}"
[ -s "$MINEFADE_RELEASE_KEYSTORE_PATH" ] || {
    echo "The persistent release keystore does not exist." >&2
    exit 2
}

keytool -list -storetype JKS \
    -keystore "$MINEFADE_RELEASE_KEYSTORE_PATH" \
    -storepass "$MINEFADE_RELEASE_STORE_PASSWORD" \
    -alias "$MINEFADE_RELEASE_KEY_ALIAS" >/dev/null

./gradlew --no-daemon :app:assembleRelease
APK="$ROOT/app/build/outputs/apk/release/app-release.apk"
[ -s "$APK" ] || {
    echo "Build completed without the signed Release APK at $APK" >&2
    exit 3
}

"$SDK_ROOT/build-tools/36.0.0/apksigner" verify --verbose --print-certs "$APK"
"$SDK_ROOT/build-tools/36.0.0/aapt" dump badging "$APK" | tee "$ROOT/app/build/outputs/apk/release/apk-badging.txt"
if grep -q "application-debuggable" "$ROOT/app/build/outputs/apk/release/apk-badging.txt"; then
    echo "Release APK must not be debuggable." >&2
    exit 4
fi
echo "Signed Release APK ready: $APK"
