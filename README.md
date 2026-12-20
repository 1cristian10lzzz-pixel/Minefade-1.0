# Minefade 1.1.5

Repositorio principal: `1cristian10lzzz-pixel/Minefade-1.0`.

## Base de código verificada

- APK oficial de referencia: `Minefade-1.1.5-release.apk`.
- SHA-256 oficial: `9f9a04712d3f2c672c60c19dfcb865aad0a00d26863cdae5132087ecadb2b0d3`.
- Commit exacto que produjo el APK: `bba1cff855509fe7a6dceea2b2052ec79986dbf8`.
- Versión publicada: `versionName=1.1.5`, `versionCode=55`.
- Esta rama parte directamente de ese commit y prepara el siguiente build como `versionName=1.1.5`, `versionCode=56`.
- `applicationId=com.minefade.nativeengine`; se conserva la firma de distribución persistente y las ABI `arm64-v8a` y `armeabi-v7a`.

La etiqueta Git llamada `Release` apunta a un árbol antiguo y no representa el código fuente de la APK actual. La base se identifica por los bytes de la APK oficial, su SHA-256 y el commit que la produjo.

## Alcance de la actualización

- Conserva el guardado MFVOX reforzado y el meshing móvil asíncrono con snapshots inmutables y revisiones de chunks vecinos.
- Consolida el runtime activo de mods en MFMod v1 instalado, habilitado y validado por Rust.
- MFMod v2/v3 y archivos planos quedan como formatos de importación/migración; se convierten a v1 antes de activarse.
- Los ajustes de gameplay heredados se migran a `data/gameplay.json`, indexado por SHA-256 dentro del paquete canónico.
- El nombre visible del juego se alinea con Minefade 1.1.5.

## Conservación y validación

No se renumeran IDs de bloques, ítems, herramientas, armaduras, entidades ni namespaces. Se mantiene compatibilidad con mundos MFVOX001–004. No se borra el historial útil ni el código fuente.

La CI debe aprobar pruebas Python, Rust y C++, recursos generados, compilación Release, certificado, package/version, smoke de Android y hash del APK. La instalación sobre la versión publicada y la apertura/guardado/reapertura de mundos en un teléfono físico siguen siendo controles antes de declarar estable.
