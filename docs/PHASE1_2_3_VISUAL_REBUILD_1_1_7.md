# Minefade 1.1.7 — cierre de fases 1, 2 y 3 y renovación visual

**Repositorio:** `1cristian10lzzz-pixel/Minefade-1.0`  
**Rama:** `work/minefade-1.1.7-phases1-3-2026-12-23`  
**Base pública:** Minefade 1.1.5 · Android `versionCode 53`  
**Candidata:** Minefade 1.1.7 · Android `versionCode 56`

## Cambios incorporados en esta revisión

- RmlUi: fallback de hit-testing geométrico para controles registrados cuando el DOM devuelve un contenedor decorativo; conserva captura de puntero y validación de liberación.
- Jugador: modelo Adventurer V2 reconstruido como malla articulada; conserva pose Rust V2, pivotes, armaduras equipadas, armas, espada enfundada y cosméticos.
- Texturas e iconos: generador de atlas Minefade V2, con bevel, sombreado ambiental, microvariación determinista, contornos de iconos y texturas de mineral/material. No usa el paquete externo antiguo de iconos.
- Renderer/streaming: pool persistente de dos workers compartido por generación y meshing; las tareas de generación siguen encoladas por prioridad de cámara y las mallas solo se publican si las revisiones de origen y vecinos coinciden.
- Terreno: generación V8 incorpora acuíferos y bolsas profundas de lava en cavidades. Los generadores V1–V7 no cambian.
- CI: artefacto separado para inspeccionar el atlas regenerado; ZIP Release solo se finaliza después de la validación Android.

## Límites aún sujetos a pruebas

- La caché conserva seis rangos contiguos de geometría opaca y sustituye solo la sección vertical afectada; las caras parciales y transparentes se actualizan de forma segura. El perfilado ARM sigue pendiente.
- La validación de reanudar desde pausa falló en el último emulador; la nueva corrección táctil debe superar ese recorrido antes de declarar fase 1.
- Se requiere perfilado sostenido en dispositivos ARM Mali/Adreno para afirmar mejoras reales de FPS, calor y memoria.
- La renovación del atlas y del jugador necesita inspección visual en el APK y pruebas de todos los iconos/IDs.
- No se ha retirado el código histórico de mods v2/v3; no se añade compatibilidad nueva. MFMod v1 sigue siendo el contrato canónico y la limpieza completa está reservada a su fase dedicada.

## Criterios de entrega

1. Pruebas Python, Rust y C++ completas.
2. Compilación Release ARM64/ARMv7 y firma de producción verificadas.
3. Instalación en emulador: inicio, crear/abrir mundo, controles, pausa, reanudar, guardar, salir y reabrir.
4. Verificación del ZIP, SHA-256, versión 1.1.7 / code 56 y ausencia de `debuggable=true`.
5. Comparación del árbol y catálogo para asegurar que no desaparecieron IDs, recursos ni formatos MFVOX anteriores.
