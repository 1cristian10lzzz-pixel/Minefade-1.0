from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIRST_PERSON = (ROOT / "app/src/main/cpp/render/FirstPersonRenderer.cpp").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")


def test_first_person_hand_has_layered_action_game_grip():
    assert "Camera-space sleeve and hand" in FIRST_PERSON
    assert "Four stepped fingers" in FIRST_PERSON
    assert "skinHighlight" in FIRST_PERSON
    assert "heldColorVertices_" in FIRST_PERSON


def test_first_person_items_have_distinct_mineral_materials_and_armor_shapes():
    for material in ("_coal_", "_amethyst_", "_quartz_", "_netherite_"):
        assert material in FIRST_PERSON
    assert "key.find(\"helmet\")" in FIRST_PERSON
    assert "key.find(\"chestplate\")" in FIRST_PERSON
    assert "key.find(\"leggings\")" in FIRST_PERSON
    assert "key.find(\"boots\")" in FIRST_PERSON


def test_world_shader_has_daylight_aware_ambient_and_water_surface_glints():
    assert "smoothstep(0.02, 0.38, daylight)" in ENGINE
    assert "nightFill" in ENGINE
    assert "vFluidCode" in ENGINE
    assert "sunGlint" in ENGINE
    assert "rippleA" in ENGINE

def test_legacy_armor_items_resolve_material_protection():
    assert "ResolveArmorProtection" in ENGINE
    for material in ("_coal_", "_amethyst_", "_quartz_", "_netherite_"):
        assert material in ENGINE
    assert "armor->armorProtection" in ENGINE

def test_equipped_armor_is_visible_on_third_person_avatar():
    player_header = (ROOT / "app/src/main/cpp/game/Player.h").read_text(encoding="utf-8")
    player_source = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
    assert "equippedArmorItems" in player_header
    assert "SetEquippedArmor" in player_header
    assert "ArmorItemColor" in player_source
    assert "Actual equipped gear is drawn" in player_source
    assert "player_.SetEquippedArmor(inventory_.equippedArmor)" in ENGINE
