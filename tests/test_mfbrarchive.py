import json
import struct
import zipfile
import pytest
from tools.mfbrarchive import ArchiveError, BrArchive, HEADER, MAGIC, SLOT_SIZE, inspect_pack

def make_archive(items):
    table, payload = bytearray(), bytearray()
    for name, content in items:
        encoded = name.encode("utf-8")
        assert 0 < len(encoded) <= 247
        slot = bytearray(SLOT_SIZE)
        slot[0] = len(encoded)
        slot[1:1+len(encoded)] = encoded
        struct.pack_into("<I", slot, SLOT_SIZE-4, len(content))
        table.extend(slot)
        payload.extend(content)
    return HEADER.pack(MAGIC, len(items), 1) + bytes(table) + bytes(payload)

def test_reads_members_from_indexed_payload():
    archive = BrArchive(make_archive([("a.json", b'{"ok":true}'), ("b.png", b"png")]))
    assert archive.read("a.json") == b'{"ok":true}'
    assert archive.read("b.png") == b"png"

def test_rejects_bad_magic():
    with pytest.raises(ArchiveError, match="magic"):
        BrArchive(b"badmagic" + struct.pack("<II", 0, 1))

def test_rejects_path_traversal():
    with pytest.raises(ArchiveError, match="unsafe member path"):
        BrArchive(make_archive([("../outside.json", b"{}")]))

def test_rejects_duplicate_names():
    with pytest.raises(ArchiveError, match="duplicate member"):
        BrArchive(make_archive([("same.json", b"{}"), ("same.json", b"{}")]))

def test_rejects_truncated_payload():
    with pytest.raises(ArchiveError, match="extends beyond"):
        BrArchive(make_archive([("a.json", b"{}")])[:-1])

def test_inspects_pack_manifest_and_nested_json(tmp_path):
    pack_path = tmp_path / "sample.mcpack"
    manifest = {"format_version": 3, "header": {"name": "Sample", "version": [1,0,0]},
                "subpacks": [{"name": "Full"}]}
    with zipfile.ZipFile(pack_path, "w") as zf:
        zf.writestr("manifest.json", json.dumps(manifest))
        zf.writestr("subpacks/SP0/__brarchive/animations.brarchive",
                    make_archive([("idle.json", b'{"animations":{}}')]))
    result = inspect_pack(pack_path)
    assert result["pack_name"] == "Sample"
    assert result["brarchive_members"] == 1
    assert result["members_by_category"] == {"animations": 1}
