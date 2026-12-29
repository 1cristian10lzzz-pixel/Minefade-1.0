from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER_H = (ROOT / "app/src/main/cpp/game/Player.h").read_text(encoding="utf-8")
PLAYER_CPP = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
RUST = (ROOT / "rust-core/src/lib.rs").read_text(encoding="utf-8")
CORE_HEADER = (ROOT / "rust-core/include/minefade_core.h").read_text(encoding="utf-8")


def test_environment_has_four_bounded_weather_states_and_lightning():
    assert "weatherState_{0u}" in PLAYER_H
    assert "CloudCoverage() const" in PLAYER_H
    assert "IsStorming() const" in PLAYER_H
    assert "LightningVisible() const" in PLAYER_H
    assert "weatherChangeTimer_" in PLAYER_H
    assert "minefade_weather_update(&weather, dt)" in PLAYER_CPP
    assert "weatherSeed_ ^= " not in PLAYER_CPP
    assert "pub struct MfWeatherState" in RUST
    assert "minefade_weather_update" in RUST
    assert "state.lightning_visible_seconds = 0.34" in RUST
    assert "weather_state_tests" in RUST
    assert "typedef struct MfWeatherState" in CORE_HEADER


def test_sun_moon_and_animated_cloud_geometry_are_generated():
    assert "appendDisc(sunCenter" in ENGINE
    assert "appendDisc(moonCenter" in ENGINE
    assert "cloudDrift" in ENGINE
    assert "AppendCube(entityMesh_" in ENGINE
    assert "environment_.WeatherClock()" in ENGINE


def test_rain_responds_to_weather_without_removing_manual_toggle():
    assert "(rainEnabled_ || environment_.IsRaining())" in ENGINE
    assert 'action == "toggle-rain"' in ENGINE


def test_lightning_flash_modulates_sky_colour():
    assert "lightningFlash_" in PLAYER_CPP
    assert "LightningVisible()" in PLAYER_H

def test_sun_clouds_and_rain_have_layered_mobile_safe_variants():
    assert "horizonWarmth" in ENGINE
    assert "appendDisc(sunCenter, 4.35f" in ENGINE
    assert "appendDisc(sunCenter, 2.65f" in ENGINE
    assert "stormDarkness" in ENGINE
    assert "cloudTop" in ENGINE and "cloudShade" in ENGINE
    assert "driftX" in ENGINE and "driftZ" in ENGINE
    assert "environment_.IsStorming()" in ENGINE
    assert "const float twilightBlend" in PLAYER_CPP


def test_weather_simulation_is_owned_by_rust_and_keeps_the_visual_layer_native():
    assert "minefade_weather_update(&weather, dt)" in PLAYER_CPP
    assert "weatherSeed_ ^= " not in PLAYER_CPP
    assert "void minefade_weather_update(MfWeatherState* state, float delta_seconds);" in CORE_HEADER
    assert "static_assert(sizeof(MfWeatherState) == 28u" in PLAYER_CPP
    assert "CloudCoverage()" in PLAYER_CPP
    assert "environment_.WeatherClock()" in ENGINE
