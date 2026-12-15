from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")


def hud_document():
    start = RML.index('constexpr char kHudDocument[] = R"RML(')
    end = RML.index(')RML";', start)
    return RML[start:end]


def test_minimap_is_the_map_button_and_old_separate_button_is_removed():
    markup = hud_document()
    assert '<button id="minimap" type="button"' in markup
    assert 'id="map-open"' not in RML
    assert 'AttachAction("minimap", "map-toggle")' in RML
    assert 'AttachAction("map-open", "map-toggle")' not in RML


def test_minimap_covers_32_by_32_world_blocks():
    assert "constexpr int kMinimapSide = 32;" in ENGINE
    assert "constexpr int kMinimapHalf = kMinimapSide / 2;" in ENGINE
    assert "row < kMinimapSide" in ENGINE
    assert "column < kMinimapSide" in ENGINE
    assert "centerX + dx, centerZ + dz" in ENGINE
    assert "mapMarkup.reserve(static_cast<std::size_t>(kMinimapSide * kMinimapSide)" in ENGINE


def test_minimap_has_transparent_dark_panel_and_fixed_top_right_position():
    markup = hud_document()
    css = markup[markup.rfind("/* Phase 1: compact, touchable minimap"):]
    assert "right: 10dp; left: auto" in css
    assert "rgba(18, 24, 29, 0.78)" in css
    assert "background: transparent" in css
    assert "2.5dp" in css


# Melee combat is intentionally triggered by touching the world, not a dedicated HUD button.
def test_attack_remains_screen_tap_action_without_extra_button():
    markup = hud_document()
    assert 'id="attack"' not in markup
    assert 'action == "attack"' in ENGINE


def test_all_primary_gameplay_buttons_keep_native_action_routes():
    for element_id, action in (
        ("chat", "chat"), ("inventory", "inventory"), ("perspective", "perspective"),
        ("pause", "pause"), ("jump", "jump"), ("crouch", "crouch"),
        ("attack", "attack"), ("resume", "resume"), ("save", "save"),
        ("save-exit", "save-exit"), ("world-map-close", "map-close"),
    ):
        assert f'AttachAction("{element_id}", "{action}")' in RML
