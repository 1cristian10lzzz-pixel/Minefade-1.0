#!/usr/bin/env python3
"""Keep the in-game pause overlay compact and action-only."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")

start = source.index('<div id="pause-panel" class="panel">')
end = source.index('<div id="mod-ui-panel"', start)
pause_markup = source[start:end]

for action_id in ("resume", "pause-settings", "mod-ui-open", "save-exit"):
    assert f'id="{action_id}"' in pause_markup

for unwanted in (
    "pause-heading", "pause-kicker", "pause-title", "pause-subtitle",
    "pause-button-note", "pause-side", "pause-info-card",
    "Partida en pausa", "El mundo está detenido", "MINEFADE · MENÚ DEL JUEGO",
):
    assert unwanted not in pause_markup

assert pause_markup.count("<button ") == 4
assert "flex-wrap: wrap" in source
assert "#pause-panel .pause-main-actions button" in source
