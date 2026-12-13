from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phase2_rust_renderer_is_wired_into_native_build():
    core = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
    render = (ROOT / "rust-core/src/render.rs").read_text(encoding="utf-8")
    header = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
    cmake = (ROOT / "app/src/main/cpp/CMakeLists.txt").read_text(encoding="utf-8")
    renderer = (ROOT / "app/src/main/cpp/render/WorldMeshRenderer.cpp").read_text(encoding="utf-8")

    assert "mod render;" in core
    assert "minefade_render_aabb_visible" in core
    assert "pub fn aabb_visible" in render
    assert "invalid_camera_or_bounds_fail_open" in render
    assert "minefade_render_aabb_visible" in header
    assert "rust-core/src/render.rs" in cmake
    assert "minefade_render_aabb_visible" in renderer
    native_world = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
    assert "minefade_render_build_opaque_mesh" in native_world
    assert "minefade_render_free_mesh" in native_world
    assert "Rust now owns the production greedy mesher" in native_world


def test_phase2_lan_validation_and_interpolation_are_rust_owned():
    core = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
    lan = (ROOT / "rust-core/src/lan.rs").read_text(encoding="utf-8")
    header = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
    cmake = (ROOT / "app/src/main/cpp/CMakeLists.txt").read_text(encoding="utf-8")
    jni = (ROOT / "app/src/main/cpp/lan/LanRustJNI.cpp").read_text(encoding="utf-8")
    bridge = (ROOT / "app/src/main/java/com/minefade/nativeengine/NativeBridge.java").read_text(encoding="utf-8")
    service = (ROOT / "app/src/main/java/com/minefade/nativeengine/LanMultiplayerService.java").read_text(encoding="utf-8")

    assert "mod lan;" in core
    assert "minefade_lan_validate_state" in core and "minefade_lan_interpolate" in core
    assert "validate_player_state" in lan and "validate_block_edit" in lan
    assert "minefade_lan_validate_state" in header and "minefade_lan_validate_block" in header
    assert "minefade_lan_interpolate" in header
    assert "lan/LanRustJNI.cpp" in cmake and "rust-core/src/lan.rs" in cmake
    assert "nativeValidateLanState" in jni and "nativeValidateLanBlock" in jni
    assert "nativeInterpolateLanState" in jni
    assert "NativeBridge.nativeValidateLanState" in service
    assert "NativeBridge.nativeValidateLanBlock" in service
    assert "NativeBridge.nativeInterpolateLanState" in service


def test_phase2_chunk_generation_drops_results_from_old_streaming_windows():
    header = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
    world = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")

    assert "generationRequestEpoch_" in header
    assert "requestEpoch" in header
    assert "job.requestEpoch = generationRequestEpoch_" in world
    assert "requestEpoch == generationRequestEpoch_" in world
    assert "Old-window results are consumed and dropped" in world

def test_phase3_emissive_block_lighting_flows_from_content_to_mobile_shader():
    abi = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
    rust = (ROOT / "rust-core/src/render.rs").read_text(encoding="utf-8")
    world_h = (ROOT / "app/src/main/cpp/world/VoxelWorld.h").read_text(encoding="utf-8")
    world = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
    registry = (ROOT / "app/src/main/cpp/blocks/BlockRegistry.cpp").read_text(encoding="utf-8")
    gpu = (ROOT / "app/src/main/cpp/render/WorldMeshRenderer.cpp").read_text(encoding="utf-8")
    engine = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")

    assert "uint8_t light_level;" in abi and "uint8_t reserved;" in abi
    assert "float emissive;" in abi and "pub emissive: f32" in rust
    assert "pub light_level: u8" in rust
    assert "light_for(block)" in rust and "light_level as f32 / 15.0" in rust
    assert "next.light_level != light_level" in rust
    assert "rust_mesher_preserves_emissive_light_levels_without_merging_different_levels" in rust
    assert "float emissive{0.0f};" in world_h
    assert "definition->lightLevel, 0u" in world
    assert "static_assert(sizeof(MfRenderBlockInfo) == 12u" in world
    assert "static_cast<float>(lightLevel) / 15.0f" in world
    assert "offsetof(WorldVertex, emissive)" in gpu
    assert "layout(location=5) in float aEmissive;" in engine
    assert "vEmissive = clamp(aEmissive, 0.0, 1.0);" in engine
    assert "litColor += texel.rgb * vEmissive * 0.78;" in engine
    assert 'BlockId::Glowstone' in registry and 'BlockId::SeaLantern' in registry
    assert 'BlockId::Torch' in registry and 'BlockId::LitRedstoneLamp' in registry
