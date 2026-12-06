from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERRAIN = (ROOT / "rust-core/src/terrain.rs").read_text(encoding="utf-8")
WORLD_H = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
WORLD_CPP = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
HOME = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeHomeScreen.java").read_text(encoding="utf-8")


def test_biome_variants_are_appended_without_reordering_legacy_ids():
    assert "const STONY_PEAKS: u8 = 19;" in TERRAIN
    assert "const SAVANNA_PLATEAU: u8 = 20;" in TERRAIN
    assert "const DESERT_LAKES: u8 = 31;" in TERRAIN
    assert "SavannaPlateau, WindsweptSavanna" in WORLD_H
    assert "Biome::DesertLakes" in WORLD_CPP


def test_ocean_temperature_and_depth_variants_fill_with_water():
    assert "WARM_OCEAN" in TERRAIN and "COLD_OCEAN" in TERRAIN
    assert "DEEP_FROZEN_OCEAN" in TERRAIN
    assert "DEEP_COLD_OCEAN" in TERRAIN
    assert "height = 22.5 + continental * 4.5 + erosion * 1.8 + depth_bias" in TERRAIN


def test_cave_generation_has_broad_and_sinuous_tunnel_paths():
    assert "broad_cavern" in TERRAIN
    assert "winding_tunnel" in TERRAIN
    assert "spaghetti_tunnel" in TERRAIN
    assert "y > 9 && y < height - 7 && cave_a > 0.58" in TERRAIN
    assert "if generation_version <= 1" in TERRAIN
    assert "if broad_cavern || winding_tunnel || spaghetti_tunnel" in TERRAIN


def test_legacy_chunk_height_is_not_silently_reinterpreted():
    assert "pub const WORLD_HEIGHT: usize = 96;" in TERRAIN
    assert "static constexpr int kWorldHeight = 96;" in WORLD_H


def test_minimap_preferences_are_connected_to_real_engine_actions():
    assert 'id="toggle-minimap"' in RML
    assert 'id="map-shape"' in RML
    assert 'id="map-position"' in RML
    assert 'action == "toggle-minimap"' in ENGINE
    assert 'action == "map-shape"' in ENGINE
    assert 'action == "map-position"' in ENGINE
    assert "SetMinimapPosition" in RML
    assert "SetMinimapVisible" in RML


def test_fps_visibility_toggle_and_wordmark_are_present():
    assert 'id="toggle-stats"' in RML
    assert 'action == "toggle-stats"' in ENGINE
    assert 'text("Minefade", 24' in HOME
    assert 'text("EXPLORA' not in HOME


def test_legacy_world_generator_version_one_is_preserved_for_future_chunks():
    assert "fn sample_column_v1(" in TERRAIN
    assert "fn sample_column_for_version(seed: u32, x: i32, z: i32, flat: bool, generation_version: u32)" in TERRAIN
    assert "if generation_version <= 1" in TERRAIN
    assert "loadedGenerationVersion=version4?kCurrentGenerationVersion:1u" in WORLD_CPP
    assert "kCurrentGenerationVersion = 2u" in WORLD_H


def test_cpp_smoke_tests_pass_saved_generator_versions_to_rust_ffi():
    smoke = (ROOT / "tests/WorldSmokeTests.cpp").read_text(encoding="utf-8")
    assert "0x4D464445u, -1, 2, 2u, 0u" in smoke
    assert "testCase.seed, testCase.x, testCase.z, 1u, 0u, &actual" in smoke
    assert "42u, 0, 0, 2u, terrainColumns.data()" in smoke
