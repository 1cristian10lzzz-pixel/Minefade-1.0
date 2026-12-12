# Plan de mejora en tres fases — Minefade 1.0

Fecha: 2026-12-12
Base: Minefade 1.1.5
Rama de trabajo: `work/three-phase-upgrade`

Este plan amplía el motor existente de Minefade 1.0. No crea Minefade 2.0, no sustituye MFMod por otro gestor y no declara funciones listas solo porque aparezcan en un manifiesto.

## Fase 1 — Base segura, contratos y estabilidad (esta entrega)

Objetivo: dejar una base predecible para ampliar mods, shaders e iluminación sin romper partidas ni cargar perfiles manipulados.

### Alcance
- Auditar el funcionamiento real de MFMod y MFShader antes de ampliar capacidades.
- Mantener MFMod como sistema de mods único y conservar importadores de compatibilidad.
- Endurecer el ciclo de vida de los perfiles MFShader existentes: importación temporal, validación antes de activar, actualización atómica de un perfil que conserva el mismo ID y rechazo de rutas fuera del directorio privado.
- Volver a leer y validar el archivo en disco al activarlo; no confiar en una instantánea PackInfo que pudo quedar obsoleta.
- Añadir pruebas de contrato para límites, claves admitidas, validación al activar y actualización atómica.
- Documentar de forma explícita lo que el runtime soporta y lo que sigue reservado.

### Criterios de aceptación
- Suite Python completa aprobada.
- Pruebas Rust y C++ aprobadas.
- Compilación Android Release y verificación de paquete, versión y firma aprobadas.
- Smoke test de Android aprobado: instalación, inicio, entrada a mundo, pausa, reanudación, guardado y reentrada.
- Ninguna capacidad no implementada se presenta como disponible.
- La fase solo se marca completada cuando todos esos criterios pasan. El test de emulador no sustituye una prueba sostenida en un dispositivo ARM64 real.

## Fase 2 — Completar el gestor MFMod existente

Objetivo: que los mods aporten contenido jugable integrado, con dependencias y recursos coherentes.

### Trabajo
- Mantener un único flujo MFMod y un solo registro de contenido.
- Mejorar la biblioteca visual: importar, activar, desactivar, actualizar y quitar paquetes; mostrar versión, autor, dependencias, errores y compatibilidad.
- Resolver dependencias, conflictos y orden de carga de forma determinista; persistir el conjunto activo por mundo.
- Completar la integración runtime de bloques, objetos, recetas, entidades, biomas y estructuras; ampliar eventos declarativos de forma acotada.
- Completar el ciclo de vida de texturas, modelos, animaciones y controladores, incluyendo UV, materiales y referencias cruzadas.
- Integrar audio, partículas e interfaces de mods con validación de formatos y límites de memoria.
- Añadir pruebas de compatibilidad entre varios mods y pruebas de importación/exportación Android.
- Conservar formatos históricos mediante migración; nunca ejecutar código nativo, DEX, JAR ni scripts arbitrarios de paquetes.

### Criterios de aceptación
- Paquetes de ejemplo propios cubren cada categoría soportada.
- Dos o más mods cooperan sin sobrescrituras silenciosas.
- Errores y dependencias se explican en la interfaz.
- Guardar, cerrar y reabrir un mundo conserva su selección de mods.
- Pruebas automáticas y smoke test Android aprobados.

## Fase 3 — Shaders, iluminación y rendimiento gráfico

Objetivo: mejorar la fidelidad visual en móviles manteniendo una ruta de renderizado escalable.

### Trabajo
- Extender el perfil MFShader existente con perfiles Bajo, Medio, Alto, Ultra y Personalizado; no introducir un segundo gestor.
- Separar calidad de sombras, agua, niebla, cielo, partículas, resolución y distancia de renderizado.
- Diseñar un pipeline de materiales con mapas base, normales, rugosidad y emisión cuando la ruta GLES y el presupuesto de memoria lo permitan.
- Implementar sombras dinámicas del sol con cascadas/distancia adaptativa y fallback para GPU de gama baja.
- Mejorar iluminación de bloques y fuentes locales: antorchas, lava, fuego y emisivos; añadir propagación o aproximación de luz indirecta sin recalcular todo el mundo cada frame.
- Añadir ciclo día/noche, niebla atmosférica, agua con reflejos/ondas y luz bajo el agua.
- Incorporar resolución dinámica y escalado de efectos según FPS, temperatura y memoria.
- Validar shader programs, uniforms, GLES y límites de GPU antes de aceptar paquetes con código GLSL. No ejecutar GLSL arbitrario en la primera versión.
- Medir frametime p50/p95/p99, CPU, GPU, memoria y temperatura en hardware ARM64 representativo.

### Criterios de aceptación
- Cada nivel gráfico tiene un presupuesto explícito de GPU/memoria.
- Las GPU incompatibles reciben fallback seguro, sin pantalla negra.
- Pruebas de regresión visual y de recursos GLES aprobadas.
- Medición sostenida en dispositivos ARM64 de distintas capacidades; no basta el emulador.
- Las opciones gráficas se guardan y restauran correctamente.

## Reglas de trabajo para las tres fases
- Trabajar exclusivamente sobre el repositorio Minefade 1.0 y su rama de mantenimiento.
- No duplicar gestores ni formatos existentes.
- Cada cambio debe incluir pruebas y una entrada en el changelog.
- No marcar una fase ni una función como terminada antes de superar sus criterios.
- No redistribuir recursos de terceros sin autorización verificable.
- No declarar un APK final hasta descargarlo y verificar firma, paquete, versión, checksum e instalación.


## Auditoría del punto de partida (12-12-2026)
La fase 2 y la fase 3 no parten de cero. El código existente ya incorpora:
- MFMod: paquetes v1/v3, integridad, validación declarativa Rust, dependencias SemVer, conflictos, orden determinista y registro nativo de contenido.
- Renderer: luz hemisférica día/noche, niebla, ondas y brillo de agua, emisión animada de lava, viento de hojas, sombras de contacto, LOD y distancia configurable.

Estas capacidades se consideran base existente y quedan protegidas por pruebas de regresión. No se confunden con los objetivos pendientes: biblioteca visual avanzada y pruebas multi-mod en Android; sombras dinámicas del mundo, iluminación local propagada, materiales PBR, reflejos y resolución dinámica.
