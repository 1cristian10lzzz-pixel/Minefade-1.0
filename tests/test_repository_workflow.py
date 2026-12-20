#!/usr/bin/env python3
"""Repository-level checks for the Minefade 1.x Android build and release workflow."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
GRADLE = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
BUILD_DOC = (ROOT / "docs/ANDROID_BUILD_AND_RELEASE.md").read_text(encoding="utf-8")


def test_pull_requests_build_and_generated_assets_are_verified():
    assert "pull_request:" in WORKFLOW
    assert 'branches: [main, "release/**", "work/**"]' in WORKFLOW
    assert "Verify deterministic generated assets" in WORKFLOW
    assert "git diff --cached --quiet" in WORKFLOW
    assert "git push origin HEAD:main" not in WORKFLOW
    assert "contents: read" in WORKFLOW
    candidate = WORKFLOW.index("Upload installable validation APK candidate before emulator smoke")
    smoke = WORKFLOW.index("Build x86_64 emulator smoke APK")
    assert candidate < smoke
    assert "Minefade-1.0.1-APK-CANDIDATE" in WORKFLOW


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
    assert "versionCode = 39" in GRADLE
    assert 'versionName = "1.0.1"' in GRADLE
    assert "versionCode = 39" in BUILD_DOC
    assert "versionName = 1.0.1" in BUILD_DOC
    assert "versionCode: 39" in WORKFLOW
    assert "versionName: 1.0.1" in WORKFLOW



def test_validation_apk_is_preserved_when_emulator_smoke_fails():
    start = WORKFLOW.index("Upload installable validation APK candidate before emulator smoke")
    end = WORKFLOW.index("Build x86_64 emulator smoke APK", start)
    candidate = WORKFLOW[start:end]
    assert "if: success()" in candidate
    assert "uses: actions/upload-artifact@v7" in candidate
    assert "retention-days: 90" in candidate


if __name__ == "__main__":
    test_pull_requests_build_and_generated_assets_are_verified()
    test_write_permission_is_isolated_to_signed_release_job()
    test_release_uses_persistent_signing_key_and_production_apk()
    test_android_version_and_release_documentation_match()
    test_validation_apk_is_preserved_when_emulator_smoke_fails()
    print("Minefade repository workflow checks passed.")
