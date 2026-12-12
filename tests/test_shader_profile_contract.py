#!/usr/bin/env python3
"""Guard the existing MFShader v1 profile lifecycle against unsafe regressions."""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app/src/main/java/com/minefade/nativeengine/ShaderPackManager.java"
SPEC = ROOT / "docs/MF_SHADER_FORMAT_V1.md"
source = SOURCE.read_text(encoding="utf-8")
spec = SPEC.read_text(encoding="utf-8")

# Keep the existing data-only format and its bounded parser. Full arbitrary
# GLSL execution is intentionally not part of MFShader v1.
assert "MAX_BYTES = 64 * 1024" in source
assert "MAX_LINES = 128" in source
assert 'case "water.waves"' in source
assert 'case "lava.animation"' in source
assert 'case "leaves.wind"' in source
assert 'case "leaves.strength"' in source
assert "Float.isFinite(strength)" in source
assert "No ejecuta código" in spec
assert "no reemplaza directamente los programas nativos" in spec

# Re-importing an existing ID must replace the profile only after the new
# temporary file has passed the parser, using the atomic rename path.
duplicate = source.index("if (existing.id.equalsIgnoreCase(validated.id))")
replace_block = source[duplicate:source.index("\n            }", duplicate) + 14]
assert "Os.rename(temporary.getAbsolutePath(), existing.file.getAbsolutePath())" in replace_block
assert "return read(existing.file);" in replace_block

# Activation must not trust a stale PackInfo snapshot or a path outside the
# private shader directory. It re-parses the current on-disk file.
activation = source[source.index("public synchronized boolean activate"):source.index("public static void selectBuiltIn")]
assert "getCanonicalFile()" in activation
assert "canonicalDirectory.equals(canonicalFile.getParentFile())" in activation
assert "PackInfo current = read(pack.file);" in activation
assert "current == null || !current.id.equals(pack.id)" in activation
assert "Map<String, String> values = current.settings;" in activation

print("MFShader v1 profile lifecycle contract checks passed.")
