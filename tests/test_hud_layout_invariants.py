from pathlib import Path

RUNTIME = Path("app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")


def test_full_hud_uses_compact_transparent_map_and_hotbar():
    assert "#minimap {\n  top: 58dp; left: 10dp; width: 92dp; padding: 5dp;" in RUNTIME
    assert "background: #211d1add; border: 1dp #c1a77fbb; border-radius: 8dp;" in RUNTIME
    assert "left: auto; right: auto; width: auto; margin-left: 0dp;" in RUNTIME
    assert "justify-content: flex-start; gap: 3dp; padding: 0dp; background-color: transparent;" in RUNTIME
    assert "#quickbar .slot {\n  flex: 0 0 auto; width: 34dp; min-width: 34dp; height: 38dp;" in RUNTIME


def test_top_navigation_buttons_are_compact_and_keep_action_wiring():
    assert "#topbar button {\n  width: 34dp; min-width: 34dp; height: 34dp; min-height: 34dp;" in RUNTIME
    for binding in (
        'AttachAction("chat", "chat");',
        'AttachAction("map-open", "map-toggle");',
        'AttachAction("inventory", "inventory");',
        'AttachAction("perspective", "perspective");',
        'AttachAction("pause", "pause");',
    ):
        assert binding in RUNTIME


def test_survival_hud_uses_red_health_amber_hunger_and_green_xp():
    assert "#vitals-health-fill { background: #e53946; }" in RUNTIME
    assert "#vitals-hunger-fill { background: #d9a64e; }" in RUNTIME
    assert "#vitals-xp-fill { height: 6dp; background: #79c943; }" in RUNTIME
    assert '<span class="vital-symbol heart-on">♥</span>' in RUNTIME
    assert 'SetProperty("width", std::to_string(healthPercent) + "%")' in RUNTIME
    assert 'SetProperty("width", std::to_string(hungerPercent) + "%")' in RUNTIME
