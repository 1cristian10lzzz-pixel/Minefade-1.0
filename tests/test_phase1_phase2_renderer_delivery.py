from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CPP = ROOT / "app/src/main/cpp"
RENDER = (ROOT / "rust-core/src/render.rs").read_text(encoding="utf-8")
LIB = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
ABI = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
WORLD = (CPP / "world/VoxelWorld.cpp").read_text(encoding="utf-8")
ENGINE = (CPP / "engine/Engine.cpp").read_text(encoding="utf-8")
HUD = (CPP / "ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")


def test_phase1_minimap_is_64_contiguous_blocks_and_uses_its_own_touch_target():
    assert "constexpr int size = 64;" in ENGINE
    assert "constexpr int half = size / 2;" in ENGINE
    compact_start = ENGINE.index("constexpr int size = 64;")
    compact_end = ENGINE.index("        const bool walking", compact_start)
    compact = ENGINE[compact_start:compact_end]
    assert "centerX + column - half, centerZ + row - half" in compact
    assert "const int oldRow = row + deltaZ;" in compact
    assert "const int oldColumn = column + deltaX;" in compact
    assert "for (int row = 0; row < size; ++row)" in ENGINE
    assert "for (int column = 0; column < size; ++column)" in ENGINE
    assert "minimapSnapshot_.assign(64u * 64u, '.');" in ENGINE
    assert '<button id="minimap" type="button"' in HUD
    assert 'id="map-open"' not in HUD
    assert 'AttachAction("minimap", "map-toggle")' in HUD
    assert 'AttachAction("map-open", "map-toggle")' not in HUD


def test_phase1_minimap_is_dark_and_anchored_to_top_right():
    assert "right: 10dp; left: auto" in HUD
    assert "#10171d" in HUD
    assert "#minimap-grid" in HUD and 'grid->SetProperty("background-color", "#342b22")' in HUD
    assert 'src="minefade://minimap"' in HUD
    assert "#minimap-image { width: 64dp; height: 64dp; display: block; }" in HUD


def test_phase1_primary_controls_are_bound_to_engine_actions():
    for element_id, action in (
        ("chat", "chat"), ("inventory", "inventory"), ("perspective", "perspective"),
        ("pause", "pause"), ("jump", "jump"), ("crouch", "crouch"),
        ("attack", "attack"), ("resume", "resume"), ("save", "save"),
        ("save-exit", "save-exit"), ("starter-chest-open", "starter-chest-open"),
        ("world-map-close", "map-close"),
    ):
        assert f'AttachAction("{element_id}", "{action}")' in HUD
    assert 'element->AddEventListener("click"' in HUD


def test_phase2_rust_mesh_publication_rejects_any_stale_halo_revision():
    assert "pub fn mesh_revisions_match(captured: &[u64], current: &[u64]) -> bool" in RENDER
    assert "captured.len() == 5 && current.len() == 5 && captured == current" in RENDER
    assert "minefade_render_mesh_revisions_match" in LIB
    assert "minefade_render_mesh_revisions_match" in ABI
    assert "minefade_render_mesh_revisions_match(" in WORLD
    assert "completed.neighbourhoodRevisions.data(), liveRevisions.data()" in WORLD
    assert "mesh_revision_guard_rejects_source_or_any_neighbor_edit" in RENDER


def test_phase2_rust_greedy_mesher_skips_empty_vertical_layers_safely():
    assert "let mut min_y = MESH_WORLD_HEIGHT;" in RENDER
    assert "let mut max_y = 0usize;" in RENDER
    assert "if min_y == MESH_WORLD_HEIGHT { return Vec::new(); }" in RENDER
    assert "let height_range = max_y - min_y + 1;" in RENDER
    assert "(u + min_y) as i32" in RENDER
    assert "rust_mesher_preserves_high_altitude_blocks_after_vertical_range_culling" in RENDER
    assert "rust_mesher_skips_empty_chunks_without_emitting_geometry" in RENDER


def test_expanded_map_and_compact_minimap_use_independent_loop_bounds():
    expanded_start = ENGINE.index("constexpr int radius = 6;")
    compact_start = ENGINE.index("constexpr int size = 64;", expanded_start)
    compact_end = ENGINE.index("        const bool walking", compact_start)
    expanded = ENGINE[expanded_start:compact_start]
    compact = ENGINE[compact_start:compact_end]
    assert "constexpr int step = 4;" in expanded
    assert "for (int dz = -radius; dz <= radius; ++dz)" in expanded
    assert "for (int dx = -radius; dx <= radius; ++dx)" in expanded
    assert "for (int row = 0; row < size; ++row)" in compact
    assert "for (int column = 0; column < size; ++column)" in compact
    assert "centerX + column - half, centerZ + row - half" in compact

def test_rust_renderer_uses_vertical_sections_with_cross_section_halos():
    assert "MESH_SECTION_HEIGHT: usize = 16" in RENDER
    assert "MESH_SECTION_HALO_LEN" in RENDER
    assert "minefade_render_build_opaque_mesh_section" in RENDER
    assert "section_mesher_hides_faces_across_vertical_section_boundaries" in RENDER
    assert "kMeshSectionCount" in WORLD
    assert "minefade_render_build_opaque_mesh_section" in WORLD


def test_phase2_renderer_ffi_rejects_world_coordinate_overflow():
    assert "chunk_x.checked_mul(MESH_CHUNK_SIZE as i32).is_none()" in RENDER
    assert "chunk_z.checked_mul(MESH_CHUNK_SIZE as i32).is_none()" in RENDER
    assert "chunk_mesher_ffi_rejects_coordinate_overflow_before_building_vertices" in RENDER
    assert "section_mesher_emits_outward_normals_for_all_six_faces" in RENDER
