# Minefade 1.x — continuidad de fases 1–10

Este documento amplía la hoja de ruta existente sin reemplazarla ni convertir tareas pendientes en funciones supuestamente terminadas. La línea base continúa siendo **Minefade 1.0.2**, Android package `com.minefade.nativeengine`, con sus IDs, mundos, catálogo, mods, herramientas, assets y pruebas.

## Reglas de continuidad

- No eliminar implementaciones anteriores hasta que su sustituto pase pruebas de regresión.
- No cambiar IDs de bloques/ítems, formatos MFVOX ni huellas MFMod sin migrador versionado.
- Las mallas, cachés, minimapa y LOD son datos derivados: nunca se convierten en la fuente de verdad del mundo.
- Cada entrega conserva los archivos de guardado y puede abrir una copia de mundo de la versión anterior.
- No declarar una fase cerrada solo por compilar. Requiere tests automatizados, APK, instalación, arranque, guardado/reapertura y prueba gráfica/táctil en Android.
- El APK de CI de pushes normales es de validación (debug); solo un Release firmado con la misma clave permite garantizar actualización sobre la instalación existente.

## Fases 1–3 — continuidad de la hoja de ruta original

### Fase 1 — base, contratos y seguridad

Conservar y cerrar los contratos Rust/C++/JNI, el formato MFMod v1, instalación transaccional, hashes, namespaces, permisos, rollback y migración de guardados. Pendiente de aceptación física: importación SAF, apertura/guardado/reapertura de mundos con y sin mods y prueba de recuperación tras interrupción.

### Fase 2 — terreno, renderer y streaming Rust

Conservar la generación y meshing Rust ya conectados, el fallback C++, los snapshots/revisiones y los presupuestos de upload. Pendiente: pool persistente de workers, prioridad por distancia/edición, cancelación por revisión, evicción segura de chunks, perfiles de memoria y prueba de caras en bordes/esquinas/transparencias en móviles.

### Fase 3 — jugabilidad, contenido, mods y LAN

Conservar el catálogo, inventario, recetas, supervivencia, entidades, MFMod declarativo y negociación LAN. Pendiente: terminar la progresión de supervivencia, registries y eventos seguros, sincronización autoritativa de mundo, reconexión y pruebas con dos Android.

## Fases 4–5 — cierre solicitado y actualización actual

### Fase 4 — interfaces, controles, mano y fidelidad visual

- Validar inventario, fabricación, pausa, ajustes, cofres, chat, mapa, selector de mundos y fallback Android.
- Comprobar que cada interfaz suspende elementos de HUD que no corresponden; el minimapa no debe quedar encima de inventario/menús.
- Completar los modelos de mano/objetos: bloques con caras correctas, siluetas individuales para herramientas, armas, comida, cubos, equipo y objetos especiales.
- Animar reposo, balanceo, cambio de objeto, minería, golpe, colocación y consumo con transiciones suaves y sin alterar el estado de juego.
- Auditar el atlas RGBA, sus dimensiones, índices, transparencia, UV, tiles superior/lateral/inferior, mipmaps y carga GLES.
- Revisar por separado hierba, tierra, podsol, césped de camino, hojas, plantas, agua y lava. No sustituir texturas por colores planos ni alterar assets correctos sin comparación visual.
- Puerta de salida: matriz de capturas por interfaz, primera/tercera persona, objetos en mano, bloques y biomas; pruebas táctiles de apertura/cierre y rotación.

### Fase 5 — optimización móvil y HUD

**Aplicado en esta revisión del código:**
- El minimapa pasa a una cuadrícula 5×5 muestreada cada 8 bloques: cubre 32 bloques de lado con 25 consultas de altura por actualización, frente a 49 consultas de la cuadrícula 7×7 anterior.
- El intervalo de actualización sube de 0,75 s a 1,5 s y se suspende si está desactivado o hay una interfaz modal.
- Se añade la preferencia persistente `minimap_enabled` en Ajustes → Interfaz y su puente JNI/Rust/C++ de estado.
- El minimapa se oculta al abrir inventario, fabricación, pausa, ajustes rápidos, cofre, muerte o panel de mods.
- Se corrigen estilos que aplicaban un panel beige claro; el minimapa vuelve a una superficie oscura semitransparente.
- La mano y el objeto se desplazan juntos ligeramente hacia el lado activo y más adentro de la escena; se amplían las transiciones de golpe, colocación, comida y balanceo.

**Pendiente para cerrar la fase 5:**
- Medir FPS medios, 1% low, jank, tiempo CPU/GPU, bytes de upload, RAM, VRAM y temperatura en dispositivos reales; no inventar porcentajes.
- Comparar con minimapa activado/desactivado y verificar que su coste sea despreciable.
- Ajustar el layout del minimapa con capturas de distintas resoluciones/notches y probar que nunca tape controles.
- Completar iconografía 3D de todos los ítems no colocables y revisar visualmente cada tile del atlas.
- Revisar LOD, partículas, animaciones de texturas, sombras y efectos con perfiles Bajo/Equilibrado/Alto.

## Cinco fases nuevas: 6–10

### Fase 6 — Renderizador 2.0 verificable

1. Separar pases opaco, cutout, agua/transparencia y HUD.
2. Meshing por secciones 16×16×16, snapshots inmutables y revisión de chunk + vecinos.
3. Scheduler persistente con cola acotada, deduplicación, prioridad por distancia y cancelación.
4. Culling por frustum, back-face y oclusión con fallback conservador para evitar agujeros.
5. Consolidar draw calls, formatos compactos de vértices y buffers de staging sin exceder presupuesto por frame.
6. Mantener el último mesh válido si falla una reconstrucción o una subida GPU.
7. Pruebas de caras en seis direcciones, cambios repetidos, fronteras de chunk, transparencias y restauración EGL.

### Fase 7 — mundo, biomas y simulación ambiental

1. Mejorar ruido y capas de terreno sin borrar cuevas, túneles, voladizos ni capas verticales.
2. Ampliar biomas con temperatura/humedad, transiciones, vegetación y paletas de color.
3. Añadir estructuras y puntos de interés con generación determinista por semilla.
4. Mejorar agua/lava con flujo por estados, niveles, caída y actualización localizada.
5. Clima y ciclo ambiental con presupuestos adaptativos para móviles.
6. Guardar únicamente cambios del mundo; regenerar cachés/LOD desde datos persistentes.

### Fase 8 — contenido, criaturas y animación

1. Auditar todos los bloques e ítems: obtención, receta, drop, colisión, herramienta, sonido, textura, modelo y guardado.
2. Completar comida, cocina, armaduras, durabilidad, proyectiles, combate y loot.
3. Mejorar navegación e IA con límites por distancia y densidad.
4. Rigs y animaciones coherentes para jugador y criaturas; culling de entidades y animaciones fuera de pantalla.
5. Completar modelos de mano y objetos con atlas/materiales reales, no cubos genéricos para todo.
6. Compatibilidad de IDs y guardados anteriores en cada grupo de contenido.

### Fase 9 — mods y multijugador completos

1. Registries namespaced para bloques, ítems, recetas, entidades, biomas, estructuras, loot, audio y partículas.
2. Dependencias, conflictos, versiones, orden de carga y capacidades con validación Rust.
3. Recursos de mods con atlas compartido, carga diferida y límites de memoria.
4. Eventos declarativos seguros; nunca ejecutar DEX/JAR/bibliotecas nativas de terceros.
5. LAN autoritativa con estado inicial, cambios incrementales, inventario, entidades, clima, hora y reconciliación.
6. Reconexión, persistencia del host, límites de paquetes y pruebas entre dos o más Android.

### Fase 10 — calidad, rendimiento y publicación sostenible

1. Perfiles de rendimiento por GPU/ABI y límites de memoria configurables.
2. Pruebas automáticas de arranque, mundos antiguos, guardado, importación, interfaz, renderer y mods.
3. Matriz física Mali/Adreno, ARM64/ARMv7, resoluciones y versiones Android soportadas.
4. Capturas comparativas y métricas antes/después, con escenarios reproducibles.
5. Verificación de APK, certificado, versionCode, SHA-256, instalación encima de la versión anterior y rollback.
6. Registro de fallos, telemetría local opcional y diagnóstico exportable sin datos privados.
7. Solo publicar estable cuando pasen CI y pruebas físicas; no afirmar compatibilidad universal sin evidencia.

## Referencias de optimización

- Sodium: greedy meshing, consolidación de pases, culling de caras, scheduler de chunks y buffers compactos.
- Android Developers: perfiles de CPU/GPU, reducción de overdraw, render thread y estabilidad de frame time.
- Minefade: `docs/RENDER2_STABILITY_RESEARCH.md`, `docs/RENDERER_UPGRADE_PLAN_2_0.md`, `docs/PHASE2_FOUNDATION_1_0.md` y `docs/PHASE2_GAMEPLAY_AND_PHASE3_MODS_MULTIPLAYER.md`.

Las técnicas se adaptan a la arquitectura C++/OpenGL ES + Rust de Minefade; no se copian módulos de Minecraft/Sodium incompatibles con sus licencias o APIs.
