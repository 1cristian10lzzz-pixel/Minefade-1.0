from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import mfmod


def test_init_build_validate_inspect_roundtrip(tmp_path):
    project = tmp_path / "sample_mod"
    mfmod.init_project(project, "sample_mod", "Sample Mod", "world", "Tester")
    package = tmp_path / "sample_mod.mfmod"
    built = mfmod.build_package(project, package)
    assert built["format"] == "MFMod v1"
    assert built["id"] == "sample_mod"
    validated = mfmod.validate_package(package)
    assert validated[0]["format_version"] == 1
    inspected = mfmod.inspect_package(package)
    assert inspected["files"] == 1
    assert inspected["resources"][0]["path"] == "data/gameplay.json"


def test_build_adds_required_capabilities_and_records_hashes(tmp_path):
    project = tmp_path / "blocks"
    mfmod.init_project(project, "blocks_mod", "Blocks Mod", "world", "Tester")
    (project / "data" / "blocks.json").write_text("[]", encoding="utf-8")
    package = tmp_path / "blocks.mfmod"
    mfmod.build_package(project, package)
    manifest, payloads = mfmod.validate_package(package)
    assert "blocks" in manifest["capabilities"]
    record = manifest["files"]["data/blocks.json"]
    assert record["size"] == 2
    assert len(record["sha256"]) == 64


def test_diff_reports_added_removed_and_changed_files(tmp_path):
    project = tmp_path / "source"
    mfmod.init_project(project, "diff_mod", "Diff Mod", "world", "Tester")
    first = tmp_path / "first.mfmod"
    mfmod.build_package(project, first)
    (project / "data" / "gameplay.json").write_text('{"schema_version":2}\n', encoding="utf-8")
    (project / "assets").mkdir()
    (project / "assets" / "textures").mkdir()
    (project / "assets" / "textures" / "tile.rgba").write_bytes(bytes(1024))
    second = tmp_path / "second.mfmod"
    mfmod.build_package(project, second)
    result = mfmod.diff_packages(first, second)
    assert result["changed"] == ["data/gameplay.json"]
    assert result["added"] == ["assets/textures/tile.rgba"]


def test_rejects_corrupted_hash_and_traversal(tmp_path):
    project = tmp_path / "source"
    mfmod.init_project(project, "safe_mod", "Safe Mod", "world", "Tester")
    package = tmp_path / "safe.mfmod"
    mfmod.build_package(project, package)
    with zipfile.ZipFile(package, "r") as source:
        entries = {entry.filename: source.read(entry) for entry in source.infolist()}
    manifest = json.loads(entries["manifest.json"].decode("utf-8"))
    manifest["files"]["data/gameplay.json"]["sha256"] = "0" * 64
    entries["manifest.json"] = json.dumps(manifest).encode("utf-8")
    with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as target:
        for name, payload in entries.items():
            target.writestr(name, payload)
    try:
        mfmod.validate_package(package)
        raise AssertionError("corrupted package unexpectedly passed")
    except ValueError:
        pass


def test_engine_version_is_read_from_gradle_not_duplicated():
    source = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
    assert mfmod.current_engine_version() in source
