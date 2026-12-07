    // Build only the spawn chunk synchronously so the first world frame contains terrain.
    // All neighbouring chunks are streamed by the bounded generation/mesh queues.
    ENGINE_LOGI("Building initial spawn mesh");
    world_.BuildMesh(meshBuildScratch_, static_cast<int>(std::floor(player_.position.x)),
        static_cast<int>(std::floor(player_.position.z)), 0, nullptr, nullptr, 0u, false, lodEnabled_);
    UploadWorldMesh();
    UploadTransparentWorldMesh();
    RebuildEntityMesh();
    UploadEntityMesh();
    UploadItemMesh();
    ENGINE_LOGI("Initial mesh upload complete: opaque=%zu transparent=%zu entity=%zu item=%zu",
        worldRenderer_.OpaqueVertexCount(), worldRenderer_.TransparentVertexCount(),
        entityMesh_.size(), itemMesh_.size());
    if (const GLenum error = glGetError(); error != GL_NO_ERROR) {
        char code[24]{};
        std::snprintf(code, sizeof(code), "0x%04X", static_cast<unsigned int>(error));
        return failInitialisation(std::string("Falló la construcción o transferencia de las mallas del mundo: ") + code);
    }
