# Auditoría de las cinco fases — Minefade 1.1.5 (Main integrado)

**Repositorio principal:** `1cristian10lzzz-pixel/Minefade-1.0`  
**Versión declarada en esta revisión:** `versionName=1.1.5`, `versionCode=56`  
**applicationId:** `com.minefade.nativeengine`  
**Release base verificada:** APK oficial Minefade 1.1.5, SHA-256 `9f9a04712d3f2c672c60c19dfcb865aad0a00d26863cdae5132087ecadb2b0d3`; commit fuente `bba1cff855509fe7a6dceea2b2052ec79986dbf8` (build 55).  
**Base de actualización:** rama creada directamente desde el commit que produjo el APK oficial código 55; esta actualización conserva versionName 1.1.5 y avanza a versionCode 56 sin borrar historial ni recursos.

## Reglas no negociables

- No resetear Main a la etiqueta antigua ni borrar sus commits posteriores.
- No renumerar bloques, ítems, herramientas, armaduras, entidades ni IDs namespaced.
- Mantener carga de mundos MFVOX001–004; las revisiones de chunks son datos de ejecución y no se serializan.
- No activar expulsión de chunks modificados sin almacenamiento regional, checksum, journal y recuperación.
- Conservar fallback real de C++/Android hasta validar equivalencia del sustituto Rust.
- Mantener un único runtime canónico MFMod v1. Los formatos v2/v3 y archivos planos solo se aceptan en importación/migración, nunca como loaders activos.
- Un APK debug es un candidato de pruebas, no una actualización de producción.
- Ninguna fase se declara cerrada por documentación o compilación aislada. Exige tests, APK, instalación, guardado/reapertura y pruebas físicas donde corresponda.

## Resumen del estado

| Fase | Alcance | Estado de esta revisión |
|---|---|---|
| 1 | Controles, HUD, pausa, minimapa y protección de partidas | Se añade guardado durable del archivo principal, bloqueo de salida si falla y regresiones. Falta matriz completa de ciclo de vida, sidecars transaccionales y pruebas físicas. |
| 2 | Renderer 2.0, chunks, streaming, terreno y biomas | Se amplía el meshing móvil a dos trabajos asíncronos limitados con snapshots/revisiones. Falta CI verde, oráculo geométrico amplio, medición en dispositivos y almacenamiento regional seguro. |
| 3 | Jugador, objetos, entidades, supervivencia y combate | Parcial en la base; siguen pendientes IA/pathfinding, combate completo, durabilidad/reparación, loot/cadáveres, domesticación/monturas y sincronización de carga de jugadores. |
| 4 | Agua, fluidos, clima y natación | Hay renderizado y simulación parcial; faltan niveles/caudales, contenedores, corrientes, oxígeno y natación completa. |
| 5 | Interfaces, ajustes, mods, LAN y publicación | UI y MFMod/LAN tienen bases funcionales; falta consolidar una única API de mods, LAN autoritativo, ajustes completos y Release firmada probada sobre instalación previa. |

---

## Fase 1 — Controles, HUD, pausa, minimapa y persistencia

### Ya presente en Main
- HUD con RmlUi y controles Android de recuperación cuando la interfaz principal no está disponible.
- Movimiento táctil, multitáctil por `pointerId`, hotbar, inventario, chat, perspectiva, minimapa y pausa.
- Panel de pausa rediseñado, Guardar, Guardar y salir, reanudar y persistencia de mundo/sidecars.
- MFVOX004 como formato actual y cargador compatible con 001–003.

### Cambios de esta revisión
1. `VoxelWorld::Save` escribe el archivo temporal, valida el flujo, lo cierra y ejecuta `fsync` antes del rename; después sincroniza el directorio padre.
2. Se conserva MFVOX004 y su orden de campos. No se serializan revisiones del renderer.
3. `Save` solo muestra éxito cuando `SaveWorld()` confirma el guardado.
4. Guardar y salir y el control de respaldo Android ya no abandonan la partida si falla el guardado. Mantienen la pausa visible y muestran un mensaje.
5. Se agregan pruebas nativas de que una solicitud inválida no sustituye el último mundo válido.
6. Se agregan pruebas de fuente para el contrato de Guardar y salir en RmlUi y en los controles Android de respaldo.

### Pendiente para cierre
- Crear/entrar → mover y usar varios dedos → pausar → reanudar → guardar → salir → cerrar app → reabrir la partida, en emulador y Android físico.
- Verificar `ACTION_UP`, `ACTION_CANCEL`, pérdida de foco, cierre de diálogo y recreación/destrucción de Surface sin dedos/controladores atascados.
- Auditar sidecars `.spawn`, `.modids`, claims/protección, progresión, armadura, modo, supervivencia, durabilidad, cofre y contenedores. Varios usan temporales/rename, pero aún no hay una transacción de snapshot único con journal que recupere una interrupción entre ficheros.
- Probar poco espacio, escritura interrumpida, archivos temporales dañados, permisos revocados y mundo grande.
- Verificar minimapa y overlays en todas las resoluciones/densidades. El código actual de Main usa la cuadrícula 5×5 muestreada cada 8 bloques; conservar ese comportamiento salvo que una revisión visual y de rendimiento justifique cambiarlo.
- Medir pausa/guardado y evitar ANR en dispositivos de baja memoria.

**Criterio de cierre:** no se pierde progreso con un fallo de guardado, no quedan controles capturados y un mundo de la versión anterior se reabre sin cambios.

## Fase 2 — Renderer 2.0, chunks, terreno y biomas

### Ya presente en Main
- Mesher Rust para caras de cubos opacos y ruta C++ para formas parciales, cutout y transparencia.
- Snapshots inmutables para el meshing, halo cardinal y revisiones del chunk/vecinos.
- Invalidación de chunk y vecinos al romper/colocar, caché por chunk y VBO reutilizable.
- Presupuestos de subida GPU, LOD, frustum culling, ordenación transparente acotada y fallback completo.
- Generación determinista del terreno y catálogo de biomas/vegetación existente.

### Cambios de esta revisión
1. El camino de calidad baja mantiene hasta dos trabajos de meshing asíncronos en vuelo.
2. Cada trabajo contiene su snapshot inmutable del chunk y sus cuatro vecinos.
3. Los resultados se publican solo si las revisiones del chunk fuente y los cuatro vecinos siguen coincidiendo, y si el chunk está dentro del radio y conserva el LOD esperado.
4. Si algo cambió, el resultado se descarta y el chunk vuelve a quedar marcado para reconstrucción.
5. El scheduler limita la cola con `kMeshWorkerCount`; mantiene fallback síncrono cuando no se puede crear/ejecutar el worker.
6. Se añade una prueba nativa que cambia un bloque vecino durante el meshing y verifica que se reconstruye la cara visible en el borde.
7. No se modifica el formato MFVOX ni la generación histórica del mundo.

### Pendiente para cierre
- Ejecutar tests Rust/C++/Python y construir APK ARM64/ARMv7 para el SHA exacto.
- Ampliar oráculo geométrico: caras faltantes/duplicadas, slabs, escaleras, puertas, hojas, agua, vidrio, bloques transparentes solapados, chunks vacíos, esquinas y coordenadas negativas.
- Validar GPU real: shaders, atlas/UV, FBO/viewport, transparencia, recreación EGL y conservación de buffers.
- Sesiones prolongadas con exploración rápida, cambios de render distance y ediciones simultáneas; medir p50/p95/p99 de frame-time, generación, meshing y upload, además de RAM/VRAM/cola pendiente.
- Dos futures asíncronos acotados no equivalen a un pool persistente de hilos; si la medición lo justifica, evolucionar a pool fijo con backpressure y cancelación.
- Añadir almacenamiento regional con índice, checksum, journal y recuperación antes de expulsar chunks modificados.
- Completar golden seeds, transiciones entre biomas, árboles/estructuras entre chunks, ríos y cuevas; los mundos explorados conservan su generación histórica.
- Mejorar LOD lejano para cuevas, voladizos y estructuras verticales sin costuras.

**Criterio de cierre:** regresiones geométricas limpias; ningún resultado de malla obsoleto; ningún chunk modificado perdido; métricas verificadas en Android real.

## Fase 3 — Jugador, objetos, entidades, supervivencia y combate

### Ya presente
- Jugador y avatar, animaciones básicas, inventario, herramientas, objetos soltados, entidades y reglas de daño iniciales.
- Hay rutas Rust y C++ conectadas para lógica portable y renderizado/Android.

### Pendiente
- Completar estados y blending del jugador: reposo, caminar, correr, salto, caída, aterrizaje, nadar, atacar y recibir daño.
- Mejorar modelo y anclajes de objetos equipados en primera/tercera persona sin alterar hitbox.
- Física de drops con gravedad, colisión, fricción, reposo, apilado y recogida fiable; limitar rotación y pooling.
- Combatir con alcance/hitbox centralizados, cooldown, knockback, invulnerabilidad breve y daño por armadura.
- Durabilidad y reparación de armadura/herramientas, conservando IDs y reglas de materiales.
- IA con navegación, obstáculos, recuperación de atascos y presupuesto por región.
- Loot tables, cadáveres, domesticación, reproducción y monturas.
- Cargar animales y jugadores con permisos por mundo; la opción de cargar jugadores debe ser autoritativa del anfitrión y replicada por LAN.

**Criterio de cierre:** no se duplican/pierden objetos; colisiones coherentes; IA y combate reproducibles; acciones de entidades sincronizadas.

## Fase 4 — Agua, fluidos, clima y natación

### Ya presente
- Materiales y renderizado de agua/lava, transparencia y efectos parciales.
- Hay trabajo de simulación parcial; el efecto visual no debe confundirse con propagación física completa.

### Pendiente
- Simulación determinista por ticks/regiones con niveles, fuentes, flujo, contención y límites de trabajo.
- Recoger/colocar líquido solo mediante cubos y recipientes; interacciones de agua/lava con reglas separadas.
- Corrientes, flotabilidad, resistencia, inmersión de cabeza, oxígeno y salida del agua.
- Animaciones y cámara de nado, sonidos, burbujas, salpicaduras y niebla subacuática.
- Clima y partículas con presupuestos por distancia.
- Pruebas de piscinas, cascadas, ríos, chunks limítrofes, líquidos superpuestos y FPS.

**Criterio de cierre:** simulación estable y determinista, recipientes funcionales y transiciones de nado completas sin picos de CPU.

## Fase 5 — Interfaces, ajustes, mods, LAN y Release

### Ya presente
- Menú principal, lista de mundos, inventario, fabricación, pausa, ajustes, panel de mods y logros.
- Importación/validación de mods con núcleo Rust y registros de contenido namespaced.
- Transporte y validación de mensajes LAN con interpolación.
- CI de APK de validación y Release firmada por secretos persistentes.

### Pendiente
- Unificar UI y comprobar cada botón con acción observable, estados vacíos/error y accesibilidad.
- Ajustes persistentes completos: distancia de chunks, niebla, nubes, sol/luna, minimapa/coordenadas, días jugados, perspectiva, FPS, balanceo y permisos por mundo.
- MFMod: runtime unificado exclusivamente en v1 instalado, habilitado y validado por Rust. v2/v3 y archivos planos se convierten a v1; los ajustes migrados usan data/gameplay.json con SHA-256. Los autores deben adaptar paquetes a la API v1 y declarar rango de motor. Resolver dependencias, conflictos, capabilities, lockfile/fingerprint por mundo y rollback transaccional.
- No borrar formatos heredados ni invalidar mods instalados hasta completar migrador y pruebas de recuperación.
- LAN autoritativo: sincronización de bloques, chunks, inventario, jugadores, entidades, combate y guardado; permisos, timeout, reconexión y protección contra duplicación.
- Probar LAN con dos Android reales y redes con latencia/pérdida.
- Release: verificar APK, versionCode creciente, firma persistente, package, SHA-256 e instalación sobre versión previa sin desinstalar. No publicar estable sin abrir/guardar/reabrir mundo.

**Criterio de cierre:** un único runtime MFMod compatible, LAN entre dos dispositivos, ajustes persistentes y APK Release firmada y probada en instalación existente.

## Versionado de esta actualización

- `versionName=1.1.5` alinea Main con la versión jugable solicitada.
- `versionCode=56` supera el candidato Release firmado anterior (versionCode 54); mantiene `versionName=1.1.5`. No se reduce a 39, que era el código del árbol fuente del tag Release.
- Se mantiene `applicationId=com.minefade.nativeengine`.
- La CI actualiza comprobaciones de package/version y el APK candidato se publica antes del smoke de emulador.
- El APK generado por CI en ramas de trabajo es debug y no certifica actualización de producción.

## Estado de verificación

Esta rama registra cambios de código y tests. Las fases 1 y 2 no deben declararse completas hasta que CI pase en el SHA final y se haga prueba de instalación, controles, render, pausa, guardado y reapertura en Android físico. Las fases 3–5 conservan los pendientes listados; no se presentan como terminadas.
