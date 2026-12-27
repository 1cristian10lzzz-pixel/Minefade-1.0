from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = (ROOT / "app/src/main/cpp/ui/RmlUiOpenGLES.h").read_text(encoding="utf-8")
RENDERER = (ROOT / "app/src/main/cpp/ui/RmlUiOpenGLES.cpp").read_text(encoding="utf-8")


def test_texture_resource_tracks_actual_allocated_dimensions():
    resource = HEADER[HEADER.index("struct TextureResource"):HEADER.index("GLuint CompileShader")]
    assert "int width{0};" in resource
    assert "int height{0};" in resource
    assert "TextureResource{texture, 1u, {}, sourceDimensions.x, sourceDimensions.y}" in RENDERER


def test_minimap_reallocates_storage_when_source_dimensions_change():
    upload = RENDERER[RENDERER.index("void RmlUiOpenGLES::SetMinimapPixels"):
                      RENDERER.index("void RmlUiOpenGLES::SetBlockAtlas")]
    assert "resource->second.width != width" in upload
    assert "resource->second.height != height" in upload
    assert "if (dimensionsChanged)" in upload
    assert "glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0," in upload
    assert "glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, width, height," in upload
    assert "resource->second.width = width;" in upload
    assert "resource->second.height = height;" in upload
    assert "if (uploadError == GL_NO_ERROR)" in upload


def test_initial_minimap_storage_matches_the_current_engine_texture_size():
    assert "int minimapWidth_{64};" in HEADER
    assert "int minimapHeight_{64};" in HEADER
