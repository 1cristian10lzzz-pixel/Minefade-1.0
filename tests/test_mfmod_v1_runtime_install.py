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


def test_android_has_exactly_one_mod_import_path_and_rejects_old_formats():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    importer = manager[manager.index("public synchronized ModInfo importMod(Uri uri)"):
                       manager.index("public synchronized boolean setEnabled")]
    assert "return importModV1(uri);" in importer
    assert "importMod2" not in manager and "importMod3" not in manager
    assert "isValidInstalledV2Package" not in manager
    assert "isValidInstalledV3Package" not in manager
    assert "convertLegacyFlatFile" not in manager
    assert "convertLegacyPackageToV1" not in manager
    assert "migrateInstalledLegacyPackages" not in manager
    assert "private ModInfo read(File file)" not in manager
    assert "private ModInfo readV1(File root)" in manager
    assert "MFMod v3" not in manager
    assert "isSafeMod3Entry" not in manager
    assert "maxMod3EntryBytes" not in manager
    assert 'optInt("format", -1) == 3' not in manager
    assert "gameplay.mfmod" not in manager
    assert "private ModInfo importModV1(Uri uri)" in manager
    assert "private ModInfo readV1(File root)" in manager
    assert ".mfmod2" not in manager and ".mfmod3" not in manager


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


def test_installed_packages_are_read_only_inside_the_game():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    assert "MFMod v1 es de solo lectura dentro del juego" in manager
    assert "incrementa su versión SemVer y vuelve a importarlo" in manager
