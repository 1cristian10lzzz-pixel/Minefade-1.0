#!/usr/bin/env python3
"""Guard the atlas refinement pass and existing world/catalogue identity."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
engine = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
catalog = json.loads(
    (ROOT / "app/src/main/assets/data/minefade_block_catalog.json").read_text(encoding="utf-8")
)
header = (ROOT / "app/src/main/cpp/blocks/BlockRegistry.h").read_text(encoding="utf-8")
world = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")

assert engine.count("ApplyTextureRefinements(correctedAtlas, atlasWidth, atlasHeight);") == 2
assert "correctedAtlas.assign(atlasPixels, atlasPixels + kBlockAtlasByteCount);" in engine
for material in ("grass", "dirt", "stone", "cobblestone", "sand", "gravel", "planks", "log"):
    assert 'paintMaterial(BlockId::' in engine
    assert f'"{material}"' in engine

# This is an in-memory visual pass: the canonical block catalogue and IDs stay unchanged.
assert catalog["count"] == 414
assert [entry["id"] for entry in catalog["blocks"]] == list(range(414))
for signature in ("MFVOX001", "MFVOX002", "MFVOX003", "MFVOX004"):
    assert signature in world

assert re.search(r"enum class BlockId", header)
