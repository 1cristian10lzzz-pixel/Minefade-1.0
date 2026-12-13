# Nuevo plan de mejora Minefade 1.1.x — controles unificados y juego

Fecha: 2026-12-12  
Base obligatoria: repositorio Minefade 1.0, motor 1.1.5.  
Rama de trabajo: `feature/unified-touch-controls-three-phase`

## Objetivo principal

Sustituir el esquema táctil actual por un único sistema de entrada móvil coherente basado en controles clásicos. No mantener dos implementaciones que se comporten distinto entre el HUD RmlUi y el HUD Android de recuperación. Ambos deben compartir el mismo contrato de acciones, propiedad de punteros, zonas y disposición.

La única pieza visual que se conserva sin rediseño es la barra rápida de nueve espacios: misma apariencia, iconos, cantidades, durabilidad, selección y fondo transparente. Se puede corregir su adaptación a pantallas pequeñas, pero no cambiar su identidad visual.

## Auditoría del fallo actual

- El HUD principal RmlUi presenta un pad de cuatro direcciones y controles de acción separados.
- El movimiento se calcula como entradas discretas; no existe una respuesta analógica radial completa.
- La captura de movimiento depende de la geometría fija del pad.
- El HUD Android de recuperación implementa su propia jerarquía de vistas y despacho, distinta de la ruta RmlUi.
- La ejecución GitHub Actions #690 (12-12-2026) aprobó Python, Rust/C++, compilación Android, verificación de paquete/firma de validación y arranque del mundo; falló en el paso de interacción al abrir pausa: no apareció el evento esperado de acción HUD. No hay APK final validado.

## Diseño del nuevo sistema táctil unificado

### Modelo de entrada

- Un único router de entrada para el juego, con acciones semánticas estables: mover, mirar, saltar, agacharse, minar/atacar, usar/colocar, abrir interfaz y barra rápida.
- Un único registro de punteros activos por ID. Cada dedo conserva propietario y acción hasta UP/CANCEL; un dedo secundario nunca puede liberar la acción de otro.
- Una sola fuente de configuración para HUD normal y recuperación Android. La recuperación no debe tener un segundo esquema de controles.
- Los eventos se entregan al motor en el hilo GL; ningún callback UI accede directamente al estado mutable de la simulación.

### Distribución y ergonomía

- Cruceta clásica de cuatro botones (arriba, abajo, izquierda y derecha) bajo el pulgar izquierdo. Mantener pulsado mueve; dos direcciones simultáneas producen diagonales normalizadas.
- Cada dedo conserva la dirección que inició hasta UP/CANCEL. Un segundo dedo puede mantener otra dirección para caminar en diagonal sin liberar la primera.
- Cámara con deslizamiento directo en la zona derecha, sin joystick derecho obligatorio.
- Acciones primarias agrupadas en una zona compacta derecha y con objetivos táctiles amplios; acciones contextuales solo cuando estén disponibles.
- Gestos de toque, pulsación larga y doble toque configurables cuando no provoquen acciones accidentales.
- Ajuste de mano izquierda, escala, opacidad, sensibilidad horizontal/vertical e inversión vertical. No mostrar ajustes de joystick ni zona muerta.
- Indicador de pulsación visible incluso cuando el dedo cubre el control; vibración breve opcional y regulable.
- Evitar zonas de gestos del sistema Android, recortes, barras del sistema y solapamiento con la barra rápida.

### Seguridad de entrada

- Manejo completo de ACTION_DOWN, ACTION_POINTER_DOWN, ACTION_MOVE, ACTION_POINTER_UP, ACTION_UP y ACTION_CANCEL.
- Liberación de todas las acciones al cancelar, pausar, abrir inventario, cambiar de mundo, perder foco o destruir la superficie.
- Límites de velocidad y valores finitos; ninguna coordenada o delta NaN/Infinity puede entrar en el motor.
- No generar eventos de minado/ataque al cancelar ni al levantar un dedo que no inició la acción.
- Pruebas para 1–5 dedos, dedos fuera de zona, cruces, cambio de orientación, escalado DPI, pausa y reanudación.

## Fase 1 — Controles unificados y base estable

1. Crear el router táctil único y restaurar la cruceta clásica de cuatro botones como control principal.
2. Implementar pulsación mantenida, diagonales normalizadas y sprint por doble toque rápido hacia delante; eliminar por completo el joystick.
3. Unificar el contrato de entrada entre RmlUi, Android de recuperación y motor.
4. Rediseñar salto, agacharse, minar/atacar y usar/colocar con acciones contextuales.
5. Mantener la barra rápida visualmente idéntica y protegerla con pruebas de regresión.
6. Rehacer el editor de controles para posicionar grupos reales, previsualizar, guardar, cancelar y restablecer sin solapamientos.
7. Corregir la ruta de pausa/reanudación y garantizar cancelación de todos los punteros.
8. Añadir pruebas automatizadas de geometría de la cruceta, propiedad independiente de punteros, diagonales, doble toque de sprint, multitáctil y ciclo de vida.
9. Validar en CI: Python, Rust, C++, APK, paquete, certificado, instalación, entrada al mundo, acciones, pausa, reanudación, guardado y reentrada.

Criterio de aceptación: cruceta clásica en HUD principal y recuperación, misma semántica de botones, diagonales multitáctiles, cero acciones atascadas y smoke Android completo aprobado.

## Fase 2 — Jugabilidad, mundo y MFMod

1. Terminar la biblioteca visual MFMod: autor, versión, compatibilidad, dependencias, conflictos, permisos de contenido, errores accionables y orden de carga.
2. Probar varios paquetes MFMod v3 reales juntos, por mundo, con instalación/desinstalación segura y recuperación ante paquetes dañados.
3. Completar los contratos pendientes de criaturas, modelos/rigs, animaciones, audio, partículas, materiales, interfaces y eventos declarativos.
4. Mejorar interacción con bloques: alcance, selección, progreso, rotura, colocación, uso contextual y feedback de herramienta.
5. Completar progresión de supervivencia: recetas, estaciones, inventario, equipo, durabilidad, comida, salud y botín coherentes.
6. Mejorar criaturas: navegación, seguimiento, evasión, combate, animación y comportamiento estable en chunks.
7. Mejorar generación del mundo con biomas diferenciados, cuevas, minerales, ríos/lagos y estructuras regionales deterministas, sin romper mundos guardados.
8. Reforzar guardado/carga, migraciones, copias temporales, recuperación y pruebas de cambio entre mundos.
9. Mejorar LAN: sincronización de cambios, reconexión y límites de paquetes; no declarar persistencia completa si solo existe historial de sesión.

Criterio de aceptación: dos o más mods compatibles funcionando simultáneamente en Android, mundos antiguos conservados y bucle de supervivencia jugable sin errores de inventario, fabricación o guardado.

## Fase 3 — Renderer, iluminación y rendimiento móvil

1. Añadir sombras dinámicas de mundo con cascadas o solución equivalente de bajo coste y fallback por GPU.
2. Añadir iluminación local de antorchas, fuego y lava con presupuesto acotado y actualización incremental.
3. Aproximar iluminación indirecta y oclusión ambiental sin introducir un coste fijo excesivo.
4. Mejorar agua: transparencia ordenada, Fresnel limitado por calidad, reflejos aproximados y profundidad/niebla bajo el agua.
5. Añadir materiales PBR selectivos (albedo, normal, roughness/metallic cuando proceda), manteniendo ruta simple para móviles modestos.
6. Mejorar transparencias: escenas de prueba de agua/vidrio/hojas y política de ordenación medida; OIT solo experimental y con fallback.
7. Resolución dinámica y escalado interno con histéresis, objetivos de FPS y límites térmicos.
8. Mejorar streaming/meshing con colas acotadas, prioridad por distancia y dirección, cancelación obsoleta y presupuestos por tiempo/bytes.
9. Añadir perfiles Bajo/Medio/Alto/Ultra/Personalizado que cambien calidad real, no solo etiquetas.
10. Telemetría de FPS p50/p95/p99, frame time, memoria CPU/GPU, tiempo de meshing y subidas GPU; validación sostenida en ARM64.

Criterio de aceptación: GLSL válido en GPU objetivo, fallback funcional, estabilidad térmica y mejora medida frente a la baseline en escenas repetibles.

## Mejoras adicionales priorizadas por utilidad

- P0: entrada táctil fiable, pausa/retorno, guardado seguro, no perder mundos.
- P1: transparencia de agua/vidrio, navegación de criaturas, selección/uso de bloques, inventario/fabricación.
- P1: perfilado GPU y control térmico antes de activar efectos caros.
- P2: partículas y audio posicional por material/bioma.
- P2: optimización de LOD y streaming tras medir cuellos de botella.
- P2: mejoras LAN y sincronización duradera después de asegurar el protocolo y el guardado.

## Reglas de trabajo y publicación

- Usar exclusivamente Minefade 1.0 y la versión 1.1.x confirmada por los workflows más recientes del repositorio.
- No usar el repositorio Minefade 2.0 como fuente de implementación.
- No duplicar gestores MFMod/MFShader ni introducir formatos incompatibles.
- No sustituir ni migrar mundos sin pruebas de lectura/escritura y recuperación.
- No marcar una fase completa por pruebas estáticas solamente.
- No llamar APK final a un candidato; validar firma, package, versionCode/versionName, SHA-256, instalación y smoke Android.
- Registrar cada cambio, prueba, fallo y artefacto en el changelog y el documento de estado.

## Decisión actualizada — 2026-12-13: controles clásicos
La propuesta de joystick analógico queda descartada por preferencia del usuario. La implementación vigente vuelve a la cruceta de cuatro botones. Se mantienen cámara por deslizamiento derecho, salto/agacharse, mano izquierda, editor HUD y barra rápida original. Las referencias al joystick anteriores son historial y no diseño vigente.

## Avance de implementación de fases 2 y 3 — 2026-12-13
- Fase 2: el repositorio ya dispone de MFMod v1/v3, validación Rust de contenido, verificación de integridad, resolución SemVer de dependencias, conflictos y orden de carga, registro de bloques/recetas/entidades/biomas/estructuras y eventos declarativos. También existen supervivencia, inventario/durabilidad, combate y compatibilidad LAN con fingerprint de contenido. Queda pendiente probar varios paquetes reales juntos en Android y completar la biblioteca visual, recursos y comportamiento que falten.
- Fase 3: se conserva el renderer GLES actual con iluminación hemisférica día/noche, niebla, Fresnel de agua, emisión animada de lava, viento, culling, LOD, greedy meshing Rust y presupuestos de subida GPU. Se está extendiendo el formato de vértice para transportar la intensidad de luz de cada bloque emisivo (incluidos bloques MFMod) al shader. Esto ilumina la propia superficie emisiva; todavía no equivale a propagación de luz a bloques vecinos ni a sombras dinámicas completas.
- No se declara completa ninguna fase por tener solo código o pruebas estáticas. La aceptación exige suites Python/Rust/C++, APK Release firmado y smoke test Android.
