#!/usr/bin/env python3
"""Compatibility entry point that now emits only canonical MFMod v1 packages."""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

try:
    from tools.mfmod import create_package as create_v1_package
    from tools.mfmod import validate_package
except ModuleNotFoundError:  # Direct execution as: python tools/mfmod2.py
    from mfmod import create_package as create_v1_package
    from mfmod import validate_package


def create_package(
    gameplay_path: Path,
    output_path: Path,
    package_version: str,
    engine_min: str,
    engine_max: str,
) -> dict[str, object]:
    """Wrap a legacy gameplay-settings file in the single canonical MFMod v1 ZIP."""
    if output_path.suffix.lower() != ".mfmod":
        raise ValueError("los paquetes nuevos deben terminar en .mfmod; MFMod v2 ya no se genera")
    with tempfile.TemporaryDirectory(prefix="minefade-mfmod-v1-") as temporary:
        root = Path(temporary)
        data = root / "data"
        data.mkdir(parents=True)
        source = gameplay_path.read_bytes()
        (data / "gameplay.mfmod").write_bytes(source)
        return create_v1_package(
            root, output_path, engine_min, engine_max,
            version=package_version,
            description="Ajustes de jugabilidad migrados al paquete MFMod v1",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate")
    validate.add_argument("package", type=Path)
    validate.add_argument("--engine-version", default="1.0.2")
    pack = sub.add_parser("pack")
    pack.add_argument("gameplay", type=Path)
    pack.add_argument("output", type=Path)
    pack.add_argument("--version", default="1.0.0")
    pack.add_argument("--engine-min", default="1.0.0")
    pack.add_argument("--engine-max", default="1.0.99")
    args = parser.parse_args()
    try:
        if args.command == "validate":
            result = validate_package(args.package, args.engine_version)
        else:
            result = create_package(args.gameplay, args.output, args.version,
                                    args.engine_min, args.engine_max)
        print("OK MFMod v1: " + __import__("json").dumps(result, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR MFMod v1: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
