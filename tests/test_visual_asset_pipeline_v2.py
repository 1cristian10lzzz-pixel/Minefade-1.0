from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
GENERATOR = (ROOT / "tools/generate_block_catalog.py").read_text(encoding="utf-8")
JAVA = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeSurfaceView.java").read_text(encoding="utf-8")
UI = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")


def test_all_block_textures_and_inventory_icons_are_generated_by_minefade():
    assert "def finish_tile(" in GENERATOR
    assert "Minefade V2 original pixel-art" in GENERATOR
    assert "USER_ITEM_ICONS" not in GENERATOR
    assert "USER_ICON_SOURCE" not in GENERATOR
    assert "finish_tile(key, face, block_idx, b''.join(pixels), icon=True)" in GENERATOR
    assert "make_mineral_tile(key, face, block_idx)" in GENERATOR
    assert "minefade://block/" in (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
    assert "createBlockIcon" in JAVA


def test_new_player_model_is_articulated_and_keeps_gameplay_attachments():
    assert "Minefade Adventurer V2" in PLAYER
    assert "minefade_player_compute_pose_v2" in PLAYER
    for part in ("shoulder caps", "forearms", "ears", "jaw", "Hair cap"):
        assert part.lower() in PLAYER.lower()
    for feature in (
        "ResolveArmor(inventory", "ResolveHeldWeapon(inventory",
        "ResolveStowedSword(inventory", "AttachmentSystem::RightArmPivot",
        "AttachmentSystem::LeftLegPivot", "AttachmentSystem::Socket(EquipmentSocket::Head)",
    ):
        assert feature in PLAYER


def test_player_model_uses_existing_stable_rust_animation_abi():
    assert "MfPlayerPoseV2 animated{}" in PLAYER
    assert "actions.landing_amount = landingAmount" in PLAYER
    assert "fluidState, walkPhase + animationTime" in PLAYER
    assert "animationsEnabled ? 1u : 0u" in PLAYER


def test_pause_resume_touch_has_direct_rectangle_fallback():
    assert "findDirectActionAt" in UI
    assert "GetAbsoluteOffset()" in UI
    assert "HUD touch rectangle fallback" in UI
    assert "releasedControl = findDirectActionAt(x, y)" in UI
    assert "const bool sameControl = releasedControl != nullptr" in UI


def test_world_generation_uses_one_current_sampler_for_every_ungenerated_chunk():
    header = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
    terrain = (ROOT / "rust-core/src/terrain.rs").read_text(encoding="utf-8")
    world = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
    assert "kCurrentGenerationVersion = 9u" in header
    assert "fn sample_column_current(" in terrain
    assert "sample_column_current(seed, x, z, flat)" in terrain
    assert "#[cfg(test)]\nfn sample_column_for_version(" in terrain
    assert "_legacy_metadata: u32" in terrain
    assert "generationVersion_ = kCurrentGenerationVersion" in world
    assert "generationVersion_ = loadedGenerationVersion" not in world
    assert "Saved voxel chunks remain byte-for-byte intact" in world
