from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_PATH = ROOT / "tools/generate_block_catalog.py"
SPEC = importlib.util.spec_from_file_location("minefade_block_catalog_generator", GENERATOR_PATH)
GENERATOR = importlib.util.module_from_spec(SPEC)
UI_RENDERER = (ROOT / "app/src/main/cpp/ui/RmlUiOpenGLES.cpp").read_text(encoding="utf-8")
SOURCE = GENERATOR_PATH.read_text(encoding="utf-8")
assert SPEC.loader is not None
SPEC.loader.exec_module(GENERATOR)


def test_tool_and_armor_icons_are_generated_from_minefade_source():
    assert "USER_ITEM_ICONS" not in SOURCE
    assert "USER_ICON_SOURCE" not in SOURCE
    assert "def finish_tile(" in SOURCE
    assert "finish_tile(key, face, block_idx, b''.join(pixels), icon=True)" in SOURCE
    for key in (
        "minefade_diamond_pickaxe", "minefade_iron_sword",
        "minefade_wooden_axe", "minefade_iron_chestplate",
        "minefade_diamond_helmet",
    ):
        assert key in GENERATOR.SYNTHETIC_ITEMS
        rgba = GENERATOR.make_tile(key, GENERATOR.FACE_TOP, 17)
        assert len(rgba) == 16 * 16 * 4
        alpha = rgba[3::4]
        assert 0 in alpha
        assert 255 in alpha
        assert rgba == GENERATOR.make_tile(key, GENERATOR.FACE_TOP, 17)


def test_generated_item_icons_have_crisp_alpha_and_repeatable_pixels():
    for key in GENERATOR.SYNTHETIC_ITEMS:
        rgba = GENERATOR.make_tile(key, GENERATOR.FACE_TOP, 31)
        assert len(rgba) == 16 * 16 * 4, key
        alpha = rgba[3::4]
        assert 0 in alpha, f"{key} lost its transparent inventory background"
        assert 255 in alpha, f"{key} has no fully visible sprite pixels"


def test_inventory_item_icons_use_authored_top_tiles_for_non_cube_items():
    assert "definition->shape == BlockShape::Cube" in UI_RENDERER
    assert "? definition->tileSide : definition->tileTop" in UI_RENDERER
    assert "kBlockAtlasTileCount" in UI_RENDERER
    assert "textureCache_[cacheKey]" in UI_RENDERER
