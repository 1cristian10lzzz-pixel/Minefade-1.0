# Archivo de ajustes MFMod de texto — formato heredado de importación

**Importante:** este documento describe el antiguo archivo de texto clave=valor, no el paquete moderno. El formato que se debe crear y distribuir ahora es un ZIP .mfmod con manifest.json, format = "MFMod" y format_version = 1. Consulta docs/MFMOD_V1_SPEC.md.

El antiguo archivo de texto puede seguir importándose por compatibilidad. Minefade lo convierte al paquete canónico cuando corresponda; no es un segundo runtime ni debe usarse para crear nuevos formatos de paquete.

## Sintaxis antigua

Texto UTF-8 con una propiedad clave=valor por línea. Las líneas que empiezan por # son comentarios. El lector acepta una lista cerrada de campos y rechaza claves desconocidas o repetidas. El archivo no ejecuta código.

## Metadatos antiguos

| Clave | Valores |
|---|---|
| id | Identificador estable en minúsculas, números, _, . o - |
| name | Nombre visible, hasta 96 caracteres |
| version | Versión antigua del formato: 1 o 1.0 |
| enabled | Activación antigua; al migrar, el estado real del paquete pasa a .enabled |
| description | Texto opcional, hasta 512 caracteres |

## Ajustes heredados que el motor conserva

| Clave | Tipo | Rango | Efecto |
|---|---:|---:|---|
| spawn.sheep, spawn.cow, spawn.bird, spawn.pig | entero | 0–24 | Apariciones adicionales por especie, sujetas a los topes del motor |
| spawn.rabbit | entero | 0–24 | Apariciones adicionales de conejos |
| spawn.zombie, spawn.skeleton | entero | 0–24 | Apariciones adicionales de enemigos |
| player.speed | decimal | 0.5–2.0 | Velocidad general del jugador |
| player.jump | decimal | 0.75–1.5 | Fuerza de salto |
| player.crouch_speed | decimal | 0.25–1.0 | Velocidad relativa agachado |
| entity.speed | decimal | 0.5–2.0 | Multiplicador general de criaturas |
| entity.passive_speed | decimal | 0.5–2.0 | Velocidad de criaturas pasivas |
| entity.hostile_speed | decimal | 0.5–2.0 | Velocidad de enemigos |
| entity.flee_radius | decimal | 2–16 | Radio de huida de criaturas pasivas |
| entity.alert_radius | decimal | 4–32 | Radio de alerta de enemigos |
| entity.spawn_radius | decimal | 1–8 | Separación radial de criaturas al aparecer |
| world.day_speed | decimal | 0.25–4.0 | Ritmo del ciclo día/noche |
| world.entity_cap | entero | 8–128 | Límite general de entidades |
| world.spawn_interval | decimal, segundos | 30–900 | Intervalo de aparición ambiental |
| world.spawn_distance | decimal | 8–48 | Distancia de aparición ambiental |
| world.passive_cap | entero | 1–64 | Tope de criaturas pasivas ambientales |
| drops.pickup_radius | decimal | 0.8–4.0 | Radio de recogida de objetos |
| drops.lifetime | decimal, segundos | 30–900 | Duración de objetos abandonados |
| drops.quantity | entero | 1–4 | Cantidad de drop de bloque |
| mining.speed | decimal | 0.5–3.0 | Multiplicador de velocidad de minería |

Los límites combinados de aparición también se aplican en el motor; un valor individual válido no puede superar los topes globales.

## Seguridad y migración

- Tamaño de texto hasta 32 KiB y 128 líneas.
- Valores numéricos finitos dentro del rango.
- No se ejecutan Lua, JavaScript, Java, JNI, C++, bibliotecas nativas ni comandos.
- La importación conserva los ajustes permitidos y los envuelve en el paquete canónico MFMod v1.
- Una vez instalado, la activación se controla con el marcador .enabled y no con el campo enabled antiguo.
- El paquete nuevo debe tener un manifiesto con hashes; cualquier modificación posterior debe actualizarse a través del gestor de mods para mantener integridad.

No se recomienda editar manualmente el payload antiguo dentro de un paquete instalado. Utiliza el creador canónico tools/mfmod.py o el gestor de Minefade.
