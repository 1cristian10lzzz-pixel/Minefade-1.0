#!/usr/bin/env python3
"""Keep native pause sizing and Android resume smoke-test geometry synchronized."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/emulator_world_entry_smoke.py").read_text(encoding="utf-8")


def test_pause_elements_have_stable_ids_and_numeric_native_widths():
    for element_id in ("pause-shell", "pause-heading", "pause-columns",
                       "pause-main-actions", "pause-side", "resume"):
        assert f'id="{element_id}"' in RML
    assert 'GetElementById("pause-shell")' in RML
    assert '"pause-main-actions"' in RML
    assert '"pause-main-actions"' in RML and 'const char* pauseContentIds[]' in RML
    assert 'SetProperty("min-width", pauseContentWidth)' in RML


def test_pause_smoke_checks_the_real_resume_action_not_a_second_pause_tap():
    assert "HUD pause resume bounds: x=" in SMOKE
    assert "resume_center_x = x + width * 0.5" in SMOKE
    assert "resume_center_y = y + height * 0.5" in SMOKE
    assert "effective_width_dp * 0.5 * density" not in SMOKE
    assert 'wait_for_log_count("HUD action received: resume"' in SMOKE
    assert 'HUD touch action dispatched: resume' in SMOKE
    assert "Second pause-button tap did not resume gameplay" not in SMOKE

def test_pause_dim_never_intercepts_modal_controls():
    dim_rule = RML.split("#pause-panel .pause-dim {", 1)[1].split("}", 1)[0]
    shell_rule = RML.split("#pause-panel .pause-shell {", 1)[1].split("}", 1)[0]
    assert "pointer-events: none;" in dim_rule
    assert "pointer-events: auto;" in shell_rule
    assert 'AttachAction("resume", "resume")' in RML
