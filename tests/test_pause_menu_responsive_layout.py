from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/emulator_world_entry_smoke.py").read_text(encoding="utf-8")


def test_pause_dialog_content_stretches_instead_of_collapsing_to_intrinsic_width():
    pause = RML[RML.index("/* Pause menu redesign"):RML.index("</style>", RML.index("/* Pause menu redesign"))]
    assert "display: flex; flex-direction: column; align-items: stretch; width: 92%; max-width: 560dp" in pause
    assert "#pause-panel .pause-heading" in pause
    assert "display: block; width: 100%; min-width: 0dp; flex: 0 0 auto; align-self: stretch" in pause
    assert "#pause-panel .pause-columns" in pause
    assert "align-items: stretch" in pause
    assert "#pause-panel .pause-main-actions button" in pause
    assert "display: flex; width: 100%; min-width: 0dp" in pause


def test_emulator_resume_tap_tracks_the_full_width_pause_heading_contract():
    assert "heading block=80dp" in SMOKE
    assert "surface_height_dp * 0.07 + 15.0 + 80.0 + 12.0 + 27.0" in SMOKE
    assert 'wait_for_log_count("HUD action received: resume"' in SMOKE
    assert '"HUD pause state: visible=0 paused=0"' in SMOKE
