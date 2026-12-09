from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_mod_sound_overrides_use_the_canonical_enabled_marker():
    source = (ROOT / "app/src/main/java/com/minefade/nativeengine/SoundEffects.java").read_text(encoding="utf-8")
    assert 'new File(packageRoot, "manifest.json")' in source
    assert 'new File(packageRoot, ".enabled")' in source
    assert 'descriptor.optInt("format_version", -1) != 1' in source
    assert '"MFMod".equals(descriptor.optString("format", ""))' in source
    assert 'new File(new File(packageRoot, "data"), "sounds.json")' in source
    assert "gameplay.mfmod" not in source


def test_sound_override_paths_remain_confined_and_bounded():
    source = (ROOT / "app/src/main/java/com/minefade/nativeengine/SoundEffects.java").read_text(encoding="utf-8")
    assert 'relative.startsWith("assets/")' in source
    assert 'relative.contains("..")' in source
    assert 'relative.indexOf(\\\\\\'\\\\\\') >= 0' in source
    assert 'canonicalFile.startsWith(canonicalRoot)' in source
    assert '4L * 1024L * 1024L' in source
    assert 'modSoundOverrides.size() >= 32' in source
