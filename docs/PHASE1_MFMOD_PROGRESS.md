# MFMod — avance de la fase 1

Base inspeccionada el 19 de diciembre de 2026:

- Repositorio: `1cristian10lzzz-pixel/Minefade-1.0`.
- Línea del juego: Minefade `1.1.5`, `versionCode 54`.
- Commit de partida: `5dabcd94ecaba2eb3fee000bc90e6b91191052af` (rama de herramientas 1.1.5, basada en `work/1.1.5-phase1-2-renderer`).
- Rama incremental: `work/1.1.5-phase1-mfmod-integrity`.

## Cambio aplicado

La conversión histórica `.mfmod3 → .mfmod` conserva la capability `resource_overrides`, pero la lista canónica de Rust no la admitía. Eso podía hacer que un paquete histórico válido con `data/overrides.json` fallara al normalizarse. Rust ahora reconoce esa capability. Los paquetes API 1 conservan el comportamiento anterior; para API 2 o superior, `data/overrides.json` exige declarar `resource_overrides`.

Además, el gestor único `ModManager.java` incorpora `data/overrides.json` a la validación de contenido que ya delega en Rust. El validador existente comprueba el tipo de reemplazo, que el objetivo local exista y que la textura esté declarada entre los recursos del paquete. El registro C++ existente sigue consumiendo el mismo archivo; no se añadió ningún cargador ni registro paralelo.

## Compatibilidad y límites

- Se mantiene el paquete canónico `.mfmod`, `format_version: 1`, y la ruta histórica de conversión.
- No se borran mods, mundos ni recursos durante este cambio.
- No se habilitan audio, partículas ni otras categorías que todavía no tengan un consumidor completo en el runtime.
- El APK de esta actualización solo se considera entregable después de compilar, verificar versión/ABI/firma e instalar y abrir en el flujo Android existente.

## Validación pendiente

La rama base ya tenía pruebas Python, Rust y C++ que habían pasado en GitHub Actions. El análisis estático adicional detectó errores Clippy preexistentes en funciones FFI inseguras (documentación `# Safety` ausente y otras advertencias). Las nuevas pruebas y la nueva ejecución Android deben terminar antes de marcar esta parte de la fase 1 como completada.
