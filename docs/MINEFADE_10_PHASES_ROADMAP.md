# Plan maestro de mejora de Minefade — 10 fases

**Repositorio principal:** `1cristian10lzzz-pixel/Minefade-1.0`  
**Última release pública:** Minefade 1.1.5, Android `versionCode 53`  
**Base de código:** candidata Minefade 1.1.7, Android `versionCode 56`  
**Commit base de esta continuación:** `014a6c76847ca69d2638d242f119d3b0e2dcfb83`  
**Rama de implementación:** `work/minefade-1.1.7-phases1-3-2026-12-23`  
**Versión candidata:** Minefade 1.1.7, Android `versionCode 56`

Este plan se aplica al contenido y sistemas existentes del proyecto. No autoriza reiniciar el código desde una 1.0.x, mezclar ramas antiguas 2.x ni reemplazar subsistemas por maquetas. Cada fase mejora lo que ya funciona, añade lo que falta y conserva los formatos y recursos previos.

## Reglas obligatorias entre versiones

1. Antes de editar, comprobar la versión publicada, la rama más reciente, el commit y los workflows. Una rama cerrada o una PR no fusionada no se considera una versión publicada.
2. Trabajar sobre una rama identificada por versión y commit. No sobrescribir `main` ni una release para experimentar.
3. Mantener IDs estables de bloques, objetos, entidades, biomas y recetas; no borrar assets ni archivos de mundo salvo que se demuestre que son obsoletos y exista una sustitución verificada.
4. Preservar lectura de mundos MFVOX001–004 y los sidecars que no se conozcan. Las migraciones deben ser versionadas, recuperables y probadas con copias de mundos reales.
5. No retirar Java ni C++ solo por preferencia de lenguaje. La capa Android, JNI y GLES se sustituye únicamente después de implementar y probar un reemplazo equivalente en Rust. Rust será el núcleo portable y de lógica de juego donde aporte seguridad, consistencia y rendimiento.
6. Mantener una sola versión y un solo runtime de mods. MFMod v1 es el contrato canónico de la línea 1.1.x. No añadir cargadores, adaptadores ni compatibilidad permanente para formatos antiguos. Los mods incompatibles deben ser actualizados por sus creadores a la API vigente; Minefade debe mostrar el error exacto y la guía técnica. Los importadores y pruebas v2/v3 que aún existen se retirarán en la Fase 8.
7. Cada actualización registra versión, `versionCode`, commit, archivos tocados, pruebas, APK y limitaciones. No se llama estable a una APK que solo haya compilado.

## Estado de actualización 1.1.7 (candidata, no release)

- Se corrige el enrutamiento táctil de botones estáticos de RmlUi con fallback geométrico por rectángulo; falta confirmar el recorrido de pausa/reanudación en emulador.
- El modelo del jugador se reconstruye como Adventurer V2 articulado, manteniendo ABI de animación Rust, sockets, armaduras, herramientas y accesorios.
- El generador visual elimina el atlas externo antiguo de iconos y crea texturas de bloques e iconos de objetos con acabado pixel-art Minefade V2 determinista.
- La generación de chunks y mallas usa un pool persistente de dos workers, en vez de crear hilos con `std::async` por trabajo.
- La generación V8 añade acuíferos y bolsas de lava solo a mundos nuevos; versiones 1–7 conservan su comportamiento.
- La prueba Android de reanudar falló en la ejecución anterior. No hay APK final hasta que se vuelva a validar y empaquetar.

## Fase 1 — Experiencia base, interfaz, controles y estabilidad

**Objetivo:** hacer fiable y coherente el recorrido completo desde abrir el juego hasta crear/abrir un mundo, jugar, pausar, guardar y regresar al menú.

Alcance:
- Menú principal y selección/creación de mundos; navegación y estados de carga/error reales.
- Menú de pausa con reanudar, ajustes y guardar/salir; evitar paneles negros, botones inaccesibles y pantallas que no reflejen el estado real del motor.
- Un solo esquema táctil, multitáctil robusto, zonas activas grandes y disposición adaptable; acciones de inventario, chat, perspectiva, salto, agacharse y barra rápida.
- HUD coherente entre RmlUi y el fallback Android; minimapa compacto y ampliado, coordenadas, orientación, visibilidad por mundo y no solapamiento con ventanas modales.
- Inventario, fabricación y paneles ya existentes: orden, iconos, cantidades, durabilidad, filtros y flujo de cierre.
- Guardado atómico, recuperación ante pausa/cierre, sidecars resistentes a interrupciones y diagnósticos de arranque que no bloqueen el menú sin motivo.
- Pruebas de interacción por accesibilidad y geometría real, instalación de APK firmada, apertura y reapertura de mundos.

**Criterio de salida:** Python/Rust/C++ verdes; APK Release firmada y no-debuggable; instalación/arranque/entrada a mundo/pausa/reanudar/guardar/salir/reabrir en emulador; actualización sin pérdida de IDs/archivos. Validación física en ARM real para cerrar la aceptación de dispositivo.

## Fase 2 — Renderer voxel y rendimiento de streaming

- Auditar el camino de voxels → snapshots → malla CPU → revisión de vecinos → upload GPU → publicación.
- Secciones verticales para que editar un bloque no reconstruya altura innecesaria; límites entre chunks y caras visibles/internas correctos.
- Pool persistente de dos workers para generación y meshing, con cola de generación priorizada por cámara, cancelación por epoch y publicación protegida por revisión.
- Greedy meshing por material/cara y seis secciones verticales de 16 bloques, con halo 18×18×18 que valida vecinos también entre secciones.
- Guardas de revisión para rechazar meshes obsoletos; el C++ conserva fallback para bloques parciales y transparencia.
- El pool persistente y la caché incremental por sección ya están conectados; solo se sustituye el rango vertical modificado y se refrescan las colas de geometría parcial/transparente de forma segura. Sigue pendiente el perfilado en dispositivos ARM; no se declarará optimizado sin mediciones.
- Reutilización de VBO/VAO, presupuestos de memoria GPU, LOD y descarga regional segura solo tras persistir modificaciones.
- Medición p50/p95/p99 de frame time, CPU, GPU, memoria, calor y generación de chunks en Android ARM.

## Fase 3 — Terreno, biomas, cuevas y estructuras

- Mejorar la generación determinista, relieve, montañas, valles, ríos, lagos, acuíferos, cuevas 3D, vetas y distribución de minerales.
- Transiciones de bioma por temperatura, humedad, altura y continentalidad; vegetación y árboles con identidad por ambiente. Se añadió generación v8 de acuíferos, sin alterar los samplers v1–v7.
- Generación v7: nueva deformación de relieve por erosión, crestas y cortes de río; cámaras y túneles 3D más conectados y entradas de cueva en tierra firme. Generación v8: acuíferos subterráneos y bolsas profundas de lava; v1–v7 permanecen inmutables.
- Árboles y estructuras MFMod con anclajes de coordenadas globales y recorte determinista en ambos lados de los límites de chunk; estructuras acotadas a 47×47 bloques.
- Mejorar densidad y variedad sin regenerar mundos existentes; versionar algoritmos y conservar el generador antiguo para mundos guardados.

## Fase 4 — Catálogo de bloques, objetos, herramientas y fabricación

- Verificar cada ID y cada entrada del catálogo: modelo, caras/UV, colisión, dureza, herramienta, drops, sonido, luz, transparencia, receta y comportamiento.
- Completar atlas, iconos del inventario, variantes por bioma y recursos originales/licenciados.
- Mejorar herramientas, armas, materiales, armaduras, estaciones y recetas; detectar IDs duplicados y recursos sin referencia.
- Mantener la correspondencia de IDs y probar carga de mundos anteriores y paquetes instalados.

## Fase 5 — Jugador, supervivencia, inventario y combate

- Movimiento, colisiones, natación, hambre, salud, caída, daño, regeneración, XP y progresión con reglas consistentes.
- Inventario de 36 espacios, barra rápida, equipo, durabilidad, transferencia y apilamiento; evitar pérdidas y duplicaciones.
- Armaduras con protección/durabilidad/reparación; herramientas y armas con daño y alcance adecuados.
- Combate con objetivos, línea de visión, golpes, retroceso, invulnerabilidad breve y feedback visual/sonoro.

## Fase 6 — Entidades, IA, modelos y animaciones

- Un registro único de entidades y modelos, rig consistente y transiciones de animación por estado.
- Animaciones completas del jugador y criaturas: caminar, correr, saltar, caer, reposo, ataque, daño, muerte, alimentación y reproducción.
- IA con navegación/pathfinding, percepción, memoria, rutinas y límites de actualización por distancia.
- Loot, experiencia, drops físicos, cadáveres interactivos, domesticación, reproducción, monturas y jefes donde el diseño actual lo requiera.
- Validar modelos, pivotes, UV, colisión, texturas y LOD de entidades.

## Fase 7 — Agua, fluidos, clima y ambientes

- Simulación limitada y determinista de agua/lava con propagación, fuentes, reacciones y presupuesto de CPU.
- Transparencia y profundidad coherentes; normales, reflejos aproximados, espuma y perfiles de calidad para móviles.
- Natación, flotación, inmersión, oxígeno, corrientes y transiciones de entrada/salida.
- Lluvia, nieve, tormentas, viento, partículas y efectos por bioma/altura; persistencia versionada sin romper MFVOX.

## Fase 8 — Plataforma única de mods y API de creadores

- Un runtime canónico MFMod, manifiesto versionado, namespaces, registro de contenido y eventos seguros.
- Bloques, objetos, recetas, entidades, biomas, estructuras, sonidos, partículas, texturas, modelos y UI declarativa, según capacidades soportadas.
- Dependencias, conflictos, orden, permisos/capacidades, hashes, validación, instalación en staging, backup, rollback y actualización transaccional.
- Scripts solo si existe sandbox verificable; no ejecutar DEX/JAR, bibliotecas nativas ni código arbitrario descargado.
- Retirar los importadores, validadores, herramientas y pruebas dedicadas a MFMod v2/v3; no mantenerlos como rutas de compatibilidad. El único paquete aceptado por el juego será MFMod v1. Cuando cambie el contrato, los creadores deberán actualizar sus mods y Minefade ofrecerá diagnósticos precisos, validación previa y documentación de migración manual. No se conservará un runtime paralelo ni se traducirán automáticamente mods antiguos.

## Fase 9 — LAN y multijugador

- Descubrimiento de sesiones, negociación de protocolo y huellas de contenido/mods.
- Autoridad del host/servidor, sincronización de chunks, jugadores, inventarios, entidades, clima y cambios del mundo.
- Reconexión, pérdida de paquetes, latencia, permisos, chat, protección contra estados inválidos y cierre seguro.
- Guardado consistente en host y pruebas entre dos dispositivos reales; mantener compatibilidad clara por versión/protocolo.

## Fase 10 — Audio, acabado visual, accesibilidad y certificación

- Audio espacial y mezcla por ambiente, pasos/materiales, criaturas, interfaz y eventos; eliminar repeticiones mecánicas.
- Partículas, iluminación, shaders escalables, efectos de cámara, viewmodels y calidad visual coherente con el presupuesto móvil.
- Ajustes, controles configurables, zurdos, escalado, contraste, accesibilidad, localización y rendimiento térmico.
- Suite de regresión integral, perfiles de calidad, benchmarks reproducibles, actualización sobre instalación anterior, migración de mundos y validación en distintas GPU Android.
- APK Release firmada, ABI comprobadas, checksum, certificado persistente, notas de versión y registro de cambios.

## Estado

- Fase 1: corrección del diagnóstico vacío, cierre de informe localizado, guardado atómico nativo y fsync del directorio del catálogo de mundos; pruebas de pausa/guardado y emulador ampliadas. Gate Android y prueba física siguen pendientes.
- Fase 2: renderer Rust por seis secciones verticales de 16 bloques, halo 18³ y test de oclusión en las costuras y de argumentos FFI inválidos. El fallback C++ sigue disponible para geometría parcial/transparente. Implementado en 1.1.7: caché incremental por sección; pendiente benchmarks ARM.
- Fase 3: generación v7 versionada; relieve con erosión/crestas/ríos; árboles con anclajes globales y copas compartidas entre chunks; estructuras de mods con anclajes vecinos y clipping determinista. Los mundos v1–v6 conservan sus samplers/vegetación previos.
- Fases 4–10: no forman parte de esta actualización.
- Ninguna fase se declara cerrada hasta que sus pruebas y el APK Release firmado superen CI. La prueba física ARM y la actualización sobre la instalación real del usuario solo pueden certificarse con un dispositivo y una copia de seguridad reales.
