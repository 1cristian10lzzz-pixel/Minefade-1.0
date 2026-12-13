# Estado de las fases 1, 2 y 3 — Minefade 1.0

Fecha de actualización: 2026-12-12
Rama: `feature/unified-touch-controls-three-phase`

Este documento registra el estado real. Una fase solo se marca como terminada cuando su código, pruebas y validación Android correspondientes han pasado.

## Fase 1 — diagnóstico y estabilidad de entrada

### Hecho
- Inspeccionados el arranque Android, EGL/GLES, JNI, inicialización del motor, carga de mundo y primer upload de malla.
- Corregido el log nativo de RmlUi que tenía un marcador de formato sin argumento.
- Corregido el cálculo de coordenadas de pulsación del botón pausa para usar los límites de ventana Android.
- Añadida una prueba preventiva para el log de RmlUi y pruebas del smoke test de pausa.
- Documentado que un run anterior alcanzó `WORLD_ENTRY_READY`; su fallo posterior era la interacción de pausa, no la generación del mundo.

### Validación pendiente
- El smoke test actual debe confirmar entrada, pausa, reanudación, salida y reentrada a mundo guardado en emulador Android.
- El APK candidato anterior fue firmado y verificado, pero su paso de emulador fue cancelado al entrar nuevos commits. No cuenta como aceptación final.

## Fase 2 — recursos y sistema de mods existente

### Hecho
- No se creó un segundo gestor ni una nueva versión de MFMod.
- Corregida la lectura del marcador `.enabled` para los overrides de sonido, manteniendo compatibilidad heredada.
- Corregida la carga de entidades MFMod sin textura externa: el renderer puede usar los colores por cara que ya almacena MFModel v1.
- Ampliado el compilador existente `tools/mfmodelc.py` para convertir:
  - expresiones matemáticas Bedrock limitadas y seguras a keyframes muestreados;
  - keyframes `pre/post`, Catmull-Rom y step;
  - UV de cubo Bedrock [u,v] a seis caras;
  - texturas PNG/TGA a RGBA mediante `--texture-image`.
- Añadidas pruebas preventivas de activación de audio, fallback de textura, expresiones, interpolación y UV.
- SP2 Full Experience se conserva como referencia técnica principal, SP1 como comparación y SP0 como auxiliar.

### Pendiente
- Resolver las referencias reales de geometría, textura, clips y controladores de las entidades seleccionadas de Action Stuff.
- Completar la conversión y validación visual de al menos una entidad y su conjunto de animaciones en Android.
- Adaptar el atlas de bloques completo y sus IDs/UV sin romper mundos guardados.
- Integrar los sonidos compatibles con conversión real OGG/WAV, y revisar partículas, materiales y UI según capacidad del motor.
- Los recursos de Oreville Studios no se copian al repositorio público ni al APK distribuible sin una autorización de redistribución comprobada. El código de conversión sí permanece en Minefade.

## Fase 3 — rendimiento, estabilidad y entrega

### Base existente verificada en el código
- Meshing con snapshots inmutables y rechazo de resultados obsoletos.
- Mesher greedy Rust y pruebas de equivalencia de caras.
- Presupuestos de upload por número de chunks, bytes y tiempo.
- Caché GPU con límite de memoria y expulsión de chunks lejanos.
- Upload transaccional de pases opacos y transparentes.
- LOD opcional, frustum culling conservador y métricas de frametime p50/p95/p99, CPU/GPU y memoria.
- Pruebas de regresión para framebuffer, shaders, límites GPU, streaming y minimapa.

### Aceptación pendiente
- Suite completa Python/Rust/C++ sobre el commit final.
- APK Release firmado, package/version/certificate y SHA-256 comprobados.
- Smoke test Android de entrada a mundo, controles, pausa, reanudación, salida y reentrada.
- Prueba sostenida de exploración en ARM64 real para medir memoria y estabilidad; el emulador por sí solo no certifica rendimiento en el teléfono del usuario.
- Entregar el APK únicamente después de que la validación Android termine correctamente.

## Workflow actual

La última compilación se sigue en GitHub Actions:
https://github.com/1cristian10lzzz-pixel/Minefade-1.0/actions

No se declara terminada ninguna aceptación que siga pendiente en este documento.


---

## Nuevo programa de mejora en tres fases — 2026-12-12

### Avance adicional del 12-12-2026

**Fase 1**
- [x] Corregida la prueba del botón de pausa para utilizar la posición normalizada persistida del HUD y los límites de la ventana Android.
- [x] Corregida la expectativa del test del workflow para aceptar `main` y ramas `release/**` en pull_request.
- [ ] Repetir suite completa y smoke Android. El workflow #670 falló por dos tests desactualizados; la corrección está enviada y #677 está pendiente de resultado.

**Fase 2**
- [x] Mejoradas las tarjetas de la biblioteca MFMod con versión, ID y descripción truncada.
- [x] Añadida prueba de regresión de la biblioteca.
- [ ] Probar dos o más mods reales juntos en Android y cerrar recursos/categorías que falten.

**Fase 3**
- [x] Añadido Fresnel de bajo coste al brillo del agua, limitado por calidad gráfica.
- [x] Añadida prueba de regresión del shader.
- [ ] Validar compilación GLSL en GPU ARM64; sombras dinámicas, luz local propagada, PBR y resolución dinámica siguen pendientes.



Este programa es una planificación nueva y distinta de las fases técnicas anteriores descritas arriba. Su especificación completa está en `docs/ROADMAP_TRES_FASES_MEJORA_MINEFADE_1_0.md`.

### Fase 1 nueva — base segura y contratos
- [x] Crear hoja de ruta de las tres fases con criterios de aceptación.
- [x] Mantener MFMod y MFShader existentes; no duplicar gestores ni formatos.
- [x] Hacer que importar un perfil MFShader con el mismo ID reemplace la versión anterior mediante rename atómico tras validación.
- [x] Revalidar el archivo MFShader en disco al activarlo y restringir su ruta canónica al directorio privado.
- [x] Añadir prueba estática de contrato para límites, claves, reemplazo y revalidación.
- [ ] Ejecutar y aprobar la suite Python completa en esta rama.
- [ ] Aprobar pruebas Rust y C++.
- [ ] Compilar APK Release y verificar package, versión y certificado.
- [ ] Aprobar smoke test Android de instalación, entrada, pausa/reanudación, guardado y reentrada.
- [ ] Descargar y verificar el APK producido por este commit.

**Estado:** implementación de código y documentación realizada; aceptación de la fase 1 pendiente de CI y validación Android. No se marca completa todavía.

### Fase 2 nueva — completar MFMod
Planificada; no iniciada en esta rama.

### Fase 3 nueva — shaders, iluminación y rendimiento
Planificada; no iniciada en esta rama.

### Rama de trabajo
`work/three-phase-upgrade`

La rama de mantenimiento `release/1.1.5-repository-refresh` no se modificó para evitar cancelar el workflow #653 que estaba ejecutándose. Cuando ambos flujos estén validados, se podrá integrar esta rama sin perder la ejecución de validación previa.


### Auditoría adicional del runtime existente — fase 2
La inspección del código de esta rama confirma que Minefade 1.0 ya contiene una parte importante de la integración MFMod. Esto es inventario verificado del código existente, no una afirmación de que toda la fase esté terminada:
- [x] Importación/validación de paquetes MFMod v1/v3 y verificación de integridad instalada.
- [x] Validación declarativa Rust de bloques, objetos, recetas, entidades, biomas, estructuras, eventos, recursos y overrides.
- [x] Resolución determinista de dependencias SemVer, conflictos, ciclos y orden de carga, integrada en `ModContentRegistry`.
- [x] Registro nativo de contenido, atlas de texturas, recetas, entidades y recursos de interfaz de mods.
- [x] Pruebas de contrato nuevas que protegen validación, orden de carga y rutas acotadas.
- [ ] Mejorar la biblioteca visual para mostrar autor, dependencias, compatibilidad y errores accionables.
- [ ] Confirmar selección de mods por mundo y compatibilidad simultánea con dos o más paquetes reales en Android.
- [ ] Cerrar la integración de audio, partículas, materiales y todos los controladores/modelos que aún falten.

### Auditoría adicional del renderer existente — fase 3
El renderer actual ya dispone de parte de la base visual; no equivale todavía a sombras dinámicas completas ni PBR:
- [x] Ciclo día/noche y luz ambiental hemisférica con tonos de cielo y suelo.
- [x] Niebla por distancia, ondas de agua, brillo especular limitado, emisión animada de lava y viento de hojas.
- [x] Opción de sombras de contacto para jugador y entidades, además de LOD y distancia de renderizado.
- [x] Pruebas de contrato nuevas para las rutas de iluminación y opciones GLES existentes.
- [ ] Sombras dinámicas del mundo, luz local propagada de antorchas/fuego y aproximación de iluminación indirecta.
- [ ] Materiales PBR completos, reflejos de agua y controles gráficos por niveles con fallback por GPU.
- [ ] Resolución dinámica y mediciones sostenidas en varios teléfonos ARM64.

### Corrección de la automatización Android
- [x] La prueba de pausa ya calcula el toque desde la posición guardada del grupo HUD móvil, en vez de asumir que el botón está pegado al borde de la ventana.
- [ ] Volver a ejecutar el smoke test completo para confirmar pausa, reanudación, guardado y reentrada.


---

## Nuevo programa — controles táctiles unificados y mejoras de juego (12-12-2026)

### Fase 1 — controles y estabilidad: implementación inicial enviada a CI
- [x] Crear una hoja de ruta nueva de tres fases para controles, jugabilidad/MFMod y renderer.
- [x] Reemplazar el D-pad RmlUi de cuatro direcciones por un joystick radial analógico con zona muerta 16 %, magnitud progresiva y diagonales.
- [x] Mantener el mismo puntero propietario durante el movimiento aunque el dedo salga del anillo visible.
- [x] Agrupar salto y agacharse en un único grupo configurable.
- [x] Añadir contrato analógico JNI para el HUD Android de recuperación.
- [x] Reemplazar el D-pad de recuperación por un joystick circular y conservar la barra rápida.
- [x] Actualizar pruebas estáticas para la nueva geometría y el despacho analógico.
- [ ] Completar pruebas de ciclo de vida para rotación, pérdida de foco, cancelación de Android y cambio de pantalla.
- [ ] Ejecutar y aprobar Python, Rust/C++, compilación Android y smoke test de instalación/entrada/acciones/pausa/reanudación/guardado/reentrada.
- [ ] Probar en un dispositivo físico y ajustar sensibilidad/ergonomía.

**Estado:** primera implementación del joystick analógico y de la ruta de recuperación realizada; no se declara completada hasta CI y pruebas de uso real.

### Fase 2 — jugabilidad y MFMod
- [ ] Biblioteca visual con autor, dependencias, compatibilidad, conflictos y errores accionables.
- [ ] Prueba Android con varios paquetes MFMod v3 activos en un mismo mundo.
- [ ] Completar modelos/rigs, animaciones, sonidos, partículas, materiales y UI declarativos.
- [ ] Mejorar minado, colocación, uso contextual, inventario, recetas y progresión.
- [ ] Mejorar navegación y comportamiento de criaturas, generación de biomas/estructuras y guardado/carga.
- [ ] Validar sincronización LAN y reconexión sin prometer persistencia que el protocolo aún no garantice.

### Fase 3 — renderer y rendimiento
- [ ] Sombras dinámicas del mundo y luces locales de antorchas/fuego/lava.
- [ ] Aproximación de iluminación indirecta, agua y transparencia ordenada.
- [ ] Materiales PBR selectivos y reflejos con fallback GLES.
- [ ] Resolución dinámica, perfiles gráficos reales y límites térmicos.
- [ ] Perfilar FPS p50/p95/p99, memoria y presupuestos CPU/GPU en ARM64.

### CI del nuevo trabajo
- Rama nueva: `feature/unified-touch-controls-three-phase`.
- Base de trabajo: commit validado por Python/Rust/C++ de la rama anterior; la ejecución #690 había fallado solamente en la interacción de pausa, por lo que sigue siendo un bloqueo pendiente.
- No hay APK final de esta revisión.

---

## Actualización vigente — 2026-12-13

### Cambio de controles solicitado
El joystick analógico queda descartado. La implementación actual de la rama vuelve a la cruceta clásica de cuatro botones: arriba, abajo, izquierda y derecha. Se admiten dos dedos simultáneos para diagonales; salto y agacharse siguen en el grupo de acciones. Cámara por deslizamiento derecho. La barra rápida conserva su aspecto.

- [x] Sustituir la zona circular de joystick por cuatro botones direccionales en RmlUi.
- [x] Sustituir el control de recuperación Android por la misma cruceta y los mismos IDs de acción.
- [x] Reutilizar el router de punteros del motor; mantener cada dirección hasta UP/CANCEL.
- [x] Normalizar diagonales y limpiar movimiento al pausar o perder foco.
- [x] Retirar el JNI de movimiento analógico y el ajuste de zona muerta.
- [ ] Ejecutar suite completa y compilar APK.
- [ ] Instalar, abrir y probar el HUD en emulador y dispositivo físico.

### Fase 2 — avance real de contenido y mods
La rama conserva e integra el runtime MFMod existente: validación Rust, integridad de paquetes, dependencias SemVer, conflictos, orden de carga determinista, registro de contenido y eventos declarativos. El juego ya contiene bloques, recetas, biomas, estructuras, entidades, inventario con durabilidad, supervivencia y combate.

- [x] Mantener el resolver Rust y el registro nativo existentes; no crear un gestor duplicado.
- [x] Mantener el soporte de niveles de luz declarados por bloques MFMod.
- [x] Ampliar el diagnóstico de la biblioteca para mostrar rango compatible de Minefade, dependencias, conflictos declarados y capacidades por paquete.
- [ ] Validar dos o más paquetes reales compatibles juntos en Android y en mundos separados.
- [ ] Completar mejoras de biblioteca visual, diagnóstico accionable, recursos de audio/partículas/materiales y comportamiento pendiente de criaturas.
- [ ] Ejecutar pruebas de regresión y smoke de guardado/carga con contenido modificado.

### Fase 3 — renderer e iluminación
- [x] Mantener iluminación hemisférica día/noche, niebla, Fresnel de agua, animación emisiva de lava, viento, LOD, culling y presupuestos de upload GPU.
- [x] Extender el ABI Rust/C++ de malla para transportar light_level por bloque y emissive por vértice.
- [x] Pasar el nivel de emisión de bloques vanilla y MFMod al greedy mesher Rust y a la ruta C++ de respaldo.
- [x] Añadir atributo GLES de emisión y suma de color emisivo en el fragment shader.
- [x] Añadir niveles de luz a calabaza iluminada y magma.
- [ ] Validar el nuevo ABI, shader y rendimiento en CI/ARM64.
- [ ] Implementar propagación de luz local a bloques vecinos, sombras dinámicas, resolución dinámica y materiales PBR; no están terminados en esta actualización.

### Verificación y entrega
La última ejecución conocida anterior fue 49060720978. Los commits posteriores han cambiado controles, ABI del renderer y pruebas; por tanto, hace falta una ejecución nueva. No hay APK nuevo validado ni se debe anunciar como instalable hasta superar compilación, firma, instalación y arranque.
