from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
REGISTRY = (ROOT / "app/src/main/cpp/mods/ModContentRegistry.cpp").read_text(encoding="utf-8")
VISUALS = (ROOT / "app/src/main/cpp/entity/EntityVisualSystem.cpp").read_text(encoding="utf-8")


def test_mod_entity_models_can_render_without_external_texture_files():
    start = ENGINE.index("// Load every registered external model")
    end = ENGINE.index("// Clear any stale driver error", start)
    loader = ENGINE[start:end]

    assert "modEntity.modelPath.empty()" in loader
    assert "modEntity.texturePath.empty()" not in loader
    assert "LoadModEntityModel" in loader


def test_mod_entity_texture_is_optional_and_uses_baked_face_colours():
    start = REGISTRY.index("JsonValue entitiesJson;")
    end = REGISTRY.index("// Resource overrides are data-only", start)
    entity_loader = REGISTRY[start:end]

    assert "if (!entity.texturePath.empty()" in entity_loader
    assert "RegisterTexture(packageRoot, entity.texturePath" in entity_loader
    assert "modelTextureAvailable" in VISUALS
    assert "cube.faceColors" in VISUALS
