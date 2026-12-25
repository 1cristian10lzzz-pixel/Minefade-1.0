package com.minefade.nativeengine;

import android.content.Context;
import android.net.Uri;
import android.system.Os;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.FileInputStream;
import java.io.FilterInputStream;
import java.io.IOException;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Set;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Data-only .mfmod packs. No native code or executable scripts are loaded. */
public final class ModManager {
    public static final class ModInfo {
        public final File file;
        public final String id;
        public final String name;
        public final String version;
        public final String description;
        public final boolean enabled;
        public final Map<String, String> settings;

        ModInfo(File file, Map<String,String> values) {
            this.file = file;
            this.id = values.getOrDefault("id", file.getName());
            this.name = values.getOrDefault("name", id);
            String resolvedVersion = values.getOrDefault("version", "1");
            File packageManifest = packageManifestFor(file);
            if (packageManifest != null && packageManifest.length() > 0L && packageManifest.length() <= 65536L) {
                try (InputStream input = new FileInputStream(packageManifest);
                     ByteArrayOutputStream bytes = new ByteArrayOutputStream()) {
                    byte[] buffer = new byte[2048];
                    int count;
                    while ((count = input.read(buffer)) != -1) {
                        if (bytes.size() + count > 65536) throw new IOException("Manifiesto demasiado grande.");
                        bytes.write(buffer, 0, count);
                    }
                    String packageVersion = new JSONObject(
                            new String(bytes.toByteArray(), StandardCharsets.UTF_8)).optString("version", "");
                    if (isSemanticVersion(packageVersion)) resolvedVersion = packageVersion;
                } catch (Exception ignored) { }
            }
            this.version = resolvedVersion;
            this.description = values.getOrDefault("description", "Paquete de datos");
            this.enabled = Boolean.parseBoolean(values.getOrDefault("enabled", "false"));
            this.settings = values;
        }
    }

    private final Context context;
    private final File modsDirectory;

    public ModManager(Context context) {
        this.context = context.getApplicationContext();
        modsDirectory = new File(this.context.getFilesDir(), "mods");
        if (!modsDirectory.exists()) modsDirectory.mkdirs();
        // Legacy packages are ignored by the v1 library, never deleted here.
    }

    public File getDirectory() { return modsDirectory; }

    public synchronized List<ModInfo> listMods() {
        ArrayList<ModInfo> result = new ArrayList<>();
        File[] files = modsDirectory.listFiles();
        if (files == null) return result;
        for (File file : files) {
            // The only runtime format is a canonical MFMod v1 directory package.
            // Legacy flat files and v2/v3 manifests are not loaded or migrated.
            if (!file.isDirectory() || !new File(file, "manifest.json").isFile()) continue;
            ModInfo info = readV1(file);
            if (info != null && file.getName().equals(info.id)) result.add(info);
        }
        result.sort(Comparator.comparing(m -> m.name.toLowerCase(Locale.ROOT)));
        return result;
    }

    public synchronized ModInfo importMod(Uri uri) {
        if (uri == null) return null;
        String raw = new File(uri.getLastPathSegment() == null ? "paquete.mfmod"
                : uri.getLastPathSegment()).getName();
        // One extension, one manifest contract, one validator. Old MFMod2/3
        // packages and flat key=value files must be rebuilt by their authors.
        if (!raw.toLowerCase(Locale.ROOT).endsWith(".mfmod")) return null;
        return importModV1(uri);
    }

    public synchronized boolean setEnabled(ModInfo info, boolean enabled) {
        if (info == null || info.file == null || !info.file.isDirectory() ||
                !new File(info.file, "manifest.json").isFile()) return false;
        if (enabled) {
            String dependencyError = dependencyError(info);
            if (!dependencyError.isEmpty()) {
                recordDiagnostic(dependencyError);
                return false;
            }
        } else {
            for (ModInfo candidate : listMods()) {
                if (!candidate.enabled || candidate.id.equals(info.id)) continue;
                if (dependsOn(candidate, info.id)) {
                    recordDiagnostic("No se puede desactivar " + info.name +
                            ": " + candidate.name + " depende de él.");
                    return false;
                }
            }
        }
        return writeAtomically(new File(info.file, ".enabled"),
                (enabled ? "true\n" : "false\n").getBytes(StandardCharsets.UTF_8));
    }

    private static byte[] readBoundedFile(File file, int maximum) throws IOException {
        if (file.length() < 0 || file.length() > maximum) throw new IOException("Archivo demasiado grande.");
        try (InputStream input = new FileInputStream(file);
             ByteArrayOutputStream output = new ByteArrayOutputStream((int)file.length())) {
            byte[] buffer = new byte[4096];
            int count;
            while ((count = input.read(buffer)) != -1) {
                if (output.size() + count > maximum) throw new IOException("Archivo demasiado grande.");
                output.write(buffer, 0, count);
            }
            return output.toByteArray();
        }
    }

    private static void deleteTree(File file) {
        if (file == null || !file.exists()) return;
        File[] children = file.listFiles();
        if (children != null) for (File child : children) deleteTree(child);
        file.delete();
    }

    private String currentEngineVersion() {
        try {
            String version = context.getPackageManager()
                    .getPackageInfo(context.getPackageName(), 0).versionName;
            return version == null || version.trim().isEmpty() ? "0.0.0" : version;
        } catch (android.content.pm.PackageManager.NameNotFoundException error) {
            return "0.0.0";
        }
    }

    private static boolean isSemanticVersion(String value) {
        return value != null && value.matches("[0-9]{1,3}\\.[0-9]{1,3}\\.[0-9]{1,3}");
    }

    private static int compareVersions(String left, String right) {
        try {
            String[] a = left.split("\\.");
            String[] b = right.split("\\.");
            for (int i = 0; i < 3; i++) {
                int difference = Integer.compare(Integer.parseInt(a[i]), Integer.parseInt(b[i]));
                if (difference != 0) return difference;
            }
        } catch (Exception ignored) { return Integer.MAX_VALUE; }
        return 0;
    }

    private static String sha256(byte[] data) throws Exception {
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(data);
        StringBuilder hex = new StringBuilder(digest.length * 2);
        for (byte value : digest) hex.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        return hex.toString();
    }

    private static void updateDigestFile(MessageDigest digest, File file, int maximum) throws Exception {
        if (file == null || !file.isFile() || file.length() < 0L || file.length() > maximum)
            throw new IOException("Recurso de mod ausente o fuera de tamaño.");
        try (InputStream input = new FileInputStream(file)) {
            byte[] buffer = new byte[4096];
            int read;
            while ((read = input.read(buffer)) != -1) digest.update(buffer, 0, read);
        }
    }

    private static byte[] readModPackageFileBounded(File file, int maximum) throws Exception {
        if (file == null || !file.isFile() || file.length() <= 0L || file.length() > maximum)
            throw new IOException("Archivo de mod inválido.");
        try (InputStream input = new FileInputStream(file);
             ByteArrayOutputStream bytes = new ByteArrayOutputStream((int)file.length())) {
            byte[] buffer = new byte[4096];
            int read;
            while ((read = input.read(buffer)) != -1) {
                if (bytes.size() + read > maximum) throw new IOException("Archivo de mod demasiado grande.");
                bytes.write(buffer, 0, read);
            }
            return bytes.toByteArray();
        }
    }

    private static String sha256File(File file, int maximum) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        updateDigestFile(digest, file, maximum);
        byte[] result = digest.digest();
        StringBuilder hex = new StringBuilder(result.length * 2);
        for (byte value : result) hex.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        return hex.toString();
    }

    private String calculateModHash(ModInfo info) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        digest.update(info.id.getBytes(StandardCharsets.UTF_8));
        digest.update((byte)0);
        digest.update(info.version.getBytes(StandardCharsets.UTF_8));
        digest.update((byte)0);
        File packageManifest = packageManifestFor(info.file);
        if (packageManifest == null) {
            updateDigestFile(digest, info.file, 1024 * 1024);
        } else {
            byte[] manifestBytes = readModPackageFileBounded(packageManifest, 65536);
            digest.update(manifestBytes);
            JSONObject manifest = new JSONObject(new String(manifestBytes, StandardCharsets.UTF_8));
            if ("MFMod".equals(manifest.optString("format", "")) &&
                    manifest.optInt("format_version", -1) == 1) {
                JSONObject index = manifest.getJSONObject("files");
                if (index.length() > 4096) throw new IOException("Índice MFMod v1 demasiado grande.");
                ArrayList<String> names = new ArrayList<>();
                Iterator<String> iterator = index.keys();
                while (iterator.hasNext()) names.add(iterator.next());
                Collections.sort(names);
                File root = packageManifest.getParentFile();
                String rootPath = root.getCanonicalPath() + File.separator;
                for (String relative : names) {
                    if (relative.isEmpty() || relative.startsWith("/") || relative.contains("..") ||
                            relative.indexOf('\\') >= 0 || relative.indexOf(':') >= 0)
                        throw new IOException("Ruta MFMod v1 inválida.");
                    File asset = new File(root, relative.replace("/", File.separator));
                    if (!asset.getCanonicalPath().startsWith(rootPath) || !asset.isFile())
                        throw new IOException("Falta un recurso instalado del mod.");
                    JSONObject record = index.getJSONObject(relative);
                    long size = record.getLong("size");
                    if (size < 0L || size > 32L * 1024L * 1024L ||
                            asset.length() != size || !sha256File(asset, 32 * 1024 * 1024)
                            .equals(record.getString("sha256")))
                        throw new IOException("Un recurso MFMod v1 no coincide con su hash.");
                    digest.update(relative.getBytes(StandardCharsets.UTF_8));
                    digest.update((byte)0);
                    updateDigestFile(digest, asset, 32 * 1024 * 1024);
                }
            } else if (manifest.optInt("format", -1) == 3) {
                JSONObject index = manifest.getJSONObject("files");
                if (index.length() > 256) throw new IOException("Índice de archivos de mod inválido.");
                ArrayList<String> names = new ArrayList<>();
                Iterator<String> iterator = index.keys();
                while (iterator.hasNext()) names.add(iterator.next());
                Collections.sort(names);
                File root = packageManifest.getParentFile();
                String rootPath = root.getCanonicalPath() + File.separator;
                for (String relative : names) {
                    if (!isSafeV1Entry(relative)) throw new IOException("Ruta de recurso de mod inválida.");
                    File asset = new File(root, relative.replace("/", File.separator));
                    if (!asset.getCanonicalPath().startsWith(rootPath) || !asset.isFile())
                        throw new IOException("Falta un recurso instalado del mod.");
                    JSONObject record = index.getJSONObject(relative);
                    int maximum = maxV1EntryBytes(relative);
                    if (maximum <= 0 || asset.length() != record.getLong("size") ||
                            !sha256File(asset, maximum).equals(record.getString("sha256")))
                        throw new IOException("Un recurso instalado no coincide con su hash.");
                    digest.update(relative.getBytes(StandardCharsets.UTF_8));
                    digest.update((byte)0);
                    updateDigestFile(digest, asset, maximum);
                }
            } else {
                updateDigestFile(digest, info.file, 1024 * 1024);
            }
        }
        byte[] result = digest.digest();
        StringBuilder hex = new StringBuilder(result.length * 2);
        for (byte value : result) hex.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        return hex.toString();
    }

    private String buildWorldModsManifest(String fingerprint) throws Exception {
        ArrayList<ModInfo> enabled = new ArrayList<>();
        for (ModInfo info : listMods()) if (info.enabled) enabled.add(info);
        enabled.sort(Comparator.comparing(info -> info.id));
        JSONArray mods = new JSONArray();
        for (ModInfo info : enabled) {
            JSONObject item = new JSONObject();
            item.put("id", info.id);
            item.put("name", info.name);
            item.put("version", info.version);
            item.put("sha256", calculateModHash(info));
            mods.put(item);
        }
        JSONObject manifest = new JSONObject();
        manifest.put("format", 1);
        manifest.put("fingerprint", fingerprint);
        manifest.put("id_mapping", "stable-fnv1a16-v1");
        manifest.put("mods", mods);
        return manifest.toString();
    }

    /** Fingerprints enabled canonical MFMod v1 packages and their declared resources. */
    public synchronized String enabledModsFingerprint() {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            ArrayList<ModInfo> enabled = new ArrayList<>();
            for (ModInfo info : listMods()) if (info.enabled) enabled.add(info);
            enabled.sort(Comparator.comparing(info -> info.id));
            for (ModInfo info : enabled) {
                digest.update(info.id.getBytes(StandardCharsets.UTF_8));
                digest.update((byte)0);
                digest.update(info.version.getBytes(StandardCharsets.UTF_8));
                digest.update((byte)0);
                digest.update(calculateModHash(info).getBytes(StandardCharsets.UTF_8));
                digest.update((byte)0xff);
            }
            byte[] result = digest.digest();
            StringBuilder hex = new StringBuilder(result.length * 2);
            for (byte value : result) hex.append(String.format(Locale.ROOT, "%02x", value & 0xff));
            return hex.toString();
        } catch (Exception error) {
            return "";
        }
    }

    /**
     * Pins exact mod IDs, versions, resource hashes and the stable runtime ID mapping to a world.
     * Legacy fingerprint-only sidecars remain readable and are upgraded if they match.
     */
    public synchronized String pinOrCompareWorldMods(String worldPath) {
        if (worldPath == null || worldPath.trim().isEmpty()) return "";
        String fingerprint = enabledModsFingerprint();
        if (fingerprint.isEmpty()) return "No se pudo verificar la integridad de los mods activos.";
        File sidecar = new File(worldPath + ".mods");
        try {
            String currentManifest = buildWorldModsManifest(fingerprint);
            if (sidecar.isFile()) {
                if (sidecar.length() <= 0L || sidecar.length() > 262144L)
                    return "El manifiesto de mods del mundo está dañado.";
                String pinned = new String(readModPackageFileBounded(sidecar, 262144), StandardCharsets.UTF_8).trim();
                if (pinned.endsWith("\\n")) pinned = pinned.substring(0, pinned.length() - 2).trim();
                if (pinned.startsWith("{")) {
                    JSONObject saved = new JSONObject(pinned);
                    if (saved.optInt("format", -1) != 1 ||
                            !fingerprint.equals(saved.optString("fingerprint", "")))
                        return "Este mundo necesita exactamente las mismas versiones y recursos de mods con que fue guardado.";
                    JSONArray savedMods = saved.getJSONArray("mods");
                    JSONArray currentMods = new JSONObject(currentManifest).getJSONArray("mods");
                    if (savedMods.length() != currentMods.length())
                        return "La lista de mods de este mundo no coincide con la instalación actual.";
                    for (int i = 0; i < savedMods.length(); i++) {
                        JSONObject oldMod = savedMods.getJSONObject(i);
                        JSONObject newMod = currentMods.getJSONObject(i);
                        if (!oldMod.getString("id").equals(newMod.getString("id")) ||
                                !oldMod.getString("version").equals(newMod.getString("version")) ||
                                !oldMod.getString("sha256").equals(newMod.getString("sha256")))
                            return "Falta una versión exacta de los mods utilizados por este mundo.";
                    }
                    return "";
                }
                // Compatibility with the previous plain SHA-256 sidecar.
                if (!pinned.equals(fingerprint))
                    return "Este mundo fue guardado con otro conjunto de mods. Restaura esos mods antes de seguir jugando.";
            }
            return writeAtomically(sidecar, currentManifest.getBytes(StandardCharsets.UTF_8))
                    ? "" : "No se pudo guardar el manifiesto exacto de mods del mundo.";
        } catch (Exception error) {
            return "No se pudo comprobar el manifiesto de mods del mundo.";
        }
    }

    private static File packageManifestFor(File gameplayFile) {
        if (gameplayFile == null) return null;
        if (gameplayFile.isDirectory()) {
            File direct = new File(gameplayFile, "manifest.json");
            return direct.isFile() ? direct : null;
        }
        if (gameplayFile.getParentFile() == null ||
                !"data".equals(gameplayFile.getParentFile().getName()) ||
                gameplayFile.getParentFile().getParentFile() == null) return null;
        File manifest = new File(gameplayFile.getParentFile().getParentFile(), "manifest.json");
        return manifest.isFile() ? manifest : null;
    }

    private static boolean writeAtomically(File target, byte[] bytes) {
        if (target == null || target.getParentFile() == null || bytes == null) return false;
        File temporary = new File(target.getParentFile(), target.getName() + ".tmp");
        try (FileOutputStream output = new FileOutputStream(temporary, false)) {
            output.write(bytes);
            output.flush();
            output.getFD().sync();
        } catch (Exception error) {
            temporary.delete();
            return false;
        }
        try {
            Os.rename(temporary.getAbsolutePath(), target.getAbsolutePath());
            return target.isFile() && target.length() == bytes.length;
        } catch (Exception error) {
            temporary.delete();
            return false;
        }
    }

    private ModInfo importModV1(Uri uri) {
        File stagingRoot = null;
        try (InputStream input = context.getContentResolver().openInputStream(uri);
             ByteArrayOutputStream bytes = new ByteArrayOutputStream()) {
            if (input == null) return null;
            byte[] buffer = new byte[16384];
            int count;
            while ((count = input.read(buffer)) != -1) {
                if (bytes.size() + count > 128 * 1024 * 1024)
                    throw new IOException("El paquete supera 128 MiB.");
                bytes.write(buffer, 0, count);
            }
            byte[] packageBytes = bytes.toByteArray();
            String validation = NativeBridge.nativeValidateModPackage(packageBytes);
            if (validation != null && !validation.isEmpty()) {
                recordDiagnostic(validation);
                return null;
            }
            String packageId = readV1PackageId(packageBytes);
            if (packageId == null) {
                recordDiagnostic("No se pudo leer el ID del manifiesto MFMod v1.");
                return null;
            }

            // Rust installs into a private staging root; the live mods/ folder
            // is not changed until the package has passed canonical validation.
            stagingRoot = createModStagingDirectory("mfmod-v1");
            String installError = NativeBridge.nativeInstallModPackage(
                    packageBytes, stagingRoot.getAbsolutePath());
            if (installError != null && !installError.isEmpty()) {
                recordDiagnostic(installError);
                return null;
            }
            File stagedPackage = new File(stagingRoot, packageId);
            return commitStagedV1Package(stagedPackage, packageId);
        } catch (Exception error) {
            recordDiagnostic("No se pudo importar MFMod v1: " + error.getMessage());
            return null;
        } finally {
            if (stagingRoot != null) deleteTree(stagingRoot);
        }
    }

    /**
     * Returns a private staging directory outside mods/. It shares filesDir's
     * filesystem so publishing the new folder and preserving the old one use
     * atomic directory renames.
     */
    private File createModStagingDirectory(String prefix) throws IOException {
        File base = new File(context.getFilesDir(), "mod-staging");
        if (!base.isDirectory() && !base.mkdirs())
            throw new IOException("No se pudo crear files/mod-staging.");
        File stage = new File(base, prefix.replaceAll("[^a-zA-Z0-9._-]", "_")
                + "-" + System.nanoTime());
        if (!stage.mkdirs()) throw new IOException("No se pudo crear el directorio temporal del mod.");
        return stage;
    }

    /**
     * Publishes only a canonical MFMod v1 directory. A previous installation
     * remains outside mods/ until the replacement passes content, manifest,
     * active-state and Rust dependency checks. Failed updates restore the backup.
     */
    private ModInfo commitStagedV1Package(File stagedPackage, String packageId) {
        File destination = new File(modsDirectory, packageId);
        File backup = null;
        boolean previousEnabled = false;
        boolean newPackagePublished = false;
        try {
            if (stagedPackage == null || !stagedPackage.isDirectory() ||
                    !packageId.matches("[a-z0-9][a-z0-9_.-]{0,63}")) {
                recordDiagnostic("El staging MFMod no contiene un directorio de paquete válido.");
                return null;
            }
            String contentError = validateInstalledV1Content(stagedPackage, packageId);
            if (!contentError.isEmpty()) {
                recordDiagnostic(contentError);
                return null;
            }
            ModInfo stagedInfo = readV1(stagedPackage);
            if (stagedInfo == null || !packageId.equals(stagedInfo.id)) {
                recordDiagnostic("El paquete no superó la validación canónica posterior a la instalación.");
                return null;
            }

            if (destination.exists()) {
                ModInfo previous = readV1(destination);
                if (previous == null) {
                    recordDiagnostic("Ya existe una carpeta con ese ID, pero no es un MFMod v1 íntegro. No se sobrescribió.");
                    return null;
                }
                int versionOrder = compareVersions(stagedInfo.version, previous.version);
                if (versionOrder == 0) {
                    recordDiagnostic("El mod " + packageId + " ya tiene la versión " + previous.version
                            + ". No se reemplazó con el mismo SemVer; incrementa la versión para actualizar.");
                    return null;
                }
                if (versionOrder < 0) {
                    recordDiagnostic("Se rechazó la versión antigua " + stagedInfo.version + " de " + packageId
                            + "; la instalada es " + previous.version + ".");
                    return null;
                }
                previousEnabled = previous.enabled;
                File backupRoot = new File(context.getFilesDir(), "mod-backups");
                if (!backupRoot.isDirectory() && !backupRoot.mkdirs())
                    throw new IOException("No se pudo preparar files/mod-backups.");
                backup = new File(backupRoot, packageId + "-" + previous.version + "-"
                        + System.currentTimeMillis() + "-" + System.nanoTime());
                Os.rename(destination.getAbsolutePath(), backup.getAbsolutePath());
                if (!backup.isDirectory())
                    throw new IOException("No se pudo crear el respaldo atómico del mod anterior.");
            }

            Os.rename(stagedPackage.getAbsolutePath(), destination.getAbsolutePath());
            if (!destination.isDirectory())
                throw new IOException("No se pudo publicar la nueva carpeta MFMod.");
            newPackagePublished = true;
            if (previousEnabled && !writeAtomically(new File(destination, ".enabled"),
                    "true\n".getBytes(StandardCharsets.UTF_8))) {
                throw new IOException("No se pudo conservar el estado activo del mod actualizado.");
            }

            ModInfo committed = readV1(destination);
            if (committed == null) throw new IOException("La nueva instalación no superó readV1.");
            contentError = validateInstalledV1Content(destination, packageId);
            if (!contentError.isEmpty()) throw new IOException(contentError);
            if (previousEnabled) {
                String dependencyError = dependencyError(committed);
                if (!dependencyError.isEmpty())
                    throw new IOException("Las dependencias no son compatibles: " + dependencyError);
            }
            if (backup != null) {
                recordDiagnostic("Mod " + packageId + " actualizado de forma transaccional. "
                        + "Respaldo conservado en files/mod-backups/" + backup.getName()
                        + "; revisa la compatibilidad del mundo antes de entrar.");
            }
            return committed;
        } catch (Exception error) {
            if (newPackagePublished && destination.exists()) deleteTree(destination);
            if (backup != null && backup.exists()) {
                try {
                    if (!destination.exists()) Os.rename(backup.getAbsolutePath(), destination.getAbsolutePath());
                    if (!destination.isDirectory()) {
                        recordDiagnostic("ERROR CRÍTICO: no se pudo restaurar " + packageId
                                + ". El respaldo permanece en " + backup.getAbsolutePath()
                                + ". Motivo: " + error.getMessage());
                    } else {
                        recordDiagnostic("Actualización de " + packageId
                                + " revertida al respaldo anterior. " + error.getMessage());
                    }
                } catch (Exception restoreError) {
                    recordDiagnostic("ERROR CRÍTICO: no se pudo restaurar " + packageId
                            + ". Respaldo preservado en " + backup.getAbsolutePath()
                            + ". Motivo: " + restoreError.getMessage());
                }
            } else {
                recordDiagnostic("No se pudo instalar MFMod " + packageId + ": " + error.getMessage());
            }
            return null;
        }
    }

    private static boolean isSafeV1Entry(String name) {
        if (name == null || name.isEmpty() || name.startsWith("/") ||
                name.indexOf('\\') >= 0 || name.indexOf(':') >= 0) return false;
        String[] parts = name.split("/", -1);
        for (String part : parts)
            if (part.isEmpty() || part.equals(".") || part.equals("..")) return false;
        if ("manifest.json".equals(name)) return true;
        Set<String> dataFiles = new HashSet<>();
        Collections.addAll(dataFiles, "data/gameplay.mfmod", "data/blocks.json", "data/items.json",
                "data/recipes.json", "data/entities.json", "data/biomes.json",
                "data/structures.json", "data/events.json", "data/ui.json", "data/sounds.json", "data/overrides.json");
        if (dataFiles.contains(name)) return true;
        if (!name.startsWith("assets/") || parts.length < 3) return false;
        String lower = name.toLowerCase(Locale.ROOT);
        return lower.endsWith(".rgba") || lower.endsWith(".png") || lower.endsWith(".webp") ||
                lower.endsWith(".mfmodel") || lower.endsWith(".json") || lower.endsWith(".wav") ||
                lower.endsWith(".ogg") || lower.endsWith(".rml") || lower.endsWith(".rcss") ||
                lower.endsWith(".ttf") || lower.endsWith(".otf");
    }

    private static int maxV1EntryBytes(String name) {
        String lower = name.toLowerCase(Locale.ROOT);
        if ("data/gameplay.mfmod".equals(name)) return 32 * 1024;
        if (lower.endsWith(".mfmodel") || lower.endsWith(".ttf") || lower.endsWith(".otf"))
            return 8 * 1024 * 1024;
        if (lower.endsWith(".wav") || lower.endsWith(".ogg")) return 4 * 1024 * 1024;
        if (lower.endsWith(".rgba") || lower.endsWith(".png") || lower.endsWith(".webp"))
            return 2 * 1024 * 1024;
        if (lower.endsWith(".json") || lower.endsWith(".rml") || lower.endsWith(".rcss") ||
                lower.endsWith(".mfmod")) return 1024 * 1024;
        return 0;
    }

    private static String readV1PackageId(byte[] packageBytes) throws Exception {
        try (ZipInputStream zip = new ZipInputStream(
                new java.io.ByteArrayInputStream(packageBytes))) {
            ZipEntry entry;
            while ((entry = zip.getNextEntry()) != null) {
                if (!"manifest.json".equals(entry.getName())) continue;
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                byte[] buffer = new byte[4096];
                int count;
                while ((count = zip.read(buffer)) != -1) {
                    if (bytes.size() + count > 256 * 1024)
                        throw new IOException("Manifiesto demasiado grande.");
                    bytes.write(buffer, 0, count);
                }
                JSONObject manifest = new JSONObject(
                        new String(bytes.toByteArray(), StandardCharsets.UTF_8));
                String id = manifest.optString("id", "");
                if (!"MFMod".equals(manifest.optString("format", "")) ||
                        manifest.optInt("format_version", -1) != 1 ||
                        !id.matches("[a-z][a-z0-9_.-]{0,63}")) return null;
                return id;
            }
        }
        return null;
    }

    private String validateInstalledV1Content(File root, String modId) {
        try {
            JSONObject content = new JSONObject();
            String[][] categories = {
                {"blocks", "data/blocks.json"},
                {"items", "data/items.json"},
                {"recipes", "data/recipes.json"},
                {"entities", "data/entities.json"},
                {"biomes", "data/biomes.json"},
                {"structures", "data/structures.json"},
                {"events", "data/events.json"},
                {"overrides", "data/overrides.json"}
            };
            for (String[] category : categories) {
                File file = new File(root, category[1].replace("/", File.separator));
                if (!file.exists()) continue;
                byte[] bytes = readModPackageFileBounded(file, 4 * 1024 * 1024);
                content.put(category[0], new JSONArray(new String(bytes, StandardCharsets.UTF_8)));
            }
            JSONObject manifest = new JSONObject(new String(
                    readModPackageFileBounded(new File(root, "manifest.json"), 256 * 1024),
                    StandardCharsets.UTF_8));
            JSONObject fileIndex = manifest.getJSONObject("files");
            JSONArray resources = new JSONArray();
            Iterator<String> paths = fileIndex.keys();
            while (paths.hasNext()) {
                String path = paths.next();
                if (path.startsWith("assets/")) resources.put(path);
            }
            content.put("resources", resources);
            String error = NativeBridge.nativeValidateModContent(
                    modId, content.toString().getBytes(StandardCharsets.UTF_8));
            return error == null ? "No se pudo validar el contenido del mod."
                    : error;
        } catch (Exception error) {
            return "Definiciones MFMod v1 inválidas: " + error.getMessage();
        }
    }

    private Map<String, String> readGameplaySettings(File gameplayFile, String expectedId,
                                                              String expectedName) {
        Map<String, String> values = new LinkedHashMap<>();
        if (!gameplayFile.exists()) return values;
        try {
            byte[] bytes = readModPackageFileBounded(gameplayFile, 32768);
            String source = new String(bytes, StandardCharsets.UTF_8);
            if (source.indexOf('\0') >= 0) return null;
            String[] lines = source.split("\n", -1);
            if (lines.length > 129) return null;
            int totalBytes = 0;
            for (String line : lines) {
                totalBytes += line.getBytes(StandardCharsets.UTF_8).length + 1;
                if (totalBytes > 32768) return null;
                String trimmed = line.trim();
                if (trimmed.isEmpty() || trimmed.startsWith("#")) continue;
                int split = trimmed.indexOf('=');
                if (split <= 0) return null;
                String key = trimmed.substring(0, split).trim();
                String value = trimmed.substring(split + 1).trim();
                if (!isSupportedKey(key) || key.length() > 64 || value.length() > 512 ||
                        values.containsKey(key) || value.indexOf('\n') >= 0 ||
                        value.indexOf('\r') >= 0) return null;
                values.put(key, value);
            }
            if (!isValidPack(values) || !expectedId.equals(values.get("id")) ||
                    !expectedName.equals(values.get("name"))) return null;
            return values;
        } catch (Exception invalid) {
            return null;
        }
    }

    private ModInfo readV1(File root) {
        if (root == null || !root.isDirectory()) return null;
        File manifestFile = new File(root, "manifest.json");
        try {
            byte[] bytes = readModPackageFileBounded(manifestFile, 256 * 1024);
            JSONObject manifest = new JSONObject(new String(bytes, StandardCharsets.UTF_8));
            String id = manifest.optString("id", "");
            String name = manifest.optString("name", id);
            String version = manifest.optString("version", "");
            JSONObject engineRange = manifest.getJSONObject("engine");
            String minimumEngine = engineRange.getString("min");
            String maximumEngine = engineRange.getString("max");
            JSONObject apiRange = manifest.getJSONObject("api");
            int minimumApi = apiRange.getInt("min");
            int maximumApi = apiRange.getInt("max");
            if (!"MFMod".equals(manifest.optString("format", "")) ||
                    manifest.optInt("format_version", -1) != 1 ||
                    !root.getName().equals(id) || !id.matches("[a-z0-9][a-z0-9_.-]{0,63}") ||
                    name.trim().isEmpty() || name.length() > 128 ||
                    !isSemanticVersion(version) || !isSemanticVersion(minimumEngine) ||
                    !isSemanticVersion(maximumEngine) || compareVersions(minimumEngine, maximumEngine) > 0 ||
                    compareVersions(currentEngineVersion(), minimumEngine) < 0 ||
                    compareVersions(currentEngineVersion(), maximumEngine) > 0 ||
                    minimumApi > 1 || maximumApi < 1) return null;
            Map<String,String> values = new LinkedHashMap<>();
            values.put("id", id);
            values.put("name", name);
            values.put("version", "1");
            values.put("description", manifest.optString("description", "Paquete MFMod v1"));
            File enabledFile = new File(root, ".enabled");
            String enabled = "false";
            if (enabledFile.isFile() && enabledFile.length() <= 8) {
                byte[] state = readModPackageFileBounded(enabledFile, 8);
                String text = new String(state, StandardCharsets.UTF_8).trim();
                if ("true".equals(text) || "false".equals(text)) enabled = text;
            }
            File gameplayFile = new File(root, "data/gameplay.mfmod");
            if (gameplayFile.exists()) {
                JSONObject fileIndex = manifest.getJSONObject("files");
                JSONObject record = fileIndex.optJSONObject("data/gameplay.mfmod");
                if (record == null) return null;
                byte[] gameplayBytes = readModPackageFileBounded(gameplayFile, 32768);
                if (record.optInt("size", -1) != gameplayBytes.length ||
                        !sha256(gameplayBytes).equals(record.optString("sha256", ""))) return null;
                Map<String,String> gameplay = readGameplaySettings(gameplayFile, id, name);
                if (gameplay == null) return null;
                for (Map.Entry<String,String> entry : gameplay.entrySet()) {
                    String key = entry.getKey();
                    if (!"id".equals(key) && !"name".equals(key) && !"version".equals(key) &&
                            !"description".equals(key) && !"enabled".equals(key)) {
                        values.put(key, entry.getValue());
                    }
                }
            }
            values.put("enabled", enabled);
            return new ModInfo(root, values);
        } catch (Exception ignored) {
            return null;
        }
    }

    private static boolean isSupportedKey(String key) {
        switch (key) {
            case "id":
            case "name":
            case "version":
            case "description":
            case "enabled":
            case "spawn.sheep":
            case "spawn.cow":
            case "spawn.bird":
            case "spawn.pig":
            case "spawn.rabbit":
            case "spawn.zombie":
            case "spawn.skeleton":
            case "player.speed":
            case "player.jump":
            case "player.crouch_speed":
            case "entity.speed":
            case "entity.passive_speed":
            case "entity.hostile_speed":
            case "entity.flee_radius":
            case "entity.alert_radius":
            case "entity.spawn_radius":
            case "world.day_speed":
            case "world.entity_cap":
            case "world.spawn_interval":
            case "world.spawn_distance":
            case "world.passive_cap":
            case "drops.pickup_radius":
            case "drops.lifetime":
            case "drops.quantity":
            case "mining.speed":
                return true;
            default:
                return false;
        }
    }


    /** Returns a stable human-readable dependency error from canonical MFMod v1 manifests. */
    /**
     * Java only adapts installed manifest data to the Rust resolver.
     * Dependency validation and deterministic topological ordering live in Rust.
     * Rust returns the deterministic topological load order for the registry.
     */
    private String dependencyError(ModInfo info) {
        if (info == null) return "No hay ningún mod seleccionado.";
        try {
            JSONArray descriptors = new JSONArray();
            for (ModInfo candidate : listMods()) {
                if (!candidate.enabled && !candidate.id.equals(info.id)) continue;
                JSONObject descriptor = new JSONObject();
                descriptor.put("id", candidate.id);
                descriptor.put("version", isSemanticVersion(candidate.version)
                        ? candidate.version : "1.0.0");

                JSONArray dependencies = new JSONArray();
                File manifestFile = packageManifestFor(candidate.file);
                if (manifestFile != null && manifestFile.isFile()) {
                    JSONObject manifest = new JSONObject(new String(
                            readBoundedFile(manifestFile, 65536), StandardCharsets.UTF_8));
                    Object rawDependencies = manifest.opt("dependencies");
                    if (rawDependencies instanceof JSONArray) {
                        JSONArray source = (JSONArray) rawDependencies;
                        for (int i = 0; i < source.length(); i++) {
                            JSONObject dependency = source.optJSONObject(i);
                            if (dependency != null) dependencies.put(dependency);
                        }
                    } else if (rawDependencies instanceof JSONObject) {
                        JSONObject source = (JSONObject) rawDependencies;
                        Iterator<String> ids = source.keys();
                        while (ids.hasNext()) {
                            String dependencyId = ids.next();
                            JSONObject dependency = new JSONObject();
                            dependency.put("id", dependencyId);
                            dependency.put("version", source.optString(dependencyId, "*"));
                            dependency.put("optional", false);
                            dependencies.put(dependency);
                        }
                    }
                    JSONArray conflicts = manifest.optJSONArray("conflicts");
                    JSONArray loadAfter = manifest.optJSONArray("load_after");
                    descriptor.put("conflicts", conflicts == null ? new JSONArray() : conflicts);
                    descriptor.put("load_after", loadAfter == null ? new JSONArray() : loadAfter);
                } else {
                    descriptor.put("conflicts", new JSONArray());
                    descriptor.put("load_after", new JSONArray());
                }
                descriptor.put("dependencies", dependencies);
                descriptors.put(descriptor);
            }

            String resolved = NativeBridge.nativeResolveModLoadOrder(
                    descriptors.toString().getBytes(StandardCharsets.UTF_8));
            if (resolved == null || !resolved.trim().startsWith("[")) {
                return resolved == null || resolved.trim().isEmpty()
                        ? "Rust no pudo resolver las dependencias de " + info.name + "."
                        : resolved;
            }
            // Parsing the returned array also verifies that the JNI result is valid JSON.
            new JSONArray(resolved);
            return "";
        } catch (Exception error) {
            return "No se pudieron resolver las dependencias de " + info.name + ".";
        }
    }

    /** Java adapts the manifest; Rust answers whether the dependency edge exists. */
    private boolean dependsOn(ModInfo candidate, String dependencyId) {
        if (candidate == null || dependencyId == null || dependencyId.trim().isEmpty()) return false;
        try {
            JSONObject descriptor = new JSONObject();
            descriptor.put("id", candidate.id);
            descriptor.put("version", isSemanticVersion(candidate.version)
                    ? candidate.version : "1.0.0");
            JSONArray dependencies = new JSONArray();
            File manifestFile = packageManifestFor(candidate.file);
            if (manifestFile != null && manifestFile.isFile()) {
                JSONObject manifest = new JSONObject(new String(
                        readBoundedFile(manifestFile, 65536), StandardCharsets.UTF_8));
                Object rawDependencies = manifest.opt("dependencies");
                if (rawDependencies instanceof JSONArray) {
                    JSONArray source = (JSONArray) rawDependencies;
                    for (int i = 0; i < source.length(); i++) {
                        JSONObject dependency = source.optJSONObject(i);
                        if (dependency != null) dependencies.put(dependency);
                    }
                } else if (rawDependencies instanceof JSONObject) {
                    JSONObject source = (JSONObject) rawDependencies;
                    Iterator<String> ids = source.keys();
                    while (ids.hasNext()) {
                        String id = ids.next();
                        JSONObject dependency = new JSONObject();
                        dependency.put("id", id);
                        dependency.put("version", source.optString(id, "*"));
                        dependency.put("optional", false);
                        dependencies.put(dependency);
                    }
                }
            }
            descriptor.put("dependencies", dependencies);
            JSONArray packages = new JSONArray().put(descriptor);
            return NativeBridge.nativeModDependsOn(
                    packages.toString().getBytes(StandardCharsets.UTF_8),
                    candidate.id, dependencyId);
        } catch (Exception ignored) {
            // A malformed dependency manifest must never permit unsafe removal.
            return true;
        }
    }

    public synchronized String dependencyReport() {
        StringBuilder report = new StringBuilder();
        List<ModInfo> installed = listMods();
        report.append("ADMINISTRADOR DE MODS · ").append(installed.size()).append(" instalados\n\n");
        for (ModInfo mod : installed) {
            report.append(mod.name).append(" · v").append(mod.version)
                    .append(mod.enabled ? " · ACTIVO" : " · INACTIVO").append("\n");
            String issue = dependencyError(mod);
            if (!issue.isEmpty()) report.append("  ⚠ ").append(issue).append("\n");
            File manifestFile = packageManifestFor(mod.file);
            if (manifestFile != null && manifestFile.isFile()) {
                try {
                    JSONObject manifest = new JSONObject(new String(readBoundedFile(manifestFile, 65536), StandardCharsets.UTF_8));
                    JSONArray capabilities = manifest.optJSONArray("capabilities");
                    report.append("  Recursos: ");
                    if (capabilities == null || capabilities.length() == 0) report.append("sin declarar");
                    else for (int i = 0; i < capabilities.length(); i++) {
                        if (i > 0) report.append(", ");
                        report.append(capabilities.optString(i));
                    }
                    report.append("\n");
                } catch (Exception error) {
                    report.append("  ⚠ Manifiesto ilegible\n");
                }
            }
        }
        if (installed.isEmpty()) report.append("No hay paquetes instalados.");
        String result = report.toString();
        recordDiagnostic(result);
        return result;
    }

    private void recordDiagnostic(String message) {
        try {
            File log = new File(modsDirectory, "mod-diagnostics.log");
            String line = java.text.DateFormat.getDateTimeInstance().format(new java.util.Date())
                    + " · " + message.replace('\n', ' ') + "\n";
            try (FileOutputStream output = new FileOutputStream(log, true)) {
                output.write(line.getBytes(StandardCharsets.UTF_8));
                output.flush();
            }
            if (log.length() > 256L * 1024L) {
                byte[] tail = readBoundedFile(log, 512 * 1024);
                int start = Math.max(0, tail.length - 128 * 1024);
                try (FileOutputStream output = new FileOutputStream(log, false)) {
                    output.write(tail, start, tail.length - start);
                }
            }
        } catch (Exception ignored) { }
    }

    public synchronized boolean updateSetting(ModInfo info, String key, String value) {
        if (info == null || info.file == null || !info.file.isDirectory() ||
                !isSupportedKey(key) || "id".equals(key) || "version".equals(key) ||
                "enabled".equals(key) || "name".equals(key) || "description".equals(key)) return false;
        Map<String,String> values = new LinkedHashMap<>(info.settings);
        values.put("id", info.id);
        values.put("name", info.name);
        values.put("version", "1");
        values.put("enabled", Boolean.toString(info.enabled));
        values.put(key, value == null ? "" : value.trim());
        if (!isValidPack(values)) return false;

        StringBuilder data = new StringBuilder("# Minefade MFMod v1 gameplay settings\n");
        for (Map.Entry<String,String> entry : values.entrySet()) {
            String entryKey = entry.getKey();
            String entryValue = entry.getValue();
            if (isSupportedKey(entryKey) && entryValue.indexOf('\n') < 0 &&
                    entryValue.indexOf('\r') < 0) {
                data.append(entryKey).append('=').append(entryValue).append('\n');
            }
        }
        byte[] updatedGameplay = data.toString().getBytes(StandardCharsets.UTF_8);
        File dataDirectory = new File(info.file, "data");
        if (!dataDirectory.isDirectory() && !dataDirectory.mkdirs()) return false;
        File gameplayFile = new File(dataDirectory, "gameplay.mfmod");
        File manifestFile = new File(info.file, "manifest.json");
        byte[] previousGameplay = null;
        byte[] previousManifest;
        try {
            if (gameplayFile.isFile()) previousGameplay = readModPackageFileBounded(gameplayFile, 32768);
            previousManifest = readModPackageFileBounded(manifestFile, 256 * 1024);
            JSONObject manifest = new JSONObject(new String(previousManifest, StandardCharsets.UTF_8));
            JSONObject fileIndex = manifest.getJSONObject("files");
            JSONObject gameplayRecord = new JSONObject();
            gameplayRecord.put("size", updatedGameplay.length);
            gameplayRecord.put("sha256", sha256(updatedGameplay));
            fileIndex.put("data/gameplay.mfmod", gameplayRecord);
            manifest.put("files", fileIndex);

            JSONArray modules = manifest.optJSONArray("modules");
            if (modules == null) modules = new JSONArray();
            boolean hasDataModule = false;
            for (int i = 0; i < modules.length(); i++) {
                JSONObject module = modules.optJSONObject(i);
                if (module != null && "data".equals(module.optString("type", "")) &&
                        "data/".equals(module.optString("path", ""))) {
                    hasDataModule = true;
                    break;
                }
            }
            if (!hasDataModule) {
                JSONObject dataModule = new JSONObject();
                dataModule.put("type", "data");
                dataModule.put("path", "data/");
                modules.put(dataModule);
            }
            manifest.put("modules", modules);
            byte[] updatedManifest = manifest.toString().getBytes(StandardCharsets.UTF_8);

            if (!writeAtomically(gameplayFile, updatedGameplay)) {
                recordDiagnostic("No se pudo guardar el módulo de ajustes de " + info.name);
                return false;
            }
            if (!writeAtomically(manifestFile, updatedManifest)) {
                if (previousGameplay != null) writeAtomically(gameplayFile, previousGameplay);
                else gameplayFile.delete();
                recordDiagnostic("No se pudo actualizar el índice de integridad de " + info.name);
                return false;
            }
            recordDiagnostic("Ajuste guardado en MFMod v1: " + info.id + " · " + key);
            return true;
        } catch (Exception error) {
            if (previousGameplay != null) {
                writeAtomically(gameplayFile, previousGameplay);
            } else if (gameplayFile.exists()) {
                gameplayFile.delete();
            }
            recordDiagnostic("No se pudo editar MFMod v1 " + info.id + ": " + error.getMessage());
            return false;
        }
    }

    public synchronized boolean removeMod(ModInfo info) {
        if (info == null || info.file == null) return false;
        for (ModInfo candidate : listMods()) {
            if (candidate.enabled && !candidate.id.equals(info.id) && dependsOn(candidate, info.id)) {
                recordDiagnostic("Eliminación bloqueada: " + candidate.id + " depende de " + info.id);
                return false;
            }
        }
        File target = info.file;
        boolean removed;
        if (target.getParentFile() != null && "data".equals(target.getParentFile().getName())) {
            File root = target.getParentFile().getParentFile();
            removed = root != null && root.getParentFile().equals(modsDirectory);
            if (removed) deleteTree(root);
        } else {
            removed = target.getParentFile() != null && target.getParentFile().equals(modsDirectory) && target.delete();
        }
        if (removed) recordDiagnostic("Mod eliminado: " + info.id);
        return removed;
    }

    public synchronized String editorSummary(ModInfo info) {
        if (info == null) return "No hay ningún mod seleccionado.";
        StringBuilder out = new StringBuilder();
        out.append(info.name).append(" · ").append(info.id).append("\nVersión: ").append(info.version)
                .append("\n\nAjustes editables:");
        for (Map.Entry<String,String> entry : info.settings.entrySet()) {
            if (!"id".equals(entry.getKey()) && !"name".equals(entry.getKey())
                    && !"version".equals(entry.getKey()) && !"description".equals(entry.getKey())
                    && !"enabled".equals(entry.getKey()))
                out.append("\n").append(entry.getKey()).append(" = ").append(entry.getValue());
        }
        String dependency = dependencyError(info);
        if (!dependency.isEmpty()) out.append("\n\nDEPENDENCIAS: ").append(dependency);
        return out.toString();
    }

    private static boolean isValidPack(Map<String,String> values) {
        String id = values.get("id");
        String name = values.get("name");
        String format = values.get("version");
        String enabled = values.get("enabled");
        String description = values.getOrDefault("description", "");
        if (id == null || !id.matches("[a-z][a-z0-9_.-]{0,63}")) return false;
        if (name == null || name.trim().isEmpty() || name.length() > 128) return false;
        if (!"1".equals(format) && !"1.0".equals(format)) return false;
        if (!"true".equals(enabled) && !"false".equals(enabled)) return false;
        if (description.length() > 512) return false;

        for (String key : new String[]{"spawn.sheep", "spawn.cow", "spawn.bird", "spawn.pig",
                "spawn.rabbit", "spawn.zombie", "spawn.skeleton"}) {
            String value = values.get(key);
            if (value == null) continue;
            try {
                int count = Integer.parseInt(value);
                if (count < 0 || count > 24) return false;
            } catch (NumberFormatException invalid) {
                return false;
            }
        }
        if (!isFiniteInRange(values.get("player.speed"), 0.5f, 2.0f)) return false;
        if (!isFiniteInRange(values.get("player.jump"), 0.75f, 1.5f)) return false;
        if (!isFiniteInRange(values.get("player.crouch_speed"), 0.25f, 1.0f)) return false;
        if (!isFiniteInRange(values.get("entity.speed"), 0.5f, 2.0f)) return false;
        if (!isFiniteInRange(values.get("entity.passive_speed"), 0.5f, 2.0f)) return false;
        if (!isFiniteInRange(values.get("entity.hostile_speed"), 0.5f, 2.0f)) return false;
        if (!isFiniteInRange(values.get("entity.flee_radius"), 2.0f, 16.0f)) return false;
        if (!isFiniteInRange(values.get("entity.alert_radius"), 4.0f, 32.0f)) return false;
        if (!isFiniteInRange(values.get("entity.spawn_radius"), 1.0f, 8.0f)) return false;
        if (!isFiniteInRange(values.get("world.day_speed"), 0.25f, 4.0f)) return false;
        if (!isFiniteInRange(values.get("drops.pickup_radius"), 0.8f, 4.0f)) return false;
        if (!isFiniteInRange(values.get("drops.lifetime"), 30.0f, 900.0f)) return false;
        if (!isFiniteInRange(values.get("mining.speed"), 0.5f, 3.0f)) return false;
        if (!isIntegerInRange(values.get("world.entity_cap"), 8, 128)) return false;
        if (!isFiniteInRange(values.get("world.spawn_interval"), 30.0f, 900.0f)) return false;
        if (!isFiniteInRange(values.get("world.spawn_distance"), 8.0f, 48.0f)) return false;
        if (!isIntegerInRange(values.get("world.passive_cap"), 1, 64)) return false;
        if (!isIntegerInRange(values.get("drops.quantity"), 1, 4)) return false;
        return true;
    }

    private static boolean isIntegerInRange(String value, int minimum, int maximum) {
        if (value == null) return true;
        try {
            int number = Integer.parseInt(value);
            return number >= minimum && number <= maximum;
        } catch (NumberFormatException invalid) {
            return false;
        }
    }

    private static boolean isFiniteInRange(String value, float minimum, float maximum) {
        if (value == null) return true;
        try {
            float number = Float.parseFloat(value);
            return !Float.isNaN(number) && !Float.isInfinite(number)
                    && number >= minimum && number <= maximum;
        } catch (NumberFormatException invalid) {
            return false;
        }
    }
}
