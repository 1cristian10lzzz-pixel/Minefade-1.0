# Minefade — migración del mundo y mejora del motor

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

**Fase 2 — política unificada corregida:** un único generador actual (ríos, costas, cuevas conectadas, acuíferos, biomas, árboles y estructuras) se utiliza para toda zona no generada, incluso al abrir partidas antiguas. Los chunks existentes se cargan desde sus bloques guardados y no se regeneran. Los metadatos MFVOX antiguos se aceptan, pero ya no seleccionan una implementación distinta. Vegetación y estructuras usan el mismo muestreador actual y clipping por límites de chunk. Queda pendiente medir transición visual entre bordes antiguos/nuevos en dispositivos ARM/Mali.

**Comprobaciones completadas:** continuidad de muestreo en bordes de chunk; compatibilidad de MFVOX001–004; snapshot numérico de contenido de mods sin punteros de strings; etapas separadas de terreno, vegetación y estructuras; clipping determinista de árboles y estructuras con bounding boxes; ríos y costas del generador actual; y conservación de los chunks guardados antiguos. La única validación pendiente de esta fase es el perfil de rendimiento y la exploración prolongada en hardware Android ARM/Mali.

## Fase 3 — Simulación integrada y rendimiento móvil

- Trasladar progresivamente a Rust las reglas de bloques, fluidos, clima, entidades y supervivencia.
- Unificar el scheduler de generación y meshing con límites de CPU y prioridades por distancia/edición.
- Conectar las revisiones de chunks con snapshots inmutables y cancelación de trabajos obsoletos.
- Integrar generación por secciones 16×16×16 con el renderer 2.0, culling y uploads GLES controlados.
- Reducir memoria mediante regiones persistentes y descarga segura.
- Validar guardado, LAN, mods, reanudación y rendimiento en ARM64/Mali.

### Fase 3 — sistemas de juego y rendimiento (en curso)

- Combate, mitigación de armadura y movimiento en agua/lava se delegan al núcleo Rust y tienen pruebas deterministas.
- El scheduler de chunks prioriza por distancia/dirección, agrupa solicitudes por ventana y descarta resultados de épocas antiguas.
- El meshing por secciones invalida revisiones locales para que las ediciones no publiquen geometría obsoleta.
- Pendiente: completar el presupuesto adaptativo por tiempo de frame, validar cancelación/reanudación en sesiones largas y perfilar ARM/Mali.

## Fase 4 — simulación de fluidos y consistencia del mundo (iniciada)

- El kernel determinista de agua/lava vive en Rust y tiene reglas de caída, expansión de fuentes y reacciones agua-lava.
- El motor recopila un snapshot compacto de hasta 256 celdas, ejecuta una sola llamada FFI por lote y confirma las ediciones después del cálculo.
- Se conserva el FFI de celda individual como respaldo; el ABI nativo sube a 7 para identificar el nuevo contrato por lotes.
- Se añaden pruebas de equivalencia entre kernel unitario y batch, reacciones, límites y argumentos inválidos.
- Pendiente: perfilar el coste de búsqueda de candidatos, probar masas de agua/lava largas y validar estabilidad en ARM/Mali.

## Fase 5 — acabado visual y presentación (siguiente)
- Mejorar iluminación, materiales de agua, niebla y respuesta día/noche sin crear pipelines duplicados.
- Revisar filtrado/atlas y calidad de texturas respetando el estilo voxel y el presupuesto de memoria móvil.
- Unificar y pulir las interfaces de pausa, inventario, HUD y configuración.
- Validar las mejoras gráficas en varios niveles de calidad y dispositivos Android reales.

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

La generación actual es única: los chunks guardados de versiones antiguas permanecen intactos y las zonas nuevas usan el mismo generador que las partidas nuevas. La comparación golden independiente entre el muestreador C++ anterior y Rust ya está implementada y pasó en CI para 16 combinaciones de semillas/coordenadas, incluidos negativos y bordes de chunk. La prueba física en Android/Mali sigue pendiente. Las mejoras de distribución del terreno se integran en el único generador actual; el metadato de versión no selecciona algoritmos.
