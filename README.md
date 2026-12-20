# Minefade 1.1.5

Repositorio principal: `1cristian10lzzz-pixel/Minefade-1.0`.

## Versión y compatibilidad Android

- Versión del juego: **1.1.5**.
- Android `versionCode`: **41** (incremental respecto al 40 de Main).
- `applicationId`: `com.minefade.nativeengine`.
- ABI de publicación: `arm64-v8a` y `armeabi-v7a`.
- Base conservada: etiqueta `Release`, Minefade 1.1.5, commit `bd0fef54badbbbb5bd7dfe43ec1fc83a8bb28087`.
- La rama `main` ya incluía 30 commits posteriores a ese commit de Release; las actualizaciones se aplican sobre ese historial, sin resetearlo.

## Estado de desarrollo

Esta revisión integra mejoras de seguridad del guardado, rechazo de salida cuando falla el guardado, scheduler de meshing de chunks acotado y validación de mallas por revisiones del chunk y sus vecinos. El registro detallado de las fases 1–5 está en [docs/MINEFADE_1_1_5_FIVE_PHASE_AUDIT.md](docs/MINEFADE_1_1_5_FIVE_PHASE_AUDIT.md).

La versión 1.1.5 se considera una base jugable de continuidad, pero esta actualización sigue siendo candidata hasta que pasen los tests Python/Rust/C++, el build Android, el smoke de emulador y la instalación/guardado/reapertura en un dispositivo físico. No se deben presentar APK debug como actualizaciones de producción.

## Compilación

Requisitos principales: JDK 17, Android SDK Platform 36, NDK `28.2.13676358`, CMake 3.22.1, Gradle 9.6.0 y Rust stable.

```bash
python3 -m pytest -q tests
bash tests/run-world-tests.sh
gradle --no-daemon :app:assembleDebug
```

El APK debug se genera en `app/build/outputs/apk/debug/app-debug.apk`. La publicación Release requiere la misma clave privada persistente y verificación de certificado, package, versionCode y SHA-256. Nunca se sube el keystore ni sus secretos a Git.

## Conservación de datos

No se deben renumerar IDs de bloques/ítems ni eliminar contenido existente. El cargador conserva compatibilidad con MFVOX001–004. No se activa expulsión regional de chunks modificados hasta tener journal, checksum y recuperación probados.
