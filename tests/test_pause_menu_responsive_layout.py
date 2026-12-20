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


def test_emulator_resume_tap_tracks_the_full_width_pause_heading_contract():
    assert "heading block=80dp" in SMOKE
    assert "surface_height_dp * 0.07 + 15.0 + 80.0 + 12.0 + 27.0" in SMOKE
    assert 'wait_for_log_count("HUD action received: resume"' in SMOKE
    assert '"HUD pause state: visible=0 paused=0"' in SMOKE



def test_pause_modal_uses_explicit_density_aware_widths_for_all_actions():
    assert 'id="pause-shell" class="pause-shell"' in RML
    assert 'id="pause-heading" class="pause-heading"' in RML
    assert 'id="pause-columns" class="pause-columns"' in RML
    assert 'id="pause-main-actions" class="pause-main-actions"' in RML
    assert 'id="pause-side" class="pause-side"' in RML
    assert "const float pauseShellWidthDp = std::min(" in RML
    assert "const float pauseContentWidthDp = std::max(186.0f, pauseShellWidthDp - 34.0f);" in RML
    assert 'pauseShell->SetProperty("width", std::to_string(pauseShellWidthDp) + "dp");' in RML
    assert 'pauseShell->SetProperty("left", std::to_string(pauseShellLeftDp) + "dp");' in RML
    assert 'setPauseBlockWidth(document_->GetElementById("pause-heading"));' in RML
    assert 'setPauseBlockWidth(document_->GetElementById("pause-main-actions"));' in RML
    assert 'setPauseBlockWidth(action);' in RML
    for action in ("resume", "pause-settings", "hud-layout-open", "mod-ui-open", "save-exit"):
        assert f'"{action}"' in RML



def test_pause_heading_buttons_and_side_cards_are_sized_from_the_same_content_width():
    assert 'id="pause-progress-card" class="pause-info-card"' in RML
    assert 'id="pause-controls-card" class="pause-info-card"' in RML
    assert 'id="pause-resume-title" class="pause-button-title"' in RML
    assert 'id="pause-resume-note" class="pause-button-note"' in RML
    assert "const char* pauseInfoIds[]" in RML
    assert "const char* pauseTextIds[]" in RML
    assert 'setPauseBlockWidth(document_->GetElementById(id));' in RML
    assert "const float pauseShellHeightDp = std::max(180.0f, surfaceHeightDp * 0.86f);" in RML
