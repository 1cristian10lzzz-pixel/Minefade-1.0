from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/emulator_world_entry_smoke.py").read_text(encoding="utf-8")


def test_pause_dialog_content_uses_block_flow_to_prevent_intrinsic_width_collapse():
    start = RML.index("/* Final pause layout fallback")
    pause = RML[start:RML.index("</style>", start)]
    assert "#pause-panel .pause-shell" in pause
    assert "display: block; width: 92%; max-width: 560dp" in pause
    assert "#pause-panel .pause-heading" in pause
    assert "#pause-panel .pause-columns" in pause
    assert "#pause-panel .pause-main-actions" in pause
    assert "display: block; width: 100%; min-width: 100%; box-sizing: border-box" in pause
    assert "display: block; width: 100%; min-width: 100%; box-sizing: border-box;" in pause
    assert "#pause-panel .pause-main-actions button" in pause
    assert "margin: 0dp 0dp 8dp 0dp" in pause


def test_emulator_resume_tap_uses_native_measured_pause_button_bounds():
    assert "HUD pause resume bounds: x=" in SMOKE
    assert "resume_center_x = x + width * 0.5" in SMOKE
    assert "resume_center_y = y + height * 0.5" in SMOKE
    assert "surface_height_dp * 0.07 + 15.0 + 80.0 + 12.0 + 27.0" not in SMOKE
    assert 'wait_for_log_count("HUD action received: resume"' in SMOKE
    assert '"HUD pause state: visible=0 paused=0"' in SMOKE



def test_emulator_pause_waits_for_native_state_markers_after_action_dispatch():
    assert "def wait_for_log_marker(" in SMOKE
    assert '"HUD pause state: visible=1 paused=1", "opening pause"' in SMOKE
    assert '"HUD pause state: visible=0 paused=0", "resuming"' in SMOKE
