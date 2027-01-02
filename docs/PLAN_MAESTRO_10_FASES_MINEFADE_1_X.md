# Plan maestro de 10 fases — Minefade 1.x

**Repositorio principal:** 1cristian10lzzz-pixel/Minefade-1.0  
**Base de trabajo:** continuación 1.x derivada de work/1.1.12-phases1-3-completion.  
**Versión base inspeccionada:** 1.1.15 candidata, versionCode 64.  
**Objetivo:** completar Minefade por etapas sin perder funciones, mundos, recursos, identificadores ni compatibilidad de actualización.

## Reglas obligatorias

- La línea Minefade 1.x de este repositorio es la fuente principal. No importar código, assets ni flujos de Minefade 2.x.
- Antes de cada fase, comparar el árbol y los recursos con la base anterior. No borrar funciones hasta verificar sustitutos y pruebas equivalentes.
- Java se conserva como adaptador de Android (Activity, ciclo de vida, permisos, SAF, NSD y SurfaceView) mientras sea necesario. La lógica portable pasa a Rust gradualmente; OpenGL/EGL y RmlUi mantienen su dueño de hilo/contexto.
- Un único sistema de mods: MFMod v1. No cargar, convertir ni mantener runtimes antiguos en paralelo. Los autores actualizan sus paquetes con la especificación vigente y reciben errores concretos del validador.
- No cambiar applicationId, certificado de firma, IDs de bloques ni formatos de mundo sin una migración probada.
- Una APK solo se entrega como Release firmada, no depurable, con versionCode creciente, certificado esperado, SHA-256, instalación encima de la versión previa y pruebas de arranque/partida/guardado/reentrada.
- Una compilación verde no demuestra por sí sola que el juego funcione en un dispositivo físico. No inventar FPS ni declarar validación física que no se haya ejecutado.

## Las 10 fases

### Fase 1 — Controles, HUD, minimapa, pausa y protección de partidas
Objetivo: cerrar la estabilidad de la experiencia base y evitar pérdida de progreso.
1. Unificar acciones entre RmlUi y controles fallback; verificar cada botón y estado.
2. Validar pointer IDs, multitouch, dedo propietario, ACTION_UP/CANCEL, pérdida de foco, rotación y recreación de Surface.
3. Mantener una única tarea GL por MotionEvent multitáctil y limitar trabajo en la cola de render.
4. Verificar HUD, hotbar de nueve espacios, vida, hambre, XP, mira, minimapa, mapa ampliado, insets, zurdos, densidades y zonas táctiles.
5. Comprobar que pausa cancela minería/comida/sprint/ataques/punteros; reanudar conserva exactamente la sesión.
6. Guardado durable y atómico de mundo y sidecars: temporal, escritura completa, fsync, rename, fsync del directorio y preservación del archivo previo si falla.
7. Probar disco lleno, cierre forzado, sidecar corrupto/simbólico, cambio rápido de mundos, exportación y apertura de MFVOX001–004.
8. Ejecutar Python, Rust, C++, build Release firmado, apksigner, versionado, SHA-256, emulador y pruebas físicas.

**Gate F1:** todos los controles responden; no quedan dedos/acciones atascados; pausa/reanudación funciona; ningún fallo de guardado descarta el mundo; partidas antiguas abren; actualización in-place conserva datos; CI pasa para el SHA exacto y la APK Release está firmada y no depurable.

### Fase 2 — Renderer 2.0, chunks y rendimiento móvil
1. Oráculo geométrico para caras faltantes/fantasma, winding, normales, UV, atlas, bloques parciales y límites XYZ.
2. Meshing por secciones, greedy meshing, halos de vecinos, snapshots inmutables y mallas vacías válidas.
3. Invalidación versionada/epoch; rechazar resultados obsoletos tras editar, pausar o cambiar de mundo.
4. Scheduler persistente con límites de workers, prioridad por distancia/dirección, deduplicación, cancelación y backpressure.
5. Separar opacos, cutout, transparencias, agua/vidrio y partículas; subir buffers solo desde el hilo EGL.
6. Presupuestos CPU/RAM/GPU, cachés, evicción solo después de persistir y liberación segura.
7. Medir p50/p95/p99 de frame-time, generación, meshing, upload y memoria en Mali/Adreno y equipos modestos.

**Gate F2:** pruebas geométricas sin caras incorrectas, sin resultados obsoletos, sin pérdida de chunks y métricas comparables con la baseline.

### Fase 3 — Generación del mundo, biomas y estructuras
1. Un único generador activo para todos los chunks nuevos; conservar intactos los chunks ya guardados.
2. Mejorar continentes, montañas, valles, erosión, costas, ríos continuos, lagos y cascadas.
3. Cuevas volumétricas, cámaras, túneles, grietas, acuíferos y lava conectada.
4. Minerales por profundidad/bioma, vetas conectadas y semilla determinista.
5. Biomas con temperatura/humedad, transiciones graduales, suelo, vegetación y árboles propios.
6. Estructuras ancladas globalmente y recortadas entre chunks sin duplicados ni huecos.
7. Golden seeds, coordenadas negativas, fronteras de chunks, guardado/reapertura y tiempos de generación.

**Gate F3:** generación determinista, sin costuras estructurales, sin pérdida de terreno y con continuidad entre chunks históricos y nuevos.

### Fase 4 — Jugador, inventario, objetos y supervivencia
1. Inventario completo, transferencias, stacks, división, soltar/recoger, durabilidad y persistencia.
2. Herramientas, armas, armaduras, recetas, estaciones, drops, XP y loot.
3. Combate con alcance, línea de visión, cooldown, knockback, invulnerabilidad y mitigación.
4. Hambre, alimentos, cocción, cultivos, efectos, muerte, respawn y puntos de aparición.
5. Física de objetos en el suelo con escala correcta, colisión y recogida fiable.
6. Migrar reglas deterministas a Rust tras pruebas de equivalencia con el comportamiento anterior.

**Gate F4:** no duplicar ni perder objetos; combate y progreso se guardan/cargan correctamente.

### Fase 5 — Criaturas, IA y animaciones
1. Rigs, pivotes, hitboxes y escalas coherentes para jugador y entidades.
2. Animaciones de reposo, caminar, correr, saltar, caer, nadar, atacar, recibir daño, morir y usar objetos.
3. IA con percepción, línea de visión, memoria de objetivo, pathfinding por presupuesto y recuperación de atascos.
4. Conductas por especie/bioma, huida, persecución, grupos, reproducción y domesticación cuando corresponda.
5. Monturas, transporte, carga, límites de entidades y sincronización de animaciones.
6. LOD de modelos/animaciones y pooling para entidades lejanas.

**Gate F5:** entidades sin atravesar geometría, animaciones sin saltos, IA acotada y estados persistentes.

### Fase 6 — Agua, fluidos, natación y clima
1. Agua/lava con niveles, fuentes, caída, propagación, corrientes y reacciones.
2. Cubos y recipientes con interacción y persistencia.
3. Natación, flotación, buceo, oxígeno, corrientes y cámara.
4. Superficies con transparencia/profundidad estables, espuma y reflejos escalables.
5. Lluvia, nieve, tormentas, nubes, niebla y ciclos por bioma/altura.
6. Simulación CPU en Rust con presupuesto por tick; render GLES en su hilo propietario.

**Gate F6:** fluidos y clima no bloquean frames, sobreviven guardado/carga y pasan pruebas de bordes/piscinas/cascadas.

### Fase 7 — MFMod v1 único y herramientas para creadores
1. Mantener un único formato .mfmod ZIP, manifiesto canónico y validador Rust.
2. Completar staging, hash de todos los recursos, instalación atómica, rollback y lockfile por mundo.
3. Resolver dependencias, SemVer, conflictos, ciclos, permisos, presupuestos y orden determinista.
4. Completar registros de bloques, ítems, recetas, entidades, biomas, estructuras, eventos, audio, modelos y UI.
5. Mejorar el diagnóstico para indicar archivo, ruta, campo, versión requerida y solución.
6. Documentar API estable y ejemplos actualizados; los autores reconstruyen sus mods si cambia el contrato.
7. No ejecutar código nativo, DEX/JAR, APK, WASM ni scripts arbitrarios.

**Gate F7:** importar, validar, instalar, activar, desactivar y quitar un mod; probar dependencias/conflictos/rollback; ningún runtime antiguo activo.

### Fase 8 — Multijugador LAN/online
1. Descubrimiento de sesiones, host/cliente, autenticación local y límites de paquetes.
2. Autoridad del host para mundo, bloques, inventario, entidades y combate.
3. Snapshots iniciales, deltas, compresión, secuencias y reconciliación.
4. Streaming de chunks con prioridad y backpressure.
5. Reconexión, timeout, salida segura, sincronización de reloj y recuperación ante pérdida de paquetes.
6. Compatibilidad de versiones de motor, ABI, mundo y MFMod; rechazo claro de incompatibilidades.
7. Pruebas entre dos dispositivos físicos y redes con latencia/pérdida.

**Gate F8:** dos dispositivos mantienen una sesión estable, sin duplicación de entidades ni divergencia de inventario/mundo.

### Fase 9 — Interfaces, audio, accesibilidad y pulido
1. Menú principal, selector de mundos, pausa, inventario, fabricación, ajustes, chat y paneles de mods con diseño coherente.
2. Ningún botón decorativo sin acción; estados de carga, vacío, error, confirmación y deshabilitado.
3. Ajustes gráficos escalables, controles editables, zurdos, escalado de UI y accesibilidad.
4. Audio espacial, mezcla, sonidos por material y ambientes con límites por distancia.
5. Localización, textos legibles, navegación por foco y contraste.
6. Tutoriales, guía de recetas, logros/progresión y diagnósticos accesibles.

**Gate F9:** recorridos completos de interfaz, controles y accesibilidad en varios tamaños/orientaciones.

### Fase 10 — Consolidación Rust, optimización y Release final
1. Inventariar cada módulo Java/C++ restante y decidir: adaptador Android, backend GLES/RmlUi o lógica migrable.
2. Portar lógica determinista a Rust con ABI versionada y pruebas de equivalencia.
3. Retirar implementaciones antiguas solo después de cobertura y comparación funcional.
4. Revisar seguridad de paquetes, serialización, memoria, concurrencia y errores.
5. Ejecutar regresiones completas de mundo, contenido, renderer, mods, LAN, UI y ciclo de vida.
6. Medir rendimiento y estabilidad en dispositivos ARM físicos de distintas capacidades.
7. Verificar firma persistente, applicationId, versionCode, SHA-256, instalación encima de la versión anterior y conservación de datos.
8. Publicar solo APK Release firmada y no depurable, con notas, hashes y diagnósticos.

**Gate F10:** CI verde en el SHA publicado, pruebas físicas superadas y APK instalable/actualizable con la firma persistente.

## Estado de Fase 1 al iniciar esta rama

La auditoría de la rama de continuidad ya documenta agrupación multitáctil en la cola GL, minimapa incremental, editor de HUD, limpieza de punteros al pausar y guardado durable/atómico de mundo y sidecars. No se deben volver a implementar en paralelo. La fase se considera **en validación**, no terminada: faltan confirmar CI del commit exacto, pruebas de ciclo de vida y guardado/reapertura, y validación física Android. Cualquier APK candidata sin esas pruebas queda marcada como no distribuible.

## Seguimiento de implementación — actualización 1.1.17 / 2027-01-02

- **Fase 1:** se conserva el guardado de mundo atómico y el control de entrada/pausa; se amplía la protección anti-symlink a carpetas de mundo, migración heredada y exportación. El borrado recursivo usa lstat/remove para no recorrer destinos de enlaces. Tests estáticos cubren lectura, exportación y borrado.
- **Fase 2:** se conserva el mesher Rust por secciones, halos, revisiones de vecinos, publicación de mallas como pareja y presupuestos CPU/GPU. La tanda anterior pasó las suites Python/Rust/C++ y Android/emulador; Miri quedó cancelado y Adreno/Mali físicos siguen pendientes.
- **Fase 3:** se mantiene un único generador Rust, con clima/biomas, relieve, ríos/costas, cuevas/acuíferos/lava, minerales, vegetación y estructuras. Se añade prevalidación de coordenadas y de todos los offsets de estructura antes de alterar buffers. Se añaden tests sentinela y checks de integración.
- Los chunks ya guardados se cargan desde el archivo; el generador solo crea chunks nuevos. No se cambian formatos MFVOX ni IDs de bloques.
- **Versión candidata:** 1.1.16 / versionCode 65; mismo applicationId y flujo de firma persistente.
- **Estado:** falta que CI vuelva a validar el SHA final de 1.1.16; tampoco se declara prueba física ARM ni mediciones de rendimiento todavía.
- Informe completo: docs/IMPLEMENTACION_FASES_1_2_3_MINEFADE_1_X.md.


## Seguimiento Fase 4 — 1.1.17 / 2027-01-02

- El tick determinista de supervivencia pasa a Rust mediante un estado C ABI de seis floats, validación de rangos/no finitos y delta acotado a 50 ms.
- El gasto distingue inactividad, caminata, sprint y agacharse; la regeneración exige hambre suficiente y consume una unidad; la inanición emite daño cada ocho segundos.
- C++ conserva detección de caídas, cactus y proximidad de enemigos, HUD y ciclo de vida. El sidecar `.survival` no cambia y no hay migración de formato de mundo.
- El smoke de pausa/reanudación espera el marcador de estado nativo después del evento de toque para evitar falsos negativos por latencia de logcat.
- **Candidata:** 1.1.17 / versionCode 66. Cierre sujeto a CI completo del mismo SHA; la validación física ARM/Mali continúa pendiente.


## Seguimiento Fase 4 — 1.1.18 / 2027-01-02

- Los objetos soltados se guardan en sidecar versionado `.drops` sin modificar MFVOX ni `.survival`.
- Carga con límite de 2.048 registros, tamaño exacto, anti-symlink, valores finitos y restauración transaccional.
- Escritura atómica con el writer seguro compartido; el archivo previo se conserva si falla la sustitución.
- Los IDs de mods no disponibles se retienen por encima del rango vanilla para no perder contenido.
- Tests C++ prueban restauración válida y que un registro corrupto no pisa el snapshot válido.
- **Candidata:** 1.1.18 / versionCode 67. La Fase 4 sigue abierta; la APK requiere CI y emulador del SHA final.


## Seguimiento Fase 8 — 1.1.19 / 2027-01-02

- Se limita cada línea TCP entrante a 4.096 caracteres antes de parsear, evitando crecimiento ilimitado de memoria por mensajes hostiles.
- HELLO, recepción en cliente y recepción en host usan el mismo lector acotado.
- El diario de reconexión de 16.384 cambios permanece sin cambios, pues cada BLOCK se transmite en su propia línea.
- Tests verifican longitud máxima, rechazo mediante IOException y uso en las tres rutas.
- **Candidata:** 1.1.19 / versionCode 68. Falta ejecutar suite y validación Android del SHA final.
