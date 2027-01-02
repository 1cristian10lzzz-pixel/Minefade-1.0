from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUST = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
SURVIVAL = (ROOT / "rust-core/src/survival.rs").read_text(encoding="utf-8")
FLUID = (ROOT / "rust-core/src/fluid.rs").read_text(encoding="utf-8")
ABI = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
PLAYER_CPP = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
PLAYER_H = (ROOT / "app/src/main/cpp/game/Player.h").read_text(encoding="utf-8")
PLAYER_GAME_CPP = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
WORLD_CPP = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
WORLD_H = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
ENGINE_CPP = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
ENGINE_H = (ROOT / "app/src/main/cpp/engine/Engine.h").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/WorldSmokeTests.cpp").read_text(encoding="utf-8")
ANDROID_SMOKE = (ROOT / "tests/emulator_world_entry_smoke.py").read_text(encoding="utf-8")


def test_phase3_combat_mitigation_is_rust_owned_and_regression_covered():
    assert "minefade_combat_mitigate_damage" in RUST
    assert "combat_damage_uses_bounded_armour_mitigation" in RUST
    assert "minefade_combat_mitigate_damage" in ABI
    assert "minefade_combat_mitigate_damage(" in ENGINE_CPP
    assert "rawDamage * armorFactor" not in ENGINE_CPP
    assert "combat calculations are Rust-owned" in SMOKE


def test_phase3_melee_hits_have_cooldown_and_collision_aware_knockback():
    assert "hitCooldown" in PLAYER_H and "knockbackVelocity" in PLAYER_H
    assert "target.hitCooldown = 0.35f" in PLAYER_GAME_CPP
    assert "target.knockbackVelocity.x += forward.x * 3.2f" in PLAYER_GAME_CPP
    assert "const float damping = std::exp(-6.5f * dt)" in PLAYER_GAME_CPP
    assert "Hostile entity hits have a short invulnerability window" in SMOKE


def test_phase3_crouch_tap_carries_and_drops_passive_entities():
    assert "ToggleCarry" in PLAYER_H
    assert "bool EntitySystem::ToggleCarry" in PLAYER_GAME_CPP
    assert "if (entity.carried)" in PLAYER_GAME_CPP
    assert "entities_.ToggleCarry(player_, world_)" in ENGINE_CPP
    assert "Passive animals can be carried by crouch-tapping" in SMOKE


def test_phase3_water_and_lava_movement_have_distinct_swim_physics():
    assert "minefade_player_swim_up" in RUST
    assert "minefade_player_apply_fluid_pose" in RUST
    assert "fluid_pose_animates_limbs_and_remains_finite" in RUST
    assert "swimming_adds_a_bounded_upward_impulse_for_water_and_lava" in RUST
    assert "water_and_lava_apply_distinct_drag_and_buoyancy" in RUST
    assert "minefade_player_swim_up" in ABI
    assert "minefade_player_apply_fluid_pose" in ABI
    assert "fluidState" in PLAYER_H
    assert "minefade_player_swim_up(&state, fluidState)" in PLAYER_CPP
    assert "minefade_player_compute_pose_v2(" in PLAYER_CPP
    assert "minefade_player_apply_fluid_pose(fluid_kind, animation_phase, &mut base)" in RUST
    assert "BlockId::FlowingWater" in PLAYER_CPP and "BlockId::FlowingLava" in PLAYER_CPP


def test_phase4_fluid_kernel_is_deterministic_bounded_and_integrated():
    assert "pub fn next_cell(" in FLUID
    assert "source-only" in FLUID
    assert "mixed-fluid boundary" in FLUID
    assert "water_and_lava_fall_into_air_below_them" in FLUID
    assert "only_source_fluids_spread_sideways_over_a_floor" in FLUID
    assert "neighbors.iter().any(|id| water(*id))" in FLUID
    assert "return if center == LAVA_SOURCE { OBSIDIAN } else { COBBLESTONE };" in FLUID
    assert "fn lava_reacts_to_water_on_all_six_faces()" in FLUID
    assert "minefade_fluid_next_cell" in RUST and "minefade_fluid_next_cell" in ABI
    assert "minefade_fluid_step_batch" in RUST and "minefade_fluid_step_batch" in ABI
    assert "batch_matches_single_cell_kernel_and_rejects_invalid_ranges" in RUST
    assert "lava_reacts_to_water_on_all_six_faces" in FLUID
    assert "pub below: u16" in RUST
    assert "StepFluids" in WORLD_H and "StepFluids" in WORLD_CPP
    assert "one snapshot" in WORLD_CPP and "commit after the scan" in WORLD_CPP
    assert "fluidScanCursor_ = (startCursor + scannedCells) % totalCells;" in WORLD_CPP
    assert "scannedCells < scanBudget && inputs.size() < maxChanges" in WORLD_CPP
    assert "minefade_fluid_step_batch(" in WORLD_CPP
    assert "fluidSimulationAccumulator_" in ENGINE_H
    assert "world_.StepFluids(bodyX, bodyY, bodyZ, 6, 24u)" in ENGINE_CPP
    assert "centerWorldY - 8" in WORLD_CPP
    assert "water_and_lava" in SMOKE.lower() or "BlockId::FlowingWater" in SMOKE


def test_phase1_pause_smoke_uses_native_resume_bounds_and_checks_dispatch():
    assert "HUD pause resume bounds: x=" in ANDROID_SMOKE
    assert "actual RmlUi button bounds after layout" in ANDROID_SMOKE
    assert "resume_center_x = x + width * 0.5" in ANDROID_SMOKE
    assert "HUD action received: resume" in ANDROID_SMOKE
    assert "clickable_target_center(root, \"Volver al juego\")" not in ANDROID_SMOKE



def test_phase4_survival_tick_is_rust_owned_bounded_and_preserves_the_save_format():
    assert "mod survival;" in RUST
    assert "minefade_survival_step" in RUST
    assert "MfSurvivalState" in RUST
    assert "minefade_survival_step" in ABI
    assert "typedef struct MfSurvivalState" in ABI
    assert "MINEFADE_CORE_ABI_VERSION 8u" in ABI
    assert "minefade_survival_step(&survivalState" in ENGINE_CPP
    assert "survivalState.health" in ENGINE_CPP and "survivalState.hunger" in ENGINE_CPP
    assert "activity = 2u" in ENGINE_CPP and "activity = 3u" in ENGINE_CPP
    assert "hungerExhaustion_ +=" not in ENGINE_CPP
    assert "starvationTimer_ +=" not in ENGINE_CPP
    assert "regenerationTimer_ +=" not in ENGINE_CPP
    assert "sprinting_consumes_more_hunger_than_walking_and_crouching" in SURVIVAL
    assert "starvation_damage_is_emitted_once_per_eight_seconds" in SURVIVAL
    assert 'storagePath_ + ".survival"' in ENGINE_CPP
    assert "MFVOX001/002/003" in ENGINE_CPP
