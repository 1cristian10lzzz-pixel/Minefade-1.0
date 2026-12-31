from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER_CPP = (ROOT / "app/src/main/cpp/game/Player.cpp").read_text(encoding="utf-8")
PLAYER_H = (ROOT / "app/src/main/cpp/game/Player.h").read_text(encoding="utf-8")
WORLD_SMOKE = (ROOT / "tests/WorldSmokeTests.cpp").read_text(encoding="utf-8")


def test_entity_pathfinding_is_cached_and_checks_live_collision_each_frame():
    entity = PLAYER_H[PLAYER_H.index("struct Entity {"):PLAYER_H.index("struct DroppedItem")]
    assert "navigationRefreshTimer" in entity
    assert "navigationGoalX" in entity
    assert "navigationDirectionX" in entity
    assert "navigationRefreshCount" in entity
    update_start = PLAYER_CPP.index("void EntitySystem::Update(")
    update_end = PLAYER_CPP.index("void EntitySystem::AppendMesh", update_start)
    update = PLAYER_CPP[update_start:update_end]
    assert "entity.navigationRefreshTimer = std::max(0.0f, entity.navigationRefreshTimer - dt)" in update
    assert "entity.navigationRefreshTimer = 0.15f" in update
    assert "minefade_navigation_find_step(" in update
    assert "world.IsSolid(blockX, feetCell, blockZ)" in update
    assert "entity.navigationPathValid = false" in update
    assert "navigationBudgetEntities.Entities().front().navigationRefreshCount" in WORLD_SMOKE
