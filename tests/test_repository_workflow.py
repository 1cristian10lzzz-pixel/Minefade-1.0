#!/usr/bin/env python3
"""Repository-level checks for the Minefade 1.x Android build and release workflow."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
GRADLE = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
BUILD_DOC = (ROOT / "docs/ANDROID_BUILD_AND_RELEASE.md").read_text(encoding="utf-8")
SMOKE = (ROOT / "tools/android-emulator-smoke.sh").read_text(encoding="utf-8")


def test_pull_requests_build_and_generated_assets_are_verified():
    assert "pull_request:" in WORKFLOW
    assert "branches: [main]" in WORKFLOW
    assert "Verify deterministic generated assets" in WORKFLOW
    assert "git diff --cached --quiet" in WORKFLOW
    assert "git push origin HEAD:main" not in WORKFLOW
    assert "contents: read" in WORKFLOW
    assert 'branches: [main, "release/**", "work/**"]' in WORKFLOW
    candidate = WORKFLOW.index("Upload installable validation APK candidate before emulator smoke")
    smoke = WORKFLOW.index("Build x86_64 emulator smoke APK")
    assert candidate < smoke
    assert "Minefade-1.1.5-APK-CANDIDATE" in WORKFLOW
    assert "Minefade-1.1.5-validation.zip" in WORKFLOW
    assert "Package APK and verification evidence as ZIP" in WORKFLOW
    assert "script: bash tools/android-emulator-smoke.sh" in WORKFLOW
    assert "capture_diagnostics() {" in SMOKE
    assert "adb install -r app/build/outputs/apk/debug/app-debug.apk" in SMOKE
    assert "MainActivity" in SMOKE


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
    assert "Upload signed Release APK candidate before emulator smoke" in WORKFLOW


def test_android_version_and_release_documentation_match():
    assert "versionCode = 56" in GRADLE
    assert 'versionName = "1.1.5"' in GRADLE
    assert "versionCode = 56" in BUILD_DOC
    assert "la versión actual minefade 1.1.5" in BUILD_DOC.lower()
    assert "versionCode: 56" in WORKFLOW
    assert "versionName: 1.1.5" in WORKFLOW


if __name__ == "__main__":
    test_pull_requests_build_and_generated_assets_are_verified()
    test_write_permission_is_isolated_to_signed_release_job()
    test_release_uses_persistent_signing_key_and_production_apk()
    test_android_version_and_release_documentation_match()
    test_installable_workflow_publishes_apk_and_zip()
    print("Minefade repository workflow checks passed.")



def test_installable_workflow_publishes_apk_and_zip():
    installable = (ROOT / ".github/workflows/apk-installable.yml").read_text(encoding="utf-8")
    assert "versionCode='56'" in installable
    assert "versionName='1.1.5'" in installable
    assert "dist/Minefade-1.1.5.apk" in installable
    assert "dist/Minefade-1.1.5.zip" in installable
    assert "Package APK and verification evidence as ZIP" in installable
