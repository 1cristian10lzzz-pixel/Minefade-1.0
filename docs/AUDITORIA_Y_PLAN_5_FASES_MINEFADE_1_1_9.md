# Auditoría integral y plan de cinco fases — Minefade 1.1.15

**Repositorio principal:** `1cristian10lzzz-pixel/Minefade-1.0`  
**Base inspeccionada:** rama `work/minefade-1.1.8-phase1-2-complete`, commit `fecb2421380a109c84a7712a5251cff402a65e57` antes de esta iteración.  
**Versión candidata de partida:** 1.1.13, versionCode 62.  
**Propósito:** revisar lo que ya existe, completar lo pendiente de los planes anteriores y evitar volver a crear sistemas paralelos.

## 1. Alcance y método de auditoría

Se inspeccionó el árbol completo de la rama (274 archivos), los módulos Android/Java, C++20/OpenGL ES, Rust, recursos, documentación de auditorías previas, hojas de ruta, pruebas Python/C++/Rust y workflows Android/seguridad. La auditoría de código no sustituye las pruebas en un teléfono físico: GPU, tacto real, temperatura y rendimiento sostenido siguen requiriendo dispositivo.

### Inventario y arquitectura confirmados

- Android/Java: Activity, ciclo de vida, permisos, SurfaceView/EGL, controles fallback, gestor de mundos, importación de archivos, audio y servicio LAN.
- C++20/OpenGL ES: Engine, mundo voxel, chunks, mallas, renderer, UI RmlUi, entidades, jugador, inventario y puente JNI.
- Rust: núcleo ABI C con terreno/generación, render/meshing, fluidos, navegación, LAN y contenido/paquetes/registro de mods.
- Mundo: formatos MFVOX001–004 legibles; guardado moderno con temporal, fsync y reemplazo; chunks residentes y offsets de chunks almacenados.
- Contenido: catálogo con 414 entradas de bloques; IDs históricos deben permanecer estables. Hay recetas, herramientas, armaduras, inventario, hotbar y recursos de audio.
- Entidades: cargador/validador de modelos, esqueleto y controlador de animación; cobertura de rigs y ciclos completos todavía limitada.
- Interfaz: HUD RmlUi, fallback Android, pausa, inventario, fabricación, chat, minimapa, mapa ampliado y editor de controles.
- Mods: el runtime se ha consolidado en MFMod v1. Se retiraron importadores, verificadores, registro, herramientas y pruebas v2/v3; los archivos planos no se importan ni migran. Los ejemplos antiguos se conservaron en `examples/legacy/` y los nuevos ejemplos instalables están en `examples/mfmod_v1/`.
- LAN: descubrimiento, TCP y puentes están presentes; no equivalen a replicación autoritativa completa.

## 2. Hallazgos y trabajo pendiente

### Estabilidad e input
Hay despacho táctil nativo y fallback, IDs de puntero, captura RmlUi, limpieza de fallback y persistencia del layout. Riesgos a cerrar: saturación de la cola GL con multitouch, cancelación por pérdida de foco/superficie, dedos que cambian de control, discrepancias de acciones entre HUD y fallback, zonas seguras/resoluciones, y pruebas de pausa/reanudación reales.

### Guardado y compatibilidad
El mundo ya escribe un archivo temporal, sincroniza datos y directorio y conserva chunks no residentes. Debe ampliarse la matriz de fallos: almacenamiento lleno, proceso terminado durante escritura, sidecars dañados/desconocidos, cambio rápido A→B→A, migración de saves antiguos y actualización encima de una instalación previa. Los previews no deben comprometer el archivo anterior al fallar una sustitución.

### Renderer y streaming
Existen meshing por secciones, greedy meshing, culling, cachés, revisiones/epochs, uploads limitados y separación de opacos/transparencias. Sigue siendo obligatorio verificar caras faltantes/fantasma, orden de transparencias, límites de chunk, mallas obsoletas, presión de RAM/GPU, LOD en cuevas/voladizos y tirones al explorar. No se declarará una mejora de FPS sin medición comparable en el mismo dispositivo/escena.

### Mundo y generación
Se mantiene un solo generador activo. Los chunks históricos ya guardados no se regeneran; todo chunk nuevo en mundos antiguos o nuevos usa el generador actual. El metadato antiguo se lee solo para compatibilidad. Pendiente: blending visual en bordes históricos/nuevos, pruebas de coordenadas negativas, ríos/costas/acuíferos conectados, colocación determinista de estructuras entre chunks y rendimiento en ARM/Mali.

### Jugador, objetos y entidades
Existen movimiento, cámara, salud/hambre/XP, inventario, combate básico, mitigación de armadura y movimiento acuático inicial. Faltan o requieren cierre: durabilidad/reparación, knockback e invulnerabilidad completos, loot tables, drops/XP, cadáveres, pathfinding, conducta por bioma, domesticación, reproducción, monturas, animaciones completas y persistencia coherente de estados.

### Fluidos y clima
Hay kernel Rust de agua/lava por lotes, snapshots y reacciones; la actualización está limitada por región/tick. No es todavía simulación completa: faltan niveles, caudales, fuentes, recipientes/cubos, persistencia explícita de estado, corrientes, inmersión/oxígeno, efectos submarinos, lluvia/nieve y pruebas físicas de piscinas/cascadas.

### Contenido, mods y LAN
La presencia de un bloque en JSON no prueba que tenga textura, geometría, colisión, luz, drop, herramienta, sonido, receta y comportamiento correctos. MFMod debe terminar en una sola versión/runtime/API; autores actualizan sus paquetes cuando cambia el contrato y el validador debe indicar errores concretos. LAN necesita autoridad del host, replicación, reconciliación, reconexión y validación entre dos dispositivos.

### Migración a Rust
No se eliminará Java/C++ por porcentaje ni por limpieza. Se migran a Rust reglas deterministas y lógica CPU con ABI documentada; Android conserva Java donde necesita framework, ciclo de vida y permisos; OpenGL/EGL conserva dueño de hilo/contexto. Cada sustituto debe tener pruebas equivalentes antes de retirar el anterior.

---

# 3. Plan maestro de cinco fases

Las fases incluyen todos los pendientes de los planes anteriores. Los sistemas que ya existen se reparan y completan; no se reescriben desde cero sin una causa demostrada.

## Fase 1 — Entrada, controles, HUD, pausa y protección de partidas

**Objetivo:** que todos los controles respondan de forma consistente y que ninguna transición de aplicación o guardado pierda progreso.

1. Unificar la entrada: D-pad único, salto, agachado, ataque/romper/colocar/usar, hotbar, inventario, chat, perspectiva, pausa, reanudar y salir.
2. Auditar pointer IDs, captura del dedo dueño, multitouch, ACTION_UP/CANCEL, pérdida de foco, destrucción/recreación de Surface y cambios de orientación.
3. Reducir presión de cola GL: agrupar el movimiento/cancelación de todos los dedos de un MotionEvent en una sola tarea, manteniendo el orden y el dueño de cada puntero.
4. Alinear RmlUi y fallback Android con un contrato único de acciones; fallback solo como recuperación real, no como segundo sistema funcional divergente.
5. HUD: glifos, áreas táctiles, barra rápida de nueve slots, vida/hambre/XP, mira, minimapa y accesibilidad; probar zurdos, insets/notch, 360/390/430 dp, tabletas y densidades.
6. Minimapa/mapa ampliado: cobertura, orientación, coordenadas, centro, caché incremental, cierre y ocultación; evitar trabajo si está oculto o tapado por una ventana.
7. Pausa/ciclo de vida: conservar jugador/mundo/inventario/entidades, reanudar sin reconstrucciones incorrectas y no cerrar mundo si el guardado falla.
8. Persistencia: sidecars con temporal/checksum/versionado/fsync/reemplazo atómico; fallos de disco, cierres forzados, A→B→A, migraciones MFVOX001–004, exportación y actualización sobre instalación previa.
9. Pruebas: suite Python/Rust/C++, emulador de arranque/entrada/pausa/guardar/reabrir y validación manual táctil/GPU.

**Implementación de esta iteración:** `MinefadeSurfaceView.onTouchEvent` agrupa todos los punteros de ACTION_MOVE y ACTION_CANCEL en una única tarea de la cola GL por MotionEvent. El HUD fallback también agrupa movimientos y cancelaciones multitáctiles en una sola tarea GL; el minimapa principal cubre 64×64 bloques (4.096 muestras) en una sola textura RGBA; al caminar desplaza la caché y remuestrea solo los bordes expuestos, y reconstruye el mapa completo si cambia la revisión de chunks/bloques. El fallback recibe una vista 7×7 muestreada del mismo mapa, con visibilidad, colores de bioma/terreno y forma cuadrada/circular; la posición del minimapa se controla desde el mismo editor de HUD en RmlUi y en el fallback, y se conserva al rotar. El editor permite restablecer la distribución y confirma el guardado sincrónico de las 12 coordenadas normalizadas; Android informa si no pudo persistirlas. Los controles aplican estados visibles de foco, pulsado, deshabilitado y activo, y la ventana respeta los insets seguros de notch/cutout en ambas orientaciones. El botón fallback Guardar y salir solo abandona el mundo tras un guardado correcto y permite reabrir la pausa sin reanudar accidentalmente. La pausa cancela minería, comida mantenida, combate pendiente, sprint y punteros; el guardado automático local/host se ejecuta cada 120 segundos. Las transiciones de pausa y retorno al menú esperan el guardado de forma asíncrona en el hilo GL sin bloquear el hilo principal de Android; si falla Guardar y salir en el HUD fallback, el resultado llega a Android por JNI y se muestra un aviso sin cerrar la partida. Las preferencias del minimapa usan el escritor de sidecars O_NOFOLLOW/fsync/rename con aviso si falla. `Engine::Pause` cancela las capturas RmlUi, libera todos los IDs de puntero, limpia movimiento/agachado y solo después guarda. Las vistas previas reemplazan el JPEG mediante `Os.rename` atómico. Además, `Engine::SaveWorld` usa un único helper de escritura durable para sidecars: escritura completa, `fsync` del temporal, reemplazo POSIX sin borrar el archivo anterior, `fsync` del directorio y rechazo de temporales simbólicos; si falla un sidecar requerido, pausa informa error y la partida permanece abierta. Los registros de armadura, modo, supervivencia, durabilidad, progreso, cofre, spawn, IDs de mods y protección ya no se tratan como guardado exitoso cuando fallan. Se añadieron regresiones. Esta actualización añade el cierre de mapa basado en bounds RmlUi medidos en el hilo GL y una caché de superficies crudas para reclasificar el relieve al cambiar la altura del jugador sin volver a consultar las 4.096 columnas. La validación Android completa del commit candidato sigue pendiente; no se declara completa la fase.

**Gate F1:** todos los controles tienen acción real; ningún dedo queda atascado; pausa/reanudación y guardar/reabrir pasan; un fallo de guardado no descarta el mundo; instalación encima de la anterior conserva datos.

## Fase 2 — Renderer 2.0, chunks, generación y biomas

1. Corregir y probar caras fantasma/faltantes, winding, normales, UV, atlas, iluminación, caras internas y bloques parciales.
2. Validar opacos, cutout, agua/vidrio/transparencias, orden entre chunks y fallback íntegro cuando falla una malla.
3. Reforzar snapshots, revisiones, epochs, invalidación de vecinos, cancelación y rechazo de resultados obsoletos.
4. Scheduler acotado por CPU/GPU/tiempo/bytes, deduplicación, prioridad por distancia/dirección, backpressure, caché y evicción segura.
5. Perfil de RAM/GPU, p50/p95/p99 de frame time, generación, meshing y upload en dispositivos ARM de baja memoria.
6. Mantener un único generador actual para mundos antiguos y nuevos; chunks ya guardados permanecen intactos y chunks nuevos usan el generador actual.
7. Añadir blending visual entre terreno histórico guardado y terreno nuevo; no seleccionar generadores por versión antigua.
8. Mejorar relieve, cuevas, minerales, ríos, costas, biomas, transiciones de clima/altura, árboles, vegetación, estructuras y LOD sin costuras.
9. Verificar el catálogo de bloques sin renumerar IDs: geometría, colisión, textura por cara, transparencia, luz, herramienta, drop, sonido, receta y estado.

**Gate F2:** pruebas golden sin caras residuales/faltantes; sin pérdida de chunks; continuidad de bordes y generación determinista; rendimiento medido, no supuesto.

## Fase 3 — Jugador, objetos, supervivencia, entidades y combate

1. Completar rig/animaciones de jugador: reposo, caminar, correr, salto, caída, nado, ataque, daño y muerte; primera/tercera persona y equipo visible.
2. Corregir modelos/escala/pivotes/orientación de herramientas, armas, armaduras y drops; físicas con recogida fiable y sin duplicación.
3. Completar durabilidad, protección, reparación, cooldown, hitbox, knockback, invulnerabilidad, daño y sincronización visual.
4. Implementar loot tables, drops, XP, cadáveres, muerte/respawn y persistencia de objetos.
5. IA/pathfinding con obstáculos/alturas, persecución/huida, memoria de objetivos, comportamiento por bioma y actualización por distancia.
6. Completar domesticación, reproducción, monturas y carga de animales/jugadores, con límites de entidades.
7. Completar alimentos, cocción, cultivos, crecimiento, cosecha, pesca, efectos temporales, pociones, progresión y logros.
8. Migrar lógica determinista de gameplay a Rust de forma incremental; conservar puente anterior hasta pruebas de equivalencia.

**Gate F3:** sin duplicación/pérdida de objetos; estados persistidos; entidades y animaciones coherentes; IA limitada por presupuesto.

## Fase 4 — Fluidos, natación, clima y ambientes

1. Completar agua/lava con niveles, caída, propagación, fuentes, reacciones, corrientes y contención, mediante simulación local acotada.
2. Cubos/recipientes: recoger y colocar solo con la interacción prevista; persistir estados sin romper MFVOX antiguo.
3. Natación: flotación, superficie, buceo, oxígeno, corrientes, salida del agua, cámara y controles táctiles.
4. Render de fluidos: transparencia/profundidad/orden correctos, espuma, reflejos y calidad escalable por dispositivo.
5. Clima: lluvia, nieve, tormentas, nubes, niebla y ciclos ambientales por bioma/altura; opciones independientes.
6. Partículas y audio ambientales con límites por distancia y presupuesto; no crear cargas ilimitadas por frame.
7. Integrar lógica de fluidos/clima/movimiento en Rust cuando sea CPU determinista; GL sigue en su hilo propietario.

**Gate F4:** simulación no bloquea el frame; estados sobreviven guardar/cargar; pruebas de piscinas, cascadas, bordes de chunk y dispositivos modestos.

## Fase 5 — Interfaces completas, MFMod único, LAN, migración final y Release

1. Rediseñar y conectar menú principal, selector de mundos, pausa, inventario, fabricación, ajustes, chat, módulos y logros con una identidad visual profesional coherente.
2. Completar ajustes persistentes globales/por mundo: distancia, FPS/frame pacing, niebla, nubes, sol/luna, minimapa, coordenadas, días, perspectiva, balanceo, zurdos y controles.
3. Completar búsquedas/filtros y estados vacíos/carga/error/confirmación; no mostrar controles sin acción.
4. **Consolidación de código MFMod v1 implementada:** importador/listado Java, verificador Rust, registro C++ y herramientas admiten una sola versión; no se convierten mods antiguos. Falta validar en CI, probar dependencias/rollback y comprobar dos dispositivos. Los autores deberán actualizar su mod al contrato vigente y recibir errores accionables.
5. Completar registros namespaced de bloques, objetos, recetas, entidades, biomas, estructuras, sonidos, partículas y UI; dependencias, conflictos, capacidades, permisos, hooks tipados, lockfile por mundo y rollback transaccional.
6. Completar LAN con host autoritativo, replicación de chunks/jugador/inventario/entidades/combate/clima/cambios, reconciliación, reconexión, timeout, límites de paquetes y mods coincidentes.
7. Migrar a Rust la lógica portable pendiente con ABI y pruebas; Java conserva integración Android y C++/GLES conserva el contexto de render hasta que exista sustituto validado.
8. Certificar instalación sobre versión anterior, firma persistente, package/versionCode/ABI, checksum, mundos, IDs, assets y recursos.
9. Entregar APK firmado y ZIP de evidencias tras cada actualización; si falla smoke o prueba crítica, identificarlo como candidato de diagnóstico, nunca como release estable.

**Gate F5:** interfaz funcional, único runtime MFMod, LAN probada en dos dispositivos, actualización conservadora y APK firmado verificable.

---

## 4. Reglas permanentes de seguridad de cambios

- No eliminar assets, IDs, bloques, recetas, entidades, biomas, controles, formatos de guardado o contenido existente sin sustitución comprobada.
- No regenerar chunks ya guardados. Un solo generador activo para todo terreno nuevo.
- No retirar Java/C++ fallback hasta que Rust pase pruebas equivalentes en CI y Android.
- No duplicar sistemas: un renderer, un generador, un contrato de acciones, un runtime de mods.
- Comparar el diff con la base anterior y revisar archivos eliminados, IDs, assets, mundos y sidecars.
- No afirmar FPS, estabilidad física, compatibilidad GPU o finalización por tener pruebas estáticas.
- Cada versión candidata incrementa versionCode y entrega APK firmado, SHA-256, ABI, package, certificado y resultado de smoke.

## 5. Estado de esta entrega

- Fase 1: batching multitouch nativo y fallback, liberación de controles al pausar, minimapa fallback 7×7/visibilidad/posiciones, salida condicionada al guardado, previews atómicos y sidecars durables implementados; pendientes CI, matriz de fallos de disco y prueba en Android real.
- Fase 2: base Rust de renderer/terreno y generador único ya existen; la muestra de superficie distingue columnas vacías de chunks ausentes y la caché minimapa evita relieve obsoleto al subir/bajar; blending de bordes y validación física ARM/Mali siguen pendientes.
- Fase 3: movimiento, combate, navegación Rust y durabilidad de herramientas tienen base; la IA de persecución/huida reutiliza la ruta local y vuelve a ejecutar A* en una cadencia acotada (~0,15 s) con colisión comprobada cada frame. IA por bioma, loot completo, monturas/reproducción y pruebas de ciclos de entidades siguen pendientes.
- Fase 4: kernel Rust batch de agua/lava existe; simulación completa y clima pendientes.
- Fase 5: el código MFMod v1 único y su verificación SemVer en Rust están implementados; interfaces finales, LAN de dos dispositivos y retirada gradual de Java siguen pendientes.

No se declara ninguna fase completa por este documento.


## Registro de actualización 1.1.12 (candidata, 25-12-2026)

- Fase 1: la prueba de emulador lee el rectángulo táctil real del botón Cerrar mapa desde RmlUi tras el layout, en vez de adivinar coordenadas. El minimapa conserva muestras crudas y vuelve a clasificar el relieve al cambiar la altura sin remuestrear todo el mapa.
- Fase 2: las muestras distinguen un chunk ausente de una columna válida vacía; la caché sigue invalidándose por revisión local de chunk.
- Fase 3: la navegación A* local se recalcula por intervalo y cuando cambia de forma significativa la dirección objetivo; la colisión inmediata se comprueba cada frame. Se añade una regresión nativa de cadencia.
- Conservación: no se renumeran bloques, no se cambian formatos MFVOX ni sidecars, no se regeneran chunks guardados y no se modifica MFMod v1.
- Estado: candidata 1.1.12 / versionCode 61. No publicar como estable hasta que pasen Python, Rust/C++, firma, instalación, apertura, minimapa, pausa/reanudación, guardado y reentrada Android.


## Registro de corrección CI 1.1.12 (25-12-2026)

- El primer CI de la candidata detectó pruebas Python desincronizadas: el test del mapa esperaba coordenadas fijas, otros buscaban la implementación antigua del minimapa y navegación, y dos pruebas fijaban metadatos 1.1.11/60. Se actualizaron para comprobar el contrato actual y leer la versión desde Gradle.
- El ejemplo oficial MFMod v1 ahora declara compatibilidad hasta 1.1.x (1.1.99), en lugar de bloquearse en 1.1.11.
- El workflow Android sincroniza APK, ZIP, tag y verificación con 1.1.12 / versionCode 61.
- Fase 4: el kernel Rust ya tiene propagación vertical por snapshot, expansión lateral solo desde fuentes, reacción agua/lava en seis caras y ABI batch acotada. Se añade prueba ABI de lote para verificar resultados y rechazo de buffers cortos. No se habilitan niveles de fluido inexistentes en MFVOX ni se afirma que haya corrientes/clima completos.


## Registro de corrección de atlas, minimapa y coordenadas Android — 1.1.12

- Se detectó en el log del emulador una discrepancia entre el atlas empaquetado y el manifiesto nativo: Java tenía dimensiones fijas antiguas (576×702), mientras el generador ya había ampliado el catálogo y producido un atlas de 576×828. Ahora Java lee dimensiones, número de tiles, padding, tamaño de celda y SHA-256 desde `data/minefade_block_catalog.json`, y valida el payload antes de JNI; el atlas de emergencia usa la misma geometría.
- El upload de minimapa intentaba escribir 64×64 sobre una textura inicial de 32×32 (`GL_INVALID_VALUE`). Se almacena el tamaño realmente asignado por textura y se reasigna con `glTexImage2D` al cambiar; `glTexSubImage2D` queda para dimensiones iguales.
- El test táctil usaba el origen de la ventana de actividad, aunque los eventos nativos se expresan desde `GLSurfaceView`, que puede comenzar desplazado por insets del sistema. Los puntos medidos del mapa/pausa ahora añaden el origen real de la superficie.
- Se agregan regresiones Python para atlas dinámico, hash, reasignación del minimapa y origen de la vista. El formato MFVOX, IDs de bloques, mundos, recursos originales y contrato MFMod v1 no cambian.


## Registro de mejoras adicionales — candidata 1.1.13

- Se reparó el cálculo de coordenadas de pausa del smoke test: el parser vuelve a leer los límites de la variable local correcta (window_node) y tiene prueba unitaria con ventana horizontal de 1794×1080 y framebuffer de 1920×1080.
- El test de entrada Android deja de usar el origen de la ventana para controles RmlUi y usa límites visibles de la superficie de juego.
- El atlas y el recorte de iconos ya no dependen de dimensiones Java fijadas manualmente: se lee minefade_block_catalog.json, se valida el SHA-256 y se usa un fallback con el mismo tamaño publicado.
- El recurso GPU del minimapa conserva dimensiones reales; se reserva de nuevo con glTexImage2D al cambiar el tamaño y se usa glTexSubImage2D solo con dimensiones coincidentes.
- La simulación de fluidos avanza un tramo rotatorio acotado del vecindario. Se mantiene el kernel Rust, el batch ABI, el máximo de cambios y el snapshot antes del commit; el cursor es transitorio y no se serializa.
- No se cambian los bytes MFVOX, los IDs históricos, las recetas, los mundos existentes, la firma Android ni el contrato único MFMod v1.

- La transición meteorológica (Xorshift aislado, probabilidades de cuatro estados, temporizadores y activación de relámpago/sonido) se trasladó de C++ a Rust. C++ construye y recoge un MfWeatherState transitorio con un contrato C ABI de 28 bytes; la capa de renderizado conserva cielo, nubes, lluvia y relámpago. No se añade a los datos guardados de los mundos.

- El smoke test del botón de pausa ya no se basa en el tamaño/posición estimados del topbar. RmlUi registra el rectángulo real del elemento `pause` después del layout; el test añade el origen de `GLSurfaceView` y toca el centro exacto. Esto evita falsos negativos cuando se personaliza el HUD o hay insets Android.


## Candidata 1.1.14 — diagnóstico de guardado

- Añadido diagnóstico granular para `.modids`: ruta, existencia, versión/cabecera, truncamiento, IDs que invaden el rango vanilla, claves inválidas/duplicadas y colisiones entre IDs y namespaced IDs. El guardado mantiene la política fail-closed y preserva el sidecar anterior hasta conocer la causa.

- Causa del fallo Android de guardado localizada y corregida: `std::filesystem::is_symlink(path, ec)` establece `ENOENT` para un `.modids` inexistente. El flujo ahora sólo ejecuta esa comprobación cuando `exists` ha confirmado el archivo; para mundos nuevos, el registro vacío es un estado válido. Se mantiene el rechazo de symlinks existentes y de datos previos corruptos.


## Candidata 1.1.15 — compatibilidad visual RmlUi

- Las capturas de emulador de 1.1.14 mostraron que varios símbolos Unicode del HUD no existían en la fuente cargada y se renderizaban como cuadrados. Se sustituyeron por caracteres ASCII (`C`, `...`, `INV`, `3D`, `WASD`, `H/F`, `^/V`) sin tocar IDs ni acciones.
- Se limpiaron propiedades RCSS rechazadas por la versión de RmlUi (`text-shadow`, `transition`, `color: inherit`, `justify-content: stretch`, `border-radius: 50%`, `border: none`) y la asignación de fondo de imagen `none` en quickbar. Se añade regresión estática para impedir que vuelvan.
- Pendiente de revalidar en APK/emulador; no considerar validado hasta pasar pruebas.
