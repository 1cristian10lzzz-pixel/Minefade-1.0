#!/usr/bin/env python3
"""Safely inspect Bedrock-style .brarchive containers used by resource packs."""
from __future__ import annotations
import argparse, json, struct, sys, zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable

MAGIC = bytes.fromhex("7d2725b1a0527026")
HEADER = struct.Struct("<8sII")
SLOT_SIZE = 256
MAX_MEMBERS = 100_000
MAX_MEMBER_BYTES = 128 * 1024 * 1024
MAX_ARCHIVE_BYTES = 1024 * 1024 * 1024

class ArchiveError(ValueError):
    """Malformed or unsafe archive."""

@dataclass(frozen=True)
class Member:
    name: str
    size: int
    offset: int

class BrArchive:
    def __init__(self, data: bytes):
        if len(data) < HEADER.size:
            raise ArchiveError("archive is shorter than its header")
        if len(data) > MAX_ARCHIVE_BYTES:
            raise ArchiveError("archive exceeds the 1 GiB inspection limit")
        magic, count, version = HEADER.unpack_from(data)
        if magic != MAGIC:
            raise ArchiveError("unrecognized .brarchive magic")
        if version != 1:
            raise ArchiveError(f"unsupported .brarchive table version: {version}")
        if count > MAX_MEMBERS:
            raise ArchiveError("member count exceeds safety limit")
        table_end = HEADER.size + count * SLOT_SIZE
        if table_end > len(data):
            raise ArchiveError("member table extends beyond end of archive")
        members, seen = [], set()
        payload_offset = table_end
        for index in range(count):
            slot = data[HEADER.size + index*SLOT_SIZE:HEADER.size + (index+1)*SLOT_SIZE]
            name_length = slot[0]
            if name_length == 0 or name_length > 247:
                raise ArchiveError(f"member {index} has invalid name length")
            try:
                name = slot[1:1+name_length].decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ArchiveError(f"member {index} name is not UTF-8") from exc
            size = struct.unpack_from("<I", slot, SLOT_SIZE-4)[0]
            if size > MAX_MEMBER_BYTES:
                raise ArchiveError(f"member {name!r} exceeds the 128 MiB member limit")
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or "\\" in name or "\0" in name:
                raise ArchiveError(f"unsafe member path: {name!r}")
            if name in seen:
                raise ArchiveError(f"duplicate member path: {name!r}")
            seen.add(name)
            if payload_offset + size > len(data):
                raise ArchiveError(f"member {name!r} payload extends beyond archive")
            members.append(Member(name, size, payload_offset))
            payload_offset += size
        if payload_offset != len(data):
            raise ArchiveError("archive contains trailing or unindexed payload bytes")
        self._data, self.members = data, tuple(members)

    def read(self, member: Member | str) -> bytes:
        if isinstance(member, str):
            matches = [item for item in self.members if item.name == member]
            if not matches:
                raise KeyError(member)
            member = matches[0]
        return self._data[member.offset:member.offset+member.size]

def inspect_pack(path: Path) -> dict:
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise ArchiveError(f"cannot open resource pack: {exc}") from exc
    with archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ArchiveError("resource pack contains duplicate ZIP paths")
        if "manifest.json" not in names:
            raise ArchiveError("resource pack has no root manifest.json")
        try:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ArchiveError(f"invalid pack manifest: {exc}") from exc
        if not isinstance(manifest, dict):
            raise ArchiveError("pack manifest root must be an object")
        archive_rows, total_members = [], 0
        categories, extensions = {}, {}
        definitions = {"animation_clips": 0, "animation_controller_states": 0,
                       "render_controller_definitions": 0, "geometry_definitions": 0}
        for zip_name in names:
            if not zip_name.endswith(".brarchive"):
                continue
            archive_bytes = archive.read(zip_name)
            br = BrArchive(archive_bytes)
            total_members += len(br.members)
            category = PurePosixPath(zip_name).name.removesuffix(".brarchive")
            categories[category] = categories.get(category, 0) + len(br.members)
            json_members = 0
            for member in br.members:
                suffix = PurePosixPath(member.name).suffix.lower() or "(none)"
                extensions[suffix] = extensions.get(suffix, 0) + 1
                if suffix != ".json":
                    continue
                try:
                    document = json.loads(br.read(member).decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ArchiveError(f"invalid JSON in {zip_name}:{member.name}: {exc}") from exc
                json_members += 1
                if isinstance(document, dict):
                    for key, output in (("animations", "animation_clips"),
                                        ("animation_controllers", "animation_controller_states"),
                                        ("render_controllers", "render_controller_definitions"),
                                        ("minecraft:geometry", "geometry_definitions")):
                        value = document.get(key)
                        if isinstance(value, dict):
                            definitions[output] += len(value)
                        elif key == "minecraft:geometry" and isinstance(value, list):
                            definitions[output] += len(value)
            archive_rows.append({"path": zip_name, "category": category,
                                 "members": len(br.members), "json_members": json_members,
                                 "bytes": len(archive_bytes)})
        header = manifest.get("header", {})
        subpacks = manifest.get("subpacks", [])
        return {
            "pack_name": header.get("name") if isinstance(header, dict) else None,
            "pack_version": header.get("version") if isinstance(header, dict) else None,
            "min_engine_version": header.get("min_engine_version") if isinstance(header, dict) else None,
            "format_version": manifest.get("format_version"),
            "capabilities": manifest.get("capabilities", []),
            "subpacks": [item.get("name") for item in subpacks if isinstance(item, dict)]
                        if isinstance(subpacks, list) else [],
            "zip_entries": len(names), "brarchive_count": len(archive_rows),
            "brarchive_members": total_members,
            "members_by_category": dict(sorted(categories.items())),
            "members_by_extension": dict(sorted(extensions.items())),
            "definitions": definitions,
            "archives": sorted(archive_rows, key=lambda row: row["path"]),
        }

def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path, help=".mcpack/.zip file to inspect")
    parser.add_argument("--output", type=Path, help="write JSON report to this path")
    args = parser.parse_args(argv)
    try:
        report = inspect_pack(args.pack)
    except ArchiveError as exc:
        print(f"mfbrarchive: error: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
