from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERRAIN = (ROOT / "rust-core/src/terrain.rs").read_text(encoding="utf-8")
WORLD = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")


def _function(source: str, start: str, end: str) -> str:
    return source[source.index(start):source.index(end, source.index(start) + len(start))]


def test_terrain_generation_preflights_chunk_footprint_before_mutable_ffi_slices():
    generate = _function(TERRAIN,
        'pub unsafe extern "C" fn minefade_terrain_generate_chunk(',
        "/// Build the block volume from stable terrain samples.")
    assert "chunk_x.checked_mul(CHUNK_SIZE as i32)" in generate
    assert "chunk_z.checked_mul(CHUNK_SIZE as i32)" in generate
    assert "base_x.checked_add(CHUNK_SIZE as i32 - 1)" in generate
    assert "base_z.checked_add(CHUNK_SIZE as i32 - 1)" in generate
    assert generate.index("checked_add(CHUNK_SIZE as i32 - 1)") < generate.index(
        "slice::from_raw_parts_mut(columns")


def test_block_builder_rejects_invalid_chunk_coordinates_before_clearing_output():
    build = _function(TERRAIN,
        'pub unsafe extern "C" fn minefade_terrain_build_chunk(',
        "/// Deterministically place trees, roots and biome ground cover")
    assert "chunk_x.checked_mul(CHUNK_SIZE as i32)" in build
    assert "chunk_z.checked_mul(CHUNK_SIZE as i32)" in build
    assert "base_x.checked_add(CHUNK_SIZE as i32 - 1)" in build
    assert "base_z.checked_add(CHUNK_SIZE as i32 - 1)" in build
    assert build.index("checked_add(CHUNK_SIZE as i32 - 1)") < build.index("output.fill(0)")
    assert "terrain_builder_rejects_chunk_coordinate_overflow_without_clearing_output" in TERRAIN


def test_mod_structure_snapshot_is_fully_validated_before_builtin_ruins_write():
    place = _function(TERRAIN,
        'pub unsafe extern "C" fn minefade_terrain_place_structures(',
        "#[cfg(test)]\nmod tests")
    validation = place[place.index("for definition in structures"):place.index("let center_index")]
    assert "checked_add(definition.block_count as usize)" in validation
    assert "!(-1..=1).contains(&(definition.anchor_offset_x as i32))" in validation
    assert "!(-1..=1).contains(&(definition.anchor_offset_z as i32))" in validation
    assert "structure_stage_rejects_invalid_anchor_offsets_before_writing_any_blocks" in TERRAIN


def test_saved_chunks_are_loaded_as_stored_data_before_any_new_generation():
    generation = WORLD[WORLD.index("bool VoxelWorld::PumpChunkGeneration()"):
                       WORLD.index("void VoxelWorld::WaitForChunkGeneration()")]
    assert "HasStoredChunk(key.first, key.second)" in generation
    assert "LoadStoredChunk(key.first, key.second, chunk)" in generation
    assert "chunk = MakeChunk(key.first, key.second);" in generation
    assert generation.index("LoadStoredChunk(key.first, key.second, chunk)") < generation.index(
        "chunk = MakeChunk(key.first, key.second);")
    assert "if (HasStoredChunk(key.first, key.second))" in generation
    assert "if (!LoadStoredChunk(key.first, key.second, chunk))" in generation
