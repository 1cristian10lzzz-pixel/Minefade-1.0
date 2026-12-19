#!/usr/bin/env python3
"""Validate stable catalogue IDs and HUD icon bindings."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads(
    (ROOT / "app/src/main/assets/data/minefade_block_catalog.json").read_text(encoding="utf-8")
)
blocks = catalog["blocks"]

assert catalog["count"] == 414
assert len(blocks) == 414
assert [entry["id"] for entry in blocks] == list(range(414))
items = [entry for entry in blocks if entry["kind"] == "item"]
assert len(items) == 72
for item in items:
    assert item["shape"] == "None"
    assert set(item["atlas"]) == {"top", "side", "bottom"}
    assert all(0 <= item["atlas"][face] < catalog["atlas"]["tile_count"]
               for face in ("top", "side", "bottom"))

engine = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
runtime = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
renderer = (ROOT / "app/src/main/cpp/ui/RmlUiOpenGLES.cpp").read_text(encoding="utf-8")

assert "ui_.SetPickupToast(pickupToastText_, static_cast<int>(pickedItemId));" in engine
assert "SetTargetBlock(targetBlockName_, targetBlockProgress_, static_cast<int>(blockId));" in engine
assert "minefade://block/" in runtime
assert "target-icon" in runtime
assert "pickup-icon" in runtime
assert "BuildFallbackBlockIcon" in renderer
assert "generating a procedural icon" in renderer
assert "syntheticItem ? definition->tileTop : definition->tileSide" in renderer
assert 'key.rfind("minefade_", 0u)' in engine
assert "std::array<std::uint16_t, 3> itemTiles" in engine
assert "definition->tileBottom" in engine
assert "for (const std::uint16_t tile : itemTiles)" in engine
assert "std::copy(pixel.begin(), pixel.end()" in engine
