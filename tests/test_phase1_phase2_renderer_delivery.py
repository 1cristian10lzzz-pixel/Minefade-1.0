from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CPP = ROOT / "app/src/main/cpp"
RENDER = (ROOT / "rust-core/src/render.rs").read_text(encoding="utf-8")
LIB = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
ABI = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
WORLD = (CPP / "world/VoxelWorld.cpp").read_text(encoding="utf-8")
ENGINE = (CPP / "engine/Engine.cpp").read_text(encoding="utf-8")
HUD = (CPP / "ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")


def test_phase1_minimap_is_32_contiguous_blocks_and_uses_its_own_touch_target():
    assert "constexpr int radius = 16;" in ENGINE
    assert "constexpr int step = 1;" in ENGINE
    assert "constexpr int size = 32;" in ENGINE
    assert "minimapSnapshot_.assign(32u * 32u, '.');" in ENGINE
    assert '<button id="minimap" type="button"' in HUD
    assert 'id="map-open"' not in HUD
    assert 'AttachAction("minimap", "map-toggle")' in HUD
    assert 'AttachAction("map-open", "map-toggle")' not in HUD


def test_phase1_minimap_is_dark_and_anchored_to_top_right():
    assert "right: 10dp; left: auto" in HUD
    assert "rgba(16, 23, 29, 0.82)" in HUD
    assert "#minimap-grid" in HUD and "background: transparent" in HUD
    assert "2.3dp" in HUD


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
    assert "pub fn mesh_revisions_match(captured: &[u64; 5], current: &[u64; 5]) -> bool" in RENDER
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
