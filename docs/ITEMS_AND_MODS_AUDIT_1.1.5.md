# Auditoría técnica: objetos, equipo y mods de Minefade 1.1.5

**Base:** rama `work/three-phase-upgrade` del repositorio Minefade 1.0.  
**Alcance:** inspección estática del catálogo, registro C++, runtime de inventario/equipo, generador de recursos, formato MFMod v3, cargador C++ y validadores Rust/Python. No sustituye pruebas en dispositivo.

## 1. Resumen ejecutivo

Minefade ya dispone de una base de contenido considerable, pero necesita separar mejor identidad, definición y estado de cada objeto antes de ampliar el catálogo sin crear incompatibilidades.

Hallazgos principales:

1. El catálogo contiene **414 entradas: 342 bloques y 72 objetos no colocables**.
2. Los 72 objetos son: 63 herramientas/piezas de armadura (7 materiales × 9 piezas) y 9 materiales/componentes (palo, 3 lingotes, 3 minerales en bruto, esmeralda y diamante).
3. Los materiales con progresión integrada son madera, piedra, cobre, hierro, oro, diamante y esmeralda. No hay todavía conjuntos completos para carbón, amatista, cuarzo ni netherita.
4. Los objetos y bloques comparten `BlockId` y `BlockDefinition`. Es una compatibilidad útil, pero mezcla responsabilidades: dureza/colisión/luz del bloque y daño/durabilidad/protección del objeto.
5. Las herramientas integradas dependen parcialmente de reglas por nombre para durabilidad y daño. Las armaduras integradas no llevan protección específica en sus definiciones generadas; el daño recibido utiliza una reducción de respaldo por número de piezas. Los objetos de mods sí pueden declarar daño, durabilidad, ranura y protección.
6. MFMod v3 ya contempla bloques, objetos, recetas, entidades, biomas, estructuras, recursos, sonidos e interfaces. La importación está limitada a contenido declarativo: no ejecuta bibliotecas nativas ni scripts arbitrarios.
7. El cargador C++ de texturas exige actualmente RGBA sin comprimir de 16×16 (1024 bytes), aunque el creador/validador Python permite incluir PNG y WebP. Esa diferencia debe resolverse para que un paquete no sea aceptado por una herramienta y rechazado al activarse.
8. La existencia de un lector de recetas de mods no demuestra que toda la fabricación del juego utilice esas recetas: `Engine::CraftRecipe` todavía contiene lógica de recetas incorporada directamente. Debe completarse y probarse la integración de extremo a extremo.

**Decisión:** conservar el motor nativo C++20/OpenGL ES + Rust + Android. No migrar a Godot ni reemplazar el motor. Primero se estabilizarán las definiciones y los datos persistentes; después se ampliarán los objetos y las capacidades de mods.

## 2. Inventario real del contenido

### 2.1 Catálogo base

Fuente principal: `app/src/main/assets/data/minefade_block_catalog.json`, generado por `tools/generate_block_catalog.py`.

| Tipo | Cantidad | Observación |
|---|---:|---|
| Bloques | 342 | Incluye terreno, construcción, mecanismos, plantas, líquidos y bloques especiales. |
| Objetos | 72 | Entradas no colocables con forma `None`. |
| Total | 414 | IDs heredados consecutivos; el catálogo también genera tres índices de atlas por entrada. |

Los 63 objetos de progresión actuales se distribuyen así:

| Material | Herramientas | Armadura |
|---|---|---|
| Madera | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |
| Piedra | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |
| Cobre | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |
| Hierro | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |
| Oro | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |
| Diamante | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |
| Esmeralda | Pico, hacha, pala, espada, azada | Casco, pechera, grebas, botas |

Los otros nueve objetos son palo, lingote de cobre/hierro/oro, cobre/hierro/oro en bruto, esmeralda y diamante.

### 2.2 Brechas de contenido

- No existen entradas integradas para pepitas o fragmentos de carbón, amatista, cuarzo y netherita.
- No existen conjuntos de herramientas y armadura para esos cuatro materiales.
- No hay una progresión de materiales descrita en un único archivo de balance; parte de los valores se deduce por el nombre del ID.
- La armadura de madera y piedra existe como entrada, pero su utilidad debe revisarse: no debe tener valores ficticios ni ser equivalente a armaduras metálicas sin una decisión de diseño.
- Hay bloques que comparten intencionadamente texturas (variantes encendidas/apagadas, estados, piezas de una misma familia). El análisis de duplicados debe distinguir variantes legítimas de texturas realmente idénticas por error; no se deben cambiar IDs o texturas solo porque dos nombres se parezcan.

### 2.3 Texturas e iconos

El generador crea un atlas RGBA de celdas 16×16 con margen y produce arte procedural para los objetos sintéticos. También permite sustituir iconos mediante los recursos de iconos proporcionados al generador.

Cada entrada mantiene tres referencias de atlas (superior, lateral e inferior). Para objetos no colocables, las tres referencias pueden ser redundantes si la representación solo necesita un icono 2D. La futura separación debe dar a cada objeto una referencia explícita de icono y, cuando proceda, otra de modelo de mano y otra de modelo en el mundo.

La inspección confirma que `FirstPersonRenderer` crea geometría de brazo y objeto en espacio de cámara, separada de la malla de entidades. Esto es una buena frontera para mejorar la mano y las animaciones sin contaminar la colisión ni la malla del jugador. No se debe asumir que el modelo de primera persona equivale a la representación de tercera persona o al objeto soltado.

## 3. Diagnóstico del sistema de objetos y equipo

### 3.1 Registro compartido

`BlockRegistry.h` define `BlockId`, `BlockDefinition` y `ModBlockRegistration`. La estructura incluye propiedades de bloque y campos añadidos para objetos: `attackDamage`, `durability`, `armorProtection` y `armorSlot`.

Los objetos integrados se generan con `BlockShape::None` y flags no colocables. El registro compartido permite que inventario, mundo, atlas y guardado utilicen IDs compactos; no conviene romperlo de golpe. Sin embargo, las nuevas funciones deben usar definiciones tipadas separadas:

- `BlockDef`: forma, colisión, selección, material, caras, transparencia, luz, dureza, herramienta de extracción y botín.
- `ItemDef`: nombre/localización, icono, apilamiento, acción de uso, colocación opcional y representación visual.
- `ToolDef`: acción compatible, nivel de extracción, velocidad, daño y durabilidad.
- `ArmorDef`: ranura, protección por tipo de daño, durabilidad y modelo/equipo visual.
- `StackState`: cantidad, desgaste y componentes particulares de esa pila.

Un bloque que puede recogerse tendrá una relación explícita con su objeto colocable. Un objeto normal, una herramienta o una armadura nunca se debe tratar como bloque colocable por defecto.

### 3.2 Herramientas y durabilidad

`Player.cpp` contiene `MaxToolDurability`: si la definición no declara durabilidad, calcula valores a partir de fragmentos del nombre (`_wooden_`, `_stone_`, `_copper_`, etc.). `Engine.cpp` hace algo similar para el daño de ataque: espada, hacha y pico reciben valores según el nombre, salvo que exista `attackDamage`.

Riesgos:
- Los nombres pasan a ser parte de la lógica y los objetos nuevos pueden recibir valores incorrectos por coincidencias.
- Las herramientas integradas y las de mods no siguen necesariamente el mismo camino de balance.
- Nivel de extracción, velocidad, daño y durabilidad no deben confundirse.
- La durabilidad se almacena aparte del identificador/cantidad de la pila; hay que asegurar que se mueve, divide, guarda y restaura junto al objeto correcto.

Diseño recomendado: una única evaluación de extracción devuelve si se puede romper, tiempo, botín permitido y coste de desgaste. El desgaste se aplica una sola vez al confirmar la acción, no por fotograma ni al cancelar una rotura.

### 3.3 Armaduras

`Inventory::EquipArmorFromSlot` detecta ranuras por `armorSlot` o por sufijo del ID. `Engine.cpp` suma `armorProtection` de las piezas equipadas; si la suma es cero, usa una reducción de respaldo basada en el número de piezas.

Eso significa que las armaduras integradas actuales no expresan una defensa específica por material en sus definiciones generadas. El sistema puede equipar piezas, pero la progresión defensiva por material no está modelada con precisión.

Diseño recomendado:
- Cuatro ranuras estables: cabeza, torso, piernas y pies.
- Valores de protección declarados por material y tipo de daño.
- Una sola función de daño: tipo de daño → reglas de bypass → protección → salud → desgaste de armadura.
- Estado de durabilidad asociado a cada pieza equipada.
- Modelo de armadura separado del icono de inventario, con partes, transformaciones y máscaras para evitar que la armadura atraviese la piel.
- Equipar/quitar como operación transaccional: si no cabe la pieza sustituida en el inventario, no se modifica nada.

### 3.4 Recetas

`Engine::CraftRecipe` mantiene una lista de recetas incorporada en código. MFMod v3 carga recetas con salida, ingredientes y estación, hasta nueve ingredientes; las estaciones actuales documentadas son inventario, mesa de trabajo, horno, yunque y cortapiedras.

Falta demostrar y cerrar la integración total entre:
1. validación de receta;
2. vista previa;
3. consumo de ingredientes;
4. desgaste de herramientas/catalizadores;
5. devolución de recipientes;
6. inserción de la salida;
7. persistencia y sincronización.

El modelo final debe soportar recetas con forma y sin forma, etiquetas de ingredientes, resultados múltiples, sobrantes, estaciones y fundición. La vista previa nunca modifica el inventario. Fabricar debe ser una transacción indivisible para evitar duplicación o pérdida de objetos.

## 4. Auditoría del formato MFMod v3

### 4.1 Capacidades declaradas y cargador

El formato documentado `docs/MF_MOD_FORMAT_V3.md` es un ZIP `.mfmod3`, con manifiesto, datos y recursos. El generador Python reconoce módulos para:

- `blocks.json`, `items.json`, `recipes.json`;
- `entities.json`, `biomes.json`, `structures.json`;
- `ui.json`, `sounds.json` y `gameplay.mfmod`;
- texturas, modelos, sonidos y UI bajo `assets/`.

El cargador `ModContentRegistry.cpp` procesa bloques, objetos, eventos limitados, recetas, biomas, estructuras, entidades, sonidos, documentos RML/RCSS y recursos. Los objetos de mods se registran actualmente mediante `ModBlockRegistration`, usando forma `None` y flags cero, y guardando daño, durabilidad y defensa en los campos adicionales.

### 4.2 Límites que ya existen

- IDs namespaced, limitados al namespace del paquete para definiciones nuevas.
- Límites por tipo de contenido (por ejemplo, bloques/objetos por paquete, recetas y entidades).
- Rutas de recursos limitadas a `assets/`; se rechazan rutas con traversal, separadores no admitidos y enlaces simbólicos en las rutas inspeccionadas.
- El paquete instalado se verifica contra la lista de archivos y SHA-256 del manifiesto.
- MFMod v3 no ejecuta código nativo, Java, DEX, JAR, Lua ni scripts arbitrarios.
- El sistema de eventos inspeccionado solo admite `block.break` con acción `drop_item`.
- Las interfaces de mods se abren desde una ruta controlada y tienen límites de recursos/acciones.

### 4.3 Discrepancias y brechas que deben resolverse

**PNG/WebP frente a RGBA:** `tools/mfmod3.py` acepta `.rgba`, `.png` y `.webp` como extensiones de recursos. Sin embargo, `ModContentRegistry::RegisterTexture` exige actualmente `.rgba` de 16×16 y 1024 bytes. Debe existir una conversión segura durante la importación o el validador debe rechazar los formatos que el runtime no puede cargar. No se debe aceptar un paquete que luego falle al activarse.

**Dependencias MFMod v3:** existe `rust-core/src/mod_registry.rs`, que resuelve dependencias requeridas/opcionales, conflictos, `load_after` y ciclos para una lista de paquetes MFMod v1. La documentación v3 consultada no define claramente el mismo contrato en su manifiesto. Hay que verificar el enlace real y, si falta, añadirlo al esquema v3 sin confundir compatibilidad del motor con dependencias entre mods.

**Recetas:** el cargador parsea y conserva recetas de mods, pero el camino de fabricación integrado en `Engine::CraftRecipe` contiene recetas nativas codificadas. Debe comprobarse el uso real de `ModContentRegistry::Recipes()` en el flujo de UI y fabricación antes de afirmar que todas las recetas de mods funcionan dentro del mundo.

**Texturas de objeto:** icono, textura de bloque, modelo de objeto y modelo de armadura deben ser recursos distintos con referencias tipadas. No basta con que un archivo exista dentro del ZIP.

**Tags y botín:** faltan un sistema general de etiquetas reutilizables y tablas de botín extensibles para entidades/condiciones. Los drops actuales de bloques y el evento limitado no sustituyen una API completa de loot.

**Instalación/actualización:** la validación criptográfica del paquete no equivale a confianza del autor. El gestor debe mostrar editor, origen, permisos/capacidades, dependencias, tamaño expandido y efecto sobre partidas; activar o actualizar debe ser transaccional y conservar una generación anterior restaurable.

## 5. Arquitectura objetivo

### 5.1 Identidad estable y compatibilidad

No cambiar el orden ni reutilizar IDs históricos. Añadir una identidad lógica permanente namespaced (por ejemplo, `minefade:iron_ingot`) y separar:
- ID lógico persistente;
- handle compacto en memoria;
- ID numérico heredado para lectura de mundos antiguos.

Los mundos deben conservar un diccionario de IDs y referencias a mods/versiones/hash. Si un mod falta, el objeto/bloque desconocido debe preservarse como contenido pendiente, no convertirse silenciosamente en aire ni desaparecer del inventario.

### 5.2 Inventarios y pilas

Toda pila debe validar:
- identidad de objeto;
- cantidad mayor que cero y no superior al máximo;
- objetos duraderos no apilables;
- desgaste y componentes compatibles;
- igualdad de componentes al fusionar.

Usar operaciones planificar → validar → confirmar para mover, dividir, fusionar, equipar, fabricar y fundir. Los límites de ranura pertenecen al motor, no a la interfaz.

### 5.3 Recursos y renderizado

Cada objeto debe declarar:
- icono de inventario;
- representación en primera persona;
- agarre/transformación en tercera persona;
- representación al caer en el mundo;
- modelo de equipo, si es armadura.

Mantener cachés por generación del registro y recurso visual. Las referencias lógicas no deben depender de una posición concreta del atlas. La expansión de atlas debe ser determinista y medir memoria CPU/GPU antes de aceptar lotes grandes.

### 5.4 Mod API segura

La primera API estable debe ser declarativa y sin código descargado: contenido, recetas, tags, drops, modelos, animaciones, sonidos, UI y eventos permitidos. Si más adelante se incorpora scripting, será una capa opcional con capacidades y límites de CPU/memoria, no bibliotecas nativas de terceros.

La instalación propuesta:
`resolver dependencias → staging → validar manifiesto/rutas/hashes → parsear → compilar registros → comprobar referencias → preparar recursos → activar generación → conservar versión anterior`.

No activar parcialmente un paquete ni reemplazar recursos activos mientras existan referencias en uso.

## 6. Investigación externa y prácticas aplicables

- **Luanti:** separa conceptualmente nodos colocables, herramientas con desgaste y objetos de fabricación; sus pilas almacenan identidad, cantidad, desgaste y metadatos. También documenta niveles de extracción y tiempos por grupos. Esto respalda separar capacidades y estado de pila sin obligar a separar todos los IDs de bloque/objeto. [Modelo de objetos](https://api.luanti.org/items/) · [Capacidades de herramientas](https://api.luanti.org/tool-capabilities/)
- **Minecraft Forge:** utiliza registros con claves namespaced y registros distintos por tipo, por ejemplo bloques e ítems. Es una referencia para nombres estables, unicidad y referencias, no una razón para adoptar Java. [Registries](https://docs.minecraftforge.net/en/1.21.x/concepts/registries/)
- **Veloren (Rust):** encapsula estado de objetos, durabilidad y restricciones de pila; sirve como referencia para proteger invariantes del inventario. [Implementación de ítems](https://github.com/veloren/veloren/blob/754dc94c/common/src/comp/inventory/item/mod.rs)
- **Luanti mods:** documenta dependencias requeridas/opcionales y carga antes de los mods dependientes; además recomienda revisar interoperabilidad y seguridad. [Dependencias](https://docs.luanti.org/for-creators/mod-dependency-management/) · [Consejos de calidad](https://docs.luanti.org/for-creators/modding-tips/)
- **Android:** las extracciones ZIP deben protegerse frente a path traversal y los recursos gráficos necesitan presupuestos explícitos de memoria. [ZIP traversal](https://developer.android.com/privacy-and-security/risks/zip-path-traversal) · [Texturas y memoria](https://developer.android.com/games/optimize/textures)
- **TUF:** sus metadatos firmados, versiones, caducidad y roles ofrecen un modelo sólido para evitar rollback y paquetes mezclados en un futuro catálogo de mods. [The Update Framework](https://theupdateframework.github.io/specification/latest/)

Estas fuentes justifican patrones arquitectónicos; no significan que Minefade ya implemente esas funciones.

## 7. Plan de implementación por etapas

### P0 — Seguridad y conservación
- Crear fixtures de los 414 IDs y comprobar su identidad en cada build.
- Crear mapa legacy-ID ↔ ID namespaced.
- Guardar referencias de contenido desconocido y mods requeridos por mundo.
- Reforzar extracción ZIP, límites de recursos y activación transaccional.
- Corregir la diferencia PNG/WebP/RGBA.

**Aceptación:** ningún objeto, bloque o pila desaparece al guardar, cargar, desactivar un mod o actualizar el juego.

### P1 — Objetos y equipo nativos
- Añadir tablas tipadas ItemDef/ToolDef/ArmorDef detrás del adaptador BlockId.
- Convertir los valores de herramienta/armadura por nombre en datos declarativos.
- Crear pepitas/fragmentos para carbón, amatista, cuarzo y netherita; añadir herramientas y armaduras con balance coherente.
- Definir recetas, fundición, drops y requisitos de nivel de extracción.
- Añadir estado de desgaste persistente a cada pila/equipo.
- Crear modelos/iconos independientes para mano, inventario, mundo y armadura.

**Aceptación:** cada objeto tiene comportamiento comprobado; equipar, usar, romper, mover y guardar mantiene exactamente sus datos.

### P2 — Recetas y catálogo unificados
- Un solo índice de recetas nativas y de mods.
- Recetas shaped/shapeless, tags, estaciones, sobrantes, catalizadores y fundición.
- Catálogo táctil con búsqueda, categorías, usos, favoritos y filtros por mod.
- Fabricación atómica y vista previa sin efectos secundarios.

**Aceptación:** todas las recetas se resuelven igual desde la interfaz y el motor; no se pueden duplicar objetos mediante acciones simultáneas o inventario lleno.

### P3 — MFMod v4 compatible
- Definir manifiesto v4 con dependencias SemVer, conflictos, orden, capacidades y lockfile por mundo.
- Mantener lectores v1/v2/v3.
- Definiciones tipadas de ítems, herramientas, armaduras, tags, recetas y loot.
- Importación de PNG/WebP mediante decodificador controlado y conversión al formato interno; o limitar explícitamente el formato admitido.
- Validador/SDK de mods, ejemplos completos y mensajes de error con archivo/campo/ID.
- Gestión de instalación, actualización, desactivación, copia de seguridad y restauración.

**Aceptación:** dos o más mods independientes pueden añadir contenido y combinar tags/recetas sin colisiones ni orden accidental; desactivarlos no destruye las partidas.

### P4 — Pruebas y rendimiento Android
- Tests de catálogo, guardado histórico, recetas ambiguas, desgaste, armadura, dependencias y fuzzing de paquetes.
- Pruebas de memoria pico durante importación/activación y de subida de texturas por lotes.
- Pruebas de pérdida de contexto OpenGL y reanudación de la aplicación.
- Validación de instalación, actualización y entrada a mundo en dispositivos/emuladores Android.

**Aceptación:** CI verde y prueba real de juego, no solo APK generado.

## 8. Puerta de calidad obligatoria

Cada actualización debe:
1. conservar todos los archivos y recursos previos;
2. preservar los IDs históricos y probar los guardados antiguos;
3. ejecutar generadores dos veces y comparar hashes;
4. ejecutar pruebas Python, Rust y C++;
5. validar que el paquete MFMod acepta exactamente los recursos que el runtime puede consumir;
6. compilar APK con el workflow oficial;
7. probar arranque, entrada a mundo, guardado, cierre y reentrada.

El README del repositorio indica que el workflow reciente ya había generado un APK firmado pero falló en la prueba de inicio/entrada al mundo del emulador. Por ello, un APK compilado no se debe presentar como versión validada.

## 9. Archivos principales inspeccionados

- `app/src/main/assets/data/minefade_block_catalog.json`
- `app/src/main/assets/data/block_modules/manifest.json`
- `tools/generate_block_catalog.py`
- `app/src/main/cpp/blocks/BlockRegistry.h` y `BlockRegistry.cpp`
- `app/src/main/cpp/game/Player.cpp`
- `app/src/main/cpp/engine/Engine.cpp`
- `app/src/main/cpp/render/FirstPersonRenderer.cpp`
- `app/src/main/cpp/mods/ModContentRegistry.h` y `ModContentRegistry.cpp`
- `rust-core/src/mod_content.rs` y `rust-core/src/mod_registry.rs`
- `tools/mfmod3.py`
- `docs/MF_MOD_FORMAT_V3.md`
- `docs/INVENTORY_JEI_REDESIGN.md`
- `tests/test_mfmod3.py` y `tests/WorldSmokeTests.cpp`
- `.github/workflows/android-apk.yml`

**Nota de documentación:** `docs/MODDING_SYSTEM_AUDIT_AND_ROADMAP.md` contiene una auditoría antigua cuya propia cabecera dice que se basa en Minefade 2.0. No se ha usado como descripción autoritativa de Minefade 1.1.5.
