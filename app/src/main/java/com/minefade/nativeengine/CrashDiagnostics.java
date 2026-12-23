package com.minefade.nativeengine;

import android.content.Context;
import android.app.ActivityManager;
import android.app.ApplicationExitInfo;
import android.content.SharedPreferences;
import android.os.Build;
import android.util.Log;

/**
 * Small persistent breadcrumb trail for diagnosing process deaths that bypass
 * Java exception handlers (for example SIGSEGV in a native render thread).
 * Writes only when a major engine stage changes, never once per frame.
 */
public final class CrashDiagnostics {
    private static final String TAG = "MinefadeCrashStage";
    private static final String PREFS = "minefade_crash_diagnostics";
    private static final String KEY_TRAIL = "trail";
    private static final String KEY_ACKNOWLEDGED_EXIT_TIMESTAMP = "acknowledged_exit_timestamp_ms";
    private static final int MAX_TRAIL_CHARS = 12000;

    private CrashDiagnostics() {}

    public static synchronized void mark(Context context, String stage, String detail) {
        if (context == null || stage == null) return;
        try {
            SharedPreferences preferences = context.getApplicationContext()
                    .getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            String safeDetail = detail == null ? "" : detail.replace('\n', ' ').replace('\r', ' ');
            if (safeDetail.length() > 600) safeDetail = safeDetail.substring(0, 600);
            String entry = System.currentTimeMillis()
                    + " | " + stage
                    + " | thread=" + Thread.currentThread().getName()
                    + " | " + safeDetail;
            String previous = preferences.getString(KEY_TRAIL, "");
            String combined = previous.isEmpty() ? entry : previous + "\n" + entry;
            if (combined.length() > MAX_TRAIL_CHARS) {
                combined = combined.substring(combined.length() - MAX_TRAIL_CHARS);
                int firstLine = combined.indexOf('\n');
                if (firstLine >= 0) combined = combined.substring(firstLine + 1);
            }
            // commit() is intentional: the last stage must survive SIGSEGV/SIGABRT.
            preferences.edit()
                    .putString(KEY_TRAIL, combined)
                    .putString("last_stage", stage)
                    .putLong("last_stage_time_ms", System.currentTimeMillis())
                    .commit();
            Log.i(TAG, entry);
        } catch (RuntimeException error) {
            Log.w(TAG, "Could not persist engine stage " + stage, error);
        }
    }

    private static ApplicationExitInfo latestReportableExit(Context context) {
        if (context == null || Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return null;
        ActivityManager manager = (ActivityManager) context.getSystemService(
                Context.ACTIVITY_SERVICE);
        if (manager == null) return null;

        java.util.List<ApplicationExitInfo> exits =
                manager.getHistoricalProcessExitReasons(context.getPackageName(), 0, 8);
        ApplicationExitInfo latestFailure = null;
        for (ApplicationExitInfo exit : exits) {
            final int reason = exit.getReason();
            final boolean reportable = reason == ApplicationExitInfo.REASON_CRASH
                    || reason == ApplicationExitInfo.REASON_CRASH_NATIVE
                    || reason == ApplicationExitInfo.REASON_ANR
                    || reason == ApplicationExitInfo.REASON_LOW_MEMORY
                    || reason == ApplicationExitInfo.REASON_SIGNALED
                    || reason == ApplicationExitInfo.REASON_EXCESSIVE_RESOURCE_USAGE;
            if (reportable && (latestFailure == null
                    || exit.getTimestamp() > latestFailure.getTimestamp())) {
                latestFailure = exit;
            }
        }
        return latestFailure;
    }

    public static synchronized String previousProcessExitReport(Context context) {
        if (context == null || Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return "";
        try {
            ApplicationExitInfo latestFailure = latestReportableExit(context);
            if (latestFailure == null) return "";

            SharedPreferences preferences = context.getApplicationContext()
                    .getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            final long acknowledgedExitTimestamp =
                    preferences.getLong(KEY_ACKNOWLEDGED_EXIT_TIMESTAMP, 0L);
            if (latestFailure.getTimestamp() <= acknowledgedExitTimestamp) return "";

            StringBuilder diagnostic = new StringBuilder(1024);
            diagnostic.append("La ejecución anterior terminó de forma inesperada.\\n")
                    .append("Motivo Android: ").append(latestFailure.getReason()).append("\\n")
                    .append("Código de salida: ").append(latestFailure.getStatus()).append("\\n")
                    .append("Descripción: ").append(latestFailure.getDescription()).append("\\n")
                    .append("Fecha (ms): ").append(latestFailure.getTimestamp())
                    .append("\\nEtiqueta: MinefadeCrashReport");

            // Include the OS tombstone/ANR trace in the same text the user copies.
            // Read the full bounded stream so Android 12 native stacks remain parseable.
            String nativeTrace = "";
            try (java.io.InputStream trace = latestFailure.getTraceInputStream()) {
                if (trace != null) {
                    java.io.ByteArrayOutputStream captured = new java.io.ByteArrayOutputStream();
                    byte[] buffer = new byte[8192];
                    int total = 0;
                    int read;
                    final int maxTraceBytes = 4 * 1024 * 1024;
                    while (total < maxTraceBytes && (read = trace.read(buffer, 0,
                            Math.min(buffer.length, maxTraceBytes - total))) > 0) {
                        captured.write(buffer, 0, read);
                        total += read;
                    }
                    nativeTrace = NativeCrashTrace.decode(captured.toByteArray());
                    if (total >= maxTraceBytes) {
                        nativeTrace += "\\n[La traza alcanzó el límite de 4 MiB y puede estar incompleta.]";
                    }
                }
            } catch (Exception traceError) {
                Log.w("MinefadeCrashReport",
                        "Previous exit trace unavailable", traceError);
            }
            if (!nativeTrace.trim().isEmpty()) {
                diagnostic.append("\\n\\n----- TRAZA NATIVA / ANR -----\\n").append(nativeTrace);
            } else {
                diagnostic.append("\\n\\nAndroid no proporcionó una traza para este cierre.");
            }
            diagnostic.append("\\n\\n----- ETAPAS INTERNAS DE MINEFADE -----\\n")
                    .append(report(context));
            String result = diagnostic.toString();
            Log.e("MinefadeCrashReport", result);
            return result;
        } catch (RuntimeException error) {
            Log.w("MinefadeCrashReport",
                    "Could not read Android process exit history", error);
            return "";
        }
    }

    /**
     * Acknowledge the latest report only after the user closes or copies it.
     * This prevents an old crash report from blocking the home screen on every launch.
     */
    public static synchronized void acknowledgePreviousProcessExitReport(Context context) {
        if (context == null || Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return;
        try {
            ApplicationExitInfo latestFailure = latestReportableExit(context);
            if (latestFailure == null) return;
            SharedPreferences preferences = context.getApplicationContext()
                    .getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            preferences.edit()
                    .putLong(KEY_ACKNOWLEDGED_EXIT_TIMESTAMP, latestFailure.getTimestamp())
                    .commit();
        } catch (RuntimeException error) {
            Log.w("MinefadeCrashReport", "Could not acknowledge previous exit report", error);
        }
    }

    public static String report(Context context) {
        if (context == null) return "No hay contexto para leer las etapas guardadas.";
        try {
            SharedPreferences preferences = context.getApplicationContext()
                    .getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            String trail = preferences.getString(KEY_TRAIL, "");
            if (trail.isEmpty()) return "No hay etapas internas guardadas antes del cierre.";
            return "Última etapa: " + preferences.getString("last_stage", "desconocida")
                    + "\nVersión Android: " + Build.VERSION.RELEASE
                    + " (API " + Build.VERSION.SDK_INT + ")"
                    + "\nFabricante/modelo: " + Build.MANUFACTURER + " / " + Build.MODEL
                    + "\nHistorial de etapas (más reciente al final):\n" + trail;
        } catch (RuntimeException error) {
            return "No se pudo leer el historial de etapas: " + error.getClass().getSimpleName();
        }
    }
}
