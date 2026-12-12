#!/usr/bin/env python3
"""Regression tests for the real clickable target and world-ready signal."""
from pathlib import Path
import sys
import struct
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
    assert "ready_count > previous_ready_count" in SMOKE
    assert "native_world_ready" in SMOKE
    assert "World ready:" in SMOKE
    assert "Initial mesh upload complete:" in SMOKE
    assert "first_ready_count = world_entry_ready_count()" in SMOKE
    assert "second_ready_count = world_entry_ready_count()" in SMOKE
    assert "def verify_pause_button_round_trip()" in SMOKE
    assert "pause_result = verify_pause_button_round_trip()" in SMOKE
    assert "HUD action received: pause" in SMOKE
    assert "HUD touch action dispatched: pause" in SMOKE
    assert "HUD pause state: visible=1 paused=1" in SMOKE
    assert "HUD pause state: visible=0 paused=0" in SMOKE
    assert "GLES startup vendor=" in SMOKE
    assert "Full world shader compiled and linked" in SMOKE
    assert "Fallback GLES world shader" not in SMOKE


def test_pause_button_screen_point_uses_android_app_window_bounds(monkeypatch):
    # The framebuffer can be 1920px wide while Android exposes a 1794-unit
    # app window. ADB input uses the logical app-window coordinates, not the
    # physical screencap buffer coordinates.
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 8 + struct.pack(">II", 1920, 1080)

    class Screenshot:
        stdout = png

    monkeypatch.setattr(smoke.subprocess, "run", lambda *args, **kwargs: Screenshot())
    monkeypatch.setattr(smoke, "adb", lambda *args, **kwargs: "Physical density: 160")
    root = ET.fromstring('<hierarchy><node bounds="[0,0][1794,1080]"/></hierarchy>')
    monkeypatch.setattr(smoke, "hierarchy", lambda: root)

    assert smoke.pause_button_screen_point() == (1768, 26)
