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


## 2026-12-12 — Prevención de regresión del arranque nativo

### Cambios exactos
- tests/test_native_startup_regressions.py: añadido test que verifica que el log de inicialización de RmlUi no contiene un marcador de formato sin argumento.
- docs/ESTUDIO_MINEFADE_1_1_5_ACTION_STUFF_1_13.md: añadida evidencia de los workflows históricos #615: el motor alcanzó WORLD_ENTRY_READY; el fallo ocurrió después en la interacción del botón de pausa.

### Evidencia
El defecto de formato de log se corrigió en el commit 004ca5685899eb9b4b0b94eff56b45f4820c755e. El workflow #615 registró subida de malla inicial, World ready y WORLD_ENTRY_READY. No se considera todavía validada la reentrada a mundos guardados.


## 2026-12-12 — Selección de fuente de recursos

- docs/ESTUDIO_MINEFADE_1_1_5_ACTION_STUFF_1_13.md: fijado SP2 Full Experience como fuente principal de sustitución; SP1 queda como referencia comparativa y SP0 como variante auxiliar. Se documentó que se integrarán todas las categorías compatibles, resolviendo referencias y evitando recursos huérfanos/duplicados.


## 2026-12-12 — Ajuste de la prueba preventiva de RmlUi

- tests/test_native_startup_regressions.py: corregida la comprobación para aceptar que la llamada C++ esté partida en varias líneas. La versión anterior del test exigía una sola línea y generó un falso negativo; no era un fallo del código RmlUi.
- Se usa una expresión regular con espacios/saltos de línea permitidos y se mantiene la comprobación contra el marcador extra.
