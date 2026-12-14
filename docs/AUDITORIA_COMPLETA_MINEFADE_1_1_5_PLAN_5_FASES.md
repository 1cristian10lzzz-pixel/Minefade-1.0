# Auditoría integral de Minefade 1.1.5 y plan maestro de cinco fases

**Fecha:** 14-12-2026  
**Repositorio principal:** \`1cristian10lzzz-pixel/Minefade-1.0\`  
**Base elegida:** \`release/1.1.5-repository-refresh\`  
**Commit base:** \`083a32f15866d4d4d05435c7b8d0523852a2b3b9\`  
**Versión Android:** \`1.1.5\`, \`versionCode 54\`, \`applicationId com.minefade.nativeengine\`  
**Estado:** auditoría estática de repositorio, lectura de código y revisión de CI. No equivale a certificación en teléfono físico.

## 1. Decisión de base y protección del contenido

Se toma la línea 1.1.5 como referencia de trabajo porque es la versión Android más avanzada identificada en el repositorio y coincide con el paquete de validación aportado. No se usa \`main\` como base inmediata: el análisis de GitHub muestra que \`release/1.1.5-repository-refresh\` está 521 commits por delante y 8 por detrás de \`main\`, con historial divergente. Reemplazar \`main\` directamente podría mezclar o descartar cambios de dos líneas históricas.

La rama de trabajo de esta auditoría parte exactamente del commit indicado arriba. No modifica \`main\`, no borra ramas anteriores y no fusiona PRs pendientes automáticamente.

### Evidencia del APK aportado

- Paquete: \`com.minefade.nativeengine\`.
- Versión: \`1.1.5\`, código 54.
- Firma: certificado Android Debug.
- Tipo declarado en el ZIP: \`debug-validation-only\`.
- SHA-256 del APK: \`2396c505cdd455d942bb129d4ab056d7d7e86d6170a9703ae3eb41a69c154af8\`.

Este APK sirve como candidato de validación y no como Release distribuible. No debe presentarse como actualización de producción ni prometerse que se instala encima de una versión firmada de producción: el certificado debug es distinto del certificado persistente de Release.

### Ramas y revisiones que se deben conservar

- \`feature/phase-2-biomes-flora\`, PR #15: incluye generación V6, tres biomas y 48 bloques añadidos; no está fusionada.
- \`feature/unified-touch-controls-three-phase\`, PR #13: revisión separada de controles y cambios de renderer; no está fusionada.
- El PR #15 tiene como base \`work/three-phase-upgrade\`, que no es la rama 1.1.5 de referencia. La comparación con la base elegida muestra 4 commits de diferencia en sentido contrario. Antes de integrar, hay que reconciliar ambas líneas y volver a ejecutar CI. No se deben copiar commits a ciegas ni reescribir IDs de bloques.

## 2. Resultado ejecutivo

Minefade ya tiene una base técnica real: Android, C++20, OpenGL ES 3, RmlUi, un núcleo Rust enlazado por C ABI, generación de terreno en Rust, validación de mods, un mesher greedy en Rust para geometría opaca, colas asíncronas de generación/meshing y pruebas de regresión. No hace falta reemplazar todo el motor de una vez.

Las mayores oportunidades de mejora están en completar la migración de subsistemas, reforzar la prueba Android de interacción, ampliar el renderer Rust a todo el flujo geométrico, mejorar el LOD y la simulación del mundo, completar gameplay/IA y convertir el soporte de mods/LAN en sistemas verificables de extremo a extremo.

### Estado por subsistema

| Subsistema | Estado observado | Brecha prioritaria |
|---|---|---|
| Android y arranque | Activity, SurfaceView, JNI, diagnóstico de cierres y pipeline CI presentes | Completar prueba automatizada de pausa, reanudación, guardado y reentrada en Android |
| Núcleo Rust | Cargo está integrado en CMake y compila para ABI Android | Trasladar más reglas reales del juego a Rust; no basta con tener módulos Rust sin consumidores |
| Generación de terreno | Muestreo, construcción de chunk, vegetación y estructuras tienen funciones Rust conectadas por FFI | Completar continuidad entre chunks, perfiles y validación de las nuevas versiones de generación |
| Renderer | Rust hace culling de frustum y meshing greedy opaco; C++ conserva GLES y partes del mesh/transparencias | Unificar el contrato de geometría y mover el meshing transparente y sus reglas a Rust |
| Chunks | Hay colas de generación y construcción asíncrona, revisiones y presupuesto de subida GPU | Scheduler persistente, secciones verticales, cancelación, caché y descarga regional verificadas |
| LOD | Hay ruta cercana de voxels y ruta lejana de heightfield | LOD jerárquico y segmentos verticales para conservar acantilados, cuevas y estructuras lejanas |
| Agua y lava | Hay geometría fluida separada, sombreado y tratamiento visual del agua | Simulación de flujo, niveles, cascadas, orillas y ordenación transparente robusta |
| Iluminación | Shader con luz direccional y hemisférica | Iluminación por bloque, emisión y propagación verificadas sin coste excesivo |
| Biomas | Hay una base amplia de biomas y generación determinista | Completar crecimiento natural, tintes, transiciones, estructuras y validación visual |
| Entidades | Registro, modelos, texturas y controlador de animación presentes | IA con navegación, estados, drops, combate y animaciones completas por especie |
| Inventario y fabricación | Inventario, barra rápida, recetas y durabilidad de herramientas tienen código y pruebas | Completar alimentos, equipo, armadura, drops, recetas y pruebas táctiles integrales |
| Interfaces y controles | RmlUi y rutas Android de respaldo; editor de HUD y pruebas táctiles | El test Android actual no confirma la acción de pausa; unificar y certificar cada acción |
| Mods | MFMod v1/v3, validación Rust y registro nativo de contenido | Compatibilidad conjunta real, carga segura de recursos, dependencias y fijación por mundo |
| LAN | Servicio Android y validadores/interpolación Rust | Sesiones, transporte, autoridad, reconexión y consistencia de mods entre dispositivos |
| Persistencia | Formatos de mundo versionados y sidecars | Pruebas de migración, backups y recuperación ante guardados interrumpidos |

## 3. Hallazgos técnicos verificables

### 3.1 Arquitectura y migración a Rust

La aplicación usa Java para integrar Android: Activity, SurfaceView, ciclo de vida, almacenamiento, permisos, servicios y controles de respaldo. C++20 mantiene la integración OpenGL ES, el motor principal, RmlUi, el registro de bloques, el adaptador de mundo y partes de entidades. Rust se compila como biblioteca estática desde CMake y expone ABI C para terreno, validación de mods, LAN, animación y operaciones de render.

La meta recomendada no es borrar Java antes de tiempo. Se deben migrar primero las reglas de juego y los servicios portables a Rust, dejando temporalmente una capa Android pequeña. Solo después se evalúa reemplazar las clases Java propias por Android NativeActivity/Rust o un puente nativo equivalente. El ciclo de vida, permisos, almacenamiento y servicios Android deben seguir funcionando.

**Regla obligatoria:** conservar cada implementación anterior hasta que su sustituto Rust pase pruebas equivalentes, pruebas de integración y una prueba Android. Después se puede retirar el código antiguo en un cambio separado.

### 3.2 Renderer y caras de bloques

- \`rust-core/src/render.rs\` contiene un mesher greedy opaco y un test de comparación contra un oráculo de caras.
- \`VoxelWorld.cpp\` invoca \`minefade_render_build_opaque_mesh\`; conserva una ruta C++ de respaldo.
- La clasificación de caras en C++ solo oculta una cara completa cuando el vecino es un cubo opaco completo. Esto evita que una losa, escalera, valla o forma parcial oculte indebidamente una cara.
- La ruta transparente sigue necesitando tratamiento específico en C++ y el renderer GLES ordena triángulos dentro de un presupuesto; al excederlo utiliza un orden de respaldo por chunk. Esto puede dejar artefactos en superficies transparentes que se cruzan.
- El renderer guarda y limita buffers GPU, prioriza chunks cercanos y conserva revisiones para no publicar resultados obsoletos.
- El meshing asíncrono actual usa tareas futuras y snapshots. El siguiente paso es un scheduler persistente con colas, cancelación y presupuesto, no crear hilos sin límite.
- El LOD lejano actual es una aproximación por heightfield. No representa cuevas, voladizos ni estructuras verticales complejas.

**Trabajo pendiente del renderer 2.0:** mover a Rust el mesh opaco y transparente con reglas compartidas; modelar formas parciales mediante máscaras de cobertura; usar snapshots con halo y revisión por sección; ordenar o resolver transparencia de forma estable; incorporar LOD jerárquico; medir tiempo de CPU/GPU, bytes residentes y latencia de generación en móviles ARM.

### 3.3 Generación y compatibilidad de mundos

La generación Rust mantiene versiones de algoritmo para no alterar silenciosamente los mundos guardados. Los formatos MFVOX históricos deben continuar legibles. La versión de generación se debe guardar por mundo; al añadir biomas, ruido, cuevas o estructuras nuevas, se incrementa solo para mundos nuevos o mediante migración explícita. Los chunks antiguos no deben cambiar al explorar después de actualizar.

La revisión PR #15 añade Redwood Forest, Autumn Forest y Alpine Grove, generación V6 y 48 bloques nuevos al final del catálogo (IDs 439–486), manteniendo los IDs anteriores. Es trabajo útil, pero todavía no está integrado en la base 1.1.5 elegida. Quedan crecimiento natural de brotes, ajuste de tintes/vegetación y validación visual.

### 3.4 Prueba Android más reciente

En GitHub Actions, la ejecución #845 del commit \`c42762ee9eb1862c0ec0907d9968e6957aca109b\` terminó con fallo en la prueba de interacción de pausa. Pasaron la regeneración determinista, las pruebas Python, Rust/C++, la compilación del APK de validación, la verificación de paquete/versión/firma y la instalación/arranque del emulador. El smoke test de inicio pasó y los logs registraron \`WORLD_ENTRY_READY\` y \`World ready\`. La prueba de mundo falló después al intentar abrir pausa: faltó el registro \`HUD action received: pause\`.

Conclusión: el motor sí llegó a crear y mostrar un mundo en esa ejecución; el pipeline no certificó la interacción de pausa. Hay que reparar el test o la ruta táctil real y repetir la prueba completa. No se declara una Release válida por haber compilado o llegado a \`WORLD_ENTRY_READY\`.

## 4. Plan maestro de cinco fases

Las fases se ejecutan en orden. Cada entrega añade una mejora concreta, conserva el contenido anterior y genera una APK candidata. Una APK solo se considera distribuible cuando pasa la firma de producción y las pruebas Android indicadas en la fase.

### Fase 1 — Consolidación 1.1.5, estabilidad y protección de datos

**Objetivo:** fijar una base reproducible y garantizar que actualizar no rompa ni borre mundos, inventario, mods, controles o contenido previo.

**Trabajo:**
1. Sincronizar las revisiones pendientes con la rama 1.1.5 elegida; resolver diferencias de forma explícita.
2. Crear un inventario automatizado de archivos, IDs de bloques/ítems, recetas, formatos de guardado, ABI y recursos.
3. Añadir pruebas de compatibilidad para MFVOX histórico, sidecars, IDs y migraciones.
4. Corregir la ruta de pausa que no recibe la acción en la prueba Android.
5. Ejecutar crear → entrar → jugar → pausar → reanudar → guardar → salir → reabrir.
6. Probar cambios de mundo para impedir que el guardado anterior se escriba en el mundo nuevo.
7. Validar memoria, EGL, JNI, SurfaceView, reanudación, pérdida de foco y cierres forzados.
8. Separar siempre APK debug de APK Release firmado; conservar applicationId, clave y versionCode creciente.
9. Mantener código Java/C++ anterior mientras el reemplazo Rust no esté verificado.

**Aceptación:** pruebas Python, Rust y C++; APK compilado; instalación y arranque; pausa y controles; apertura, guardado y reentrada; mundo antiguo intacto; firma de Release comprobada en dispositivo Android.

### Fase 2 — Renderer 2.0 en Rust y rendimiento móvil

**Objetivo:** corregir caras fantasma/faltantes y estabilizar la exploración, sin bloquear el hilo gráfico ni disparar el consumo de memoria.

**Trabajo:**
1. Unificar en Rust la generación de mallas opacas y transparentes, con un ABI versionado y fallback seguro.
2. Construir mallas por secciones 16×16×16 y mantener un halo de vecinos para bordes.
3. Usar máscaras de cobertura para cubos, losas, escaleras, vallas, paneles, puertas, plantas y líquidos.
4. Asociar cada trabajo a una revisión de sección y de vecinos; descartar resultados obsoletos.
5. Crear un scheduler persistente de generación/meshing con prioridades por distancia, dirección y urgencia de edición.
6. Limitar CPU, memoria, bytes de subida y número de buffers por frame; liberar regiones lejanas con seguridad.
7. Mejorar transparencia: clasificación de material, ordenación estable y una alternativa compatible con GLES móvil.
8. Crear LOD jerárquico por regiones, conservando segmentos verticales y materiales importantes.
9. Añadir iluminación por bloque/emisión y propagación gradual cuando el presupuesto lo permita.
10. Medir FPS, frame time p50/p95/p99, stutter, tiempo de generación, bytes GPU, RAM y temperatura en ARM64/Mali.

**Aceptación:** oráculo de caras para bloques completos y parciales; edición repetida sin caras residuales; bordes entre chunks correctos; transparencias estables; exploración prolongada sin ANR; comparación de rendimiento reproducible en dispositivo real.

### Fase 3 — Mundo 2.0, biomas, vegetación, fluidos y estructuras

**Objetivo:** hacer que el terreno sea más variado, coherente y vivo sin romper mundos existentes.

**Trabajo:**
1. Reconciliar e integrar la generación V6 de PR #15 después de la fase de compatibilidad.
2. Completar crecimiento, maduración, caída, replantación y regeneración de brotes/árboles.
3. Aplicar tintes de hierba, hojas, agua y ambiente según bioma y clima.
4. Mejorar transiciones de bioma, costas, ríos, lagos, montañas, valles, cuevas y vetas de minerales.
5. Expandir estructuras deterministas con límites de región y propiedad de chunk: campamentos, ruinas, minas, aldeas y puntos de interés.
6. Incorporar ciclos climáticos, lluvia, nieve y tormentas con partículas escalables.
7. Desarrollar simulación de agua/lava por niveles y vecinos, con flujo, fuentes, cascadas y orillas; conservar un modo de coste bajo para móviles.
8. Añadir vegetación pequeña y fauna ambiental sin saturar la generación ni el renderer.
9. Versionar cada cambio de generación y probar semillas positivas/negativas y límites de chunk.

**Aceptación:** mundos antiguos generan nuevos chunks con su versión guardada; mundos nuevos muestran biomas V6; no hay costuras ni estructuras cortadas; crecimiento y fluidos se guardan/cargan correctamente; rendimiento medido en móvil.

### Fase 4 — Jugabilidad completa, entidades, animaciones e interfaces

**Objetivo:** convertir las funciones actuales en un bucle de juego consistente y fácil de controlar.

**Trabajo:**
1. Completar supervivencia: alimentos, cocción, cultivos, efectos, armaduras, durabilidad y reparación.
2. Completar combate: daño por material, enfriamiento, retroceso, invulnerabilidad, proyectiles y feedback.
3. Añadir tablas de botín, experiencia, drops, muerte, reaparición y progresión coherente.
4. Ampliar IA: navegación, obstáculos, percepción, huida, persecución, horarios, grupos y comportamiento por especie.
5. Completar animaciones de jugador y entidades: locomoción, ataque, daño, muerte, alimentación, vuelo y transiciones.
6. Mejorar modelos, pivotes, hitboxes, texturas y LOD de entidades.
7. Unificar inventario, fabricación, equipo y barra rápida; evitar pérdida de objetos en operaciones inválidas.
8. Terminar un único esquema de controles táctiles configurable, con modo zurdo, multitáctil, cámara, agachado, salto, inventario, chat, perspectiva, minimapa y pausa.
9. Rediseñar pausa, ajustes, creación de mundo, inventario, fabricación y gestor de mods con un mismo sistema visual profesional.
10. Revisar cada botón: acción real, estado visual, respuesta, persistencia y prueba automatizada.

**Aceptación:** cada control funciona en pantalla física; no hay paneles vacíos ni botones sin acción; inventario y guardado conservan objetos; IA/combate y animaciones pasan pruebas; el HUD no tapa el área de juego.

### Fase 5 — Mods, LAN, migración final de Java y lanzamiento

**Objetivo:** convertir Minefade en una plataforma extensible y preparada para partidas compartidas y actualizaciones continuas.

**Trabajo:**
1. Consolidar MFMod v1/v3 y el registro de contenido namespaced; ampliar bloques, objetos, recetas, entidades, biomas, estructuras, sonidos y recursos.
2. Resolver dependencias SemVer, conflictos, prioridades, hashes, orden de carga y compatibilidad del conjunto completo de mods.
3. Fijar por mundo los mods requeridos y sus hashes; impedir abrir o sincronizar mundos con contenido incompatible sin aviso.
4. Crear recarga segura de recursos y rollback cuando un paquete no pueda activarse.
5. Migrar a Rust la lógica portable de instalación, validación, carga, sesiones y reglas de red; mantener Java solo como puente Android mientras sea necesario.
6. Evaluar Android NativeActivity/Rust para reducir las clases Java propias, sin retirar el puente actual hasta validar permisos, ciclo de vida, almacenamiento, Surface y notificaciones.
7. Completar LAN: descubrimiento, creación/unión, transporte, sesiones, autoridad del anfitrión, secuencias, validación, interpolación, reconexión y cierre limpio.
8. Sincronizar versión del juego, mundo, mods y recursos antes de permitir entrar a una sesión.
9. Añadir pruebas de dos o más dispositivos reales, pérdida de red, reconexión y datos inválidos.
10. Preparar Release firmada, símbolos nativos, changelog, hashes, notas de migración y APK por actualización.

**Aceptación:** dos dispositivos juegan y reconectan; contenido de mods coincide entre clientes; mundos incompatibles no se corrompen; lógica de juego ya no depende de Java; actualización instalada encima de la anterior conserva datos y firma.

## 5. Protocolo obligatorio para cada actualización

Antes de cada APK:

1. Comparar el árbol anterior y el nuevo: ningún archivo o recurso se elimina sin justificación.
2. Comparar catálogo: IDs antiguos estables; IDs nuevos añadidos al final o con migración explícita.
3. Probar lectura de mundos anteriores, inventario, sidecars, mods y preferencias.
4. Ejecutar tests Python, Rust, C++ y pruebas de recursos deterministas.
5. Compilar APK para ABI Android requeridas.
6. Verificar package, versionCode, versionName, firma y SHA-256.
7. Ejecutar instalación, arranque, entrada a mundo, controles, pausa, guardado y reentrada.
8. Probar en dispositivo ARM real antes de afirmar rendimiento o estabilidad física.
9. Adjuntar APK y diagnóstico; indicar claramente si es debug de validación o Release firmada.

No se fusiona una fase si falla una prueba de preservación de contenido. Si una sustitución Rust falla, se mantiene la implementación anterior y se registra el motivo.

## 6. Prioridad de implementación

1. Fase 1: desbloquea las entregas seguras y cierra la prueba de pausa.
2. Fase 2: corrige los defectos visuales y el stutter de chunks.
3. Fase 3: integra biomas V6 y mundo procedural más completo.
4. Fase 4: completa el ciclo de juego y la interfaz.
5. Fase 5: termina extensibilidad, LAN, reducción de Java y distribución.

**La versión 1.1.5 sigue siendo la base de compatibilidad. Este documento no declara completadas las cinco fases ni convierte el APK debug en una Release.**
