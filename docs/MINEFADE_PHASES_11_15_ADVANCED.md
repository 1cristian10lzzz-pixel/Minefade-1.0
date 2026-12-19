# Minefade 1.0 — cinco fases avanzadas nuevas (11–15)

**Estado:** propuesta técnica y criterios de aceptación. No son fases terminadas ni sustituyen las fases 1–10. La implementación debe seguirse sobre Minefade 1.0, manteniendo IDs, partidas guardadas, controles, mods y funciones existentes.

## Principios que no se pueden romper

1. No renumerar los 414 IDs existentes ni reutilizar IDs eliminados.
2. Mantener compatibilidad de los formatos de mundo MFVOX001/002/003 y conservar las asignaciones de IDs de mods guardadas.
3. Mantener GLES 3.0 como ruta de renderizado disponible mientras no exista una alternativa Vulkan que demuestre una mejora real en los dispositivos objetivo.
4. Medir antes y después por escena y por dispositivo. No atribuir una caída de FPS al minimapa, a la GPU o a los chunks sin una traza que lo confirme.
5. Los cambios de Rust deben ir a simulación, lógica y datos deterministas; la gestión del contexto GLES y las llamadas a RmlUi deben permanecer en el hilo gráfico.

## Fase 11 — Pipeline de recursos y texturas 2.0

**Objetivo:** que cada bloque y objeto tenga una representación propia, reconocible y correcta en el mundo, inventario, mano, recetas, avisos y modelos de objetos soltados.

Trabajo:
- Separar explícitamente los recursos de terreno y los sprites de objetos en dos catálogos lógicos. Cada clave de objeto debe resolver a una imagen concreta y no depender de que exista una cara lateral de bloque.
- Mantener nombres canónicos por ID y permitir variantes de textura sin cambiar el ID de mundo.
- Crear validación automática para rutas inexistentes, sprites vacíos, celdas opacas blancas accidentales, alfa incorrecta, atlas fuera de límites y referencias duplicadas.
- Generar padding alrededor de cada tile para evitar bleeding; calcular mipmaps solo cuando estén habilitados y probarlos con pixel-art de 16×16.
- Usar una textura de error visible y etiquetada si falta un recurso; nunca dibujar un cuadrado blanco silencioso.
- Auditar individualmente los 342 bloques y 72 objetos del catálogo actual, además de recursos que agreguen los mods.
- Corregir hierba con una tapa verde irregular y laterales de tierra con una transición de césped; mejorar roca, adoquín, arena, grava, madera, corteza, hojas y minerales con patrones de material coherentes.
- Mantener los dibujos originales de Minefade; los paquetes de referencia sirven para estudiar nomenclatura, atlas, padding y variantes, no para copiar recursos protegidos.

**Aceptación:** todos los IDs visibles tienen un sprite verificable; cero iconos de error blancos; todos los iconos de inventario/recetas/objetivo/recogida corresponden al ID correcto; comparación visual de atlas y capturas golden; catálogo y hash reproducibles.

## Fase 12 — Renderer móvil 2.1 y control de coste GPU

**Objetivo:** reducir el trabajo enviado a la GPU sin introducir caras fantasma ni agujeros.

Trabajo:
- Conservar snapshots inmutables de secciones 16×16×16 y colas de trabajo acotadas con deduplicación por sección.
- Separar construcción de malla, preparación de buffers y subida a GPU; cancelar trabajos obsoletos y limitar las subidas por frame.
- Clasificar opacos, recortados y transparentes; ordenar transparencia por una estrategia medida y evitar mezclarla con el pase opaco.
- Aplicar face-culling por tipo de forma y compatibilidad entre caras completas/parciales; añadir casos de borde entre cubos, losas, escaleras, paneles, vallas y fluidos.
- Consolidar draw calls por material y sección, usar índices compactos y evitar reconstruir mallas sin cambios.
- Medir overdraw, coste de shaders, triángulos, draw calls y tiempo GPU por escena.
- No habilitar occlusion culling ni reducir distancia visual sin una prueba que demuestre que no crea huecos.

**Aceptación:** ninguna cara fantasma en pruebas de rotura/colocación; sin agujeros en geometría parcial; presupuesto de subida GPU limitado; comparación de frame-time y draw calls contra la línea base en los mismos dispositivos.

## Fase 13 — Streaming de mundo, RAM y carga predictiva

**Objetivo:** explorar sin tirones y evitar que la memoria crezca indefinidamente.

Trabajo:
- Crear presupuesto de memoria por chunks, mallas GPU, entidades, texturas y UI.
- Introducir caché LRU de chunks descargables solo después de confirmar su persistencia en disco.
- Precargar chunks según movimiento y dirección de cámara, con cancelación al cambiar de dirección o detenerse.
- Evitar asignaciones temporales grandes en cada frame; reutilizar buffers y arenas por trabajador.
- Limitar entidades y partículas activas por distancia y visibilidad sin interrumpir IA esencial.
- Medir picos de memoria, GC de Java si queda código de plataforma, pausas, lecturas y escrituras.

**Aceptación:** exploración circular larga sin crecimiento de RAM no acotado; nunca se elimina un chunk no guardado; reiniciar la app recupera la misma partida; generación no bloquea el hilo de renderizado.

## Fase 14 — Rendimiento adaptativo, energía y temperatura

**Objetivo:** sostener el rendimiento en móviles modestos y evitar bajadas por calor.

Trabajo:
- Añadir frame pacing y objetivos de 30/60 FPS según perfil de dispositivo.
- Implementar escalado dinámico de resolución para el mundo 3D sin reducir la resolución de la UI.
- Ajustar por separado distancia de renderizado, sombras, partículas, animaciones y efectos.
- Integrar ADPF de forma gradual: leer estado térmico y señales de rendimiento; reducir primero los efectos de mayor coste medido; permitir desactivar la adaptación automática.
- Respetar batería, modo de ahorro y límites térmicos; nunca bloquear frecuencia ni forzar rendimiento máximo.
- Probar sesiones largas de al menos 15 minutos para observar throttling y frame-time sostenido.

**Aceptación:** las transiciones de calidad no parpadean ni alteran la jugabilidad; temperatura y consumo no empeoran frente a la línea base; el usuario controla la adaptación; los objetivos de frame-time se documentan por categoría de dispositivo.

## Fase 15 — Laboratorio de regresión y publicación segura

**Objetivo:** impedir que una mejora visual rompa el juego o una actualización destruya contenido anterior.

Trabajo:
- Crear escenas de prueba reproducibles: mundo nuevo, mundo guardado, cueva, bosque, agua, lava, construcción rápida, minería intensiva, combate, inventario y pausa.
- Automatizar pruebas de IDs, drops, inventario, recetas, guardado, migración, HUD, mods, LAN, rotura/colocación y restauración de contexto GL.
- Capturar imágenes de referencia para menú, inventario, barra rápida, objetos en mano, bloques y texturas.
- Ejecutar Android Emulator smoke tests y pruebas físicas en al menos un dispositivo de gama baja, media y alta, con ARM64 y ARMv7 cuando corresponda.
- Conservar diagnósticos Perfetto, dumpsys meminfo, logcat y métricas de frame-time para cada ejecución.
- Verificar package ID, versionCode, firma, certificado de actualización y SHA-256. No reemplazar la clave de firma de una instalación existente.
- Entregar APK de validación después de pasar CI; reservar el APK Release firmado para la rama de publicación con la clave persistente correcta.

**Aceptación:** todos los tests obligatorios pasan; el APK instala sobre la versión anterior, abre, carga una partida anterior, guarda y vuelve a cargar sin pérdida; firma y hash verificados; artefacto disponible y enlazado al commit exacto.

## Orden y dependencias

Fase 11 debe preceder a la auditoría visual final de fase 12. Fase 12 y 13 pueden avanzar en paralelo después de definir métricas comunes. Fase 14 depende de los perfiles de coste de fases 12–13. Fase 15 acompaña todas las fases y se convierte en puerta de publicación.

## Referencias técnicas consultadas

- Android Developers, [Analyze and optimize game performance](https://developer.android.com/games/optimize/gameperformance): medir escenas y distinguir CPU-bound de GPU-bound antes de modificar el motor.
- Android Developers, [CPU and GPU optimization tips](https://developer.android.com/games/optimize/optimization-tips): reducir pases innecesarios, draw calls, geometría y overdraw después de perfilar.
- Android Developers, [ADPF best practices](https://developer.android.com/games/optimize/adpf/best-practices-adpf): adaptar calidad mediante datos térmicos y cambios granulares.
- Mojang, [Bedrock samples terrain texture atlas](https://github.com/Mojang/bedrock-samples/blob/main/resource_pack/textures/terrain_texture.json) y [item texture atlas schema](https://github.com/Mojang/bedrock-schemas/blob/main/types/rp/textures/ItemTexture.d.ts): nomenclatura explícita, mapas de textura, padding y variantes.
- CaffeineMC Sodium, [block face culling option](https://github.com/CaffeineMC/sodium): referencia de la reducción temprana de caras que no deben enviarse al renderizado.

Las técnicas anteriores son referencias para adaptar y validar en el motor propio de Minefade; no son una garantía de aumento de FPS por sí mismas.
