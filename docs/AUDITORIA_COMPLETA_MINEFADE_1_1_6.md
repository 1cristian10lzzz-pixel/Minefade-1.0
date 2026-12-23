# Auditoría completa de Minefade 1.1.6 — estado de la rama

**Repositorio:** `1cristian10lzzz-pixel/Minefade-1.0`  
**Release pública usada como base:** Minefade 1.1.5 / Android `versionCode 53`  
**Estado de partida del código:** snapshot de trabajo 1.1.5 / Android `versionCode 54`, commit `6229a4bfad84f5c6f666f29e7466fb25dacca572`  
**Rama auditada:** `work/minefade-1.1.6-phase1-complete-2026-12-22`  
**Candidata:** Minefade 1.1.6 / Android `versionCode 55`

## 1. Inventario verificable del repositorio

El árbol de código del commit `1b1d8d31f45df5be1e0955bfba77bc95b26176ac` contiene 317 entradas (270 archivos), antes de añadir los tres documentos nuevos de auditoría, hoja de ruta y registro de fase. Los conteos siguientes se obtuvieron por extensión/ruta, no como líneas de código ni como medida de calidad:

| Área | Inventario |
|---|---:|
| Pruebas Python | 71 archivos |
| Código C++ (.cpp/.h) | 42 archivos |
| Código Java Android | 13 archivos |
| Módulos fuente Rust | 9 archivos |
| Recursos bajo `app/src/main/assets` | 42 archivos |
| Recursos de audio | 20 archivos |
| Rutas de modelos/entidades/animaciones | 6 archivos |
| Rutas bajo texturas | 2 archivos |
| Catálogo de bloques | 414 entradas |

El catálogo generado declara `count: 414` y contiene 414 entradas. Cada alta/corrección debe verificarse contra el registro nativo, atlas, geometría, colisión, luz, drop, herramienta, sonido, receta e inventario: que exista una definición JSON no garantiza por sí sola que el bloque se comporte correctamente en el juego.

## 2. Arquitectura actual y límite real de la conversión a Rust

Minefade no es todavía un juego escrito íntegramente en Rust:
- **Java/Android** aloja Activity, ciclo de vida, permisos, ventanas, persistencia de preferencias, servicios LAN y controles de plataforma.
- **C++20 + OpenGL ES** contienen gran parte del motor de juego, mundo voxel, renderizado, UI RmlUi y puente con el sistema Android.
- **Rust** aporta un núcleo portable conectado por ABI/C; existen módulos de terreno, paquetes/registro/contenido de mods, render, LAN, fluidos y navegación.

**Conclusión:** la conversión a Rust está avanzada por subsistemas, pero no terminada. No conviene borrar Java/C++ como una limpieza general. La ruta segura es migrar primero lógica determinista y sin estado GL a Rust, probar su ABI y sus casos límite, y retirar la implementación anterior solo cuando el reemplazo haya pasado pruebas equivalentes en Android real. OpenGL/EGL y la integración de Android requieren una frontera de plataforma explícita; no se deben mover a workers CPU ni usar desde hilos incorrectos.

## 3. Estado por sistemas

### Mundo, chunks y persistencia

**Existente:** mundo voxel por chunks, generación determinista y versionada, snapshots/revisiones, trabajos en background, invalidación, datos de bloque/material, guardado MFVOX y sidecars para preferencias/progresión/estado adicional. La documentación del motor reconoce lectores MFVOX001–004; el guardado escribe temporalmente, sincroniza y reemplaza el destino. Hay protecciones contra errores de coordenadas, datos fuera de límites y cambios rápidos de mundo.

**Mejoras pendientes:** probar corrupción/truncado, interrupción durante fsync/rename, almacenamiento lleno, swaps de mundo, migraciones, sidecars desconocidos y actualización sobre una instalación real. No modificar el generador ni la semilla de los mundos guardados por una actualización de renderer.

### Renderizador

**Existente:** malla opaca/transparente por chunks, greedy meshing, culling de frustum, caché de mallas, cola de uploads limitada por cantidad/bytes/tiempo, reutilización geométrica de buffers GPU y comprobaciones de revisiones para no publicar trabajo obsoleto. El código mantiene OpenGL en el hilo de render y el trabajo pesado de CPU fuera de él.

**Riesgos pendientes:** mallas verticales demasiado grandes, repeticiones de rebuild en límites de chunks, transparencia/orden de caras, vecinos que cambian durante el meshing, memoria residente/evicción GPU, LOD en cuevas y voladizos y coste de generar chunks al explorar. Los informes históricos registraron caras residuales y tirones al explorar; existe una corrección histórica de caras, pero debe seguir cubierta por regresiones y medición en Android ARM. No hay una cifra de FPS fiable hasta perfilar la misma escena y dispositivo.

### Generación, biomas y estructuras

**Existente:** generador determinista versionado, relieve, cuevas, minerales, vegetación, biomas y estructuras/variantes documentadas. Hay recursos y código de variantes de bosque. El versionado debe mantener la generación anterior de los mundos guardados.

**Pendiente:** transiciones suaves de bioma, distribución y variedad de estructuras, ríos/agua coherentes, balance de minerales, densidad de vegetación, altura/clima, colocación a través de fronteras de chunk y tests visuales de coordenadas positivas/negativas.

### Bloques, objetos y fabricación

**Existente:** 414 entradas en el catálogo de bloques, definiciones de referencia tipo Minecraft 1.8, atlas generado, registro nativo, inventario, barra rápida, recetas y estaciones de fabricación existentes.

**Pendiente:** comprobar la cobertura funcional de cada entrada, no solo su presencia en el catálogo. Faltan auditorías sistemáticas para variantes, colisión parcial, transparencia, iluminación, herramientas/drop correctos, sonidos, recetas, estados, animación de textura y visualización de iconos. El catálogo basado en Minecraft 1.8 no debe confundirse con paridad total con versiones modernas de Minecraft.

### Jugador, supervivencia y combate

**Existente:** movimiento y cámara en primera/tercera persona, controles de salto/agachado, salud/hambre/XP, inventario de 36 espacios, barra rápida de 9, slots de armadura, herramientas y combate básico.

**Pendiente:** durabilidad/protección/reparación completa, reglas de combate consistentes, retroceso y estados de daño, drops/XP, muerte/respawn, objetos en el suelo, navegación de criaturas, interacción y progresión más profunda. Cada acción debe sincronizar estado visual, inventario y datos persistidos.

### Entidades, modelos y animación

**Existente:** registro/validación de definiciones, carga de modelos, compatibilidad heredada de modelos y controlador de animaciones; hay recursos de oveja y sonidos de varias criaturas.

**Pendiente:** ampliar cobertura de rigs/animaciones para cada entidad, transiciones suaves, navegación y conducta, estados de vida/ataque/daño/muerte, drops y loot, domesticación, reproducción, monturas y comportamiento de entidades a larga distancia. No basta con animar el modelo del jugador y dejar criaturas sin ciclo completo.

### Agua, lava y clima

**Existente:** bloques y render de agua/lava, efectos/partículas y soporte de efectos climáticos en desarrollo.

**Pendiente:** flujo real de fluidos, fuentes y niveles coherentes, interacción agua/lava, transparencia sin ordenar mal caras, reflejos/espuma escalables, natación/buceo/oxígeno/corrientes, lluvia/nieve y acumulación por bioma. La simulación debe ser limitada por presupuesto para no bloquear el frame.

### Interfaz, controles y minimapa

**Existente:** menú principal, selector/creación de mundos, pausa, inventario, fabricación, chat, HUD RmlUi con fallback Android, controles multitáctiles, barra rápida, minimapa compacto y mapa ampliado. El minimapa compacto usa una textura 32×32, caché por revisión de chunk y se oculta detrás de ventanas modales.

**Pendiente:** matriz de prueba táctil por resoluciones/densidades, notch/insets, tabletas y rotación, controles zurdos, escala y zonas activas, lectura de iconos, navegación de teclado/mando, consistencia de estados entre fallback y RmlUi y validación física del menú de pausa/reanudación. El test de emulador no debe depender de etiquetas inglesas no existentes en la interfaz española.

### Mods

**Política solicitada:** Minefade debe aceptar una sola versión de MFMod, un solo runtime y un solo contrato API vigente. La especificación canónica es MFMod v1; los creadores deberán actualizar sus mods cuando cambie el contrato y recibir errores exactos por campos/API incompatibles. **Hallazgo crítico del código actual:** todavía hay más de una ruta de paquete: `ModManager.java` contiene importadores `importMod2`/`importMod3` y conversiones `convertLegacyPackageToV1(..., 2/3)`; `rust-core/src/mod_package.rs` conserva `verify_installed_v3_package`; `ModContentRegistry.cpp` reconoce tanto `IsV1Manifest` como `IsV3Manifest` y puede registrar paquetes v3; las pruebas `test_mfmod2.py`, `test_mfmod3.py` y `test_unified_hud_customization.py` mantienen estos contratos. Aunque el juego comparte registro de contenido, estas rutas implican aceptación y verificación de formatos/versiones antiguas y contradicen el objetivo de una sola versión. **No se han retirado en Fase 1.** La Fase 8 debe eliminar esos importadores, verificadores, ramas de registro, validadores y pruebas heredadas, dejar exclusivamente MFMod v1 y exigir que los autores actualicen sus mods. No se añadirá conversión automática ni runtime de compatibilidad. El runtime v1 es declarativo, ZIP, manifiesto versionado y verificación de hashes; no ejecuta DEX/JAR/SO/APK/WASM ni scripts arbitrarios.

**Pendiente:** completar y validar los registros dinámicos de bloques, objetos, recetas, entidades, biomas, estructuras, sonidos, partículas y UI; eventos, límites de API, capacidades, permisos, diagnóstico de conflictos, staging/rollback y actualización de paquetes. En la Fase 8 se eliminarán del producto los importadores y tests de MFMod v2/v3; los autores tendrán que publicar una versión actualizada de su mod para el contrato vigente, con errores accionables del validador. No se mantendrá compatibilidad automática con mods antiguos.

**Hallazgo de documentación corregido:** el README antiguo decía “MFMod v3”, mientras la especificación declara MFMod v1 como formato canónico. El código todavía acepta también parte del formato v3; README y hoja de ruta se han corregido para no ocultarlo. La retirada de esos caminos forma parte de la Fase 8; los documentos 2.x antiguos no son fuente de implementación.

### LAN

**Existente:** descubrimiento de sesiones Android, transporte TCP y puente Rust/Java/C++.

**Pendiente:** autoridad del host, sincronización de estado/chunks/inventarios/entidades, reconexión, latencia, protocolo versionado, verificación de mods coincidentes, permisos y prueba entre dos dispositivos. Descubrir una sesión no significa que exista todavía un multiplayer plenamente autoritativo.

### Audio, seguridad y entrega

**Existente:** 20 recursos de audio listados, carga y efectos de sonido, generación determinista de recursos, validación de paquete de mods, pruebas automatizadas, pipeline Android Release con clave de firma persistente, verificación de certificado/ABI y APK no-debuggable.

**Pendiente:** ampliar audio por ambiente/material/entidad y revisar mezcla/latencia; perfilar memoria/temperatura; validar la firma contra instalaciones existentes; añadir pruebas de actualización de mundos; realizar pruebas físicas y mantener checksums/artefactos y símbolos separados.

## 4. Hallazgo crítico de la validación previa y corrección de la fase 1

El workflow Android #1204 había pasado las suites Python, Rust y C++, la compilación, la firma y la verificación del APK. El paso de entrada a mundo falló antes de tocar el botón de jugar: el test intentaba encontrar `Got it`, pero la interfaz mostraba `Diagnóstico del cierre anterior` con botones `COPIAR` y `CERRAR`.

La inspección de código encontró dos causas:
1. `CrashDiagnostics.previousProcessExitReport()` devuelve una cadena vacía cuando Android no tiene un cierre reportable; `MainActivity` probaba solo `!= null`, mostrando un diálogo vacío.
2. Los informes reales podían reaparecer en cada lanzamiento porque no había un timestamp persistente de informe ya reconocido.

La fase 1 corrige ambas causas. Un informe real se muestra solo si no ha sido reconocido; al copiarlo/cerrarlo se registra su timestamp. El smoke guarda el contenido del diagnóstico, pulsa el botón localizado y comprueba que el diálogo desaparece. Si no hay diagnóstico, no toca nada.

## 5. Riesgos y prioridades detectadas

| Prioridad | Área | Riesgo/acción |
|---|---|---|
| Crítica | Entrada a partida | Completar el recorrido Android tras arreglar diálogo y selector; no publicar hasta pasar. |
| Alta | Renderer | Repetir regresiones de caras/chunks y medir memoria/FPS en ARM real. |
| Alta | Guardado | Pruebas de interrupción, migración y actualización sobre mundos reales respaldados. |
| Alta | UI táctil | Confirmar pausa, inventario, controles y minimapa en el teléfono físico y varias relaciones de aspecto. |
| Alta | Mods | Retirar los importadores/tests v2/v3 en Fase 8; mantener exclusivamente MFMod v1 y completar registros/capacidades. |
| Media | Contenido | Auditar las 414 entradas del catálogo por comportamiento completo; ampliar biomas/estructuras/recetas. |
| Media | Entidades | Completar rigs, animaciones y comportamientos por especie. |
| Media | LAN | Completar sincronización autoritativa y resiliencia de conexión. |
| Media | Fluidos/clima | Pasar de efectos visuales aislados a simulación y gameplay coherentes. |
| Continua | Rust | Migración por subsistemas y ABI verificable; no eliminar puentes que aún hacen falta. |

## 6. Integridad y límites de esta auditoría

- La rama de trabajo parte exactamente del commit indicado y no está basada en la rama antigua 1.0.x ni en PR 1.1.6 cerradas sin fusionar.
- La comparación final del commit `9a92a2a421a1863415e3f255a93fa1b3771a9d61` con el commit base muestra 19 commits por delante y 0 por detrás; no hay archivos eliminados en el diff de la fase 1.
- Los cambios de la fase 1 se limitan al diagnóstico de cierre, automatización, pruebas, metadatos de versión y documentación.
- No se ha ejecutado una prueba física en el dispositivo del usuario desde este entorno. Un workflow en emulador no demuestra FPS, táctil, temperatura o compatibilidad de una GPU física.
- La versión 1.1.6 es candidata de esta rama; no afirmar que es una Release estable hasta que pase el workflow completo y la validación física.
