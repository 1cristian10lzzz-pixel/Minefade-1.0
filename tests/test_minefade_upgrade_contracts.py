#!/usr/bin/env python3
"""Regression guards for the existing MFMod runtime and GLES lighting path."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = (ROOT / "app/src/main/cpp/mods/ModContentRegistry.cpp").read_text(encoding="utf-8")
MOD_MANAGER = (ROOT / "app/src/main/java/com/minefade/nativeengine/ModManager.java").read_text(encoding="utf-8")
MOD_VALIDATOR = (ROOT / "rust-core/src/mod_content.rs").read_text(encoding="utf-8")
MOD_ORDER = (ROOT / "rust-core/src/mod_registry.rs").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
SHADER_MANAGER = (ROOT / "app/src/main/java/com/minefade/nativeengine/ShaderPackManager.java").read_text(encoding="utf-8")


def test_mfmod_content_is_validated_and_registered_in_dependency_order():
    assert "NativeBridge.nativeValidateModContent(" in MOD_MANAGER
    assert "minefade_mod_resolve_v1" in REGISTRY
    assert "orderedPackages" in REGISTRY
    assert "packages = std::move(orderedPackages)" in REGISTRY
    assert "VersionReq::parse" in MOD_ORDER
    assert "Dependencias o load_after forman un ciclo" in MOD_ORDER
    for category in ("blocks", "items", "recipes", "entities", "biomes", "structures", "events", "resources", "overrides"):
        assert f'"{category}"' in MOD_VALIDATOR


def test_mfmod_registry_keeps_resource_paths_and_references_bounded():
    assert "path.contains(\"..\")" in MOD_VALIDATOR
    assert "MAX_DEFINITIONS" in MOD_VALIDATOR
    assert "validate_resource_overrides" in MOD_VALIDATOR
    assert "MAX_STRING" in MOD_VALIDATOR
    assert "MAX_INPUT" in MOD_ORDER


def test_gles_lighting_keeps_day_night_ambient_water_and_emission_paths():
    for token in (
        "uDaylight", "skyAmbient", "groundAmbient", "hemisphere",
        "vWaterGlint", "vLavaEmission", "WorldFogRange",
        "uWaterWaves", "uLavaAnimations", "uLeafWind",
    ):
        assert token in ENGINE


def test_contact_shadow_toggle_is_wired_to_player_and_entities():
    assert 'action == "toggle-shadows"' in ENGINE
    assert "player_.SetContactShadows(contactShadows_)" in ENGINE
    assert "entities_.SetContactShadows(contactShadows_)" in ENGINE


def test_mfshader_profiles_remain_data_only_and_bounded():
    assert "MAX_BYTES = 64 * 1024" in SHADER_MANAGER
    assert "MAX_LINES = 128" in SHADER_MANAGER
    assert "default: return false" in SHADER_MANAGER
    assert "Os.rename(temporary.getAbsolutePath(), existing.file.getAbsolutePath())" in SHADER_MANAGER
    assert "PackInfo current = read(pack.file);" in SHADER_MANAGER


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-q"]))
