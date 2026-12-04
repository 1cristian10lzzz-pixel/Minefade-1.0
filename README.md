# Minefade 1.0

Repositorio principal de la línea Minefade 1.x. La línea 2.4.x queda fuera de esta migración.

## Base y continuidad

- Baseline: Minefade 1.0.0, Android `versionCode 38`.
- Commit de origen de la baseline: `bc4320a37450c0133d0cf33b328d2cfb34a4428f`.
- Rama de trabajo que contiene la actualización UI iniciada: `minefade-1.0.0-next` del repositorio anterior `Minefade-2.0`.
- Commit fuente más reciente observado: `b80be6752812cecbd34ddb2cc5bf4e51ceb8f8da`.
- Android applicationId que debe mantenerse: `com.minefade.nativeengine`.

La importación debe conservar código, assets, licencias, herramientas, pruebas, historial de errores y correcciones. No se considera migrado el motor hasta que el árbol de código y los recursos estén presentes y compilados desde este repositorio.

## Firma Android y actualizaciones

El APK de producción debe ser Release, firmado con una clave persistente y no depurable. Para actualizar una instalación existente se requiere el mismo `applicationId` y el mismo certificado de firma. La clave privada nunca se guarda en Git.

No se publicará una APK como actualizable hasta verificar certificado, `versionCode` creciente, instalación sobre la versión previa sin desinstalar, arranque, guardado/reapertura y SHA-256.

## Estado de migración

Este repositorio acaba de inicializarse. La importación del árbol completo de Minefade 1.x, incluidos código, assets, pruebas y herramientas, ya está realizada desde el commit validado de la rama de mantenimiento. El inventario de nueve columnas y el catálogo de recetas inspirado en JEI están en implementación y validación. El workflow de Android ya distingue validación interna de APK Release firmada; no hay todavía una APK Release publicada.
