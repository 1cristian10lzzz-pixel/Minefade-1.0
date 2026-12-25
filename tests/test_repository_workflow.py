#!/usr/bin/env python3
"""Repository checks for the signed-only Minefade 1.1.10 Android pipeline."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
GRADLE = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
BUILD_DOC = (ROOT / "docs/ANDROID_BUILD_AND_RELEASE.md").read_text(encoding="utf-8")
SIGNING_DOC = (ROOT / "docs/RELEASE_SIGNING.md").read_text(encoding="utf-8")
BUILD_SCRIPT = (ROOT / "build-release.sh").read_text(encoding="utf-8")


def test_all_repository_pushes_use_one_signed_release_build():
    assert "push:" in WORKFLOW
    assert re.search(r"(?m)^\s*branches:\s*\[main(?:,|\])", WORKFLOW)
    assert "work/**" in WORKFLOW
    assert "release/**" in WORKFLOW
    assert "workflow_dispatch:" in WORKFLOW
    assert "pull_request:" not in WORKFLOW
    assert "Prepare persistent production signing key" in WORKFLOW
    signing_step = WORKFLOW.split("- name: Prepare persistent production signing key", 1)[1].split("- name:", 1)[0]
    assert "if:" not in signing_step
    assert "Build signed Release APK" in WORKFLOW
    assert "run: gradle --no-daemon --stacktrace :app:assembleRelease" in WORKFLOW
    assert "assembleDebug" not in WORKFLOW
    assert "app-debug.apk" not in WORKFLOW
    assert "VALIDATION-APK" not in WORKFLOW
    assert "debug-validation-only" not in WORKFLOW


def test_gradle_disables_the_debug_variant_and_builds_all_targets():
    assert 'signingConfig = signingConfigs.getByName("release")' in GRADLE
    assert "MINEFADE_RELEASE_KEYSTORE_PATH" in GRADLE
    assert 'val minefadeAbis = listOf("arm64-v8a", "armeabi-v7a", "x86_64")' in GRADLE
    assert 'beforeVariants(selector().withBuildType("debug"))' in GRADLE
    assert "variantBuilder.enable = false" in GRADLE
    assert "isDebuggable = false" in GRADLE
    assert "isDebuggable = true" not in GRADLE
    assert "minefadeEmulatorBuild" not in GRADLE


def test_signing_is_mandatory_and_release_certificate_is_verified():
    for secret in (
        "MINEFADE_RELEASE_KEYSTORE_BASE64",
        "MINEFADE_RELEASE_STORE_PASSWORD",
        "MINEFADE_RELEASE_KEY_ALIAS",
        "MINEFADE_RELEASE_KEY_PASSWORD",
    ):
        assert secret in WORKFLOW
    assert "keytool -list -storetype JKS" in WORKFLOW
    assert "The release Base64 secret does not decode" in WORKFLOW
    assert "apksigner" in WORKFLOW
    assert "application-debuggable" in WORKFLOW
    assert "versionCode='58'" in WORKFLOW
    assert "versionName='1.1.10'" in WORKFLOW
    assert "for abi in arm64-v8a armeabi-v7a x86_64; do" in WORKFLOW
    assert "grep -q \"native-code:.*'$abi'\"" in WORKFLOW


def test_emulator_installs_the_same_release_apk_that_is_distributed():
    assert "Build x86_64 emulator smoke APK" not in WORKFLOW
    assert "assembleDebug" not in WORKFLOW
    assert "app/build/outputs/apk/release/app-release.apk" in WORKFLOW
    assert "app/build/outputs/apk/debug/app-debug.apk" not in WORKFLOW
    assert "adb install --no-streaming -r app/build/outputs/apk/release/app-release.apk" in WORKFLOW
    assert "python3 tests/emulator_world_entry_smoke.py" in WORKFLOW
    assert "python3 tests/emulator_startup_smoke.py stability" in WORKFLOW


def test_only_the_signed_release_artifact_is_uploaded_after_android_smoke():
    package_step = WORKFLOW.index("- name: Package signed Release APK and verification evidence")
    candidate_step = WORKFLOW.index("- name: Upload APK ZIP candidate before emulator validation")
    emulator_step = WORKFLOW.index("- name: Install and launch Minefade in Android emulator")
    finalize_step = WORKFLOW.index("- name: Finalize emulator-validated Release ZIP")
    apk_step = WORKFLOW.index("- name: Upload validated signed Release APK and ZIP")
    symbols_step = WORKFLOW.index("- name: Upload native debug symbols separately")
    diagnostics_step = WORKFLOW.index("- name: Upload emulator diagnostics")
    assert package_step < candidate_step < emulator_step < finalize_step < apk_step < symbols_step < diagnostics_step
    assert "Minefade-1.1.10-RELEASE-APK.zip" in WORKFLOW
    assert "Minefade-1.1.10-VALIDATION-APK.zip" not in WORKFLOW
    assert "Android emulator validation is pending." in WORKFLOW
    assert "sha256sum -c SHA256SUMS.txt" in WORKFLOW
    assert "BUILD-STATUS.txt" in WORKFLOW
    apk_upload = WORKFLOW.split("- name: Upload validated signed Release APK and ZIP", 1)[1].split("- name:", 1)[0]
    assert "if: success()" in apk_upload
    assert "dist/Minefade-1.1.10-release.apk" in apk_upload
    assert "dist/Minefade-1.1.10-RELEASE-APK.zip" in apk_upload
    assert "Upload validated installable APK" not in WORKFLOW
    assert "Minefade-1.1.10-NATIVE-SYMBOLS" in WORKFLOW


def test_release_documentation_and_local_script_are_signed_only():
    assert "app/build/outputs/apk/release/app-release.apk" in BUILD_DOC
    assert "app/build/outputs/apk/debug/app-debug.apk" not in BUILD_DOC
    assert "assembleDebug" not in BUILD_DOC
    assert "certificado Android Debug" in BUILD_DOC
    assert "exporta los mundos" in BUILD_DOC
    assert "solo `assembleRelease`" in SIGNING_DOC
    assert "assembleDebug" not in SIGNING_DOC
    assert "arm64-v8a" in SIGNING_DOC and "x86_64" in SIGNING_DOC
    assert ":app:assembleRelease" in BUILD_SCRIPT
    assert "assembleDebug" not in BUILD_SCRIPT
    assert "app-debug.apk" not in BUILD_SCRIPT


def test_rust_unsafe_functions_document_pointer_and_callback_contracts():
    rust_root = ROOT / "rust-core/src"
    for source in rust_root.rglob("*.rs"):
        lines = source.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            if re.search(r'^(?:pub\s+)?unsafe(?:\s+extern\s+"C")?\s+fn\s+\w+', line.strip()):
                documentation = "\n".join(lines[max(0, index - 12):index])
                assert "# Safety" in documentation, (
                    f"{source.relative_to(ROOT)}:{index + 1} is unsafe without a # Safety contract"
                )

if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-q"]))

def test_rust_zip_dependency_is_patched_and_invalid_names_fail_closed():
    cargo = (ROOT / "rust-core/Cargo.toml").read_text(encoding="utf-8")
    package = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
    assert 'version = "=9.10.1"' in cargo
    assert 'entry.name().map_err' in package

def test_private_rust_core_is_excluded_from_crate_license_gate_without_inventing_a_license():
    cargo = (ROOT / "rust-core/Cargo.toml").read_text(encoding="utf-8")
    deny = (ROOT / "rust-core/deny.toml").read_text(encoding="utf-8")
    assert "publish = false" in cargo
    assert "[licenses.private]" in deny
    assert "ignore = true" in deny
