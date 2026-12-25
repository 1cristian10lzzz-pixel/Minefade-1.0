from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_mfmod_v1_install_is_rust_owned_and_transactional():
    package = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
    header = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
    jni = (ROOT / "app/src/main/cpp/mods/ModPackageJNI.cpp").read_text(encoding="utf-8")
    bridge = (ROOT / "app/src/main/java/com/minefade/nativeengine/NativeBridge.java").read_text(encoding="utf-8")
    assert "pub fn install_package" in package
    assert "std::fs::rename(&stage, &destination)" in package
    assert "remove_dir_all(&stage)" in package
    assert "minefade_mod_install_v1" in header and "minefade_mod_install_v1" in package
    assert "nativeInstallModPackage" in jni and "nativeInstallModPackage" in bridge


def test_android_import_and_discovery_use_only_canonical_mfmod_v1():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    assert "importModV1(uri)" in manager
    assert 'endsWith(".mfmod")' in manager
    assert "readV1(file)" in manager
    assert "migrateInstalledLegacyPackages" not in manager
    for legacy in ("importMod2", "importMod3", ".mfmod2", ".mfmod3",
                   "convertLegacyFlatFile", "convertLegacyPackageToV1"):
        assert legacy not in manager
    assert '"MFMod".equals(manifest.optString("format", ""))' in manager


def test_native_runtime_loads_v1_data_and_uses_shared_enabled_marker():
    registry = (ROOT / "app/src/main/cpp/mods/ModContentRegistry.cpp").read_text(encoding="utf-8")
    engine = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
    assert "IsV1Manifest" in registry
    assert "ReadPackageEnabled" in registry
    assert 'root / ".enabled"' in registry
    assert 'packageRoot / ".enabled"' in engine
    assert "LoadPackage(package" in registry


def test_world_fingerprint_verifies_every_v1_resource():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    assert 'manifest.optInt("format_version", -1) == 1' in manager
    assert "Un recurso MFMod v1 no coincide con su hash." in manager
    assert "calculateModHash" in manager


def test_native_runtime_revalidates_installed_v1_hashes_before_loading():
    rust = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
    core = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
    header = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
    registry = (ROOT / "app/src/main/cpp/mods/ModContentRegistry.cpp").read_text(encoding="utf-8")
    assert "verify_installed_package" in rust
    assert "SHA-256 incorrecto en archivo instalado" in rust
    assert "minefade_mod_verify_installed_v1" in core
    assert "minefade_mod_verify_installed_v1" in header
    assert "integrityStatus != 0u" in registry
    assert "MFMod v1 instalado rechazado por integridad" in registry



def test_world_mod_fingerprint_is_stable_and_lan_fails_closed():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    lan = (ROOT / "app/src/main/java/com/minefade/nativeengine/LanMultiplayerService.java").read_text(encoding="utf-8")
    assert "enabledModsFingerprint()" in manager
    assert "enabled.sort(Comparator.comparing(info -> info.id))" in manager
    assert "calculateModHash(info)" in manager
    assert "pinOrCompareWorldMods(String worldPath)" in manager
    assert 'manifest.put("id_mapping", "stable-fnv1a16-v1")' in manager
    assert "validFingerprint(fingerprint)" in lan
    assert "!contentFingerprint.equals(fingerprint)" in lan
    assert "No se pudo verificar la integridad de los mods activos." in manager

def test_native_runtime_has_one_mfmod_validator_and_no_legacy_verifier():
    rust = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
    core = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
    header = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
    registry = (ROOT / "app/src/main/cpp/mods/ModContentRegistry.cpp").read_text(encoding="utf-8")
    assert "verify_installed_package" in rust
    assert "minefade_mod_verify_installed_v1" in core
    assert "minefade_mod_verify_installed_v1" in header
    for legacy in ("verify_installed_v3_package", "minefade_mod_verify_installed_v3",
                   "IsV3Manifest", "MFMod v3"):
        assert legacy not in rust + core + header + registry


def test_gameplay_settings_are_loaded_only_from_integrity_verified_v1_packages():
    engine = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    start = engine.index("void Engine::LoadEnabledMods()")
    end = engine.index("void Engine::", start + 10)
    load = engine[start:end]
    assert "depth == 2u" in load
    assert "minefade_mod_verify_installed_v1" in load
    assert "depth == 0u" not in load
    assert "Legacy flat MFMod v1 file" not in load
    assert "Ignoring non-canonical or invalid MFMod settings module" in load
    assert "Legacy packages are ignored by the v1 library, never deleted here." in manager
    assert 'new File(modsDirectory, "minefade_ultimate_core.mfmod").delete()' not in manager
    assert 'new File(modsDirectory, "example_fauna.mfmod").delete()' not in manager


def test_missing_mod_activation_marker_never_self_enables_package_payload():
    engine = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
    start = engine.index("// A missing activation marker always means disabled;")
    end = engine.index("const auto id = values.find", start)
    block = engine[start:end]
    assert 'values["enabled"] = "false";' in block
    assert "values[\"enabled\"] = state;" in block
    assert block.index('values["enabled"] = "false";') < block.index("std::filesystem::exists(enabledMarker")

def test_gameplay_settings_are_validated_by_the_same_v1_package_contract():
    rust = (ROOT / "rust-core/src/mod_package.rs").read_text(encoding="utf-8")
    tool = (ROOT / "tools/mfmod.py").read_text(encoding="utf-8")
    assert "fn validate_gameplay_settings(" in rust
    assert 'relative == "data/gameplay.mfmod"' in rust
    assert 'name == "data/gameplay.mfmod"' in rust
    assert "validate_gameplay_settings(gameplay_payload, manifest[\"id\"], manifest[\"name\"])" in tool
    assert "def validate_gameplay_settings(" in tool
    assert "tools.validate_mfmod" not in (ROOT / "tests/test_mfmod_pack.py").read_text(encoding="utf-8")

