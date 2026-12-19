#include "RmlUiOpenGLES.h"
#include "../blocks/BlockRegistry.h"
#include "../blocks/BlockAtlasManifest.h"

#include <android/log.h>

#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <string_view>
#include <limits>
#include <cstddef>
#include <string>
#include <cstring>
#include <cstdio>

namespace minefade {
namespace {
constexpr const char* kTag = "MinefadeRmlUi";

using IconColor = std::array<std::uint8_t, 3>;

std::vector<std::uint8_t> BuildFallbackBlockIcon(std::string_view key) {
    std::vector<std::uint8_t> pixels(16u * 16u * 4u, 0u);
    const auto contains = [key](std::string_view value) {
        return key.find(value) != std::string_view::npos;
    };
    IconColor material{124u, 127u, 132u};
    if (contains("wood") || contains("plank") || contains("log") ||
        contains("stick") || contains("chest")) material = {151u, 101u, 55u};
    if (contains("copper")) material = {191u, 112u, 72u};
    if (contains("iron")) material = {184u, 193u, 199u};
    if (contains("gold")) material = {242u, 190u, 57u};
    if (contains("diamond")) material = {73u, 207u, 219u};
    if (contains("emerald")) material = {53u, 181u, 100u};
    if (contains("coal")) material = {70u, 72u, 77u};
    if (contains("redstone")) material = {177u, 57u, 48u};
    if (contains("lapis")) material = {48u, 87u, 175u};
    if (contains("sand") || contains("sandstone")) material = {211u, 190u, 133u};
    if (contains("dirt") || contains("mud") || contains("grass")) material = {124u, 84u, 54u};

    const IconColor outline{32u, 31u, 34u};
    const IconColor highlight{
        static_cast<std::uint8_t>(std::min(255, static_cast<int>(material[0]) + 48)),
        static_cast<std::uint8_t>(std::min(255, static_cast<int>(material[1]) + 48)),
        static_cast<std::uint8_t>(std::min(255, static_cast<int>(material[2]) + 48))
    };
    const auto put = [&pixels](int x, int y, IconColor color, std::uint8_t alpha = 255u) {
        if (x < 0 || x >= 16 || y < 0 || y >= 16) return;
        const std::size_t offset = (static_cast<std::size_t>(y) * 16u +
                                    static_cast<std::size_t>(x)) * 4u;
        pixels[offset] = color[0];
        pixels[offset + 1u] = color[1];
        pixels[offset + 2u] = color[2];
        pixels[offset + 3u] = alpha;
    };
    const auto rect = [&put](int x0, int y0, int x1, int y1, IconColor color) {
        for (int y = y0; y <= y1; ++y)
            for (int x = x0; x <= x1; ++x) put(x, y, color);
    };
    const auto line = [&put](int x0, int y0, int x1, int y1,
                             IconColor color, int thickness) {
        const int steps = std::max(std::abs(x1 - x0), std::abs(y1 - y0));
        for (int step = 0; step <= std::max(steps, 1); ++step) {
            const float t = static_cast<float>(step) / static_cast<float>(std::max(steps, 1));
            const int x = static_cast<int>(std::lround(x0 + (x1 - x0) * t));
            const int y = static_cast<int>(std::lround(y0 + (y1 - y0) * t));
            for (int oy = -thickness; oy <= thickness; ++oy)
                for (int ox = -thickness; ox <= thickness; ++ox)
                    if (ox * ox + oy * oy <= thickness * thickness + 1)
                        put(x + ox, y + oy, color);
        }
    };

    const bool item = key.rfind("minefade_", 0u) == 0u;
    if (item) {
        const bool armor = contains("helmet") || contains("chestplate") ||
                           contains("leggings") || contains("boots");
        if (contains("stick")) {
            line(3, 13, 12, 3, outline, 1);
            line(4, 12, 12, 4, {157u, 106u, 59u}, 0);
            put(10, 5, highlight);
        } else if (armor) {
            if (contains("helmet")) {
                rect(3, 5, 12, 8, outline);
                rect(4, 4, 11, 7, material);
                rect(2, 8, 13, 9, material);
                put(5, 5, highlight); put(10, 5, highlight);
            } else if (contains("chestplate")) {
                rect(4, 3, 11, 12, outline);
                rect(5, 4, 10, 11, material);
                rect(3, 5, 4, 10, material);
                rect(11, 5, 12, 10, material);
                rect(6, 4, 7, 6, highlight);
            } else if (contains("leggings")) {
                rect(3, 2, 12, 7, outline);
                rect(4, 3, 11, 6, material);
                rect(4, 7, 7, 13, outline);
                rect(9, 7, 12, 13, outline);
                rect(5, 8, 6, 12, material);
                rect(10, 8, 11, 12, material);
            } else {
                rect(2, 7, 7, 13, outline); rect(9, 7, 14, 13, outline);
                rect(3, 8, 6, 12, material); rect(10, 8, 13, 12, material);
                put(4, 8, highlight); put(11, 8, highlight);
            }
        } else if (contains("ingot") || contains("raw_") ||
                   contains("_diamond") || contains("_emerald")) {
            for (int y = 3; y <= 12; ++y) {
                const int half = y <= 7 ? y - 2 : 12 - y;
                const int left = 7 - std::min(5, half);
                const int right = 8 + std::min(5, half);
                for (int x = left; x <= right; ++x) put(x, y, outline);
            }
            for (int y = 4; y <= 11; ++y) {
                const int half = y <= 7 ? y - 3 : 11 - y;
                const int left = 7 - std::min(4, half);
                const int right = 8 + std::min(4, half);
                for (int x = left; x <= right; ++x)
                    put(x, y, ((x + y) % 5 == 0) ? highlight : material);
            }
            put(7, 5, highlight); put(8, 6, highlight);
        } else {
            // All five tools share a clear wooden handle, with a distinct material head.
            line(4, 13, 11, 6, outline, 1);
            line(5, 12, 11, 7, {151u, 101u, 55u}, 0);
            if (contains("pickaxe")) {
                line(3, 5, 13, 4, outline, 2);
                line(4, 5, 12, 4, material, 1);
                put(4, 4, highlight); put(12, 3, highlight);
            } else if (contains("axe")) {
                rect(3, 3, 7, 8, outline);
                rect(4, 4, 7, 7, material);
                put(5, 4, highlight);
            } else if (contains("shovel")) {
                line(9, 5, 13, 2, outline, 2);
                line(9, 5, 12, 3, material, 1);
                put(12, 3, highlight);
            } else if (contains("hoe")) {
                line(8, 5, 13, 3, outline, 1);
                line(9, 5, 12, 3, material, 0);
                put(12, 3, highlight);
            } else {
                line(8, 7, 13, 2, outline, 2);
                line(9, 6, 12, 3, material, 1);
                line(7, 8, 10, 7, outline, 1);
                line(7, 8, 9, 7, {196u, 151u, 92u}, 0);
            }
        }
        return pixels;
    }

    // A deterministic, tile-sized fallback for blocks when the atlas cannot be read.
    for (int y = 0; y < 16; ++y) {
        for (int x = 0; x < 16; ++x) {
            const int variation = ((x * 13 + y * 7 +
                static_cast<int>(key.size()) * 3) % 17) - 8;
            IconColor shade{
                static_cast<std::uint8_t>(std::clamp(static_cast<int>(material[0]) + variation, 0, 255)),
                static_cast<std::uint8_t>(std::clamp(static_cast<int>(material[1]) + variation, 0, 255)),
                static_cast<std::uint8_t>(std::clamp(static_cast<int>(material[2]) + variation, 0, 255))
            };
            if (key == "grass") {
                shade = y < 4 ? IconColor{82u, 151u, 55u} :
                                 IconColor{static_cast<std::uint8_t>(124 + variation),
                                           static_cast<std::uint8_t>(84 + variation),
                                           static_cast<std::uint8_t>(54 + variation)};
                if (y < 4 && (x + y * 3) % 7 == 0) shade = {113u, 177u, 69u};
                if (y >= 4 && (x * 7 + y * 5) % 19 == 0) shade = {91u, 61u, 41u};
            } else if (contains("ore") || contains("ancient_debris")) {
                const int fleck = (x * 7 + y * 11 + static_cast<int>(key.size())) % 23;
                if (fleck < 4) shade = highlight;
                else if (fleck == 4 || fleck == 5) shade = outline;
            } else if (contains("log")) {
                if (y < 3 || y > 12) shade = highlight;
                if ((x + static_cast<int>(key.size())) % 5 == 0) shade = outline;
            } else if (contains("leaves")) {
                if ((x * 5 + y * 9) % 13 < 3) shade = highlight;
                if ((x * 7 + y * 3) % 17 == 0) shade = outline;
            }
            put(x, y, shade);
        }
    }
    return pixels;
}

#define UI_LOGE(...) __android_log_print(ANDROID_LOG_ERROR, kTag, __VA_ARGS__)

constexpr char kVertexShader[] = R"(
#version 300 es
precision highp float;
layout(location=0) in vec2 aPosition;
layout(location=1) in vec4 aColour;
layout(location=2) in vec2 aTexCoord;
uniform vec2 uViewport;
uniform vec2 uTranslation;
out vec4 vColour;
out vec2 vTexCoord;
void main() {
    vec2 p = aPosition + uTranslation;
    vec2 clip = vec2((p.x / uViewport.x) * 2.0 - 1.0,
                     1.0 - (p.y / uViewport.y) * 2.0);
    gl_Position = vec4(clip, 0.0, 1.0);
    vColour = aColour;
    vTexCoord = aTexCoord;
}
)";

constexpr char kFragmentShader[] = R"(
#version 300 es
precision mediump float;
in vec4 vColour;
in vec2 vTexCoord;
uniform sampler2D uTexture;
uniform int uTextured;
out vec4 outColour;
void main() {
    vec4 texel = uTextured == 1 ? texture(uTexture, vTexCoord) : vec4(1.0);
    outColour = vColour * texel;
}
)";
}

RmlUiOpenGLES::~RmlUiOpenGLES() { Shutdown(); }

GLuint RmlUiOpenGLES::CompileShader(GLenum type, const char* source) {
    const GLuint shader = glCreateShader(type);
    if (shader == 0) {
        const GLenum error = glGetError();
        char code[24]{};
        std::snprintf(code, sizeof(code), "0x%04X", static_cast<unsigned int>(error));
        lastError_ = std::string("glCreateShader falló (GL ") + code + ").";
        return 0;
    }
    glShaderSource(shader, 1, &source, nullptr);
    glCompileShader(shader);
    GLint success = GL_FALSE;
    glGetShaderiv(shader, GL_COMPILE_STATUS, &success);
    if (success != GL_TRUE) {
        GLint length = 0;
        glGetShaderiv(shader, GL_INFO_LOG_LENGTH, &length);
        std::string log(static_cast<std::size_t>(std::max(length, 1)), '\0');
        glGetShaderInfoLog(shader, length, nullptr, log.data());
        lastError_ = std::string("Compilación del shader de RmlUi: ") + log;
        UI_LOGE("%s", lastError_.c_str());
        glDeleteShader(shader);
        return 0;
    }
    return shader;
}

bool RmlUiOpenGLES::Initialise() {
    Shutdown();
    lastError_.clear();
    while (glGetError() != GL_NO_ERROR) { }
    if (glGetString(GL_VERSION) == nullptr) {
        lastError_ = "No hay un contexto OpenGL ES actual en el hilo de renderizado.";
        UI_LOGE("%s", lastError_.c_str());
        return false;
    }
    const GLuint vertex = CompileShader(GL_VERTEX_SHADER, kVertexShader);
    const GLuint fragment = CompileShader(GL_FRAGMENT_SHADER, kFragmentShader);
    if (vertex == 0 || fragment == 0) {
        if (vertex != 0) glDeleteShader(vertex);
        if (fragment != 0) glDeleteShader(fragment);
        if (lastError_.empty()) lastError_ = "No se pudieron crear los shaders OpenGL ES de la interfaz.";
        return false;
    }
    program_ = glCreateProgram();
    if (program_ == 0) {
        const GLenum error = glGetError();
        char code[24]{};
        std::snprintf(code, sizeof(code), "0x%04X", static_cast<unsigned int>(error));
        lastError_ = std::string("glCreateProgram de RmlUi falló (GL ") + code + ").";
        glDeleteShader(vertex);
        glDeleteShader(fragment);
        return false;
    }
    glAttachShader(program_, vertex);
    glAttachShader(program_, fragment);
    glLinkProgram(program_);
    glDeleteShader(vertex);
    glDeleteShader(fragment);

    GLint linked = GL_FALSE;
    glGetProgramiv(program_, GL_LINK_STATUS, &linked);
    if (linked != GL_TRUE) {
        GLint length = 0;
        glGetProgramiv(program_, GL_INFO_LOG_LENGTH, &length);
        std::string log(static_cast<std::size_t>(std::max(length, 1)), '\0');
        glGetProgramInfoLog(program_, length, nullptr, log.data());
        lastError_ = std::string("Enlace del shader de RmlUi: ") + log;
        UI_LOGE("%s", lastError_.c_str());
        glDeleteProgram(program_);
        program_ = 0;
        return false;
    }

    viewportLocation_ = glGetUniformLocation(program_, "uViewport");
    translationLocation_ = glGetUniformLocation(program_, "uTranslation");
    texturedLocation_ = glGetUniformLocation(program_, "uTextured");
    samplerLocation_ = glGetUniformLocation(program_, "uTexture");
    if (viewportLocation_ < 0 || translationLocation_ < 0 || texturedLocation_ < 0 || samplerLocation_ < 0) {
        lastError_ = "El shader de RmlUi no expuso todos los uniforms requeridos.";
        UI_LOGE("%s", lastError_.c_str());
        Shutdown();
        return false;
    }
    glUseProgram(program_);
    glUniform1i(samplerLocation_, 0);
    glUseProgram(0);
    if (const GLenum error = glGetError(); error != GL_NO_ERROR) {
        char code[24]{};
        std::snprintf(code, sizeof(code), "0x%04X", static_cast<unsigned int>(error));
        lastError_ = std::string("Error OpenGL ES al preparar RmlUi (GL ") + code + ").";
        UI_LOGE("%s", lastError_.c_str());
        Shutdown();
        return false;
    }
    return true;
}

void RmlUiOpenGLES::ReleaseGeometryObject(Geometry& geometry) {
    if (geometry.ebo != 0) glDeleteBuffers(1, &geometry.ebo);
    if (geometry.vbo != 0) glDeleteBuffers(1, &geometry.vbo);
    if (geometry.vao != 0) glDeleteVertexArrays(1, &geometry.vao);
    geometry = {};
}

void RmlUiOpenGLES::Shutdown() {
    for (auto& item : geometries_) ReleaseGeometryObject(item.second);
    geometries_.clear();
    for (const auto& item : textures_) {
        const GLuint texture = item.second.object;
        if (texture != 0) glDeleteTextures(1, &texture);
    }
    textures_.clear();
    textureCache_.clear();
    blockAtlasPixels_.clear();
    blockAtlasWidth_=blockAtlasHeight_=0;
    if (program_ != 0) glDeleteProgram(program_);
    program_ = 0;
    viewportLocation_ = translationLocation_ = texturedLocation_ = samplerLocation_ = -1;
}

void RmlUiOpenGLES::SetViewport(int width, int height) {
    width_ = std::max(width, 1);
    height_ = std::max(height, 1);
}

void RmlUiOpenGLES::SetBlockAtlas(const std::uint8_t* pixels,std::size_t bytes,
                                  int width,int height) {
    ++blockAtlasVersion_;
    if (pixels == nullptr ||
        width != static_cast<int>(kBlockAtlasWidth) ||
        height != static_cast<int>(kBlockAtlasHeight)) {
        UI_LOGE("RmlUi atlas dimensions do not match the generated manifest: %dx%d",
                width, height);
        blockAtlasPixels_.clear();
        blockAtlasWidth_ = blockAtlasHeight_ = 0;
        return;
    }
    if (bytes < kBlockAtlasByteCount) {
        UI_LOGE("RmlUi block atlas is truncated: %zu < %zu",
                bytes, kBlockAtlasByteCount);
        blockAtlasPixels_.clear();
        blockAtlasWidth_ = blockAtlasHeight_ = 0;
        return;
    }
    blockAtlasPixels_.assign(pixels, pixels + kBlockAtlasByteCount);
    blockAtlasWidth_ = width;
    blockAtlasHeight_ = height;
}

Rml::CompiledGeometryHandle RmlUiOpenGLES::CompileGeometry(
    Rml::Span<const Rml::Vertex> vertices, Rml::Span<const int> indices) {
    if (vertices.empty() || indices.empty()) return 0;
    Geometry geometry;
    glGenVertexArrays(1, &geometry.vao);
    glGenBuffers(1, &geometry.vbo);
    glGenBuffers(1, &geometry.ebo);
    if (geometry.vao == 0 || geometry.vbo == 0 || geometry.ebo == 0) {
        ReleaseGeometryObject(geometry);
        return 0;
    }

    std::vector<std::uint32_t> packedIndices;
    packedIndices.reserve(indices.size());
    for (const int index : indices) {
        if (index < 0 || static_cast<std::size_t>(index) >= vertices.size()) {
            ReleaseGeometryObject(geometry);
            return 0;
        }
        packedIndices.push_back(static_cast<std::uint32_t>(index));
    }

    glBindVertexArray(geometry.vao);
    glBindBuffer(GL_ARRAY_BUFFER, geometry.vbo);
    glBufferData(GL_ARRAY_BUFFER, static_cast<GLsizeiptr>(vertices.size() * sizeof(Rml::Vertex)),
                 vertices.data(), GL_STATIC_DRAW);
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, geometry.ebo);
    glBufferData(GL_ELEMENT_ARRAY_BUFFER,
                 static_cast<GLsizeiptr>(packedIndices.size() * sizeof(std::uint32_t)),
                 packedIndices.data(), GL_STATIC_DRAW);

    glEnableVertexAttribArray(0);
    glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, sizeof(Rml::Vertex),
                          reinterpret_cast<const void*>(offsetof(Rml::Vertex, position)));
    glEnableVertexAttribArray(1);
    glVertexAttribPointer(1, 4, GL_UNSIGNED_BYTE, GL_TRUE, sizeof(Rml::Vertex),
                          reinterpret_cast<const void*>(offsetof(Rml::Vertex, colour)));
    glEnableVertexAttribArray(2);
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, sizeof(Rml::Vertex),
                          reinterpret_cast<const void*>(offsetof(Rml::Vertex, tex_coord)));
    glBindVertexArray(0);
    glBindBuffer(GL_ARRAY_BUFFER, 0);

    geometry.indexCount = static_cast<GLsizei>(packedIndices.size());
    const std::uintptr_t id = nextGeometry_++;
    geometries_.emplace(id, geometry);
    return static_cast<Rml::CompiledGeometryHandle>(id);
}

void RmlUiOpenGLES::RenderGeometry(Rml::CompiledGeometryHandle handle, Rml::Vector2f translation,
                                   Rml::TextureHandle textureHandle) {
    const auto geometry = geometries_.find(static_cast<std::uintptr_t>(handle));
    if (geometry == geometries_.end() || program_ == 0) return;

    GLuint texture = 0;
    if (textureHandle != 0) {
        const auto found = textures_.find(static_cast<std::uintptr_t>(textureHandle));
        if (found != textures_.end()) texture = found->second.object;
    }

    glUseProgram(program_);
    glUniform2f(viewportLocation_, static_cast<float>(width_), static_cast<float>(height_));
    glUniform2f(translationLocation_, translation.x, translation.y);
    glUniform1i(texturedLocation_, texture != 0 ? 1 : 0);
    glActiveTexture(GL_TEXTURE0);
    glBindTexture(GL_TEXTURE_2D, texture);
    glEnable(GL_BLEND);
    glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE);
    glBindVertexArray(geometry->second.vao);
    glDrawElements(GL_TRIANGLES, geometry->second.indexCount, GL_UNSIGNED_INT, nullptr);
    glBindVertexArray(0);
    glBindTexture(GL_TEXTURE_2D, 0);
    glUseProgram(0);
}

void RmlUiOpenGLES::ReleaseGeometry(Rml::CompiledGeometryHandle handle) {
    const auto found = geometries_.find(static_cast<std::uintptr_t>(handle));
    if (found == geometries_.end()) return;
    ReleaseGeometryObject(found->second);
    geometries_.erase(found);
}

Rml::TextureHandle RmlUiOpenGLES::LoadTexture(Rml::Vector2i& textureDimensions,const Rml::String& source) {
    constexpr char prefix[] = "minefade://block/";
    const std::string uri = source;
    if (uri.rfind(prefix, 0) != 0) {
        if (!modTextureLoader_) {
            UI_LOGE("Unsupported RmlUi texture URI: %s", source.c_str());
            return 0;
        }
        const std::string cacheKey = "mod|" + uri;
        const auto cached = textureCache_.find(cacheKey);
        if (cached != textureCache_.end()) {
            const auto resource = textures_.find(cached->second);
            if (resource != textures_.end()) {
                ++resource->second.references;
                textureDimensions = {16, 16};
                return static_cast<Rml::TextureHandle>(cached->second);
            }
            textureCache_.erase(cached);
        }
        std::vector<std::uint8_t> pixels;
        int width = 0;
        int height = 0;
        if (!modTextureLoader_(uri, pixels, width, height) ||
            width != 16 || height != 16 || pixels.size() != 1024u) {
            UI_LOGE("Rejected mod UI texture (expected a sandboxed 16x16 RGBA resource): %s",
                    source.c_str());
            return 0;
        }
        textureDimensions = {width, height};
        const Rml::TextureHandle handle = CreateTexture(
            Rml::Span<const Rml::byte>(
                reinterpret_cast<const Rml::byte*>(pixels.data()), pixels.size()),
            textureDimensions, GL_LINEAR);
        if (handle == 0) return 0;
        const auto resource = textures_.find(static_cast<std::uintptr_t>(handle));
        if (resource != textures_.end()) {
            resource->second.cacheKey = cacheKey;
            textureCache_[cacheKey] = static_cast<std::uintptr_t>(handle);
        }
        return handle;
    }
    const char* begin = uri.data() + (sizeof(prefix) - 1u);
    const char* end = uri.data() + uri.size();
    int blockId = -1;
    const auto parsed = std::from_chars(begin, end, blockId);
    if (begin == end || parsed.ec != std::errc{} || parsed.ptr != end || blockId < 0) {
        UI_LOGE("Invalid block ID in RmlUi texture URI: %s", source.c_str());
        return 0;
    }

    const BlockDefinition* definition = GetBlockDefinition(static_cast<BlockId>(blockId));
    if (definition == nullptr) {
        UI_LOGE("RmlUi block icon references unknown BlockId %d", blockId);
        return 0;
    }

    const std::string cacheKey = std::to_string(blockAtlasVersion_) + "|" + uri;
    const auto cached = textureCache_.find(cacheKey);
    if (cached != textureCache_.end()) {
        const auto resource = textures_.find(cached->second);
        if (resource != textures_.end()) {
            ++resource->second.references;
            textureDimensions = {static_cast<int>(kBlockAtlasTileSize),
                                 static_cast<int>(kBlockAtlasTileSize)};
            return static_cast<Rml::TextureHandle>(cached->second);
        }
        textureCache_.erase(cached);
    }

    const auto createFallbackIcon = [&]() -> Rml::TextureHandle {
        std::vector<std::uint8_t> fallback = BuildFallbackBlockIcon(
            definition->key != nullptr ? std::string_view(definition->key) : std::string_view("unknown"));
        textureDimensions = {16, 16};
        const Rml::TextureHandle fallbackHandle = CreateTexture(
            Rml::Span<const Rml::byte>(
                reinterpret_cast<const Rml::byte*>(fallback.data()), fallback.size()),
            textureDimensions, GL_NEAREST);
        if (fallbackHandle == 0) {
            UI_LOGE("Unable to create fallback icon for block %d (%s)",
                    blockId, source.c_str());
            return 0;
        }
        const auto resource = textures_.find(static_cast<std::uintptr_t>(fallbackHandle));
        if (resource != textures_.end()) {
            resource->second.cacheKey = cacheKey;
            textureCache_[cacheKey] = static_cast<std::uintptr_t>(fallbackHandle);
        }
        return fallbackHandle;
    };

    if (blockAtlasPixels_.empty() ||
        blockAtlasWidth_ != static_cast<int>(kBlockAtlasWidth) ||
        blockAtlasHeight_ != static_cast<int>(kBlockAtlasHeight)) {
        UI_LOGE("RmlUi atlas unavailable for %s; generating a procedural icon", source.c_str());
        return createFallbackIcon();
    }

    const bool syntheticItem = definition->key != nullptr &&
        std::string_view(definition->key).rfind("minefade_", 0u) == 0u;
    const std::size_t tile = syntheticItem ? definition->tileTop : definition->tileSide;
    const std::size_t tileLimit = GetBlockDefinitionCount() * 3u;
    if (tile >= tileLimit || tile >= kBlockAtlasTileCount) {
        UI_LOGE("Block %d maps to invalid atlas tile %zu; generating a fallback icon",
                blockId, tile);
        return createFallbackIcon();
    }

    const std::size_t column = tile % kBlockAtlasColumns;
    const std::size_t row = tile / kBlockAtlasColumns;
    const std::size_t x0 = column * kBlockAtlasCellSize + kBlockAtlasPadding;
    const std::size_t y0 = row * kBlockAtlasCellSize + kBlockAtlasPadding;
    const std::size_t tileSize = kBlockAtlasTileSize;
    if (x0 + tileSize > static_cast<std::size_t>(blockAtlasWidth_) ||
        y0 + tileSize > static_cast<std::size_t>(blockAtlasHeight_)) {
        UI_LOGE("Block %d atlas tile %zu exceeds manifest dimensions; generating a fallback icon",
                blockId, tile);
        return createFallbackIcon();
    }

    std::vector<Rml::byte> pixels(tileSize * tileSize * 4u);
    for (std::size_t y = 0; y < tileSize; ++y) {
        const std::size_t sourceOffset =
            ((y0 + y) * static_cast<std::size_t>(blockAtlasWidth_) + x0) * 4u;
        const std::size_t destinationOffset = y * tileSize * 4u;
        std::memcpy(pixels.data() + destinationOffset,
                    blockAtlasPixels_.data() + sourceOffset, tileSize * 4u);
    }

    textureDimensions = {
        static_cast<int>(tileSize),
        static_cast<int>(tileSize)
    };
    const Rml::TextureHandle handle = CreateTexture(
        Rml::Span<const Rml::byte>(pixels.data(), pixels.size()),
        textureDimensions, GL_NEAREST);
    if (handle == 0) {
        UI_LOGE("Atlas tile upload failed for block %d; generating a fallback icon", blockId);
        return createFallbackIcon();
    }

    const auto resource = textures_.find(static_cast<std::uintptr_t>(handle));
    if (resource != textures_.end()) {
        resource->second.cacheKey = cacheKey;
        textureCache_[cacheKey] = static_cast<std::uintptr_t>(handle);
    }
    return handle;
}

Rml::TextureHandle RmlUiOpenGLES::GenerateTexture(
    Rml::Span<const Rml::byte> source, Rml::Vector2i sourceDimensions) {
    return CreateTexture(source, sourceDimensions, GL_LINEAR);
}

Rml::TextureHandle RmlUiOpenGLES::CreateTexture(
    Rml::Span<const Rml::byte> source, Rml::Vector2i sourceDimensions, GLint filter) {
    if (source.empty() || sourceDimensions.x <= 0 || sourceDimensions.y <= 0) return 0;
    const std::size_t width = static_cast<std::size_t>(sourceDimensions.x);
    const std::size_t height = static_cast<std::size_t>(sourceDimensions.y);
    if (width > std::numeric_limits<std::size_t>::max() / height / 4u) return 0;
    const std::size_t expected = width * height * 4u;
    if (source.size() < expected) return 0;

    GLint previousActiveTexture = GL_TEXTURE0;
    GLint previousTexture = 0;
    GLint previousUnpackAlignment = 4;
    GLint previousUnpackRowLength = 0;
    GLint previousUnpackSkipPixels = 0;
    GLint previousUnpackSkipRows = 0;
    GLint previousPixelUnpackBuffer = 0;
    glGetIntegerv(GL_ACTIVE_TEXTURE, &previousActiveTexture);
    glActiveTexture(GL_TEXTURE0);
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &previousTexture);
    glGetIntegerv(GL_UNPACK_ALIGNMENT, &previousUnpackAlignment);
    glGetIntegerv(GL_UNPACK_ROW_LENGTH, &previousUnpackRowLength);
    glGetIntegerv(GL_UNPACK_SKIP_PIXELS, &previousUnpackSkipPixels);
    glGetIntegerv(GL_UNPACK_SKIP_ROWS, &previousUnpackSkipRows);
    glGetIntegerv(GL_PIXEL_UNPACK_BUFFER_BINDING, &previousPixelUnpackBuffer);

    // RmlUi supplies a CPU pointer. A stale pixel-unpack buffer would make GLES
    // interpret that pointer as an offset into the buffer instead.
    glBindBuffer(GL_PIXEL_UNPACK_BUFFER, 0);
    GLuint texture = 0;
    glGenTextures(1, &texture);
    if (texture == 0) {
        glBindBuffer(GL_PIXEL_UNPACK_BUFFER, static_cast<GLuint>(previousPixelUnpackBuffer));
        glPixelStorei(GL_UNPACK_ALIGNMENT, previousUnpackAlignment);
        glPixelStorei(GL_UNPACK_ROW_LENGTH, previousUnpackRowLength);
        glPixelStorei(GL_UNPACK_SKIP_PIXELS, previousUnpackSkipPixels);
        glPixelStorei(GL_UNPACK_SKIP_ROWS, previousUnpackSkipRows);
        glBindTexture(GL_TEXTURE_2D, static_cast<GLuint>(previousTexture));
        glActiveTexture(static_cast<GLenum>(previousActiveTexture));
        return 0;
    }
    glBindTexture(GL_TEXTURE_2D, texture);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, filter);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, filter);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    glPixelStorei(GL_UNPACK_ROW_LENGTH, 0);
    glPixelStorei(GL_UNPACK_SKIP_PIXELS, 0);
    glPixelStorei(GL_UNPACK_SKIP_ROWS, 0);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, sourceDimensions.x, sourceDimensions.y,
                 0, GL_RGBA, GL_UNSIGNED_BYTE, source.data());
    const GLenum uploadError = glGetError();
    glBindBuffer(GL_PIXEL_UNPACK_BUFFER, static_cast<GLuint>(previousPixelUnpackBuffer));
    glPixelStorei(GL_UNPACK_ALIGNMENT, previousUnpackAlignment);
    glPixelStorei(GL_UNPACK_ROW_LENGTH, previousUnpackRowLength);
    glPixelStorei(GL_UNPACK_SKIP_PIXELS, previousUnpackSkipPixels);
    glPixelStorei(GL_UNPACK_SKIP_ROWS, previousUnpackSkipRows);
    glBindTexture(GL_TEXTURE_2D, static_cast<GLuint>(previousTexture));
    glActiveTexture(static_cast<GLenum>(previousActiveTexture));
    if (uploadError != GL_NO_ERROR) {
        UI_LOGE("RmlUi texture upload failed with GLES error 0x%04X",
                static_cast<unsigned int>(uploadError));
        glDeleteTextures(1, &texture);
        return 0;
    }

    const std::uintptr_t id = nextTexture_++;
    textures_.emplace(id, TextureResource{texture, 1u, {}});
    return static_cast<Rml::TextureHandle>(id);
}

void RmlUiOpenGLES::ReleaseTexture(Rml::TextureHandle handle) {
    const auto found = textures_.find(static_cast<std::uintptr_t>(handle));
    if (found == textures_.end()) return;
    if (found->second.references > 1u) {
        --found->second.references;
        return;
    }
    if (!found->second.cacheKey.empty()) {
        const auto cached = textureCache_.find(found->second.cacheKey);
        if (cached != textureCache_.end() && cached->second == found->first)
            textureCache_.erase(cached);
    }
    if (found->second.object != 0) glDeleteTextures(1, &found->second.object);
    textures_.erase(found);
}

void RmlUiOpenGLES::EnableScissorRegion(bool enable) {
    scissorEnabled_ = enable;
    if (enable) glEnable(GL_SCISSOR_TEST);
    else glDisable(GL_SCISSOR_TEST);
}

void RmlUiOpenGLES::SetScissorRegion(Rml::Rectanglei region) {
    const int left = std::clamp(region.Left(), 0, width_);
    const int top = std::clamp(region.Top(), 0, height_);
    const int right = std::clamp(region.Right(), left, width_);
    const int bottom = std::clamp(region.Bottom(), top, height_);
    const int width = std::max(right - left, 0);
    const int height = std::max(bottom - top, 0);
    glScissor(left, std::max(height_ - bottom, 0), width, height);
}

} // namespace minefade
