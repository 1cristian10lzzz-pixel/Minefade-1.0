#!/usr/bin/env python3
"""Repository-level checks for the Minefade 1.x Android build and release workflow."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
GRADLE = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
BUILD_DOC = (ROOT / "docs/ANDROID_BUILD_AND_RELEASE.md").read_text(encoding="utf-8")
EMULATOR_SMOKE = (ROOT / "scripts/android-emulator-smoke.sh").read_text(encoding="utf-8")


def test_pull_requests_build_and_generated_assets_are_verified():
    assert "pull_request:" in WORKFLOW
    assert "branches: [main]" in WORKFLOW
    assert "Verify deterministic generated assets" in WORKFLOW
    assert "git diff --cached --quiet" in WORKFLOW
    assert "git push origin HEAD:main" not in WORKFLOW
    assert "contents: read" in WORKFLOW


def test_write_permission_is_isolated_to_signed_release_job():
    assert "draft-release:" in WORKFLOW
    release_job = WORKFLOW[WORKFLOW.index("  draft-release:"):]
    assert "if: startsWith(github.ref, 'refs/heads/release/')" in release_job
    assert "contents: write" in release_job
    build_job = WORKFLOW[WORKFLOW.index("  build-and-test:"):WORKFLOW.index("  draft-release:")]
    assert "contents: write" not in build_job


def test_release_uses_persistent_signing_key_and_production_apk():
    assert 'signingConfig = signingConfigs.getByName("release")' in GRADLE
    assert "MINEFADE_RELEASE_KEYSTORE_PATH" in GRADLE
    assert "assembleRelease" in WORKFLOW
    assert "MINEFADE_RELEASE_KEYSTORE_BASE64" in WORKFLOW
    assert "MINEFADE_RELEASE_KEY_ALIAS" in WORKFLOW
    assert "application-debuggable" in WORKFLOW
    assert "refs/heads/release/" in WORKFLOW
    assert "Upload signed Release APK artifact only" in WORKFLOW


def test_android_version_and_release_documentation_match():
    assert "versionCode = 41" in GRADLE
    assert 'versionName = "1.1.6"' in GRADLE
    assert "versionCode = 41" in BUILD_DOC
    assert "la siguiente versión Minefade 1.1.6" in BUILD_DOC
    assert "versionCode: 41" in WORKFLOW
    assert "versionName: 1.1.6" in WORKFLOW


def test_emulator_startup_smoke_runs_as_a_standalone_bash_script():
    assert "script: bash scripts/android-emulator-smoke.sh" in WORKFLOW
    assert "bash -n scripts/android-emulator-smoke.sh" in WORKFLOW
    assert "capture_diagnostics()" in EMULATOR_SMOKE
    assert 'adb install -r "$APK"' in EMULATOR_SMOKE
    assert 'adb shell pm path "$PACKAGE"' in EMULATOR_SMOKE
    assert 'timeout 20s adb shell am start -n "$ACTIVITY"' in EMULATOR_SMOKE
    assert "sleep 15" in EMULATOR_SMOKE
    assert "FATAL EXCEPTION|Fatal signal|ANR in" in EMULATOR_SMOKE


if __name__ == "__main__":
    test_pull_requests_build_and_generated_assets_are_verified()
    test_write_permission_is_isolated_to_signed_release_job()
    test_release_uses_persistent_signing_key_and_production_apk()
    test_android_version_and_release_documentation_match()
    test_emulator_startup_smoke_runs_as_a_standalone_bash_script()
    print("Minefade repository workflow checks passed.")
