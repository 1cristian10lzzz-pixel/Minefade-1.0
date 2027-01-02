from pathlib import Path
import hashlib
import json
import zipfile

from tools.mfmod import validate_package
from tools.validate_mfshader import parse_shader

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "dist/Minefade-Aether-Aurora-1.1.0.mfmod"
SHADER = ROOT / "dist/Minefade-Aurora-Boreal-1.1.0.mfshader"
NS = "aether_aurora_realms:"


def test_aether_package_passes_canonical_mfmod_v1_for_117():
    manifest, payloads = validate_package(PACKAGE, engine_version="1.1.17")
    assert manifest["id"] == "aether_aurora_realms"
    assert manifest["engine"] == {"min": "1.1.17", "max": "1.1.17"}
    assert manifest["api"] == {"min": 1, "max": 1}
    assert len(payloads) == 36
    assert sum(path.endswith(".rgba") for path in payloads) == 29


def test_aether_content_uses_exact_manifest_namespace_and_resolves_references():
    manifest, payloads = validate_package(PACKAGE, engine_version="1.1.17")
    blocks = json.loads(payloads["data/blocks.json"])
    items = json.loads(payloads["data/items.json"])
    recipes = json.loads(payloads["data/recipes.json"])
    biomes = json.loads(payloads["data/biomes.json"])
    structures = json.loads(payloads["data/structures.json"])
    events = json.loads(payloads["data/events.json"])
    block_ids = {item["id"] for item in blocks}
    item_ids = {item["id"] for item in items}
    for group in (blocks, items, recipes, biomes, structures, events):
        assert all(entry["id"].startswith(NS) for entry in group)
    assert len(blocks) == 7 and len(items) == 12 and len(recipes) == 10
    assert len(biomes) == 2 and len(structures) == 2 and len(events) == 4
    for block in blocks:
        drop = block["drop"]
        assert (drop["id"] if isinstance(drop, dict) else drop) in item_ids
        for face in ("top", "side", "bottom"):
            assert block["textures"][face] in payloads
    for item in items:
        assert item["icon"] in payloads
    for recipe in recipes:
        assert recipe["output"]["id"] in item_ids
        for ingredient in recipe["ingredients"]:
            assert ingredient["id"] in item_ids or ingredient["id"].startswith(("minecraft:", "minefade:"))
    for biome in biomes:
        assert biome["surface"] in block_ids and biome["filler"] in block_ids
    for structure in structures:
        for placement in structure["blocks"]:
            assert placement["block"] in block_ids
    for event in events:
        assert event["block"] in block_ids
        for action in event["actions"]:
            assert action["item"] in item_ids


def test_manifest_file_index_and_rgba_payload_hashes_are_exact():
    manifest, payloads = validate_package(PACKAGE, engine_version="1.1.17")
    assert set(manifest["files"]) == set(payloads)
    for name, data in payloads.items():
        entry = manifest["files"][name]
        assert entry["size"] == len(data)
        assert entry["sha256"] == hashlib.sha256(data).hexdigest()
        if name.endswith(".rgba"):
            assert len(data) == 16 * 16 * 4


def test_shader_profile_passes_canonical_v1_validator():
    values = parse_shader(SHADER)
    assert values["id"] == "minefade_aurora_boreal"
    assert values["lighting.tone_mapping"] == "aces"
    assert float(values["leaves.strength"]) == 0.10
    assert float(values["lighting.exposure"]) == 1.18
