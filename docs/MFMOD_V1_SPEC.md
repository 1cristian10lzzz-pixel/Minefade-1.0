# MFMod v1 — formato único de mods de Minefade 1.0

**Línea del juego revisada:** Minefade 1.0.2 (versionCode 40).  
**Formato único de paquetes nuevos:** MFMod v1.  
**API de mods:** 1.  
**Estado del trabajo de consolidación:** cambios propuestos en la rama feature/mfmod-single-runtime-1.0.2; pendientes de CI, compilación Android y pruebas en dispositivos.

## 1. Decisión de arquitectura

Minefade mantiene una sola línea de juego 1.0.x y un solo formato de paquete de mods instalado:

- Archivo nuevo: ZIP con extensión .mfmod.
- Manifiesto obligatorio: manifest.json.
- Identificación: format = "MFMod" y format_version = 1.
- Contrato del runtime: api.min/api.max, actualmente API 1.
- Validador e instalador de estructura e integridad: Rust.
- Android/Java: selección del archivo, importación y conversión de formatos antiguos.
- C++: carga del contenido del paquete MFMod v1 verificado.
- El marcador .enabled es la única fuente de verdad para activar o desactivar un paquete canónico.

No se crean MFMod v2, MFMod v3 ni otros formatos para las nuevas descargas. Tampoco se necesita una versión diferente de Minefade por cada capacidad del sistema de mods.

### Compatibilidad heredada

El importador mantiene las entradas históricas para no dejar atrás los mods existentes:

| Entrada que se puede importar | Tratamiento |
|---|---|
| Archivo .mfmod antiguo de texto clave=valor | Se lee como configuración antigua y se convierte a una carpeta MFMod v1. |
| Archivo .mfmod2 | Se valida y se convierte a MFMod v1. |
| Archivo .mfmod3 | Se valida y se convierte a MFMod v1. |
| Archivo .mfmod nuevo ZIP | Se valida e instala directamente como MFMod v1. |

Los formatos antiguos son formatos de entrada, no formatos que el motor mantenga cargados. Después de la conversión, el runtime nativo solo debe consumir MFMod v1. Una extensión antigua no debe convertirse en un segundo cargador.

La conversión está condicionada por la compatibilidad real: el importador comprueba el rango de Minefade que declara el paquete antiguo. Si un paquete exige 2.2.x, 2.4.x u otra versión que excluya Minefade 1.0.2, se rechaza; no se debe cambiar el rango a la fuerza ni asumir que sus datos son compatibles.

## 2. Estructura de un paquete

Ejemplo de organización:

    Cristales.mfmod
    ├── manifest.json
    ├── data/
    │   ├── gameplay.mfmod       (solo ajustes antiguos compatibles, opcional)
    │   ├── blocks.json
    │   ├── items.json
    │   ├── recipes.json
    │   ├── entities.json
    │   ├── biomes.json
    │   ├── structures.json
    │   ├── events.json
    │   ├── sounds.json
    │   └── ui.json              (se valida; no todas sus acciones se ejecutan)
    ├── assets/
    │   ├── textures/
    │   ├── models/
    │   ├── sounds/
    │   └── ui/

Cada archivo incluido debe estar registrado exactamente una vez en manifest.files, con su tamaño real y su SHA-256. manifest.json no se incluye a sí mismo en esa tabla.

## 3. Manifiesto canónico

Ejemplo estructural; el creador genera automáticamente los tamaños y hashes reales:

    {
      "format": "MFMod",
      "format_version": 1,
      "id": "cristales",
      "name": "Cristales",
      "version": "1.0.0",
      "engine": {
        "min": "1.0.0",
        "max": "1.0.99"
      },
      "api": {
        "min": 1,
        "max": 1
      },
      "scope": "world",
      "author": "Creador",
      "description": "Bloques y objetos de cristal",
      "license": "MIT",
      "modules": [
        { "type": "data", "path": "data/" },
        { "type": "assets", "path": "assets/" }
      ],
      "dependencies": [],
      "conflicts": [],
      "load_after": [],
      "capabilities": [
        "blocks",
        "items",
        "recipes",
        "textures"
      ],
      "permissions": [],
      "files": {
        "data/blocks.json": {
          "size": 1,
          "sha256": "HASH_SHA256_REAL"
        },
        "data/items.json": {
          "size": 1,
          "sha256": "HASH_SHA256_REAL"
        },
        "assets/textures/crystal.rgba": {
          "size": 1024,
          "sha256": "HASH_SHA256_REAL"
        }
      }
    }

Los valores size = 1 y HASH_SHA256_REAL son marcadores explicativos, no valores que se puedan usar para instalar. El creador de paquetes debe calcular los valores auténticos.

### Versiones sin duplicar el juego

Son tres conceptos distintos:

1. Minefade: la aplicación continúa dentro de la línea 1.0.x; su versionCode aumenta de forma monotónica cuando se publica una compilación.
2. MFMod format_version: identifica la estructura del contenedor; se mantiene en 1 mientras el contrato del paquete sea compatible.
3. MFMod API: identifica las funciones disponibles para el mod; permanece en 1 mientras las llamadas y los datos sigan siendo compatibles.

La versión SemVer del propio mod (manifest.version) la elige su creador. No obliga a crear una versión nueva del juego ni un nuevo formato de paquete. Los rangos engine y api se deben declarar honestamente y no se deben ampliar sin pruebas.

## 4. Contenido conectado actualmente al motor

Las siguientes son capacidades presentes en la ruta de ejecución actual. Los límites concretos se validan en los parsers de contenido; estos valores son máximos por paquete donde se indica.

### Bloques

- data/blocks.json: hasta 256 definiciones.
- IDs con namespace del mod, por ejemplo cristales:crystal_ore.
- Propiedades: nombre, dureza, herramienta preferida, límite de stack, luz, transparencia, colisión y drops.
- Formas admitidas: cube, slab, stairs, cross_plant, thin, pane, fence, door y trapdoor.
- Las texturas de bloque que consume el atlas son archivos RGBA 16x16 sin comprimir: 1024 bytes.
- Un bloque puede definir hasta cuatro resultados de drop, con mínimo, máximo y probabilidad.

### Objetos, herramientas, armas y armaduras

- data/items.json: hasta 256 definiciones.
- Tipos registrados: item, weapon, tool y armor.
- Iconos RGBA 16x16.
- Armas/herramientas: daño y durabilidad; armaduras: ranura y protección.
- En la implementación actual los objetos se registran en el registro de bloques/definiciones del motor; no constituyen todavía un sistema totalmente independiente.
- Un item personalizado no se convierte automáticamente en alimento ni gana cualquier acción de uso. Por ejemplo, la lógica de comer no acepta cualquier item modificado.

### Recetas

- data/recipes.json: hasta 512 recetas.
- Hasta nueve ingredientes por receta.
- Estaciones contempladas: inventory, crafting_table, furnace, anvil y stonecutter.
- Se comprueba que los IDs de salida e ingredientes existan.

### Entidades

- data/entities.json: hasta 128 definiciones.
- Modelo .mfmodel, textura RGBA y propiedades básicas: salud, daño, anchura, altura, altura de ojos, hostilidad y cantidad de aparición.
- Los clips/tracks que estén integrados dentro del modelo .mfmodel pueden ser interpretados por el pipeline de modelos.
- No se debe prometer que archivos JSON externos de animación o controller se carguen como un runtime completo hasta tener un loader y pruebas específicas.
- Añadir la definición visual no crea por sí sola una IA nueva ni una especie con comportamiento complejo.

### Biomas y estructuras

- data/biomes.json: hasta 64 definiciones. La integración actual permite elegir bloques de superficie y relleno usando rangos de temperatura y humedad; no implementa un ecosistema completo, lluvia ni toda la vegetación de un bioma nuevo.
- data/structures.json: hasta 64 estructuras, con un máximo de 4096 bloques por estructura. La colocación se basa en la semilla y las coordenadas de chunks para mantener resultados deterministas. Las estructuras deben respetar los límites del formato y no deben depender de escribir fuera de su área permitida.

### Eventos declarativos

data/events.json admite hasta 128 reglas. En esta implementación el único evento ejecutable es block.break y la única acción es drop_item. Cada regla admite de una a ocho acciones; count está limitado a 1–16 y chance a 0–1. Esto no es scripting y no habilita callbacks arbitrarios.

### Sonidos

- data/sounds.json puede reemplazar eventos de sonido admitidos por el motor.
- Los recursos compatibles son WAV u OGG en assets/.
- Volumen configurable de 0 a 2.
- Hay un límite global de 32 sobrescrituras.
- La activación se consulta con el mismo manifest MFMod v1 y marcador .enabled que el resto del paquete.

### Interfaces RML

- Los archivos RML se descubren en assets/ui/ de paquetes activos.
- Solo se abren documentos que estén dentro de la raíz canónica del mod.
- Cada paquete puede aportar hasta 32 documentos y el runtime limita el total global a 128.
- Cada RML/RCSS está limitado a 512 KiB. Las fuentes TTF/OTF están limitadas a 8 MiB y las texturas RGBA a 1024 bytes.
- Un documento personalizado necesita el control con id="minefade-close" para volver al juego.
- Las interfaces de mods se abren desde Pausa → Interfaces de mods.
- La interfaz puede leer los recursos permitidos dentro de su propio paquete. No obtiene acceso general al sistema de archivos, a la red, a JNI ni a OpenGL.

## 5. Capacidades que aún no están implementadas como sistemas de juego

No marcar una capability en el manifiesto no hace que aparezca un sistema. Las capacidades declaradas como loot, progression, fluids o particles no deben anunciarse como funcionales en el juego hasta que exista código runtime y pruebas integradas. Tampoco hay un motor general de scripts Lua, JavaScript, Java, DEX/JAR, C++, bibliotecas .so o WASM.

El campo data/ui.json puede ser validado, pero no debe interpretarse como una API general para conectar cualquier botón RML con cualquier acción del juego. En el runtime actual solo existen acciones de integración concretas; el resto requiere desarrollo.

## 6. Instalación, validación y seguridad

La ruta esperada es:

1. Android recibe el archivo mediante el selector de documentos.
2. Rust valida ZIP, manifiesto, rutas, duplicados, límites, tipos ejecutables, dependencias y SHA-256.
3. Rust instala dentro de un área temporal privada y confirma con rename, evitando dejar medio paquete si falla.
4. El paquete queda desactivado con .enabled = false.
5. Cuando el usuario lo activa, Android escribe .enabled = true.
6. Antes de que C++ consuma el paquete, se vuelve a verificar la integridad instalada y el formato MFMod v1.
7. El juego registra contenido en el orden de dependencias, antes de utilizarlo en el mundo.

Límites por recurso dentro de los topes globales:

| Tipo | Límite |
|---|---:|
| JSON | 1 MiB |
| RML / RCSS | 512 KiB |
| Modelos MFModel y fuentes TTF/OTF | 8 MiB |
| WAV / OGG | 4 MiB |
| RGBA / PNG / WebP | 2 MiB |
| gameplay.mfmod plano empaquetado | 32 KiB |

Límites del paquete canónico:

| Recurso | Límite |
|---|---:|
| ZIP comprimido | 128 MiB |
| Total expandido | 256 MiB |
| Entradas ZIP | 4096 |
| manifest.json | 256 KiB |
| Archivo individual | 32 MiB |
| Ratio de compresión | 200:1 |

Se rechazan rutas absolutas, traversal, rutas ambiguas, duplicados, symlinks, archivos no declarados, hashes no coincidentes y ejecutables. No se debe añadir ejecución de código al sistema de mods. Para ampliar lógica se debe preferir una API declarativa validada por el motor.

## 7. Mundos y compatibilidad de contenido

- Cada mod debe conservar un ID estable y namespace propio.
- Los mods declaran dependencias, conflictos y orden de carga.
- La resolución usa SemVer y debe ser determinista.
- Los mundos con mods deben conservar el conjunto requerido por ID, versión y hash. El archivo de huella/lock del mundo evita que una actualización cambie silenciosamente los datos que el mundo esperaba.
- Antes de quitar o actualizar un mod usado por un mundo, se debe advertir al jugador y conservar los datos desconocidos; nunca reemplazar bloques desconocidos por aire silenciosamente.
- En multijugador, host y cliente deben comparar la huella de los mods antes de entrar.

## 8. Cambios futuros sin crear formatos nuevos

Las mejoras deben añadirse a MFMod v1 mediante nuevos tipos de datos o acciones declarativas compatibles, por ejemplo:

- Más eventos tipados: item.use, block.place, entity.spawn y crafting, cada uno con contexto y operaciones limitadas.
- Componentes de item y entidades que el motor realmente consuma.
- Operaciones pequeñas de UI para cambiar textos, estilos, visibilidad o imágenes sin sustituir una pantalla completa.
- Registro de traducciones con un loader real.
- Herramienta de creación/validación/preview dentro del juego.

Solo sería necesario cambiar api.min/api.max si se rompe el contrato de forma incompatible. Incluso entonces, no significa crear otra versión de Minefade ni mantener dos runtimes simultáneos. Se mantiene un runtime y, durante la migración, un adaptador temporal.

