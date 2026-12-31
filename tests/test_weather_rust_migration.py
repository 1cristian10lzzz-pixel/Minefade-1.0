from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUST = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
C_HEADER = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")
CPP = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
PLAYER_H = (ROOT / "app/src/main/cpp/game/Player.h").read_text(encoding="utf-8")


def test_weather_ffi_struct_has_matching_c_and_rust_fields():
    fields = (
        "weather_clock", "weather_change_timer", "lightning_countdown",
        "lightning_visible_seconds", "lightning_flash", "weather_seed",
        "weather_state", "thunder_event_pending", "reserved",
    )
    for field in fields:
        assert field in RUST
        assert field in C_HEADER
    assert "static_assert(sizeof(MfWeatherState) == 28u" in CPP


def test_rust_owns_weather_rng_transition_and_lightning_timing():
    assert "pub unsafe extern \"C\" fn minefade_weather_update" in RUST
    assert "seed ^= seed << 13" in RUST
    assert "seed ^= seed >> 17" in RUST
    assert "seed ^= seed << 5" in RUST
    assert "roll < 52" in RUST and "roll < 78" in RUST and "roll < 94" in RUST
    assert "state.lightning_visible_seconds = 0.34" in RUST
    assert "state.thunder_event_pending = 1" in RUST
    assert "finite_or(delta_seconds, 0.0).clamp(0.0, 0.25)" in RUST


def test_cpp_environment_system_only_transfers_runtime_state_to_rust():
    update = CPP[CPP.index("void EnvironmentSystem::Update"):CPP.index("float EnvironmentSystem::CloudCoverage")]
    assert "minefade_weather_update(&weather, dt)" in update
    assert "weatherSeed_ ^=" not in update
    assert "weatherState_ = weather.weather_state;" in update
    assert "thunderEventPending_ = weather.thunder_event_pending != 0u;" in update
    assert "ConsumeThunderEvent" in PLAYER_H
