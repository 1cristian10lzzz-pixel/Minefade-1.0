from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_minimap_uses_bounded_32_block_grid_and_lower_update_rate():
    engine = read("app/src/main/cpp/engine/Engine.cpp")
    assert "for (int dz = -2; dz <= 2; ++dz)" in engine
    assert "for (int dx = -2; dx <= 2; ++dx)" in engine
    assert "centerX + dx * 8" in engine
    assert "centerZ + dz * 8" in engine
    assert "mapMarkup.reserve(5u * 5u * 40u)" in engine
    assert "minimapAccumulator_ >= 1.5f" in engine
    assert r'mapMarkup += "<div class=\\"map-tile map-player\\">▲</div>";' in engine
    assert r'mapMarkup += "\\"></div>";' in engine


def test_minimap_preference_is_connected_from_settings_to_native_engine():
    settings = read("app/src/main/java/com/minefade/nativeengine/MinefadeHomeScreen.java")
    surface = read("app/src/main/java/com/minefade/nativeengine/MinefadeSurfaceView.java")
    bridge = read("app/src/main/java/com/minefade/nativeengine/NativeBridge.java")
    jni = read("app/src/main/cpp/NativeEngine.cpp")
    engine_header = read("app/src/main/cpp/engine/Engine.h")
    engine = read("app/src/main/cpp/engine/Engine.cpp")
    assert '"minimap_enabled", true' in settings
    assert 'getBoolean("minimap_enabled", true)' in surface
    assert "nativeSetMinimapEnabled(boolean enabled)" in bridge
    assert "NativeBridge_nativeSetMinimapEnabled" in jni
    assert "SetMinimapEnabled(bool enabled)" in engine_header
    assert "pendingMinimapEnabled_ = enabled" in engine


def test_minimap_is_suppressed_for_modal_panels_and_has_no_light_panel():
    ui = read("app/src/main/cpp/ui/RmlUiRuntime.cpp")
    header = read("app/src/main/cpp/ui/RmlUiRuntime.h")
    assert "modalPanelVisible_" in header
    assert "UpdateMinimapVisibility();" in ui
    assert 'id == "inventory-panel"' in ui
    assert 'id == "crafting-panel"' in ui
    assert 'id == "pause-panel"' in ui
    assert "#minimap { background: #101923d8" in ui
    assert "#minimap-grid { background: #0d1722cc" in ui
    assert "background: #e5d4b8f2" not in ui
    assert ".map-tile { width: 16dp; height: 16dp;" in ui


def test_grass_texture_faces_use_distinct_vanilla_atlas_tiles():
    registry = read("app/src/main/cpp/blocks/BlockRegistry.cpp")
    mesher = read("app/src/main/cpp/world/VoxelWorld.cpp")
    catalog = read("app/src/main/assets/data/minefade_block_catalog.json")
    assert '"grass_top", "grass_side", "grass_bottom", 6, 7, 8' in registry
    assert 'if (face == 2) return def.tileTop;' in mesher
    assert 'if (face == 3) return def.tileBottom;' in mesher
    assert 'return def.tileSide;' in mesher
    assert '"top": "grass_top"' in catalog
    assert '"side": "grass_side"' in catalog
    assert '"bottom": "grass_bottom"' in catalog
