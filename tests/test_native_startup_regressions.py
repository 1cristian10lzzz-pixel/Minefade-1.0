from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RMLUI = ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp"


def test_rmlui_initialization_log_has_no_unmatched_format_placeholder():
    source = RMLUI.read_text(encoding="utf-8")
    expected = (
        '__android_log_print(ANDROID_LOG_INFO, kTag, '
        '"RmlUi %s initialised with OpenGL ES backend", '
        'Rml::GetVersion().c_str());'
    )
    assert expected in source
    assert "RmlUi %s initialised with OpenGL ES backend%s" not in source
