from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAVA = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeSurfaceView.java").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
GENERATOR = (ROOT / "tools/generate_block_catalog.py").read_text(encoding="utf-8")


def test_android_reads_dimensions_from_the_same_generated_manifest_as_native():
    assert 'assets.open("data/minefade_block_catalog.json")' in JAVA
    assert 'atlas.getInt("width")' in JAVA and 'atlas.getInt("height")' in JAVA
    assert "readBlockAtlasInfo(assetManager)" in JAVA
    assert "NativeBridge.nativeInit(displayDensity * hudScale, atlas," in JAVA
    assert "atlasInfo.width, atlasInfo.height" in JAVA
    assert "private static final int ATLAS_WIDTH" not in JAVA
    assert "private static final int ATLAS_HEIGHT" not in JAVA
    assert "private static final int ATLAS_TILE_COUNT" not in JAVA


def test_android_rejects_mismatched_or_corrupted_atlas_before_using_it():
    assert "expectedBytes != byteCount" in JAVA
    assert "sha256Hex(result).equals(info.sha256)" in JAVA
    assert "readBlockAtlas(AssetManager assets, BlockAtlasInfo info)" in JAVA
    assert "createFallbackBlockAtlas(info)" in JAVA
    assert "byteCount > 64 * 1024 * 1024" in JAVA


def test_java_inventory_icon_crop_uses_generated_atlas_layout():
    icon = JAVA[JAVA.index("public Bitmap createBlockIcon"):JAVA.index("Read per-world XP")]
    for member in ("info.tileCount", "info.tileSize", "info.cellSize", "info.columns",
                   "info.padding", "info.width", "info.height"):
        assert member in icon
    assert "final int cellSize = 18" not in icon
    assert "final int columns = 32" not in icon


def test_catalog_generator_publishes_every_native_and_android_atlas_dimension():
    for field in ("width", "height", "tile_size", "cell_size", "columns", "rows",
                  "padding", "tile_count", "byte_count", "sha256"):
        assert f"'{field}':" in GENERATOR
    assert "kBlockAtlasWidth" in GENERATOR and "kBlockAtlasHeight" in GENERATOR
    assert "textures/block_atlas.rgba" in WORKFLOW
