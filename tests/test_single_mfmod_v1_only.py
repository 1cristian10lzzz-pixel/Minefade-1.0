from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_mfmod_v1_is_the_only_shipped_mod_format():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    spec = (ROOT / "docs/MFMOD_V1_SPEC.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "MFMod v1" in readme
    assert "exclusivamente MFMod v1" in spec
    assert "se rechazan" in spec
    assert "importModV1(uri)" in manager
    for old_name in ("importMod2", "importMod3", ".mfmod2", ".mfmod3",
                     "convertLegacyFlatFile", "convertLegacyPackageToV1",
                     "migrateInstalledLegacyPackages", "isValidInstalledV2Package",
                     "isValidInstalledV3Package", "MFMod v3", "isSafeMod3Entry", "gameplay.mfmod"):
        assert old_name not in manager


def test_no_parallel_legacy_mod_tools_or_text_profiles_remain():
    removed = (
        "tools/mfmod2.py",
        "tools/mfmod3.py",
        "tools/validate_mfmod.py",
        "tests/test_mfmod2.py",
        "tests/test_mfmod3.py",
        "tests/test_mfmod_pack.py",
        "examples/Minefade_Aventura_Plus_Extendido_2_0.mfmod",
        "examples/Minefade_Aventura_Plus_Fase_1_2_3.mfmod",
    )
    for relative in removed:
        assert not (ROOT / relative).exists(), relative
    assert (ROOT / "tests/test_mfmod_v1_runtime_install.py").is_file()
    assert (ROOT / "rust-core/src/mod_package.rs").is_file()


def test_creator_update_contract_does_not_mutate_installed_manifest():
    manager = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
    editor = manager[manager.index("public synchronized boolean updateSetting"):
                     manager.index("public synchronized boolean removeMod")]
    assert "return false;" in editor
    assert "incrementa su versión SemVer" in editor
