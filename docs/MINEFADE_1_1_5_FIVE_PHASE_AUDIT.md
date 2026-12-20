# Auditoría de las cinco fases — Minefade 1.1.5

**Base única de código:** etiqueta GitHub `Release`, publicada como **Minefade 1.1.5**.  
**Repositorio:** `1cristian10lzzz-pixel/Minefade-1.0`.  
**Commit base:** `bd0fef54badbbbb5bd7dfe43ec1fc83a8bb28087`.  
**Árbol base:** `fa8d094166ff7956bbb8b8993b64f4e9fa274337`.  
**Rama de esta actualización:** `work/minefade-1.1.5-full-update`.

Este documento separa lo que ya existía en la Release, lo que se modifica en esta rama y lo que todavía necesita pruebas o desarrollo. Los planes de cinco fases se usaron como definición de alcance; el código de otras ramas/versiones no se incorporó.

## Reglas de conservación

- No cambiar el tag `Release`, el commit de origen ni los datos de mundos existentes.
- Mantener legibles MFVOX001, MFVOX002, MFVOX003 y MFVOX004.
- No renumerar bloques, ítems, herramientas, armaduras, entidades ni IDs namespaced.
- No sustituir el renderer, UI, controles o sistema de mods completos sin probar primero la paridad.
- No llamar estable a un APK debug ni inferir pruebas en teléfono a partir de pruebas estáticas.
- No incrementar Android `versionCode` ni cambiar el certificado sin verificar el APK publicado y probar la actualización sobre una instalación anterior.

## Estado ejecutivo

| Fase | Estado real en la Release | Resultado de esta rama | Pendiente para cierre |
|---|---|---|---|
| 1. Controles, HUD, pausa y persistencia | Bastante implementada; UI RmlUi y fallback, multitáctil por pointerId, pausa, guardado principal y múltiples sidecars. | Corregida la salida tras fallo de guardado; el guardado MFVOX sincroniza temporal y directorio; regresiones de guardado y salida. | Smoke completo, Android físico, ciclo de vida, sidecars como transacción recuperable y cierre sin pérdida. |
| 2. Renderer, chunks, terreno y biomas | Mesher Rust para cubos opacos, geometría C++ especializada, snapshots inmutables, revisión de cuatro vecinos, GPU uploads presupuestados, LOD y terreno determinista existente. | Cola de hasta dos meshes asíncronos; verificación de revisión del origen y halo; prueba nativa de cara de chunk que cambia durante el meshing. | Ejecutar CI; pruebas visuales/geométricas más amplias; métricas físicas; almacenamiento regional/journal; completar mejoras de worldgen y biomas del alcance. |
| 3. Jugador, objetos, entidades y combate | Inventario, modelos, animación, drops y combate básico ya existen parcialmente. | Sin ampliaciones de alcance en esta entrega. | Pathfinding, IA y loot completos, knockback/invulnerabilidad, durabilidad/reparación, cadáveres, monturas/domesticación y sincronización LAN. |
| 4. Agua, fluidos y natación | Agua/lava tienen renderizado, transparencia y algunos efectos visuales; no equivale a simulación física completa. | Sin ampliaciones de alcance en esta entrega. | Simulación determinista por regiones/ticks, niveles/caudal, contenedores, corrientes, oxígeno y natación completa con medición de coste. |
| 5. Interfaces, ajustes, mods, LAN y Release | Pantallas y ajustes amplios; LAN y MFMod están en desarrollo con validaciones Rust. | CI de ramas de trabajo; artefacto candidato se publica antes del smoke del emulador. | Resolver rutas históricas del sistema de mods en un único runtime canónico, autoridad/sincronización LAN, completar ajustes, UI y firma/compatibilidad de Release. |

## Fase 1 — Controles, HUD, pausa y persistencia

### Lo que ya existe en la base
- HUD principal sobre RmlUi y una ruta de controles Android de recuperación cuando RmlUi no se inicializa.
- Movimiento D-pad de cuatro direcciones, salto, agachado, ataque, hotbar, inventario, chat, perspectiva, minimapa y pausa.
- Identificación multitáctil mediante `pointerId`, captura de botones y rutas separadas para movimiento/cámara.
- Panel de pausa rediseñado, reanudación, opciones y acciones de guardar/salir.
- Guardado del mundo MFVOX004 con cargador compatible con los formatos 001–003 y persistencia mediante sidecars.

### Cambios de esta rama
1. `Engine::HandleUiAction("save")` solo muestra éxito si `SaveWorld()` devuelve verdadero.
2. `save-exit` y el botón Android de respaldo ya no abandonan la partida cuando el guardado falla. Mantienen la pausa visible y muestran un mensaje de error.
3. `VoxelWorld::Save` comprueba escritura, cierra y ejecuta `fsync` del archivo temporal antes del rename; después sincroniza el directorio padre. No cambia el formato MFVOX.
4. Se añaden pruebas de regresión que confirman que un guardado inválido no sustituye el archivo válido anterior, y que la salida solo ocurre tras un guardado correcto.

### Pendiente para declarar Fase 1 completa
- Ejecutar el ciclo crear → jugar → mover varios dedos → abrir pausa → reanudar → guardar → salir → cerrar app → reabrir mundo en emulador y en dispositivo Android físico.
- Verificar que cada botón visible llega a una acción del motor y que cancelar un gesto, perder foco o destruir/recrear Surface libera todos los pointer IDs.
- Auditar todos los sidecars (`.spawn`, `.modids`, protección, progresión, armadura, modo, supervivencia, durabilidad, cofre y contenedores). Aunque varios ya usan temporal/rename, no hay aún una transacción única con journal que confirme todos los archivos como un snapshot o recupere un cierre entre sidecars.
- Probar poco espacio, permisos revocados, almacenamiento lento, interrupción durante fsync/rename y mundos grandes.
- Resolver la discrepancia heredada entre los planes de minimapa: uno especifica 32×32 y otro 64×64. La Release debe mantener su alcance actual hasta decidir una cobertura única y probarla; esta rama no cambia esa cobertura.
- Medir y revisar el timeout de guardado/pausa en dispositivos lentos, sin mover arbitrariamente el estado de mundo a otro hilo.

**Gate:** no cerrar Fase 1 hasta que el smoke de controles, pausa, guardado y reapertura pase y se conserve un mundo preexistente.

## Fase 2 — Renderer, chunks, terreno y biomas

### Lo que ya existe en la base
- Meshing Rust de caras opacas para cubos completos y rutas C++ para formas parciales, cutout y superficies transparentes.
- Snapshots inmutables del chunk y cuatro vecinos para el camino móvil de una malla por frame.
- Validación de revision del chunk fuente y las cuatro revisiones vecinas antes de publicar el resultado asíncrono.
- Invalidación de mallas cuando se rompe o coloca un bloque, renderer por chunk con VBO reutilizable, orden de subida por distancia y presupuestos de bytes/tiempo.
- Ordenación transparente acotada con fallback completo, descarte por frustum, LOD opcional y límites de memoria/guardado.
- Generación de terreno y catálogo con biomas/vegetación que ya están en el repositorio. Esta auditoría no cambia el algoritmo de mundos existentes ni afirma que todo el catálogo tenga validación visual física.

### Cambios de esta rama
1. El camino de baja calidad mantiene hasta **dos** trabajos de meshing asíncronos en vuelo en lugar de un solo future.
2. Cada trabajo posee su snapshot inmutable del chunk y su halo cardinal; no consulta bloques mutables desde el worker.
3. Los resultados completados se aceptan solo si el chunk fuente, los cuatro vecinos, la ventana visible y el LOD siguen coincidiendo.
4. Si cambió cualquier revisión, la malla obsoleta se descarta y el chunk vuelve a marcarse como sucio.
5. La cantidad de trabajos simultáneos queda acotada por `kMeshWorkerCount`; el fallback síncrono se conserva si falla la creación/ejecución del worker.
6. Se agrega una prueba nativa que cambia un bloque vecino durante el cálculo y exige que reaparezca la cara en el borde del chunk.
7. No se serializan revisiones de runtime ni se cambia la estructura MFVOX.

### Pendiente para declarar Fase 2 completa
- Ejecutar todas las pruebas Rust, C++, Python y construir APK ARM64/ARMv7 desde el SHA de esta rama.
- Añadir y ejecutar una matriz geométrica reproducible para caras faltantes/duplicadas, bloques parciales, slabs/escaleras/puertas, agua/vidrio, vegetación, chunks vacíos, esquinas y coordenadas negativas.
- Verificar con GPU Android real el renderer opaco/transparent, shader, atlas, viewport/FBO, recreación EGL, buffers y sorting; CI estático no certifica lo visual en un dispositivo.
- Someter el nuevo scheduler a sesiones largas con movimiento rápido, cambios de render distance y ediciones simultáneas; medir frame-time p50/p95/p99, memoria, cola pendiente y tiempo CPU/GPU.
- El scheduler ahora conserva futures de forma acotada entre frames, pero **no** es todavía un pool persistente de hilos con workers reutilizables.
- Diseñar almacenamiento regional con checksum/índice/journal y recuperación antes de expulsar chunks modificados de RAM. La Release limita/guarda chunks, pero no tiene un subsistema regional transaccional que permita eviction agresiva segura.
- Completar golden seeds, transiciones de bioma, árboles/estructuras que cruzan chunks, cuevas y ríos. Los mundos viejos deben seguir utilizando su versión de generación original; no regenerar terreno explorado.
- Mejorar LOD distante para cuevas, voladizos y estructuras verticales sin costuras; medirlo antes de habilitarlo por defecto.

**Gate:** cero caras obsoletas en regresiones; ningún chunk modificado se pierde; exploración prolongada y métricas sin picos no medidos; mundos antiguos conservados.

## Fase 3 — Jugador, objetos, entidades y combate

La Release ya contiene jugador, inventario, avatar, animación, entidades y drops, pero son subsistemas parciales, no una simulación de supervivencia equivalente a un juego completo. Faltan validar y completar IA/pathfinding, navegación, loot/cadáveres, knockback, invulnerabilidad, durabilidad y reparación, domesticación/monturas y reglas de carga de jugadores sincronizadas por LAN. Esta rama no intenta marcar esos puntos como hechos.

## Fase 4 — Agua, fluidos y natación

El renderizado de agua/lava, transparencia y algunos efectos visuales ya existen. No debe confundirse con simulación de fluidos completa. Siguen pendientes propagación determinista por niveles, fuentes/caudales, contención, cubos, corrientes, oxígeno y transiciones completas de natación, todo con presupuestos y tests de regiones. Esta rama no afirma haberlo cerrado.

## Fase 5 — Interfaces, ajustes, mods, LAN y publicación

- Hay varias pantallas funcionales, HUD, pausa, ajustes y prototipo LAN; las pruebas físicas con dos dispositivos siguen siendo necesarias.
- La documentación define MFMod v1 como formato canónico, pero el código de la Release aún conserva rutas de importación/adaptación para v2/v3 y formatos planos antiguos, mientras el runtime conoce más de una forma de paquete. Esto contradice el objetivo de mantener un único sistema. No se borran rutas en esta entrega porque se requiere primero inventariar paquetes instalados y definir una migración reversible; debe ser una tarea dedicada con pruebas de mods y partidas existentes.
- La CI ahora se ejecuta también al recibir commits en ramas `work/**`. El APK debug candidato se sube después de pruebas/compilación/verificación y **antes** del smoke de emulador, por lo que un fallo posterior del ADB/emulador no hace desaparecer el artefacto. El candidato no se declara estable.
- El nombre de la publicación GitHub es Minefade 1.1.5, pero el árbol fuente de esa etiqueta declara `versionName=1.0.1` y `versionCode=39`. Se requiere inspección del APK binario publicado y de su certificado para reconciliarlo. No se han alterado estos valores ni se ha creado una supuesta 1.1.6.

## Verificación de conservación

La rama de trabajo se creó directamente desde el commit `bd0fef54badbbbb5bd7dfe43ec1fc83a8bb28087` de `Release`. Esta actualización solo cambia archivos de implementación/pruebas/documentación enumerados en el diff; no renumera registros, sustituye assets de catálogo ni altera formatos de guardado. El merge/publicación debe esperar a que el diff completo y CI sean revisados.

## Estado de validación de esta rama

- La escritura de código y las pruebas de regresión fuente están en la rama indicada.
- El CI debe ejecutar Python, Rust, C++, construir/verificar APK y probar el emulador para el SHA exacto.
- Un APK candidato debug no equivale a una Release firmada ni a una prueba física.
- La fase 1 y 2 solo se podrán marcar completamente cerradas tras sus gates anteriores; cualquier pendiente de dispositivos reales está explicitado y no se maquilla como completado.
