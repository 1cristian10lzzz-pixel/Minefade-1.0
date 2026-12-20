#!/usr/bin/env python3
"""Source-level regression checks for Android startup recovery and phase-2 navigation."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "app/src/main/java/com/minefade/nativeengine/MainActivity.java").read_text(encoding="utf-8")
SURFACE = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeSurfaceView.java").read_text(encoding="utf-8")
BRIDGE = (ROOT / "app/src/main/java/com/minefade/nativeengine/NativeBridge.java").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
HOME = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeHomeScreen.java").read_text(encoding="utf-8")
SMOKE = (ROOT / "tools/android-emulator-smoke.sh").read_text(encoding="utf-8")


def test_rmlui_failure_does_not_abort_a_valid_world():
    start = ENGINE.index("if (!ui_.Initialise(")
    ready = ENGINE.index("ready_ = true;", start)
    recovery = ENGINE[start:ready]
    assert "El HUD RmlUi no está disponible" in recovery
    assert "return failInitialisation" not in recovery
    assert "ready_ = true;" in ENGINE[ready:ready + 40]


def test_android_emergency_controls_and_selected_world_retry_are_connected():
    assert "private WorldManager.WorldInfo requestedWorld;" in MAIN
    assert "requestedWorld = world;" in MAIN
    assert "startGame(requestedMultiplayer, requestedPlayerSlot, requestedWorld)" in MAIN
    assert "showFallbackTouchControls();" in MAIN
    assert "dispatchFallbackWorldTouch" in MAIN
    assert "overlay.setOnTouchListener" in MAIN
    assert "nativeFallbackAction" in SURFACE
    assert "nativeIsUiReady" in SURFACE
    assert "nativeFallbackAction" in BRIDGE


def test_joystick_hit_box_is_shared_when_rmlui_is_unavailable():
    helper = RML.index("bool RmlUiRuntime::IsInMovementPad")
    touch = ENGINE.index("void Engine::Touch(int action")
    update = ENGINE.index("void Engine::HandleUiAction", touch)
    method = ENGINE[touch:update]
    movement = method.index("if (ui_.MovementVectorAt(x, y, moveX, moveY))")
    # Death-screen touches are handled first so movement cannot resume while
    # dead; in the normal gameplay path movement still precedes the UI fallback.
    ui_touch = method.index("ui_.Touch(action, pointerId, x, y)", movement)
    assert helper >= 0
    assert movement < ui_touch
    assert "state.movementPad = true;" in method
    assert "UpdateTouchMovement();" in method
    # RmlUi owns only the virtual mouse pointer; the engine keeps the shared
    # movement hit-test even when the RmlUi context cannot be initialized.
    rml_touch = RML.index("bool RmlUiRuntime::Touch(int action, int pointerId")
    rml_update = RML.index("void RmlUiRuntime::UpdateAndRender()", rml_touch)
    assert "mousePointerId_ >= 0 && mousePointerId_ != pointerId" in RML[rml_touch:rml_update]


def test_phase_two_navigation_and_layout_regressions():
    assert "LinearLayout moduleRail = column();" in HOME
    assert "moduleScroll.addView(moduleRail" in HOME
    assert "pageHeader.addView(search" in HOME
    assert "pageHeader.addView(importButton" in HOME
    assert "for (int col = 0; col < 2; col++)" in HOME
    assert "SERVIDORES PÚBLICOS" not in HOME



def test_save_exit_never_leaves_when_the_world_save_fails():
    save_actions = ENGINE[ENGINE.index('} else if (action == "save")'):
                          ENGINE.index('} else if (action == "jump")')]
    assert 'if (SaveWorld())' in save_actions
    failure = save_actions[save_actions.index('} else if (action == "save-exit")'):]
    assert failure.index('if (SaveWorld())') < failure.index('exitRequested_.store')
    assert 'Permaneces en la partida' in failure
    assert 'ui_.SetPanelVisible("pause-panel", true);' in failure


def test_android_fallback_save_exit_uses_the_same_failure_contract():
    fallback = ENGINE[ENGINE.index("void Engine::FallbackAction"):
                      ENGINE.index("void Engine::SetLastInitError")]
    save_case = fallback[fallback.index("case 5:"):fallback.index("case 10:")]
    assert save_case.index('if (SaveWorld())') < save_case.index('exitRequested_.store')
    assert 'Permaneces en la partida' in save_case

if __name__ == "__main__":
    test_rmlui_failure_does_not_abort_a_valid_world()
    test_android_emergency_controls_and_selected_world_retry_are_connected()
    test_joystick_hit_box_is_shared_when_rmlui_is_unavailable()
    test_phase_two_navigation_and_layout_regressions()
    test_save_exit_never_leaves_when_the_world_save_fails()
    test_android_fallback_save_exit_uses_the_same_failure_contract()
    print("Minefade Android startup recovery and phase-2 UI checks passed.")


def test_emulator_smoke_launches_asynchronously_and_always_captures_diagnostics():
    workflow = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
    assert "script: bash tools/android-emulator-smoke.sh" in workflow
    assert "timeout 20s adb shell am start -n com.minefade.nativeengine/.MainActivity" in SMOKE
    assert "am start -W" not in workflow
    assert "for attempt in $(seq 1 30)" in SMOKE
    assert "trap capture_diagnostics EXIT" in SMOKE
    assert "capture_diagnostics" in SMOKE
    assert "sleep 15" in SMOKE
    assert "adb logcat -b all -d -t 12000 > dist/emulator-logcat.txt" in SMOKE
    assert "adb logcat -b crash -d > dist/emulator-crash-buffer.txt" in SMOKE
    assert "adb shell dumpsys activity activities > dist/emulator-activities.txt" in SMOKE
    assert "adb shell dumpsys meminfo com.minefade.nativeengine > dist/emulator-meminfo.txt" in SMOKE
    assert "adb shell dumpsys window windows > dist/emulator-windows.txt" in SMOKE
    assert "ResumedActivity: ActivityRecord.*com.minefade.nativeengine/.MainActivity" in SMOKE
    assert "topResumedActivity=ActivityRecord.*com.minefade.nativeengine/.MainActivity" in SMOKE
    assert "pidof -s com.minefade.nativeengine" not in SMOKE
    assert "Upload emulator diagnostics" in workflow
    assert "if: always()" in workflow


def test_optional_audio_initialization_is_deferred_until_after_home_is_shown():
    on_create = MAIN[MAIN.index("protected void onCreate"):MAIN.index("private void applyImmersiveMode")]
    assert "new SoundEffects(this)" not in on_create
    assert "showHome();" in on_create
    assert "root.postDelayed(() -> ensureSoundEffects(), 350L);" in on_create

    start = MAIN.index("private SoundEffects ensureSoundEffects()")
    end = MAIN.index("private void startGame()", start)
    helper_and_menu = MAIN[start:end]
    assert "new SoundEffects(getApplicationContext())" in helper_and_menu
    assert "catch (RuntimeException error)" in helper_and_menu
    assert "SoundEffects effects = ensureSoundEffects();" in helper_and_menu
    assert "effects.playMenuClick();" in helper_and_menu

    game_start = MAIN.index("private void startGame(boolean multiplayer, int playerSlot, WorldManager.WorldInfo world)")
    game_end = MAIN.index("private void showFallbackTouchControls()", game_start)
    game_flow = MAIN[game_start:game_end]
    assert "SoundEffects effects = ensureSoundEffects();" in game_flow
    assert "new MinefadeSurfaceView(this, effects," in game_flow


def test_android_artifact_versions_match_gradle_configuration():
    gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
    validation = (ROOT / ".github/workflows/apk-installable.yml").read_text(encoding="utf-8")
    release = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
    assert "versionCode = 56" in gradle
    assert 'versionName = "1.1.5"' in gradle
    for workflow in (validation, release):
        assert "versionCode='56'" in workflow
        assert "versionName='1.1.5'" in workflow
        assert "Minefade-1.1.5" in workflow
    assert "versionCode: 56" in release
