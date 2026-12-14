#include "FirstPersonRenderer.h"

#include "../world/VoxelWorld.h"

#include <algorithm>
#include <cstddef>
#include <limits>
#include <string_view>

namespace minefade {

void FirstPersonRenderer::AppendSolidBox(
        std::vector<WorldVertex>& output, const Vec3& center,
        const Vec3& half, const std::array<float, 3>& color) {
    AppendCube(output, center, half, color);
}

void FirstPersonRenderer::ReleasePass(GpuPass& pass) {
    if (pass.vbo != 0) glDeleteBuffers(1, &pass.vbo);
    if (pass.vao != 0) glDeleteVertexArrays(1, &pass.vao);
    pass = {};
}

bool FirstPersonRenderer::StagePass(
        const std::vector<WorldVertex>& vertices, GpuPass& staged) {
    staged = {};
    if (vertices.empty()) return true;
    if (vertices.size() > static_cast<std::size_t>(std::numeric_limits<GLsizei>::max()) ||
        vertices.size() > static_cast<std::size_t>(std::numeric_limits<GLsizeiptr>::max()) /
                              sizeof(WorldVertex)) return false;

    // Do not let an earlier renderer error get attributed to this upload.
    for (int i = 0; i < 8 && glGetError() != GL_NO_ERROR; ++i) { }

    GLint oldVao = 0;
    GLint oldArrayBuffer = 0;
    glGetIntegerv(GL_VERTEX_ARRAY_BINDING, &oldVao);
    glGetIntegerv(GL_ARRAY_BUFFER_BINDING, &oldArrayBuffer);

    glGenVertexArrays(1, &staged.vao);
    glGenBuffers(1, &staged.vbo);
    bool valid = staged.vao != 0 && staged.vbo != 0;
    if (valid) {
        glBindVertexArray(staged.vao);
        glBindBuffer(GL_ARRAY_BUFFER, staged.vbo);
        glBufferData(GL_ARRAY_BUFFER,
                     static_cast<GLsizeiptr>(vertices.size() * sizeof(WorldVertex)),
                     vertices.data(), GL_STATIC_DRAW);
        glEnableVertexAttribArray(0);
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, sizeof(WorldVertex),
                              reinterpret_cast<const void*>(offsetof(WorldVertex, x)));
        glEnableVertexAttribArray(1);
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, sizeof(WorldVertex),
                              reinterpret_cast<const void*>(offsetof(WorldVertex, nx)));
        glEnableVertexAttribArray(2);
        glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, sizeof(WorldVertex),
                              reinterpret_cast<const void*>(offsetof(WorldVertex, r)));
        glEnableVertexAttribArray(3);
        glVertexAttribPointer(3, 2, GL_FLOAT, GL_FALSE, sizeof(WorldVertex),
                              reinterpret_cast<const void*>(offsetof(WorldVertex, u)));
        glEnableVertexAttribArray(4);
        glVertexAttribPointer(4, 1, GL_FLOAT, GL_FALSE, sizeof(WorldVertex),
                              reinterpret_cast<const void*>(offsetof(WorldVertex, atlasTile)));
        valid = glGetError() == GL_NO_ERROR;
    }

    glBindVertexArray(static_cast<GLuint>(oldVao));
    glBindBuffer(GL_ARRAY_BUFFER, static_cast<GLuint>(oldArrayBuffer));
    if (!valid) {
        ReleasePass(staged);
        return false;
    }
    staged.count = static_cast<GLsizei>(vertices.size());
    return true;
}

void FirstPersonRenderer::DrawPass(const GpuPass& pass) {
    if (pass.vao == 0 || pass.count <= 0) return;
    glBindVertexArray(pass.vao);
    glDrawArrays(GL_TRIANGLES, 0, pass.count);
    glBindVertexArray(0);
}

bool FirstPersonRenderer::Build(
        const Player& player, std::uint16_t itemId,
        const BlockDefinition* definition, bool leftHanded) {
    if (hasCache_ && cachedItemId_ == itemId &&
        cachedAppearance_ == player.appearance &&
        cachedLeftHanded_ == leftHanded) return false;

    armVertices_.clear();
    heldColorVertices_.clear();
    heldAtlasVertices_.clear();

    const float side = leftHanded ? -1.0f : 1.0f;
    const auto sleeve = player.FirstPersonSleeveColor();
    const auto skin = player.FirstPersonSkinColor();

    // Camera-space sleeve and hand: layered low-poly forms give the forearm,
    // cuff, palm, thumb and fingers a more deliberate action-game silhouette.
    // This viewmodel stays outside entity meshes, collision and player physics.
    const std::array<float, 3> sleeveShadow{
        sleeve[0] * 0.68f, sleeve[1] * 0.68f, sleeve[2] * 0.68f};
    const std::array<float, 3> sleeveHighlight{
        std::min(1.0f, sleeve[0] * 1.18f + 0.035f),
        std::min(1.0f, sleeve[1] * 1.18f + 0.035f),
        std::min(1.0f, sleeve[2] * 1.18f + 0.035f)};
    const std::array<float, 3> skinShadow{
        skin[0] * 0.78f, skin[1] * 0.78f, skin[2] * 0.78f};
    const std::array<float, 3> skinHighlight{
        std::min(1.0f, skin[0] * 1.12f + 0.025f),
        std::min(1.0f, skin[1] * 1.12f + 0.025f),
        std::min(1.0f, skin[2] * 1.12f + 0.025f)};
    AppendSolidBox(armVertices_, {side * 0.47f, -0.47f, -0.72f},
                   {0.135f, 0.245f, 0.125f}, sleeve);
    AppendSolidBox(armVertices_, {side * 0.405f, -0.285f, -0.835f},
                   {0.119f, 0.075f, 0.108f}, sleeveShadow);
    AppendSolidBox(armVertices_, {side * 0.405f, -0.275f, -0.852f},
                   {0.112f, 0.052f, 0.108f}, sleeveHighlight);
    // A narrow cuff separates the sleeve from the exposed hand.
    AppendSolidBox(armVertices_, {side * 0.337f, -0.222f, -0.895f},
                   {0.108f, 0.035f, 0.078f}, sleeveShadow);
    AppendSolidBox(armVertices_, {side * 0.337f, -0.218f, -0.907f},
                   {0.091f, 0.014f, 0.071f}, sleeveHighlight);

    // Palm and thumb are offset to form a visible grip around held objects.
    AppendSolidBox(armVertices_, {side * 0.285f, -0.158f, -0.946f},
                   {0.086f, 0.078f, 0.050f}, skin);
    AppendSolidBox(armVertices_, {side * 0.366f, -0.180f, -0.918f},
                   {0.034f, 0.064f, 0.044f}, skinShadow);
    AppendSolidBox(armVertices_, {side * 0.357f, -0.171f, -0.936f},
                   {0.027f, 0.052f, 0.037f}, skinHighlight);
    // Four stepped fingers, with darker knuckles and lighter tips.
    for (int finger = 0; finger < 4; ++finger) {
        const float fingerX = side * (0.215f + static_cast<float>(finger) * 0.040f);
        const float fingerY = -0.105f - static_cast<float>(finger % 2) * 0.006f;
        AppendSolidBox(armVertices_, {fingerX, fingerY, -0.981f},
                       {0.017f, 0.035f, 0.028f}, skinShadow);
        AppendSolidBox(armVertices_, {fingerX, fingerY + 0.009f, -1.003f},
                       {0.015f, 0.026f, 0.022f}, skin);
        AppendSolidBox(armVertices_, {fingerX, fingerY + 0.018f, -1.018f},
                       {0.012f, 0.010f, 0.009f}, skinHighlight);
    }

    if (definition != nullptr && itemId != static_cast<std::uint16_t>(BlockId::Air)) {
        const std::string_view key(definition->key);
        const Vec3 held{side * 0.235f, -0.12f, -0.965f};

        if (definition->shape != BlockShape::None) {
            // Placeable blocks use their real top/side/bottom atlas tiles.
            AppendTexturedBlockCube(heldAtlasVertices_, static_cast<BlockId>(itemId),
                                    held, {0.125f, 0.125f, 0.125f});
        } else {
            std::array<float, 3> material{0.48f, 0.30f, 0.16f};
            if (key.find("_stone_") != std::string_view::npos) material = {0.56f,0.60f,0.64f};
            else if (key.find("_coal_") != std::string_view::npos) material = {0.20f,0.23f,0.27f};
            else if (key.find("_copper_") != std::string_view::npos) material = {0.76f,0.39f,0.22f};
            else if (key.find("_iron_") != std::string_view::npos) material = {0.78f,0.82f,0.86f};
            else if (key.find("_gold_") != std::string_view::npos) material = {0.95f,0.73f,0.22f};
            else if (key.find("_diamond_") != std::string_view::npos) material = {0.18f,0.76f,0.85f};
            else if (key.find("_emerald_") != std::string_view::npos) material = {0.13f,0.72f,0.38f};
            else if (key.find("_amethyst_") != std::string_view::npos) material = {0.64f,0.35f,0.86f};
            else if (key.find("_quartz_") != std::string_view::npos) material = {0.88f,0.84f,0.75f};
            else if (key.find("_netherite_") != std::string_view::npos) material = {0.34f,0.31f,0.35f};

            const auto handle = [&]() {
                AppendSolidBox(heldColorVertices_,
                    {held.x, held.y - 0.015f, held.z},
                    {0.022f, 0.205f, 0.026f}, {0.47f,0.29f,0.14f});
            };

            if (key.find("_pickaxe") != std::string_view::npos) {
                handle();
                AppendSolidBox(heldColorVertices_, {held.x, held.y + 0.205f, held.z},
                               {0.155f,0.030f,0.035f}, material);
                AppendSolidBox(heldColorVertices_, {held.x - side * 0.135f, held.y + 0.17f, held.z},
                               {0.028f,0.075f,0.035f}, material);
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.135f, held.y + 0.17f, held.z},
                               {0.028f,0.075f,0.035f}, material);
            } else if (key.find("_axe") != std::string_view::npos) {
                handle();
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.11f, held.y + 0.16f, held.z},
                               {0.095f,0.105f,0.050f}, material);
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.16f, held.y + 0.19f, held.z},
                               {0.045f,0.075f,0.052f}, material);
            } else if (key.find("_shovel") != std::string_view::npos) {
                handle();
                AppendSolidBox(heldColorVertices_, {held.x, held.y + 0.225f, held.z},
                               {0.058f,0.092f,0.042f}, material);
                AppendSolidBox(heldColorVertices_, {held.x, held.y + 0.29f, held.z},
                               {0.038f,0.025f,0.038f}, material);
            } else if (key.find("_sword") != std::string_view::npos) {
                handle();
                AppendSolidBox(heldColorVertices_, {held.x, held.y + 0.205f, held.z},
                               {0.090f,0.025f,0.040f}, material);
                AppendSolidBox(heldColorVertices_, {held.x, held.y + 0.325f, held.z},
                               {0.043f,0.145f,0.027f}, material);
                AppendSolidBox(heldColorVertices_, {held.x, held.y + 0.48f, held.z},
                               {0.024f,0.035f,0.020f}, material);
            } else if (key.find("_hoe") != std::string_view::npos) {
                handle();
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.11f, held.y + 0.205f, held.z},
                               {0.125f,0.026f,0.032f}, material);
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.205f, held.y + 0.17f, held.z},
                               {0.027f,0.055f,0.032f}, material);
            } else if (key == "stick" || key.find("stick") != std::string_view::npos) {
                AppendSolidBox(heldColorVertices_, held, {0.014f,0.245f,0.016f},
                               {0.55f,0.36f,0.20f});
                AppendSolidBox(heldColorVertices_, {held.x,held.y + 0.035f,held.z},
                               {0.012f,0.18f,0.014f}, {0.68f,0.49f,0.29f});
            } else if (key.find("helmet") != std::string_view::npos) {
                AppendSolidBox(heldColorVertices_, held, {0.108f,0.085f,0.070f}, material);
                AppendSolidBox(heldColorVertices_, {held.x,held.y + 0.065f,held.z - 0.018f},
                               {0.112f,0.025f,0.074f}, material);
                AppendSolidBox(heldColorVertices_, {held.x,held.y - 0.015f,held.z - 0.078f},
                               {0.075f,0.018f,0.012f}, {0.12f,0.15f,0.18f});
            } else if (key.find("chestplate") != std::string_view::npos) {
                AppendSolidBox(heldColorVertices_, held, {0.112f,0.118f,0.055f}, material);
                AppendSolidBox(heldColorVertices_, {held.x - side * 0.092f,held.y + 0.075f,held.z},
                               {0.035f,0.070f,0.060f}, material);
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.092f,held.y + 0.075f,held.z},
                               {0.035f,0.070f,0.060f}, material);
                AppendSolidBox(heldColorVertices_, {held.x,held.y - 0.015f,held.z - 0.059f},
                               {0.055f,0.080f,0.010f}, {0.16f,0.18f,0.20f});
            } else if (key.find("leggings") != std::string_view::npos) {
                AppendSolidBox(heldColorVertices_, {held.x - side * 0.052f,held.y + 0.015f,held.z},
                               {0.045f,0.105f,0.052f}, material);
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.052f,held.y + 0.015f,held.z},
                               {0.045f,0.105f,0.052f}, material);
                AppendSolidBox(heldColorVertices_, {held.x,held.y + 0.118f,held.z},
                               {0.108f,0.025f,0.052f}, material);
            } else if (key.find("boots") != std::string_view::npos) {
                AppendSolidBox(heldColorVertices_, {held.x - side * 0.055f,held.y - 0.015f,held.z - 0.020f},
                               {0.050f,0.065f,0.075f}, material);
                AppendSolidBox(heldColorVertices_, {held.x + side * 0.055f,held.y - 0.015f,held.z - 0.020f},
                               {0.050f,0.065f,0.075f}, material);
                AppendSolidBox(heldColorVertices_, {held.x,held.y - 0.075f,held.z - 0.030f},
                               {0.112f,0.018f,0.080f}, {0.15f,0.15f,0.16f});
            } else {
                // Other non-placeable items retain a clear, compact silhouette.
                AppendSolidBox(heldColorVertices_, held, {0.070f,0.075f,0.045f},
                               {0.69f,0.48f,0.24f});
            }
        }
    }

    cachedAppearance_ = player.appearance;
    cachedItemId_ = itemId;
    cachedLeftHanded_ = leftHanded;
    hasCache_ = true;
    dirty_ = true;
    return true;
}

void FirstPersonRenderer::Clear() {
    armVertices_.clear();
    heldColorVertices_.clear();
    heldAtlasVertices_.clear();
    cachedItemId_ = 0xffffu;
    hasCache_ = false;
    dirty_ = true;
}

bool FirstPersonRenderer::Upload() {
    if (!dirty_) return true;

    GpuPass stagedArm{};
    GpuPass stagedColor{};
    GpuPass stagedAtlas{};
    const bool valid = StagePass(armVertices_, stagedArm) &&
                       StagePass(heldColorVertices_, stagedColor) &&
                       StagePass(heldAtlasVertices_, stagedAtlas);
    if (!valid) {
        ReleasePass(stagedArm);
        ReleasePass(stagedColor);
        ReleasePass(stagedAtlas);
        return false;
    }

    // All three CPU layers become active together; a failed layer keeps the
    // previous complete viewmodel visible until a retry succeeds.
    ReleasePass(armGpu_);
    ReleasePass(heldColorGpu_);
    ReleasePass(heldAtlasGpu_);
    armGpu_ = stagedArm;
    heldColorGpu_ = stagedColor;
    heldAtlasGpu_ = stagedAtlas;
    dirty_ = false;
    return true;
}

void FirstPersonRenderer::DrawHeldAtlas() const { DrawPass(heldAtlasGpu_); }
void FirstPersonRenderer::DrawHeldColor() const { DrawPass(heldColorGpu_); }
void FirstPersonRenderer::DrawArm() const { DrawPass(armGpu_); }

void FirstPersonRenderer::Shutdown() {
    ReleasePass(armGpu_);
    ReleasePass(heldColorGpu_);
    ReleasePass(heldAtlasGpu_);
    armVertices_.clear();
    heldColorVertices_.clear();
    heldAtlasVertices_.clear();
    cachedItemId_ = 0xffffu;
    hasCache_ = false;
    dirty_ = true;
}

} // namespace minefade
