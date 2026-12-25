from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "mfmod_v1"


def test_adventure_examples_are_canonical_v1_packages_with_matching_hashes():
    packages = sorted(path for path in EXAMPLES.iterdir() if path.is_dir())
    assert len(packages) >= 2
    for package in packages:
        manifest = json.loads((package / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["format"] == "MFMod"
        assert manifest["format_version"] == 1
        assert manifest["engine"]["min"] == "1.1.9"
        assert manifest["api"] == {"min": 1, "max": 1}
        assert manifest["modules"] == [{"type": "data", "path": "data/"}]
        for relative, expected in manifest["files"].items():
            payload = (package / relative).read_bytes()
            assert len(payload) == expected["size"]
            assert hashlib.sha256(payload).hexdigest() == expected["sha256"]


def test_flat_mod_examples_are_archived_and_not_in_the_active_example_root():
    assert not list((ROOT / "examples").glob("*.mfmod"))
    legacy = ROOT / "examples" / "legacy"
    assert (legacy / "README.md").is_file()
    assert list(legacy.glob("*.mfmod"))
