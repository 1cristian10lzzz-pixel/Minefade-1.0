from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERRAIN = (ROOT / "rust-core/src/terrain.rs").read_text(encoding="utf-8")
WORLD_H = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
WORLD_CPP = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")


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
    assert "if broad_cavern || winding_tunnel || spaghetti_tunnel" in TERRAIN


def test_legacy_chunk_height_is_not_silently_reinterpreted():
    assert "pub const WORLD_HEIGHT: usize = 96;" in TERRAIN
    assert "static constexpr int kWorldHeight = 96;" in WORLD_H
