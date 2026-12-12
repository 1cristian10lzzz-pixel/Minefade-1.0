# Registro de cambios de Minefade 1.1.5 — sustitución de recursos

## 2026-12-12 — Revisión del enfoque y corrección de pruebas

Rama: release/1.1.5-repository-refresh

### Cambios exactos
- tests/emulator_world_entry_smoke.py: corregido el patrón regex que extrae las cuatro coordenadas de los límites de ventana Android. El patrón doblemente escapado impedía leer los bounds y provocaba el fallo del test de pausa.
- tools/mfbrarchive.py y tests/test_mfbrarchive.py: eliminados. Eran utilidades de análisis de contenedores y no forman parte del producto solicitado; Minefade no debe ofrecer un importador de Action Stuff.
- docs/ESTUDIO_MINEFADE_1_1_5_ACTION_STUFF_1_13.md: añadido estudio del inventario de ambos proyectos, brechas de compatibilidad, mapa de sustitución y diagnóstico del flujo de entrada a mundo.
- docs/ACTION_STUFF_1_13_COMPATIBILITY.md: sustituido el documento anterior por una nota que deja claro que el objetivo es sustituir recursos internos del juego, no importar packs.

### Evidencia de pruebas
- Workflow #621: 319 pruebas Python aprobadas, 1 fallida por el regex de bounds; las fases Rust/C++ y APK quedaron omitidas porque el paso Python falló.
- El error del regex está corregido en el código, pero queda pendiente que un nuevo workflow lo valide.
- No hay APK nuevo verificado en esta actualización.

### Próxima verificación
- Confirmar que la suite Python completa pasa.
- Ejecutar tests Rust/C++.
- Construir e instalar el APK de smoke test.
- Probar creación de mundo, entrada, pausa/reanudación, salida y reentrada en el mundo guardado.
