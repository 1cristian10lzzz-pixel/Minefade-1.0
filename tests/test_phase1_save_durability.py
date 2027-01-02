from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "app/src/main/cpp/world/VoxelWorld.cpp").read_text(encoding="utf-8")
ENGINE = (ROOT / "app/src/main/cpp/engine/Engine.cpp").read_text(encoding="utf-8")
ACTIVITY = (ROOT / "app/src/main/java/com/minefade/nativeengine/MainActivity.java").read_text(encoding="utf-8")
SURFACE = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeSurfaceView.java").read_text(encoding="utf-8")
WORLD_MANAGER = (ROOT / "app/src/main/java/com/minefade/nativeengine/WorldManager.java").read_text(encoding="utf-8")


def test_world_save_flushes_temp_file_before_atomic_replace():
    save = WORLD[WORLD.index("bool VoxelWorld::Save("):WORLD.index("bool VoxelWorld::Load(")]
    assert "#include <fcntl.h>" in WORLD
    assert "#include <unistd.h>" in WORLD
    assert "::open(temp.c_str(), O_RDONLY | O_CLOEXEC)" in save
    assert "::fsync(tempFd)" in save
    assert "::close(tempFd)" in save
    assert "std::filesystem::rename(temp, path, ec);" in save
    assert "::open(parent.c_str(), O_RDONLY | O_DIRECTORY | O_CLOEXEC)" in save
    assert "::fsync(directoryFd)" in save


def test_activity_does_not_silently_discard_native_pause_save_failure():
    pause = ACTIVITY[ACTIVITY.index("protected void onPause()"):ACTIVITY.index("protected void onResume()")]
    resume = ACTIVITY[ACTIVITY.index("protected void onResume()"):ACTIVITY.index("protected void onDestroy()")]
    assert "lifecyclePausePending = true;" in pause
    assert "pauseNativeEngineAsync" in pause
    assert "saveFailurePending = true;" in pause
    assert "World save was not confirmed during Activity.onPause" in pause
    assert "surfaceView.pauseNativeEngine()" not in pause
    assert "if (saveFailurePending)" in resume
    assert "No se pudo confirmar el último guardado" in resume


def test_native_pause_waits_for_gl_thread_and_returns_save_result():
    method = SURFACE[SURFACE.index("public boolean pauseNativeEngine()"):
                     SURFACE.index("public boolean captureWorldPreview(")]
    assert "queueEvent(" in method
    assert "NativeBridge.nativePause()" in method
    assert "completed.await(20, TimeUnit.SECONDS)" in method
    assert "if (!saveSucceeded[0])" in method


def test_hud_sidecar_uses_the_same_hardened_atomic_writer_as_world_sidecars():
    save = ENGINE[ENGINE.index("bool Engine::SaveMinimapPreferences() const"):
                  ENGINE.index("void Engine::SetWorldOptions")]
    writer = ENGINE[ENGINE.index("bool WriteAtomicSidecar"):
                    ENGINE.index("template <typename T>")]
    assert "#include <fcntl.h>" in ENGINE and "#include <unistd.h>" in ENGINE
    assert "WriteAtomicSidecar(path, contents.data(), contents.size())" in save
    assert "O_NOFOLLOW" in writer
    assert "::fsync(descriptor)" in writer
    assert "::rename(temporary.c_str(), target.c_str())" in writer
    assert "return SyncDirectory(target);" in writer


def test_world_folder_symlinks_are_rejected_and_recursive_delete_unlinks_links():
    read = WORLD_MANAGER[WORLD_MANAGER.index("private WorldInfo read(File folder)"):
                         WORLD_MANAGER.index("private boolean write(WorldInfo info)")]
    delete = WORLD_MANAGER[WORLD_MANAGER.index("public synchronized boolean deleteWorld(WorldInfo info)"):
                           WORLD_MANAGER.index("private WorldInfo read(File folder)")]
    tree_delete = WORLD_MANAGER[WORLD_MANAGER.index("private static boolean deleteTree(File file)"):]

    assert "isSymbolicLinkIfExists(folder)" in read
    assert "isSymbolicLinkIfExists(info.directory)" in delete
    assert "isSymbolicLinkIfExists(file)" in tree_delete
    assert "Os.remove(file.getAbsolutePath())" in tree_delete
    assert tree_delete.index("isSymbolicLinkIfExists(file)") < tree_delete.index("file.listFiles()")
    assert "No se pudo eliminar de forma segura" in tree_delete


def test_legacy_world_migration_and_export_never_traverse_symlinked_world_entries():
    migration = WORLD_MANAGER[WORLD_MANAGER.index("private void migrateLegacyDefaultWorld()"):
                              WORLD_MANAGER.index("public synchronized List<WorldInfo> listWorlds()")]
    export = WORLD_MANAGER[WORLD_MANAGER.index("public synchronized boolean exportWorld"):
                           WORLD_MANAGER.index("public synchronized boolean deleteWorld")]
    assert "isSymbolicLinkIfExists(legacyFile)" in migration
    assert "isSymbolicLinkIfExists(folder)" in migration
    assert "isSymbolicLinkIfExists(destination)" in migration
    assert "isSymbolicLinkIfExists(info.directory)" in export
    assert "if (isSymbolicLinkIfExists(current)) return;" in export

def test_world_catalog_metadata_fsyncs_parent_directory_and_reports_failures():
    write = WORLD_MANAGER[WORLD_MANAGER.index("private boolean write(WorldInfo info)"):
                          WORLD_MANAGER.index("private static boolean deleteTree(File file)")]
    assert "Os.rename(temp.getAbsolutePath(), target.getAbsolutePath())" in write
    assert "syncDirectory(info.directory);" in write
    assert "Os.fsync(descriptor);" in write
    assert "OsConstants.O_RDONLY" in WORLD_MANAGER
    assert "Log.e(\"MinefadeWorlds\"" in write
    assert "world.json.tmp" in write


def test_world_preview_replacement_is_atomic_and_never_deletes_the_last_good_file():
    assert "Os.rename(temporary.getAbsolutePath(), destination.getAbsolutePath())" in SURFACE
    assert "if (destination.exists() && !destination.delete())" not in SURFACE
    assert "Could not atomically replace world preview" in SURFACE
    assert "Os.open(parent.getAbsolutePath()" in SURFACE
    assert "Os.fsync(directoryFd)" in SURFACE
    assert "output.getFD().sync()" in SURFACE


def test_native_pause_releases_all_pointer_and_held_movement_state_before_saving():
    pause = ENGINE[ENGINE.index("bool Engine::Pause()"):ENGINE.index("void Engine::Resume()")]
    assert "ui_.Touch(3, entry.first, entry.second.lastX, entry.second.lastY)" in pause
    assert "touches_.clear();" in pause
    assert "fallbackMovementButtons_.fill(false);" in pause
    assert "player_.SetCrouching(false);" in pause
    assert "ui_.SetCrouchEnabled(false);" in pause
    assert pause.index("touches_.clear();") < pause.index("SaveWorld()")


def test_all_world_sidecars_use_fsynced_atomic_replacement_and_propagate_failure():
    assert "bool SyncAndReplaceSidecar(" in ENGINE
    assert "O_RDWR | O_CLOEXEC | O_NOFOLLOW" in ENGINE
    assert "O_TRUNC | O_CLOEXEC | O_NOFOLLOW" in ENGINE
    assert "::fsync(descriptor)" in ENGINE
    assert "::rename(temporary.c_str(), target.c_str())" in ENGINE
    assert "bool WriteAtomicSidecar(" in ENGINE
    assert "return SyncDirectory(target);" in ENGINE
    save = ENGINE[ENGINE.index("bool Engine::SaveWorld()"):ENGINE.index("bool Engine::Pause()")]
    for temporary, target in (
        ("progressionTemp", "progressionPath"),
        ("gearTemp", "gearPath"),
        ("modeTemp", "modePath"),
        ("survivalTemp", "survivalPath"),
        ("durabilityTemp", "durabilityPath"),
        ("tempPath", "chestPath"),
        ("idsTemp", "idsPath"),
    ):
        assert f"SyncAndReplaceSidecar({temporary}, {target})" in save
    assert "WriteAtomicSidecar(path, bytes.data(), bytes.size())" in save
    assert "if (!protection_.Save())" in save
    assert "World mod ID registry is invalid (%s)" in save
    assert "preserving previous mapping file" in save
    assert "std::string idsFailureReason" in save
    assert "std::filesystem::remove(progressionPath" not in save
    assert "std::filesystem::remove(gearPath" not in save
    assert "std::filesystem::remove(modePath" not in save
    assert "std::filesystem::remove(survivalPath" not in save
    assert "std::filesystem::remove(durabilityPath" not in save
    assert "std::filesystem::remove(chestPath" not in save

def test_android_back_waits_for_durable_native_save_before_returning_home():
    surface = (ROOT / "app/src/main/java/com/minefade/nativeengine/MinefadeSurfaceView.java").read_text(encoding="utf-8")
    activity = (ROOT / "app/src/main/java/com/minefade/nativeengine/MainActivity.java").read_text(encoding="utf-8")
    assert "completed.await(20, TimeUnit.SECONDS)" in surface
    assert "Native pause/save completed in" in surface
    assert "Android back requested" in activity
    assert "Home return aborted because native world save was not confirmed" in activity
    assert "Native world save confirmed; returning to home menu" in activity


def test_android_fallback_multitouch_batches_moves_and_cancels_on_gl_thread():
    activity = ACTIVITY[
        ACTIVITY.index("private void clearFallbackPointerStates()"):
        ACTIVITY.index("private ProgressBar fallbackProgressBar")
    ]
    dispatch = ACTIVITY[
        ACTIVITY.index("private boolean dispatchFallbackOverlayTouch"):
        ACTIVITY.index("private void performFallbackClick")
    ]
    assert "surfaceView.dispatchFallbackCancel(pointerIds, heldActions, pointerXs, pointerYs)" in activity
    assert "surfaceView.dispatchFallbackTouches(2," in dispatch
    assert "clearFallbackPointerStates();" in dispatch
    assert "surfaceView.dispatchFallbackTouch(2, pointerId" not in dispatch
    assert "public void dispatchFallbackCancel(int[] pointerIds" in SURFACE
    assert "queueEvent(() -> {" in SURFACE[SURFACE.index("public void dispatchFallbackCancel"):]


def test_fallback_save_and_exit_only_requests_exit_after_successful_save():
    fallback = ENGINE[
        ENGINE.index("void Engine::FallbackAction"):
        ENGINE.index("void Engine::SetLastInitError")
    ]
    save_exit = fallback[fallback.index("case 5:"):fallback.index("case 10:")]
    assert "if (SaveWorld())" in save_exit
    assert "exitRequested_.store(true, std::memory_order_release);" in save_exit
    assert save_exit.index("if (SaveWorld())") < save_exit.index("exitRequested_.store")
    assert "el mundo permanece abierto" in save_exit


def test_native_save_button_reports_storage_failure_without_false_workshop_diagnosis():
    save = ENGINE[ENGINE.index('} else if (action == "save")'):
                  ENGINE.index('} else if (action == "save-exit")')]
    assert "if (SaveWorld())" in save
    assert "No se pudo confirmar el guardado" in save
    assert "revisa los ingredientes del taller" not in save


def test_fallback_hud_receives_a_real_7x7_minimap_and_visibility_flag():
    runtime = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
    assert 'output << "v4|"' in ENGINE
    assert "minimapSnapshot_.size() == 64u * 64u" in ENGINE
    assert "sourceRow = 8 + row * 8" in ENGINE
    assert "sourceColumn = 8 + column * 8" in ENGINE
    assert "(minimapVisible_ ? 1 : 0)" in ENGINE
    assert '"v4".equals(values[0])' in ACTIVITY
    assert "fallbackMinimapContainer.setVisibility(minimapVisible ? View.VISIBLE : View.GONE)" in ACTIVITY
    assert "mapData.length() != 49" in ACTIVITY
    assert "updateFallbackMinimapShape(Integer.parseInt(values[12]))" in ACTIVITY
    assert 'positionX(4u, kMinimapWidthDp)' in runtime
    assert 'positionY(4u, kMinimapHeightDp)' in runtime
    assert 'button id="map-position"' not in runtime
    assert 'AttachAction("map-position", "map-position")' not in runtime


def test_minimap_preferences_are_validated_and_atomically_persisted():
    load = ENGINE[ENGINE.index("void Engine::LoadMinimapPreferences()"):
                  ENGINE.index("bool Engine::SaveMinimapPreferences() const")]
    save = ENGINE[ENGINE.index("bool Engine::SaveMinimapPreferences() const"):
                  ENGINE.index("void Engine::SetWorldOptions")]
    assert 'magic != "MFMAP1"' in load
    assert "position < 0 || position > 3" in load
    assert "std::filesystem::is_symlink(status)" in load
    assert "WriteAtomicSidecar(path, contents.data(), contents.size())" in save
    assert "O_NOFOLLOW" in ENGINE[ENGINE.index("bool WriteAtomicSidecar"):ENGINE.index("template <typename T>")]
    assert "::fsync(descriptor)" in ENGINE[ENGINE.index("bool WriteAtomicSidecar"):ENGINE.index("template <typename T>")]
    actions = ENGINE[ENGINE.index('} else if (action == "toggle-minimap")'):
                     ENGINE.index('} else if (action == "toggle-stats")')]
    assert "if (!SaveMinimapPreferences())" in actions
    assert "no se pudo guardar la preferencia" in actions


def test_fallback_pause_reopens_without_unpausing_after_save_failure():
    fallback = ENGINE[
        ENGINE.index("void Engine::FallbackAction"):
        ENGINE.index("void Engine::SetLastInitError")
    ]
    activity = ACTIVITY[
        ACTIVITY.index("private void showFallbackPauseDialog()"):
        ACTIVITY.index("void showCommandDialog()")
    ]
    ensure_pause = fallback[fallback.index("case 12:"):fallback.index("default:")]
    assert "if (!paused_) Pause();" in ensure_pause
    assert "pauseVisible_ = true;" in ensure_pause
    assert "surfaceView.dispatchFallbackAction(12, true);" in activity
    assert "surfaceView.dispatchFallbackAction(3, true);" not in activity


def test_native_pause_cancels_all_transient_actions_not_only_pointer_movement():
    pause = ENGINE[ENGINE.index("bool Engine::Pause()"):ENGINE.index("void Engine::Resume()")]
    for statement in (
        "miningPointerId_ = -1;",
        "miningElapsed_ = 0.0f;",
        "SetTargetBlock({}, 0.0f);",
        "eatHeld_ = false;",
        "eatHoldConsumed_ = false;",
        "ignoreEatClick_ = false;",
        "pendingMeleeAttack_ = false;",
        "sprintEnabled_ = false;",
    ):
        assert statement in pause
    assert pause.index("touches_.clear();") < pause.index("SaveWorld()")
    assert pause.index("pendingMeleeAttack_ = false;") < pause.index("SaveWorld()")


def test_local_world_has_throttled_periodic_durable_autosave():
    header = (ROOT / "app/src/main/cpp/engine/Engine.h").read_text(encoding="utf-8")
    render = ENGINE[ENGINE.index("void Engine::Render()"):ENGINE.index("void Engine::Touch(")]
    save = ENGINE[ENGINE.index("bool Engine::SaveWorld()"):ENGINE.index("bool Engine::Pause()")]
    assert "lastWorldAutosave_" in header
    assert "std::chrono::seconds(120)" in render
    assert "(!multiplayerMode_ || multiplayerSlot_ == 0)" in render
    assert "Periodic world autosave completed" in render
    assert "No se pudo completar el guardado automático" in render
    assert "lastWorldAutosave_ = std::chrono::steady_clock::now();" in save


def test_android_lifecycle_and_return_home_do_not_block_main_thread_for_world_save():
    home = ACTIVITY[
        ACTIVITY.index("private void showHome()"):
        ACTIVITY.index("private void finishShowHome()")
    ]
    pause = ACTIVITY[
        ACTIVITY.index("protected void onPause()"):
        ACTIVITY.index("protected void onResume()")
    ]
    surface = SURFACE[
        SURFACE.index("public void pauseNativeEngineAsync"):
        SURFACE.index("public boolean pauseNativeEngine()")
    ]
    assert "pauseNativeEngineAsync" in home
    assert "pauseNativeEngine()" not in home
    assert "homeTransitionPending" in home
    assert "pauseNativeEngineAsync" in pause
    assert "CountDownLatch" not in pause
    assert "queueEvent(() -> {" in surface
    assert "post(() -> callback.onComplete(result))" in surface


def test_fallback_save_failure_reaches_android_as_a_user_visible_message():
    header = (ROOT / "app/src/main/cpp/engine/Engine.h").read_text(encoding="utf-8")
    bridge = (ROOT / "app/src/main/cpp/NativeEngine.cpp").read_text(encoding="utf-8")
    java_bridge = (ROOT / "app/src/main/java/com/minefade/nativeengine/NativeBridge.java").read_text(encoding="utf-8")
    exit_poll = ACTIVITY[ACTIVITY.index("private final Runnable exitPoll"):
                         ACTIVITY.index("private final Runnable engineTimeout")]
    assert "saveFailureRequested_" in header
    assert "ConsumeSaveFailureRequest()" in header
    assert "nativeConsumeSaveFailure" in bridge
    assert "nativeConsumeSaveFailure" in java_bridge
    assert "NativeBridge.nativeConsumeSaveFailure()" in exit_poll
    assert "El mundo sigue abierto y en pausa" in exit_poll


def test_hud_editor_confirms_only_a_durable_shared_layout_save():
    layout = (ROOT / "app/src/main/java/com/minefade/nativeengine/HudControlLayout.java").read_text(encoding="utf-8")
    activity = ACTIVITY[
        ACTIVITY.index("private void showHudLayoutEditor()"):
        ACTIVITY.index("private void closeHudLayoutEditor()")
    ]
    assert "public static boolean save(Context context, float[] values)" in layout
    assert ".putString(LAYOUT_KEY, encoded.toString()).commit()" in layout
    assert "final boolean saved = HudControlLayout.save(MainActivity.this, layout);" in activity
    assert "pero no se pudieron guardar en el dispositivo" in activity
    assert "surfaceView.setHudControlLayout(layout)" in activity


def test_minimap_is_exactly_64_by_64_centered_and_drawn_as_one_rgba_texture():
    render = ENGINE[ENGINE.index("void Engine::Render()"):ENGINE.index("void Engine::Touch(")]
    runtime = (ROOT / "app/src/main/cpp/ui/RmlUiRuntime.cpp").read_text(encoding="utf-8")
    renderer = (ROOT / "app/src/main/cpp/ui/RmlUiOpenGLES.cpp").read_text(encoding="utf-8")
    assert "constexpr int size = 64;" in render
    assert "constexpr int half = size / 2;" in render
    assert "for (int row = 0; row < size; ++row)" in render
    assert "for (int column = 0; column < size; ++column)" in render
    assert "data[static_cast<std::size_t>(half * size + half)] = '@';" in render
    assert "centerX + column - half, centerZ + row - half" in render
    assert "world_.MinimapRegionRevision(centerX, centerZ, 32)" in render
    assert "const bool canShift = cacheCompatible" in render
    assert "const int oldRow = row + deltaZ;" in render
    assert "const int oldColumn = column + deltaX;" in render
    assert "samples[destination] = minimapSurfaceSnapshot_[" in render
    assert "classifySurface(samples[index])" in render
    assert "minimapSurfaceSnapshot_ = std::move(samples)" in render
    assert "minimapWorldRevision_ == revision" in render
    assert "gridData.size() != 64u * 64u" in runtime
    assert "renderer_.SetMinimapPixels(pixels.data(), pixels.size(), 64, 64);" in runtime
    assert "width > 128 || height > 128" in renderer
    assert "minimapPixels_" in renderer


def test_fallback_minimap_preserves_visibility_and_square_or_round_shape():
    assert 'output << "v4|"' in ENGINE
    assert "(minimapVisible_ ? 1 : 0) << '|' << minimapShape_" in ENGINE
    assert '"v4".equals(values[0])' in ACTIVITY
    assert "updateFallbackMinimapShape(Integer.parseInt(values[12]))" in ACTIVITY
    assert "GradientDrawable.OVAL" in ACTIVITY
    assert "GradientDrawable.RECTANGLE" in ACTIVITY
    assert "fallbackMinimapShape == shape" in ACTIVITY
    assert "if (!mapData.equals(fallbackMinimapData))" in ACTIVITY
    for tile in ("case 's':", "case '*':", "case '#':", "case ':':", "case '?':", "case '~':"):
        assert tile in ACTIVITY
    assert 'statusButton("Ⅱ", false)' in ACTIVITY


def test_native_and_android_default_hud_layouts_match_and_keep_vitals_clear_of_hotbar():
    header = (ROOT / "app/src/main/cpp/engine/Engine.h").read_text(encoding="utf-8")
    layout = (ROOT / "app/src/main/java/com/minefade/nativeengine/HudControlLayout.java").read_text(encoding="utf-8")
    assert "0.98f, 0.02f, 0.98f, 0.20f, 0.02f, 0.78f" in header
    assert "0.98f, 0.02f,                        // fps + top action row at the right edge" in layout
    assert "0.98f, 0.20f,                        // live minimap below the top action row" in layout
    assert "0.02f, 0.78f                         // health, hunger, xp" in layout
    # The default vitals rail ends before the quickbar begins at common phone sizes.
    for height in (640, 720, 844, 932):
        vitals_top = 0.78 * (height - 58)
        quickbar_top = 0.90 * (height - 44)
        assert vitals_top + 58 <= quickbar_top


def test_android_hud_respects_display_cutouts_and_system_safe_insets():
    assert "LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES" in ACTIVITY
    assert "root.setOnApplyWindowInsetsListener" in ACTIVITY
    assert "insets.getDisplayCutout()" in ACTIVITY
    for inset in ("getSafeInsetLeft()", "getSafeInsetTop()", "getSafeInsetRight()", "getSafeInsetBottom()"):
        assert inset in ACTIVITY
    assert "view.setPadding(left, top, right, bottom);" in ACTIVITY
    assert "root.requestApplyInsets();" in ACTIVITY



def test_world_mod_id_registry_rejects_corruption_with_a_specific_reason_and_preserves_old_file():
    save = ENGINE[ENGINE.index("bool Engine::SaveWorld()"):ENGINE.index("bool Engine::Pause()")]
    assert "previous registry header is truncated" in save
    assert "previous registry magic is not MFMODID1" in save
    assert "previous registry version is unsupported" in save
    assert "previous mapping ID " in save
    assert "previous mapping has invalid namespaced key" in save
    assert "previous registry repeats namespaced key" in save
    assert "preserving previous mapping file at %s" in save
    assert "std::filesystem::remove(idsPath" not in save


def test_world_mod_id_registry_reports_the_source_of_new_mapping_collisions():
    save = ENGINE[ENGINE.index("bool Engine::SaveWorld()"):ENGINE.index("bool Engine::Pause()")]
    assert "world_.UsedModBlocks()" in save
    assert 'keepMapping(entry.runtimeId, entry.namespacedId, "world chunk")' in save
    assert 'addInventoryModId(encoded, "inventory")' in save
    assert '"equipped armor"' in save
    assert "maps runtime ID " in save and "to both " in save
    assert "uses runtime ID " in save and "inside the built-in BlockId range" in save



def test_missing_mod_id_registry_is_a_valid_new_world_state_but_existing_symlinks_are_rejected():
    save = ENGINE[ENGINE.index("bool Engine::SaveWorld()"):ENGINE.index("bool Engine::Pause()")]
    exists_check = save.index("const bool idsExist = std::filesystem::exists(idsPath, readError);")
    symlink_check = save.index("std::filesystem::is_symlink(idsPath, readError)")
    assert exists_check < symlink_check
    guard = save.rfind("else if (idsExist)", exists_check, symlink_check)
    assert guard != -1
    assert "else if (idsExist) {\n                    const bool idsIsSymlink" in save
    assert "if (idsIsSymlink)" in save
    assert "idsFailureReason = \"registry path is a symlink\";" in save




def test_world_settings_commit_one_authoritative_atomic_catalog():
    read = WORLD_MANAGER[WORLD_MANAGER.index("private WorldInfo read(File folder)"):
                         WORLD_MANAGER.index("private boolean write(WorldInfo info)")]
    update = WORLD_MANAGER[WORLD_MANAGER.index("public synchronized boolean updateWorldSettings(WorldInfo info, String rawName, int gameMode,"):
                           WORLD_MANAGER.index("public synchronized boolean markPlayed(WorldInfo info)")]
    assert "if (!json.has(\"gameMode\") && modeOverride.isFile())" in read
    assert "legacy catalogs" in read or "pre-catalog saves" in read
    assert "return write(updated);" in update
    assert "new File(info.directory, \"world.mfworld.mode.tmp\")" not in update
    assert "Os.rename(modeTemp.getAbsolutePath(), modeTarget.getAbsolutePath())" not in update


def test_world_catalog_write_is_durable_before_atomic_publication():
    write = WORLD_MANAGER[WORLD_MANAGER.index("private boolean write(WorldInfo info)"):
                          WORLD_MANAGER.index("private static void syncDirectory")]
    assert "output.flush();" in write
    assert "output.getFD().sync();" in write
    assert write.index("output.getFD().sync();") < write.index("Os.rename(")
    assert write.index("Os.rename(") < write.index("syncDirectory(info.directory);")
    assert "world.json.tmp" in write


def test_world_catalog_rejects_escaped_world_paths_and_symlink_temps():
    read = WORLD_MANAGER[WORLD_MANAGER.index("private WorldInfo read(File folder)"):
                         WORLD_MANAGER.index("private boolean write(WorldInfo info)")]
    write = WORLD_MANAGER[WORLD_MANAGER.index("private boolean write(WorldInfo info)"):
                          WORLD_MANAGER.index("private static void syncDirectory")]
    assert "folder.getCanonicalPath()" in read
    assert "worldRoot.startsWith(allowedRoot)" in read
    assert "info.directory.getCanonicalPath()" in write
    assert "isSymbolicLinkIfExists(temp)" in write
    assert "Os.lstat(file.getAbsolutePath())" in WORLD_MANAGER
    assert "OsConstants.S_IFLNK" in WORLD_MANAGER


def test_world_catalog_read_loops_until_the_bounded_json_file_is_complete():
    read = WORLD_MANAGER[WORLD_MANAGER.index("private WorldInfo read(File folder)"):
                         WORLD_MANAGER.index("private boolean write(WorldInfo info)")]
    assert "metadataLength > 16384L" in read
    assert "while (offset < bytes.length)" in read
    assert "if (count < 0) return null;" in read
    assert "new String(bytes, StandardCharsets.UTF_8)" in read


def test_dropped_item_sidecar_is_bounded_validated_and_atomically_replaced():
    load = ENGINE[ENGINE.index("bool Engine::LoadDroppedItems()"):
                  ENGINE.index("bool Engine::SaveDroppedItems() const")]
    save = ENGINE[ENGINE.index("bool Engine::SaveDroppedItems() const"):
                  ENGINE.index("bool Engine::SaveWorld()")]
    world_save = ENGINE[ENGINE.index("bool Engine::SaveWorld()"):
                         ENGINE.index("bool Engine::Pause()")]
    assert 'storagePath_ + ".drops"' in load and 'storagePath_ + ".drops"' in save
    assert "expectedMagic" in load and "'M','F','D','R','O','P','1'" in load
    assert "magic{{'M','F','D','R','O','P','1'" in save
    assert "count > maximumDrops" in load and "items.size() > 2048u" in save
    assert "fileBytes != headerBytes + recordBytes * count" in load
    assert "std::filesystem::is_symlink(status)" in load
    assert "droppedItems_.Restore(loaded)" in load
    assert "WriteAtomicSidecar(path, bytes.data(), bytes.size())" in save
    assert "SaveDroppedItems()" in world_save
    assert "previous drop sidecar is preserved" in world_save
