from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
RML = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
JAVA = (ROOT / "app/src/main/java/com/minefade/nativeengine/MainActivity.java").read_text(encoding="utf-8")


def function_body(source: str, signature: str, next_signature: str) -> str:
    start = source.index(signature)
    end = source.index(next_signature, start)
    return source[start:end]


def test_top_hud_telemetry_contains_only_fps():
    render = function_body(ENGINE, "void Engine::Render()", "void Engine::UpdateTouchMovement()")
    assert 'std::snprintf(status, sizeof(status), "FPS %.0f", fps_);' in render
    assert "VIDA %.0f/20" not in render
    assert "COMIDA %.0f/20" not in render
    assert "F %.1f/%.1fms" not in render


def test_hotbar_slots_have_fixed_width_and_cannot_flex_to_fill_screen():
    responsive = function_body(RML, "void RmlUiRuntime::ApplyResponsiveLayout()", "void RmlUiRuntime::UpdateAndRender()")
    assert 'quickbar->SetProperty("right", "auto")' in responsive
    assert 'quickbar->SetProperty("width", std::to_string(barWidth) + "dp")' in responsive
    assert 'element->SetProperty("flex", "0 0 " + slotValue)' in responsive
    assert 'element->SetProperty("max-width", slotValue)' in responsive
    assert "std::clamp(computedSlotWidth, 16.0f, 34.0f)" in responsive
    assert "#quickbar .slot {\n  flex: 0 0 auto" in RML


def test_survival_vitals_use_health_red_hunger_amber_and_xp_green():
    assert "#vitals-health-fill { background: #e53935; }" in RML
    assert "#vitals-hunger-fill { background: #c58a2c; }" in RML
    assert "#vitals-xp-fill { width: 0%; height: 6dp; background: #43a047;" in RML
    assert 'statusText("♥", 12, 0xffe53935, true)' in JAVA
    assert "fallbackHealthBar = fallbackProgressBar(0xffe53935);" in JAVA
    assert "fallbackHungerBar = fallbackProgressBar(0xffbd8128);" in JAVA
    assert "fallbackXpBar = fallbackProgressBar(0xff43a047);" in JAVA


def test_minimap_moves_above_the_previous_position_and_keeps_world_map_action():
    assert 'minimap->SetProperty("top", bottom ? "auto" : "48dp")' in RML
    assert "#minimap {\n  top: 48dp" in RML
    assert 'AttachAction("map-open", "map-toggle")' in RML
    assert 'AttachAction("world-map-close", "map-close")' in RML


def test_touch_capture_is_owned_until_release_and_actions_are_logged():
    touch = function_body(RML, "bool RmlUiRuntime::Touch(int action", "void RmlUiRuntime::SetVitals")
    assert "mouseCaptured_ = true;" in touch
    assert "mousePointerId_ = pointerId;" in touch
    assert "context_->ProcessMouseButtonDown(0, 0);" in touch
    assert "context_->ProcessMouseButtonUp(0, 0);" in touch
    assert "HUD touch captured: id=%s" in touch
    assert 'HUD click action: %s' in RML
    assert 'AttachAction("pause", "pause")' in RML
    assert 'AttachAction("resume", "resume")' in RML
    assert 'else if (action == "pause")' in ENGINE
    assert 'else if (action == "resume")' in ENGINE


def test_android_fallback_controls_keep_working_actions_and_compact_hotbar():
    assert "private boolean dispatchFallbackOverlayTouch(" in JAVA
    assert "performFallbackClick(state.clickTag)" in JAVA
    assert "if (tag == FALLBACK_TAG_INVENTORY)" in JAVA
    assert "else if (tag == FALLBACK_TAG_PAUSE) showFallbackPauseDialog();" in JAVA
    assert "Math.min(32," in JAVA
    assert 'TextView pause = statusButton("II", false);' in JAVA


def test_pause_action_logs_both_paused_and_resumed_states():
    assert 'ENGINE_LOGI("HUD pause state: visible=%d paused=%d"' in ENGINE
    assert 'else if (action == "pause")' in ENGINE
    assert 'else if (action == "resume")' in ENGINE
