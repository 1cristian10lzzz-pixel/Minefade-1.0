#!/usr/bin/env python3
"""Regression tests for the real clickable target and world-ready signal."""
from pathlib import Path
import struct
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
    assert "wait_for_log_marker(" in SMOKE
    assert "opening pause" in SMOKE and "resuming" in SMOKE
    assert "GLES startup vendor=" in SMOKE
    assert "Full world shader compiled and linked" in SMOKE
    assert "Fallback GLES world shader" not in SMOKE


def test_pause_button_point_uses_actual_rmlui_bounds_and_surface_origin(monkeypatch):
    monkeypatch.setattr(smoke, "app_surface_bounds", lambda: (10, 63, 1794, 1017))
    log = (
        "I MinefadeRmlUi: HUD pause button bounds: "
        "x=1600.0 y=16.0 width=32.0 height=30.0"
    )
    monkeypatch.setattr(smoke, "adb", lambda *args, **kwargs: log)
    assert smoke.pause_button_screen_point() == (1626, 94)


def test_pause_button_point_requires_native_measured_bounds_not_estimated_topbar_layout():
    function = SMOKE[SMOKE.index("def pause_button_screen_point"):
                     SMOKE.index("def screenshot_dimensions")]
    assert "HUD pause button bounds:" in SMOKE
    assert "app_surface_bounds()" in function
    assert "minimap_button_screen_point()" not in function
    assert "topbar_left_dp" not in function
    assert "topbar_top_dp" not in function


def test_pause_resume_button_screen_point_uses_native_measured_bounds(monkeypatch):
    monkeypatch.setattr(smoke, "app_surface_bounds", lambda: (0, 63, 1794, 1017))
    log = (
        "I MinefadeRmlUi: HUD pause resume bounds: "
        "x=250.9 y=385.2 width=1381.2 height=131.8"
    )
    monkeypatch.setattr(smoke, "adb", lambda *args, **kwargs: log)
    assert smoke.pause_resume_button_screen_point() == (942, 514)


def test_world_map_close_button_screen_point_uses_native_measured_bounds(monkeypatch):
    monkeypatch.setattr(smoke, "app_surface_bounds", lambda: (10, 63, 1794, 1017))
    log = (
        "I MinefadeRmlUi: HUD world map close bounds: "
        "x=700.0 y=750.0 width=150.0 height=60.0"
    )
    monkeypatch.setattr(smoke, "adb", lambda *args, **kwargs: log)
    assert smoke.world_map_close_button_screen_point() == (785, 843)

def test_surface_bounds_include_the_native_view_origin_for_landscape_insets(monkeypatch):
    root = ET.fromstring(
        '<hierarchy><node class="android.widget.FrameLayout" bounds="[0,0][1920,1080]">'
        '<node class="android.view.View" content-desc="Minefade: partida lista" '
        'bounds="[0,63][1794,1080]"/></node></hierarchy>'
    )
    monkeypatch.setattr(smoke, "hierarchy", lambda: root)
    assert smoke.app_surface_bounds() == (0, 63, 1794, 1017)


def test_previous_exit_diagnostic_is_preserved_and_closed_with_localized_action(
        monkeypatch, tmp_path):
    diagnostic = [
        "Diagnóstico del cierre anterior",
        "Motivo Android: 5 | Código de salida: 0",
        "Traza nativa de ejemplo",
        "COPIAR",
        "CERRAR",
    ]
    snapshots = iter((diagnostic, ["JUGAR", "MUNDOS"]))
    monkeypatch.setattr(smoke, "ROOT", tmp_path)
    monkeypatch.setattr(smoke, "labels_now", lambda: next(snapshots))
    taps = []
    monkeypatch.setattr(
        smoke, "tap_text",
        lambda target, timeout=90: taps.append((target, timeout)),
    )

    assert smoke.dismiss_previous_exit_diagnostic(timeout=8) is True
    assert taps == [("CERRAR", 8)]
    saved = (tmp_path / "emulator-previous-exit-diagnostic.txt").read_text(
        encoding="utf-8"
    )
    assert "Diagnóstico del cierre anterior" in saved
    assert "Traza nativa de ejemplo" in saved


def test_smoke_does_not_tap_when_there_is_no_previous_exit_dialog(monkeypatch):
    monkeypatch.setattr(smoke, "labels_now", lambda: ["JUGAR", "MUNDOS"])
    monkeypatch.setattr(
        smoke, "tap_text",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("unexpected tap")),
    )
    assert smoke.dismiss_previous_exit_diagnostic() is False


def test_smoke_uses_current_localized_diagnostic_not_stale_english_selector():
    assert 'dismiss_previous_exit_diagnostic(timeout=8)' in SMOKE
    assert 'tap_text("Got it", timeout=8)' not in SMOKE
    assert "emulator-previous-exit-diagnostic.txt" in SMOKE

def test_android_immersive_tutorial_is_dismissed_before_home_menu_taps(
        monkeypatch):
    snapshots = iter((
        ["Viewing full screen", "To exit, swipe down from the top.", "Got it"],
        ["JUGAR", "AVATAR", "AJUSTES"],
    ))
    monkeypatch.setattr(smoke, "labels_now", lambda: next(snapshots))
    taps = []
    monkeypatch.setattr(smoke, "tap_text", lambda target, timeout=90: taps.append((target, timeout)))

    assert smoke.dismiss_immersive_mode_tutorial(timeout=8) is True
    assert taps == [("Got it", 8)]


def test_android_immersive_tutorial_is_noop_when_not_visible(monkeypatch):
    monkeypatch.setattr(smoke, "labels_now", lambda: ["JUGAR", "AVATAR"])
    monkeypatch.setattr(
        smoke, "tap_text",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("unexpected tap")),
    )
    assert smoke.dismiss_immersive_mode_tutorial() is False



def test_pause_state_wait_handles_action_and_state_logs_in_separate_reads(monkeypatch):
    snapshots = iter((
        "HUD action received: pause",
        "HUD pause state: visible=1 paused=1",
    ))
    monkeypatch.setattr(smoke, "adb", lambda *args, **kwargs: next(snapshots))
    monkeypatch.setattr(smoke.time, "sleep", lambda _seconds: None)
    result = smoke.wait_for_log_marker(
        "HUD pause state: visible=1 paused=1", "opening pause", timeout=2
    )
    assert "HUD pause state: visible=1 paused=1" in result
