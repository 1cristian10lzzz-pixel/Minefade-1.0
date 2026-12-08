#!/usr/bin/env python3
"""Regression tests for the real clickable target and world-ready signal."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import emulator_world_entry_smoke as smoke  # noqa: E402

MAIN = (ROOT / "app/src/main/java/com/minefade/nativeengine/MainActivity.java").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/emulator_world_entry_smoke.py").read_text(encoding="utf-8")


def test_home_button_text_resolves_to_its_clickable_parent():
    root = ET.fromstring(
        '<hierarchy><node class="android.widget.FrameLayout" clickable="true" '
        'bounds="[10,10][110,50]"><node class="android.widget.TextView" '
        'text="JUGAR" clickable="false" bounds="[200,200][260,230]"/>'
        '</node></hierarchy>'
    )
    assert smoke.clickable_target_center(root, "JUGAR") == (60, 30)


def test_accessibility_hierarchy_exposes_world_ready_and_error_states():
    assert 'setContentDescription("Minefade: partida lista")' in MAIN
    assert 'setContentDescription("Minefade: error al cargar la partida")' in MAIN
    assert 'Log.i("MinefadeWorldEntry", "WORLD_ENTRY_READY")' in MAIN
    assert smoke.GAMEPLAY_READY == "Minefade: partida lista"
    assert "if GAMEPLAY_READY in labels and not loading:" in SMOKE
    assert "WORLD_ENTRY_READY" in SMOKE
    assert "GLES startup vendor=" in SMOKE
    assert "Full world shader compiled and linked" in SMOKE
    assert "Fallback GLES world shader" not in SMOKE
