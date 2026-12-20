# MFMod v1: formato único de mods de Minefade

Estado de Minefade 1.1.5 build 56: un único runtime activo MFMod v1. Rust es la autoridad para validar manifiestos, archivos, límites, hashes, dependencias e instalación. Los archivos planos históricos y los paquetes MFMod v2/v3 son formatos de importación/migración, nunca cargadores activos.

## Decisión de arquitectura

- La extensión .mfmod identifica el paquete ZIP canónico MFMod v1.
- Solo un paquete v1 instalado en su carpeta de ID, con marcador .enabled en true y árbol validado por Rust, puede entrar en el runtime.
- Ningún loader nativo lee directamente archivos antiguos gameplay.mfmod.
- Los formatos antiguos se convierten durante la importación a MFMod v1. La migración preserva los ajustes y copia los datos históricos fuera de la carpeta activa.
- Los creadores deben publicar nuevas versiones de sus mods con el manifiesto y la API v1 y declarar el rango de motor compatible.
- No se ejecutan DEX, JAR, SO, APK, WASM, scripts ni código arbitrario.

## Estructura de paquete

    Example.mfmod
    ├── manifest.json
    ├── .enabled
    ├── data/
    │   ├── gameplay.json
    │   ├── blocks.json
    │   ├── items.json
    │   ├── recipes.json
    │   ├── entities.json
    │   ├── biomes.json
    │   ├── structures.json
    │   ├── events.json
    │   ├── loot.json
    │   └── progression.json
    ├── assets/
    │   ├── textures/
    │   ├── models/
    │   ├── animations/
    │   ├── sounds/
    │   ├── particles/
    │   └── ui/
    └── locales/

Carpetas y archivos opcionales. Cada archivo que se incluya debe aparecer una sola vez en el objeto files del manifiesto. El manifiesto no se indexa a sí mismo; .enabled es el único metadato de ejecución fuera de files.

## Manifiesto mínimo de referencia

    {
      "format": "MFMod",
      "format_version": 1,
      "id": "cristales",
      "name": "Cristales",
      "version": "1.0.0",
      "engine": { "min": "1.1.5", "max": "1.1.5" },
      "api": { "min": 1, "max": 1 },
      "scope": "world",
      "author": "Creador",
      "description": "Minerales y herramientas",
      "license": "MIT",
      "modules": [
        { "type": "data", "path": "data/" },
        { "type": "assets", "path": "assets/" }
      ],
      "dependencies": [],
      "conflicts": [],
      "load_after": [],
      "capabilities": ["blocks", "items", "gameplay"],
      "permissions": [],
      "files": {
        "data/gameplay.json": {
          "size": 65,
          "sha256": "HASH_SHA256_REAL_DEL_CONTENIDO"
        }
      }
    }

Reemplaza los valores de ejemplo por los valores reales. Cada entrada de files contiene size y SHA-256 del contenido exacto. Rust rechaza índices incompletos, recursos extra, archivos duplicados, tamaños o hashes incorrectos y rutas inseguras.

## Ajustes de gameplay canónicos

data/gameplay.json es un objeto JSON de valores numéricos. Solo admite estas claves:

- Spawn: spawn.sheep, spawn.cow, spawn.bird, spawn.pig, spawn.rabbit, spawn.zombie, spawn.skeleton.
- Jugador: player.speed, player.jump, player.crouch_speed.
- Entidades: entity.speed, entity.passive_speed, entity.hostile_speed, entity.flee_radius, entity.alert_radius, entity.spawn_radius.
- Mundo: world.day_speed, world.entity_cap, world.spawn_interval, world.spawn_distance, world.passive_cap.
- Drops y minería: drops.pickup_radius, drops.lifetime, drops.quantity, mining.speed.

Ejemplo:

    {
      "player.jump": 1.2,
      "mining.speed": 1.25,
      "world.spawn_interval": 90
    }

La capability gameplay debe declararse al incluir data/gameplay.json. Rust rechaza claves desconocidas, valores no numéricos, infinitos, rangos inválidos y más de 24 ajustes. El motor lee los valores después de que el registro nativo haya recibido la lista de carpetas MFMod v1 aprobadas por Rust.

## Migración de formatos anteriores

- Los archivos planos antiguos .mfmod se reconocen solo al importar o migrar una instalación previa.
- MFMod v2 y v3 se validan como formatos heredados y se convierten a v1.
- Los ajustes del payload antiguo gameplay.mfmod se convierten a data/gameplay.json.
- El conversor actualiza el manifiesto, el índice SHA-256, las capabilities y el marcador .enabled.
- El payload antiguo se guarda fuera de la carpeta activa tras una conversión correcta; si falla la escritura del manifiesto, se intenta restaurar el original.
- El runtime no lee esas copias de respaldo ni activa esos formatos directamente.

## Capacidades activas y pendientes

Las capabilities declaradas deben coincidir con los datos que el runtime realmente procesa. La declaración por sí sola no activa funciones no implementadas. Las capacidades de loot, progression, fluids, scripting, eventos de entidad o de UI siguen sin considerarse activas mientras el motor no tenga su correspondiente consumidor y pruebas.

## Límites y seguridad

- ZIP comprimido: 128 MiB.
- Total expandido: 256 MiB.
- Entradas: 4.096.
- Manifiesto: 256 KiB.
- Archivo individual: 32 MiB.
- Ratio de compresión: 200:1.
- Se rechazan rutas absolutas, traversal, backslash, colon, duplicados, symlinks, tipos de archivo no regulares y extensiones ejecutables.
- La instalación usa staging, validación, sincronización y rename transaccional.

## Actualización para creadores de mods

La API activa es MFMod v1. Los paquetes antiguos deben importarse y convertirse. Para evitar errores, el creador debe volver a empaquetar su mod con manifest.json v1, listar todos los recursos con size y SHA-256, declarar capabilities y dependencies correctas, usar data/gameplay.json para ajustes y fijar engine.min/engine.max a versiones que realmente haya probado.
