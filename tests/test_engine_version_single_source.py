#!/usr/bin/env python3
"""Ensure Gradle is the single source for engine compatibility in MFMod v1."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
GRADLE = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
CMAKE = (ROOT / "app/src/main/cpp/CMakeLists.txt").read_text(encoding="utf-8")
REGISTRY = (ROOT / "app/src/main/cpp/mods/ModContentRegistry.cpp").read_text(encoding="utf-8")
MANAGER = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
TOOL = (ROOT / "tools/mfmod.py").read_text(encoding="utf-8")
RUST = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
ABI = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
HEADER = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")


def test_gradle_version_is_forwarded_to_the_single_v1_runtime_verifier():
    match = re.search(r'(?m)^val minefadeVersionName = "([0-9]+\.[0-9]+\.[0-9]+)"$', GRADLE)
    assert match
    assert "versionName = minefadeVersionName" in GRADLE
    assert "-DMINEFADE_ENGINE_VERSION=${minefadeVersionName}" in GRADLE
    assert "MINEFADE_ENGINE_VERSION" in CMAKE
    assert "MINEFADE_ENGINE_VERSION" in REGISTRY
    assert "currentEngineVersion()" in MANAGER
    assert 'app" / "build.gradle.kts' in TOOL
    assert "minefadeVersionName" in TOOL


def test_installed_v1_verifier_checks_the_current_semver_range():
    assert "verify_installed_package(root: &std::path::Path, engine_version: &str)" in RUST
    assert "Version::parse(engine_version)" in RUST
    assert "current < minimum || current > maximum" in RUST
    assert "engine_version: *const u8" in ABI
    assert "engine_version_length" in HEADER
    assert "minefade_mod_verify_installed_v1" in REGISTRY
    assert "compareVersions(currentEngineVersion(), minimumEngine) < 0" in MANAGER
    assert "compareVersions(currentEngineVersion(), maximumEngine) > 0" in MANAGER
