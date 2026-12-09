#!/usr/bin/env python3
"""Compatibility tests: the historical MFMod v2 tool now writes canonical v1."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.mfmod2 import create_package, validate_package


VALID_MOD = (
    "id=phase_three_test\n"
    "name=Phase Three Test\n"
    "version=1.0\n"
    "enabled=false\n"
    "player.speed=1.1\n"
)


class LegacyToolCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.gameplay = self.root / "gameplay.mfmod"
        self.gameplay.write_text(VALID_MOD, encoding="utf-8")
        self.package = self.root / "test.mfmod"

    def tearDown(self):
        self.temp.cleanup()

    def create_valid(self):
        return create_package(self.gameplay, self.package, "1.2.0", "1.0.0", "1.0.99")

    def test_legacy_creator_emits_only_canonical_v1(self):
        result = self.create_valid()
        self.assertEqual(result["format"], "MFMod")
        self.assertEqual(result["format_version"], 1)
        self.assertEqual(result["engine_min"], "1.0.0")
        self.assertEqual(result["engine_max"], "1.0.99")
        self.assertEqual(validate_package(self.package)["id"], "phase_three_test")
        with zipfile.ZipFile(self.package, "r") as archive:
            manifest = json.loads(archive.read("manifest.json"))
        self.assertEqual(manifest["format"], "MFMod")
        self.assertEqual(manifest["format_version"], 1)
        self.assertEqual(manifest["api"], {"min": 1, "max": 1})

    def test_changed_gameplay_payload_fails_sha256(self):
        self.create_valid()
        with zipfile.ZipFile(self.package, "r") as source:
            entries = {item.filename: source.read(item.filename)
                       for item in source.infolist() if not item.is_dir()}
        entries["data/gameplay.mfmod"] = VALID_MOD.replace(
            "player.speed=1.1", "player.speed=1.2").encode("utf-8")
        with zipfile.ZipFile(self.package, "w", compression=zipfile.ZIP_DEFLATED) as target:
            for name, payload in entries.items():
                target.writestr(name, payload)
        with self.assertRaisesRegex(ValueError, "hash o tamaño no coincide"):
            validate_package(self.package)

    def test_zip_slip_path_is_rejected(self):
        self.create_valid()
        with zipfile.ZipFile(self.package, "a", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("../outside.mfmod", "enabled=true")
        with self.assertRaisesRegex(ValueError, "ruta o tipo"):
            validate_package(self.package)

    def test_executable_or_unknown_resource_is_rejected(self):
        self.create_valid()
        with zipfile.ZipFile(self.package, "a", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("payload.so", "native")
        with self.assertRaisesRegex(ValueError, "ruta o tipo"):
            validate_package(self.package)

    def test_enabled_gameplay_settings_cannot_be_packaged(self):
        self.gameplay.write_text(VALID_MOD.replace("enabled=false", "enabled=true"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "desactivados"):
            create_package(self.gameplay, self.package, "1.0.0", "1.0.0", "1.0.99")

    def test_engine_version_must_be_within_manifest_range(self):
        self.create_valid()
        with self.assertRaisesRegex(ValueError, "fuera del rango"):
            validate_package(self.package, "3.0.0")

    def test_v2_extension_is_not_used_for_new_packages(self):
        old_extension = self.root / "test.mfmod2"
        with self.assertRaisesRegex(ValueError, "deben terminar en .mfmod"):
            create_package(self.gameplay, old_extension, "1.0.0", "1.0.0", "1.0.99")


if __name__ == "__main__":
    unittest.main()
