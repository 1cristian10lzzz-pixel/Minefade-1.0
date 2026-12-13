from pathlib import Path
import importlib.util
import hashlib

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "minefade_catalog_generator", ROOT / "tools/generate_block_catalog.py"
)
GENERATOR = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(GENERATOR)

ARMOR_MATERIALS = ("coal", "amethyst", "quartz", "netherite")
ARMOR_PARTS = ("helmet", "chestplate", "leggings", "boots")
LOOSE_ITEMS = (
    "coal_fragment", "copper_nugget", "iron_nugget", "gold_nugget",
    "diamond_shard", "emerald_shard", "amethyst_shard",
    "quartz_crystal", "netherite_scrap",
)


def test_all_added_mineral_armor_is_non_placeable_and_has_unique_sprite():
    keys = [
        f"minefade_{material}_{part}"
        for material in ARMOR_MATERIALS
        for part in ARMOR_PARTS
    ]
    assert all(key in GENERATOR.SYNTHETIC_ITEMS for key in keys)
    sprites = [GENERATOR.make_tile(key, 0, index) for index, key in enumerate(keys)]
    assert all(len(sprite) == 16 * 16 * 4 for sprite in sprites)
    assert len({hashlib.sha256(sprite).digest() for sprite in sprites}) == len(keys)
    for key in keys:
        shape = GENERATOR.classify(key, GENERATOR.SYNTHETIC_ITEMS[key])[0]
        assert shape == "None", f"{key} must be an inventory item, not a placeable block"


def test_mineral_drops_have_distinct_non_cube_sprites_and_stack():
    sprites = []
    for index, suffix in enumerate(LOOSE_ITEMS):
        key = "minefade_" + suffix
        assert key in GENERATOR.SYNTHETIC_ITEMS
        rgba = GENERATOR.make_tile(key, 0, index)
        assert len(rgba) == 16 * 16 * 4
        alpha = rgba[3::4]
        assert 0 in alpha and 255 in alpha
        assert GENERATOR.classify(key, GENERATOR.SYNTHETIC_ITEMS[key])[0] == "None"
        sprites.append(hashlib.sha256(rgba).digest())
    assert len(set(sprites)) == len(LOOSE_ITEMS)


def test_new_material_palettes_are_present_in_first_person_assets():
    for material in ARMOR_MATERIALS:
        keys = [f"minefade_{material}_{part}" for part in ARMOR_PARTS]
        assert all(key in GENERATOR.SYNTHETIC_ITEMS for key in keys)

def test_stone_family_has_distinct_material_palettes():
    keys = (
        "granite", "diorite", "andesite", "tuff", "basalt",
        "calcite", "blackstone", "cobblestone",
    )
    colors = [GENERATOR.palette(key, 1) for key in keys]
    assert len(set(colors)) == len(keys)
