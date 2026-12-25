# Minefade — migración del mundo a Rust en tres fases

## Regla de migración

Cada subsistema se convierte con equivalencia verificable, se mejora y se conecta al juego real. No se considera migrado un módulo Rust que no sea llamado por el motor. Java conserva las responsabilidades propias de Android; la generación actual de terreno de Minefade estaba en VoxelWorld.cpp, no en Java.

## Fase 1 — Núcleo determinista de terreno (implementada en esta rama)

- Portar a Rust el ruido Perlin 2D y el ruido fractal por octavas que usa la generación actual.
- Portar clasificación climática/biomas y altura de superficie.
- Portar los campos de ruido vertical usados por cuevas, cavernas y minerales.
- Generar las 256 columnas y sus campos de ruido por chunk mediante una llamada FFI; reutilizar muestras climáticas/continentales para reducir muestreos redundantes.
- Mantener IDs de biomas, fórmulas, semilla y preset plano compatibles con el generador anterior.
- Mantener fallback C++ si falla la llamada Rust para no convertir un error FFI en un chunk vacío.
- Añadir pruebas Rust para determinismo, límites, preset plano, buffers inválidos y coordenadas negativas.
- Integrar pruebas de regresión Python para comprobar que MakeChunk consume los resultados Rust y que CMake compila el módulo nuevo.

### Límite intencional de fase 1

La selección de materiales, reglas de colocación, árboles, vegetación, ruinas y estructuras todavía se ejecutan en C++. También la serialización MFVOX sigue en C++. Esto permite validar primero el mismo terreno base y las muestras de ruido antes de mover la mutación de bloques.

## Fase 2 — Construcción de chunks y contenido procedural

**Bloques integrados de Fase 2:** el relleno de voxels, estratos, reglas de superficie por bioma, capa de agua, tallado de cuevas, distribución de minerales, árboles, raíces y vegetación natural ya se ejecutan en Rust mediante `minefade_terrain_build_chunk` y `minefade_terrain_place_vegetation`. Los bloques de superficie/relleno de biomas de mods se resuelven en C++ y cruzan la ABI como IDs numéricos validados, sin transferir punteros de strings. Si falla la ABI o alguna etapa, se conserva el camino C++ de respaldo.

**Bloques de estructuras integrados:** ruinas naturales y estructuras de mods también se colocan en Rust mediante `minefade_terrain_place_structures`. C++ construye un snapshot plano de estructuras y resuelve los IDs de bloques antes de cruzar la ABI; Rust valida rangos, límites de chunk y reemplazo de bloques. Se conserva el camino C++ de respaldo.

**Metadatos de generación integrados:** el guardado `MFVOX004` persiste `generationVersion`; los formatos `MFVOX001`–`MFVOX003` siguen cargando con versión 1 por defecto. La versión actual para mundos nuevos es 9; las versiones 1–8 se conservan como rutas deterministas de compatibilidad. Los mundos existentes conservan la versión de generación que guardaron; MFVOX001–003 se cargan con la versión histórica predeterminada y MFVOX004 conserva el metadato explícito. Cualquier cambio futuro de distribución del terreno debe incrementar la versión sin modificar las fórmulas anteriores.

**Cierre de Fase 2 en esta rama:** se añaden pruebas FFI de vegetación real entre chunks y estructuras de mods que cruzan costuras. La versión 9 incorpora canales fluviales continuos en coordenadas de mundo, bandas de costa escalonadas y cuevas más conectadas. Los generadores v1–v8 permanecen intactos y cada mundo conserva su `generationVersion`. La ABI nativa pasa a la versión 6: vegetación y estructuras resuelven anclas con el mismo muestreador versionado del mundo, y las estructuras usan bounding boxes locales para evitar trabajo en chunks que no intersectan. Los perfiles ARM/Mali y la validación física siguen pendientes de dispositivos reales.

**Comprobaciones completadas:** continuidad de muestreo en bordes de chunk; compatibilidad de MFVOX001–004; snapshot numérico de contenido de mods sin punteros de strings; etapas separadas de terreno, vegetación y estructuras; clipping determinista de árboles y estructuras con bounding boxes; ríos y costas de V9; y conservación de los generadores antiguos. La única validación pendiente de esta fase es el perfil de rendimiento y la exploración prolongada en hardware Android ARM/Mali.

## Fase 3 — Simulación integrada y rendimiento móvil

- Trasladar progresivamente a Rust las reglas de bloques, fluidos, clima, entidades y supervivencia.
- Unificar el scheduler de generación y meshing con límites de CPU y prioridades por distancia/edición.
- Conectar las revisiones de chunks con snapshots inmutables y cancelación de trabajos obsoletos.
- Integrar generación por secciones 16×16×16 con el renderer 2.0, culling y uploads GLES controlados.
- Reducir memoria mediante regiones persistentes y descarga segura.
- Validar guardado, LAN, mods, reanudación y rendimiento en ARM64/Mali.

### Fase 3 — primer bloque integrado (en esta rama)

- El paso de fluidos se calcula en Rust por lotes de snapshots inmutables, con una sola llamada FFI por tick en lugar de una llamada por celda.
- C++ conserva la lectura del mundo y confirma los cambios después de completar el lote, evitando que el orden de iteración propague líquidos varias celdas en un mismo tick.
- Se conserva el FFI de celda individual como fallback; los IDs MFVOX y los guardados no cambian.
- Prueba Rust añadida para equivalencia lote/celda individual, reacciones agua-lava y rechazo de argumentos inválidos.
- Pendiente de esta fase: validar el lote en CI y ampliar la integración a snapshots/revisiones, cancelación de trabajos obsoletos y presupuesto de scheduler.

## Validación obligatoria

- cargo test --manifest-path rust-core/Cargo.toml
- Pruebas Python de creación/carga de mundos y regresión del renderer.
- Pruebas C++ de chunks, bloques, estructuras y compatibilidad MFVOX.
- APK ARM64 y ARMv7 generado por CI.
- Prueba física en Android: generación en bordes de chunks, exploración prolongada, carga de partidas antiguas, pausa/reanudación y ausencia de terreno vacío o discontinuidades.

## Fuentes técnicas de referencia

- Minecraft Forge 1.12.2 ChunkGeneratorOverworld: https://nekoyue.github.io/ForgeJavaDocs-NG/javadoc/1.12.2/net/minecraft/world/gen/ChunkGeneratorOverworld.html
- Minecraft 1.12.2 generación de ruido y octavas: https://minecraft.wiki/w/Noise_generator
- Rust FastNoise Lite (referencia de algoritmos disponibles; no sustituye las fórmulas compatibles de fase 1): https://docs.rs/fastnoise-lite/latest/fastnoise_lite/
- Rust noise crate: https://docs.rs/noise/latest/noise/

La migración conserva los generadores v1–v8 y añade la versión 9 sin cambiar el formato base de los bloques ni descartar partidas guardadas. La comparación golden independiente entre el muestreador C++ anterior y Rust ya está implementada y pasó en CI para 16 combinaciones de semillas/coordenadas, incluidos negativos y bordes de chunk. La prueba física en Android/Mali sigue pendiente. Las mejoras visuales y de distribución del terreno se introducen en la fase 2 con un identificador de versión por mundo.
