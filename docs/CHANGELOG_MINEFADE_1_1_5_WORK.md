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


## 2026-12-12 — Fase 2: integración con el gestor de mods existente

### Cambios exactos
- app/src/main/java/com/minefade/nativeengine/SoundEffects.java: corregida la detección de mods activos para que lea el marcador `.enabled` en la raíz del paquete, que es el estado autoritativo que ya utilizan ModManager y el registro nativo. Se mantiene la lectura de `data/gameplay.mfmod` únicamente como compatibilidad con paquetes planos antiguos.
- Se añade comprobación de ruta canónica y tamaño acotado del marcador; un marcador inválido o manipulado desactiva el override de sonido en lugar de cargarlo.
- tests/test_mod_audio_enablement.py: añadida prueba preventiva para impedir que los sonidos de mods vuelvan a depender del antiguo campo `enabled` en gameplay.mfmod.

### Alcance y compatibilidad
- No se crea otro gestor ni un formato nuevo. Se conserva MFMod v1 como formato actual y se mantiene la compatibilidad de importación con los paquetes heredados.
- Esta corrección hace que los overrides WAV/OGG ya admitidos por el gestor se activen y desactiven siguiendo el mismo estado que el motor y la interfaz.

### Verificación pendiente
- Ejecutar la suite Python/Rust/C++ y compilar el APK.
- Probar en Android la activación, desactivación y recarga de sonidos de un paquete MFMod instalado.
- La corrección no se declara terminada hasta que el workflow confirme los pasos anteriores.


## 2026-12-12 — Fase 2: compatibilidad de modelos MFMod sin textura externa

### Cambios exactos
- app/src/main/cpp/engine/Engine.cpp: el cargador de entidades de mods ya no descarta modelos solo porque `texturePath` esté vacío. Se sigue exigiendo un modelo `.mfmodel` y se mantienen las comprobaciones de ruta canónica, tamaño y validación del modelo.
- Se aprovecha el fallback que ya existe en EntityVisualSystem: cuando no hay textura externa, el renderer utiliza los colores por cara almacenados en MFModel v1. No se introduce un formato nuevo.
- tests/test_mod_entity_texture_fallback.py: prueba preventiva de la carga sin textura y del fallback por colores de cara.

### Compatibilidad
- Los paquetes MFMod existentes que incluyen textura conservan su ruta de carga actual.
- Los paquetes que declaran una entidad con modelo y sin textura dejan de ser ignorados; sus colores por cara se muestran mediante el renderer existente.

### Verificación pendiente
- Ejecutar las pruebas Python/Rust/C++ y la compilación Android.
- Validar visualmente una entidad MFMod sin textura en Android; no se considera validación visual completada por una prueba estática.
