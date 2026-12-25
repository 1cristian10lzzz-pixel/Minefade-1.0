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
    assert "engineReady && !surfaceView.pauseNativeEngine()" in pause
    assert "saveFailurePending = true;" in pause
    assert "World save was not confirmed during Activity.onPause" in pause
    assert "if (saveFailurePending)" in resume
    assert "No se pudo confirmar el último guardado" in resume


def test_native_pause_waits_for_gl_thread_and_returns_save_result():
    method = SURFACE[SURFACE.index("public boolean pauseNativeEngine()"):
                     SURFACE.index("public boolean captureWorldPreview(")]
    assert "queueEvent(" in method
    assert "NativeBridge.nativePause()" in method
    assert "completed.await(20, TimeUnit.SECONDS)" in method
    assert "if (!saveSucceeded[0])" in method


def test_hud_sidecar_syncs_data_and_directory_before_reporting_success():
    save = ENGINE[ENGINE.index("bool Engine::SaveMinimapPreferences()"):
                  ENGINE.index("void Engine::SetWorldOptions")]
    assert "#include <fcntl.h>" in ENGINE and "#include <unistd.h>" in ENGINE
    assert "::open(temporary.c_str(), O_RDONLY | O_CLOEXEC)" in save
    assert "::fsync(tempFd)" in save
    assert "std::filesystem::rename(temporary, path, error)" in save
    assert "::open(parent.c_str(), O_RDONLY | O_DIRECTORY | O_CLOEXEC)" in save
    assert "::fsync(directoryFd)" in save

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
    assert "World mod ID registry is invalid; preserving previous mapping file\");\n                    return false;" in save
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
