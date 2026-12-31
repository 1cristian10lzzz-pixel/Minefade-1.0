from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = (ROOT / "tests/emulator_world_entry_smoke.py").read_text(encoding="utf-8")
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")


def test_emulator_pause_coordinates_use_the_actual_rmlui_button_bounds():
    pause = SMOKE[SMOKE.index("def pause_button_screen_point"):
                   SMOKE.index("def screenshot_dimensions")]
    assert 'HUD pause button bounds: x=' in RML
    assert "pauseButtonBoundsLogged_" in RML
    assert "pause->GetAbsoluteOffset()" in RML
    assert "pause->GetClientWidth()" in RML
    assert "pause->GetClientHeight()" in RML
    assert "screen_x = left + round(x + width * 0.5)" in pause
    assert "screen_y = top + round(y + height * 0.5)" in pause
    assert "app_surface_bounds()" in pause
    assert "topbar_left_dp" not in pause
    assert "topbar_top_dp" not in pause
    assert "landscape_navigation_inset_dp" not in pause




def test_emulator_checks_minimap_open_and_close_by_touching_the_map_itself():
    assert "def minimap_button_screen_point():" in SMOKE
    assert 'HUD touch action dispatched: map-toggle' in SMOKE
    assert 'HUD touch action dispatched: map-close' in SMOKE
    assert 'map_result = verify_minimap_open_and_close()' in SMOKE
    assert 'def world_map_close_button_screen_point():' in SMOKE
    # Touch the actual native RmlUi hit rectangle, not a guessed CSS coordinate.
    assert 'def app_surface_bounds():' in SMOKE
    assert 'left, top, view_width, view_height = app_surface_bounds()' in SMOKE
    assert 'r"HUD world map close bounds: x=' in SMOKE
    assert 'screen_x = left + round(x + width * 0.5)' in SMOKE
    assert 'screen_y = top + round(y + height * 0.5)' in SMOKE
    assert 'Measured map-close center is outside the app window' in SMOKE
    assert 'emulator-minimap-open-screen.png' in SMOKE
    assert 'id="map-open"' not in RML


def test_minimap_uses_a_dark_rmlui_supported_color_and_no_light_override():
    assert 'background: #10171d' in RML
    assert 'minimap->SetProperty("background-color", "#10171d")' in RML
    assert 'background: rgba(16, 23, 29, 0.82)' not in RML

def test_rmlui_touch_hit_test_accepts_actionable_hit_element_itself():
    assert "touchActionByElementId_.find(hitId) != touchActionByElementId_.end()" in RML
    assert "control = hit;" in RML
    assert 'control = hit->Closest("button");' in RML
