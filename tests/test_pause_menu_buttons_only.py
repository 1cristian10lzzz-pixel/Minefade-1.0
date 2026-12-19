#!/usr/bin/env python3
"""Keep both the primary and safe-mode pause overlays free of descriptive copy."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")

pause_panels = re.findall(
    r'<div id="pause-panel" class="panel">(.*?)</div>(?=\s*<div id="(?:mod-ui-panel|starter-chest-panel|death-panel))',
    source,
    re.DOTALL,
)
assert len(pause_panels) == 2

primary, safe_mode = pause_panels
for action_id in ("resume", "pause-settings", "mod-ui-open", "save-exit"):
    assert f'id="{action_id}"' in primary

for unwanted in (
    "pause-heading", "pause-kicker", "pause-title", "pause-subtitle",
    "pause-button-note", "pause-side", "pause-info-card",
    "Partida en pausa", "El mundo está detenido", "MINEFADE · MENÚ DEL JUEGO",
):
    assert unwanted not in primary
    assert unwanted not in safe_mode

assert primary.count("<button ") == 4
assert safe_mode.count("<button ") == 2
assert 'id="resume"' in safe_mode
assert 'id="save-exit"' in safe_mode
assert "flex-wrap: wrap" in source
assert "#pause-panel .pause-main-actions button" in source
