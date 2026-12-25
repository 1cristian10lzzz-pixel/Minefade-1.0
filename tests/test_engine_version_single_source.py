#!/usr/bin/env python3
"""Ensure the current engine version has one Gradle source and no legacy MFMod ABI."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
GRADLE = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
MANAGER = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
TOOL = (ROOT / "tools/mfmod.py").read_text(encoding="utf-8")
RUST = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
ABI = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
HEADER = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")


def test_gradle_version_is_the_single_source_for_runtime_and_mod_authoring():
    match = re.search(r'(?m)^val minefadeVersionName = "([0-9]+\.[0-9]+\.[0-9]+)"$', GRADLE)
    assert match
    assert "versionName = minefadeVersionName" in GRADLE
    assert "currentEngineVersion()" in MANAGER
    assert 'app" / "build.gradle.kts' in TOOL
    assert "minefadeVersionName" in TOOL
    assert "MINEFADE_ENGINE_VERSION" not in GRADLE + ABI + HEADER


def test_installed_package_integrity_uses_only_the_canonical_v1_verifier():
    assert "verify_installed_package" in RUST
    assert "verify_installed_v3_package" not in RUST
    assert "minefade_mod_verify_installed_v1" in ABI
    assert "minefade_mod_verify_installed_v1" in HEADER
    assert "minefade_mod_verify_installed_v3" not in ABI + HEADER
    assert "compareVersions(currentEngineVersion(), minimumEngine) < 0" in MANAGER
    assert "compareVersions(currentEngineVersion(), maximumEngine) > 0" in MANAGER
