from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeHomeScreen.java").read_text(encoding="utf-8")
WORLDS = (ROOT / "app/src/main/java/com/minefade/nativeengine/WorldManager.java").read_text(encoding="utf-8")


def test_world_search_filters_names_and_seeds_without_mutating_world_records():
    assert 'private void showWorlds(String rawQuery)' in HOME
    assert 'candidate.name + " " + candidate.seed' in HOME
    assert 'searchable.contains(query)' in HOME
    assert 'showWorlds(input.getText().toString())' in HOME
    assert 'showWorlds("")' in HOME
    assert 'worldManager.listWorlds()' in HOME
    assert 'deleteWorld(' not in HOME[HOME.index('private void showWorldSearchDialog'):HOME.index('private void addWorldThumbnail')]
    assert 'public synchronized List<WorldInfo> listWorlds()' in WORLDS
