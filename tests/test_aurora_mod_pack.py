#!/usr/bin/env python3
"""Regression checks for the Aether MFMod and Aurora Boreal shader delivered with 1.1.16."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.mfmod import validate_gameplay_settings, validate_package
from tools.validate_mfshader import parse_shader

PACKAGE = ROOT / "dist" / "Minefade-Aether-Aurora-1.0.0.mfmod"
SHADER = ROOT / "dist" / "Minefade-Aurora-Boreal.mfshader"


class AuroraModPackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.payloads = validate_package(PACKAGE, engine_version="1.1.16")

    def test_package_is_canonical_mfmod_v1_for_current_engine(self):
        self.assertEqual(self.manifest["format"], "MFMod")
        self.assertEqual(self.manifest["format_version"], 1)
        self.assertEqual(self.manifest["id"], "aether_aurora_realms")
        self.assertEqual(self.manifest["api"], {"min": 1, "max": 1})
        self.assertEqual(self.manifest["scope"], "world")

        def version_tuple(value):
            return tuple(int(part) for part in value.split("."))

        current = version_tuple("1.1.16")
        self.assertLessEqual(version_tuple(self.manifest["engine"]["min"]), current)
        self.assertLessEqual(current, version_tuple(self.manifest["engine"]["max"]))
        self.assertFalse(any(name.endswith((".mfmod2", ".mfmod3")) for name in self.payloads))

    def test_all_manifest_hashes_and_rgba_dimensions_match(self):
        self.assertEqual(set(self.manifest["files"]), set(self.payloads))
        for path, payload in self.payloads.items():
            record = self.manifest["files"][path]
            self.assertEqual(len(payload), record["size"], path)
            self.assertEqual(hashlib.sha256(payload).hexdigest(), record["sha256"], path)
            if path.endswith(".rgba"):
                self.assertEqual(len(payload), 16 * 16 * 4, path)

    def test_blocks_items_recipes_biome_structure_and_events_are_linked(self):
        blocks = json.loads(self.payloads["data/blocks.json"])
        items = json.loads(self.payloads["data/items.json"])
        recipes = json.loads(self.payloads["data/recipes.json"])
        biomes = json.loads(self.payloads["data/biomes.json"])
        structures = json.loads(self.payloads["data/structures.json"])
        events = json.loads(self.payloads["data/events.json"])
        block_ids = {entry["id"] for entry in blocks}
        item_ids = {entry["id"] for entry in items}
        self.assertEqual(len(blocks), 5)
        self.assertEqual(len(items), 9)
        self.assertEqual(len(recipes), 7)
        self.assertEqual(len(biomes), 1)
        self.assertEqual(len(structures), 1)
        self.assertEqual(len(events), 2)
        for block in blocks:
            self.assertIn(block["drop"]["id"], item_ids)
            for face in ("top", "side", "bottom"):
                self.assertIn(block["textures"][face], self.payloads)
        for item in items:
            self.assertIn(item["icon"], self.payloads)
        for recipe in recipes:
            self.assertIn(recipe["output"]["id"], item_ids)
            for ingredient in recipe["ingredients"]:
                self.assertTrue(ingredient["id"] in item_ids or ingredient["id"].startswith("minecraft:"))
        for biome in biomes:
            self.assertIn(biome["surface"], block_ids)
            self.assertIn(biome["filler"], block_ids)
        for structure in structures:
            for placement in structure["blocks"]:
                self.assertIn(placement["block"], block_ids)
                x, y, z = placement["pos"]
                self.assertTrue(-7 <= x <= 7 and -64 <= y <= 64 and -7 <= z <= 7)
        for event in events:
            self.assertEqual(event["event"], "block.break")
            self.assertIn(event["block"], block_ids)
            for action in event["actions"]:
                self.assertEqual(action["type"], "drop_item")
                self.assertIn(action["item"], item_ids)

    def test_gameplay_profile_is_valid_and_opt_in(self):
        values = validate_gameplay_settings(
            self.payloads["data/gameplay.mfmod"],
            self.manifest["id"], self.manifest["name"],
        )
        self.assertEqual(values["enabled"], "false")
        self.assertEqual(values["mining.speed"], "1.12")
        self.assertEqual(values["world.entity_cap"], "96")

    def test_shader_profile_is_accepted_by_official_v1_validator(self):
        values = parse_shader(SHADER)
        self.assertEqual(values["id"], "minefade_aurora_boreal")
        self.assertEqual(values["lighting.tone_mapping"], "aces")
        self.assertAlmostEqual(float(values["leaves.strength"]), 0.075)
        self.assertAlmostEqual(float(values["lighting.exposure"]), 1.10)


if __name__ == "__main__":
    unittest.main()
