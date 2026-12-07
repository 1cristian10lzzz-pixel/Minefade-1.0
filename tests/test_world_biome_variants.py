from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERRAIN = (ROOT / "rust-core/src/terrain.rs").read_text(encoding="utf-8")
WORLD_H = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
WORLD_CPP = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
ENGINE_H = (ROOT / "app/src/main/cpp/engine/Engine.h").read_text(encoding="utf-8")
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
RML_H = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.h").read_text(encoding="utf-8")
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
    assert "kCurrentGenerationVersion = 4u" in WORLD_H
    assert "if generation_version <= 1" in TERRAIN
    assert "else if generation_version <= 3" in TERRAIN
    assert "else { sample_column_v3(seed, x, z, flat) }" in TERRAIN


def test_unified_v1_keeps_seeded_biome_landmarks_without_generator_dispatch():
    assert "if (generateStructures_ && !flatWorld_)" in WORLD_CPP
    assert "landmarkHash(0x544f5745u)" in WORLD_CPP
    assert "landmarkHash(0x57454c4cu)" in WORLD_CPP
    assert "landmarkHash(0x534e4f57u)" in WORLD_CPP
    assert "validSite(5, 11, 5, 11)" in WORLD_CPP
    assert "fn minefade_terrain_place_structures(" in TERRAIN
    assert "structure_stage_places_seeded_ruins_and_mod_snapshot_blocks" in TERRAIN
    landmarks = WORLD_CPP[WORLD_CPP.index("Unified terrain V1 adds deterministic biome landmarks"):]
    assert "generationVersion_" not in landmarks


def test_cpp_smoke_tests_pass_saved_generator_versions_to_rust_ffi():
    smoke = (ROOT / "tests/WorldSmokeTests.cpp").read_text(encoding="utf-8")
    assert "0x4D464445u, -1, 2, 2u, 0u" in smoke
    assert "testCase.seed, testCase.x, testCase.z, 1u, 0u, &actual" in smoke
    assert "42u, 0, 0, 2u, terrainColumns.data()" in smoke

def test_minimap_reads_each_loaded_column_once_and_caches_by_world_revision():
    assert "GetMinimapSurfaceSample" in WORLD_H
    assert "const Chunk* chunk = FindChunk(FloorDiv(x, kChunkSize), FloorDiv(z, kChunkSize));" in WORLD_CPP
    assert "WorldRevision()" in WORLD_H
    assert "world_.WorldRevision()" in ENGINE
    assert "minimapWorldRevision_" in ENGINE_H
    assert "minimapCacheValid_" in ENGINE_H
    assert "GetMinimapSurfaceSample(centerX + dx * step" in ENGINE


def test_map_visibility_is_not_overridden_by_refresh_and_expanded_map_is_independent():
    assert "(mapExpanded_ ? \"none\" : \"flex\")" not in RML
    assert "if (document_ == nullptr || mapExpanded_ || !minimapVisible_) return;" in RML
    assert "SetWorldMap(" in RML_H
    assert "SetWorldMapCoordinates(" in RML_H
    assert "IsMapExpanded() const" in RML_H
    assert "constexpr int radius = 6;" in ENGINE
    assert "constexpr int step = 4;" in ENGINE
    assert "constexpr int radius = 3;" in ENGINE


def test_minimap_has_heading_biome_colours_and_persistent_per_world_options():
    assert "kFacingGlyphs[8]" in ENGINE
    assert "map-sand" in ENGINE and "map-snow" in ENGINE and "map-rock" in ENGINE
    assert 'storagePath_ + ".hud"' in ENGINE
    assert '"MFMAP1"' in ENGINE
    assert "SaveMinimapPreferences()" in ENGINE
    assert "SetMinimapPosition(minimapPosition_)" in ENGINE

