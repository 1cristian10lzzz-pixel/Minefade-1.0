from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLUID = (ROOT / "rust-core/src/fluid.rs").read_text(encoding="utf-8")
CORE = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
WORLD = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
HEADER = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")


def test_fluid_kernel_preserves_legacy_ids_and_uses_immutable_neighbour_snapshots():
    assert "pub const FLOWING_WATER: u16 = 8;" in FLUID
    assert "pub const WATER_SOURCE: u16 = 9;" in FLUID
    assert "pub const FLOWING_LAVA: u16 = 10;" in FLUID
    assert "pub const LAVA_SOURCE: u16 = 11;" in FLUID
    assert "pub fn next_cell(" in FLUID
    assert "if water(above) { return FLOWING_WATER; }" in FLUID
    assert "if lava(above) { return FLOWING_LAVA; }" in FLUID
    assert "lava_reacts_to_water_on_all_six_faces" in FLUID


def test_fluid_batch_is_bounded_and_validates_output_capacity():
    assert "count > 4096" in CORE
    assert "output_capacity < count" in CORE
    assert "minefade_fluid_step_batch" in CORE
    assert "fluid_batch_matches_scalar_kernel_and_rejects_short_output_buffers" in CORE


def test_world_fluid_updates_are_local_bounded_and_commit_after_snapshot():
    start = WORLD.index("std::size_t VoxelWorld::StepFluids")
    end = WORLD.index("bool VoxelWorld::IsSolid", start)
    step = WORLD[start:end]
    assert "radiusInBlocks = std::clamp(radiusInBlocks, 1, 12);" in step
    assert "maxChanges = std::min<std::size_t>(maxChanges, 256u);" in step
    assert "inputs.size() < maxChanges" in step
    assert "minefade_fluid_step_batch(" in step
    assert "for (const FluidEdit& edit : edits)" in step
    assert step.index("minefade_fluid_step_batch(") < step.index("for (const FluidEdit& edit : edits)")


def test_fluid_candidate_scheduler_rotates_and_bounds_work_without_new_save_metadata():
    start = WORLD.index("std::size_t VoxelWorld::StepFluids")
    end = WORLD.index("bool VoxelWorld::IsSolid", start)
    step = WORLD[start:end]
    assert "std::size_t fluidScanCursor_{0u};" in HEADER
    assert "Runtime-only round-robin scheduler" in HEADER
    assert "const std::size_t startCursor = fluidScanCursor_ % totalCells;" in step
    assert "std::max<std::size_t>(maxChanges * 64u, 512u)" in step
    assert "scannedCells < scanBudget && inputs.size() < maxChanges" in step
    assert "const std::size_t linear = (startCursor + scannedCells) % totalCells;" in step
    assert "fluidScanCursor_ = (startCursor + scannedCells) % totalCells;" in step
    assert "for (int y = minY;" not in step
    assert "minefade_fluid_step_batch(" in step
    assert step.index("minefade_fluid_step_batch(") < step.index("for (const FluidEdit& edit : edits)")


def test_engine_ticks_fluids_at_a_fixed_budget_not_every_render_frame():
    assert "fluidSimulationAccumulator_ += safeDelta;" in ENGINE
    assert "fluidSimulationAccumulator_ >= 0.24f" in ENGINE
    assert "StepFluids(bodyX, bodyY, bodyZ, 6, 24u)" in ENGINE
