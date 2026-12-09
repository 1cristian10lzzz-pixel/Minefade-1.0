# Auditoría y plan de consolidación del sistema de mods — Minefade 1.0

**Base examinada:** rama principal Minefade 1.0, aplicación 1.0.2, versionCode 40.  
**Objetivo:** mantener una sola línea de juego, un único formato de paquete y un solo runtime de mods, sin perder las capacidades ya conectadas.  
**Rama de trabajo:** feature/mfmod-single-runtime-1.0.2.  
**Estado:** cambios de consolidación preparados en una rama separada; pendientes de CI, compilación Android y pruebas en dispositivos reales. No se ha publicado un APK nuevo ni se ha cambiado la versión de la aplicación.

---

## 1. Conclusión ejecutiva

Minefade 1.0 ya contiene la mayor parte de la arquitectura necesaria para mantener un sistema de mods serio: un formato canónico MFMod v1, validación e instalación transaccional en Rust, conversores Android para formatos anteriores y registros nativos C++ para contenido.

El problema principal no era que faltaran varios formatos de archivo. Era que algunas rutas de ejecución todavía trataban los formatos antiguos como alternativas activas, había herramientas que creaban paquetes incompatibles con la versión real del juego y varios subsistemas no consultaban el mismo estado de activación.

La decisión técnica recomendada y aplicada en esta rama es:

1. Mantener Minefade dentro de una única línea de producto 1.0.x. No crear nuevas líneas de juego para cada mejora del sistema de mods.
2. Usar un solo paquete nuevo: ZIP .mfmod con manifest.json, format = "MFMod" y format_version = 1.
3. Mantener una sola API de mods: API 1, ampliada de forma compatible.
4. Utilizar Rust como autoridad para validar, verificar e instalar paquetes.
5. Dejar a Java/Android la interfaz de importación y los adaptadores para convertir archivos históricos.
6. Dejar a C++ un solo runtime de contenido: MFMod v1 verificado.
7. Usar el archivo .enabled como la única fuente de verdad para activar o desactivar paquetes instalados.
8. Mantener las capacidades actuales y ampliar el motor con módulos declarativos y seguros, no con cinco sistemas de mods paralelos.

Un mod puede tener su propia versión SemVer sin crear una versión nueva de Minefade. La versión del juego, la versión del formato del paquete y la versión de la API son contratos distintos.

## 2. Estado real revisado en el repositorio

La rama principal que se tomó como referencia declara Minefade 1.0.2 y versionCode 40 en app/build.gradle.kts. La revisión anterior de Minefade 1.1.5 pertenece a otra rama y no debe usarse como referencia más reciente de la línea principal de este repositorio.

Archivos centrales:

| Archivo o componente | Responsabilidad |
|---|---|
| app/src/main/java/.../ModManager.java | Importación Android, gestión de mods, migración de formatos heredados, activación, dependencias y huellas de mundo. |
| rust-core/src/mod_package.rs | Validación MFMod v1, límites, manifiesto, hashes e instalación/verificación transaccional. |
| rust-core/src/mod_registry.rs | Resolución de dependencias, versiones, conflictos y orden de carga. |
| app/src/main/cpp/mods/ModContentRegistry.cpp | Registro y carga de bloques, objetos, recetas, entidades, biomas, estructuras, eventos y documentos de interfaz. |
| app/src/main/cpp/engine/Engine.cpp | Aplicación de los ajustes antiguos de jugabilidad guardados dentro de paquetes. |
| app/src/main/java/.../SoundEffects.java | Sonidos del juego y sustituciones de sonido declaradas por los mods. |
| app/src/main/cpp/ui/RmlUiRuntime.cpp | Documentos RML, recursos permitidos y sandbox de interfaces. |
| tools/mfmod.py | Creador y validador único de paquetes nuevos MFMod v1. |

La estructura ya tenía una especificación MFMod v1 y un instalador Rust; el trabajo de esta rama conecta las rutas que aún no respetaban completamente ese contrato.

## 3. Capacidades actuales que se deben conservar

### 3.1 Ajustes heredados de jugabilidad

El formato de texto antiguo permite configurar sistemas que ya existen:

- Apariciones adicionales de ovejas, vacas, pájaros, cerdos, conejos, zombis y esqueletos.
- Velocidad, salto y movimiento agachado del jugador.
- Velocidad de criaturas pasivas y hostiles, radios de huida y alerta.
- Radio de aparición de entidades.
- Ritmo del ciclo día/noche.
- Límites de entidades y aparición ambiental.
- Radio de recogida y tiempo de vida de objetos del suelo.
- Cantidad de drops y velocidad de minería.

Los valores se validan con listas permitidas y rangos concretos en Android y C++. La migración conserva estos datos dentro de data/gameplay.mfmod. En una instalación canónica, el estado .enabled decide si los ajustes se aplican; el campo enabled del archivo antiguo no puede ser una segunda fuente de verdad.

### 3.2 Bloques

- Archivo: data/blocks.json.
- Límite: hasta 256 definiciones por paquete.
- Identificadores con namespace, por ejemplo cristales:crystal_ore.
- Nombre visible, dureza, herramienta preferida, tamaño de stack, luz, transparencia, colisión y drops.
- Formas admitidas: cube, slab, stairs, cross_plant, thin, pane, fence, door y trapdoor.
- Las texturas consumidas por el atlas de bloques son archivos RGBA 16×16 sin comprimir, 1024 bytes.
- Un bloque puede definir resultados de drop; el registro admite hasta cuatro resultados por definición.

Un archivo PNG o WebP aceptado por una herramienta no significa que el atlas de bloques lo decodifique. Para las texturas de bloque se debe usar el recurso RGBA que lee el motor.

### 3.3 Objetos, herramientas, armas y armaduras

- Archivo: data/items.json.
- Límite: hasta 256 definiciones por paquete.
- Tipos actuales: item, weapon, tool y armor.
- Iconos RGBA de 16×16.
- Armas y herramientas pueden declarar daño y durabilidad.
- Armaduras pueden declarar ranura y protección.

En la implementación actual, las definiciones dinámicas se registran a través del registro de bloques/definiciones del motor. Esto permite que existan IDs y propiedades de objetos personalizados, pero no equivale todavía a un sistema independiente de componentes para todos los objetos. Declarar un item no lo convierte automáticamente en comida ni le asigna cualquier acción de uso.

### 3.4 Recetas

- Archivo: data/recipes.json.
- Límite: hasta 512 recetas por paquete.
- Hasta nueve ingredientes por receta.
- Estaciones contempladas: inventory, crafting_table, furnace, anvil y stonecutter.
- El validador comprueba IDs de salida e ingredientes y límites de cantidades.

### 3.5 Entidades

- Archivo: data/entities.json.
- Límite: hasta 128 entidades por paquete.
- Modelo .mfmodel y recurso de textura RGBA.
- Propiedades declaradas: salud, daño, dimensiones, hostilidad y cantidad de aparición.
- El pipeline visual del motor carga modelos mediante el loader y el controlador de animación existentes.
- Los clips, tracks y keyframes incorporados dentro del modelo pueden formar parte del recurso visual.

No se debe prometer un loader completo de animaciones externas o controllers JSON hasta que exista una ruta de ejecución comprobada para esos archivos. Un modelo nuevo tampoco crea automáticamente navegación, reproducción, domesticación, combate o una IA compleja.

### 3.6 Biomas

- Archivo: data/biomes.json.
- Límite: hasta 64 biomas por paquete.
- Rangos de temperatura y humedad.
- Selección de bloques de superficie y relleno.

La integración actual no crea por sí sola un ecosistema completo, vegetación distribuida, clima, lluvia ni ciclos ambientales personalizados.

### 3.7 Estructuras

- Archivo: data/structures.json.
- Límite: hasta 64 estructuras por paquete.
- Hasta 4096 bloques por estructura.
- Colocación determinista basada en semilla del mundo e información de chunks.

La validación restringe las coordenadas y referencias; las estructuras deben respetar esos límites. No equivale todavía a un editor visual de mazmorras ni a un generador de estructuras ilimitado.

### 3.8 Eventos declarativos

- Archivo: data/events.json.
- Límite: hasta 128 reglas.
- Evento ejecutable actual: block.break.
- Acción ejecutable actual: drop_item.
- Entre una y ocho acciones por regla.
- Cantidad de drop de 1 a 16 y probabilidad de 0 a 1.

Esto es una API declarativa con operaciones enumeradas. No ejecuta funciones arbitrarias, scripts, código nativo ni callbacks del usuario.

### 3.9 Sonidos

- Archivo: data/sounds.json.
- Sustitución de una lista cerrada de eventos de audio.
- Recursos WAV u OGG dentro de assets/.
- Volumen entre 0 y 2.
- Hasta 32 sustituciones cargadas.

Se identificó que el subsistema de audio consultaba el antiguo campo enabled dentro de gameplay.mfmod, en vez del marcador .enabled del paquete instalado. La rama de consolidación cambia esa lectura para comprobar manifest MFMod v1 y .enabled, y mantiene las comprobaciones de tamaño y ruta dentro del paquete.

### 3.10 Interfaces RML

- Documentos bajo assets/ui/.
- Descubrimiento de hasta 32 documentos por paquete y 128 en total.
- RML y RCSS limitados a 512 KiB por documento.
- Fuentes TTF/OTF limitadas a 8 MiB.
- Texturas RGBA limitadas a 1024 bytes.
- Cada documento modificado requiere un control id="minefade-close".
- Los documentos de mods se abren desde Pausa → Interfaces de mods.
- El acceso a archivos se confina a las raíces canónicas de paquetes activos.

La integración actual permite abrir documentos RML personalizados y leer recursos permitidos. No es un sistema general de parches de UI. Tampoco se debe anunciar data/ui.json como una API que conecte automáticamente cualquier botón con todas las acciones del juego.

## 4. Lo que no está activo aunque aparezca en esquemas o manifiestos

Una palabra en capabilities no crea un sistema del motor. Antes de anunciar una característica se deben encontrar su parser, su registro runtime, su uso durante una partida y sus pruebas.

No se deben presentar como plenamente funcionales hasta completar la integración:

- Loot tables generales y botín de entidades.
- Progresión, experiencia y efectos de estado.
- Un sistema dinámico de fluidos.
- Partículas personalizadas completas.
- Localización global: por ahora el validador rechaza archivos locales/; no existe un loader de traducciones conectado a todo el juego.
- Acciones universales para botones RML.
- Un bus de eventos general para item.use, entity.tick, world.tick, block.place o crafting.
- Scripts Lua/JavaScript o plugins ejecutables.

Tampoco se permite cargar .so, DEX, JAR, APK, WASM, código C++ externo ni comandos arbitrarios. Para esta etapa, el modelo data-only es intencional: limita las posibilidades de un mod malicioso y evita que un archivo descargado obtenga acceso al proceso del juego.

## 5. Diseño unificado

### 5.1 Una línea de Minefade

La aplicación se mantiene en la línea Minefade 1.0.x. Las mejoras del sistema de mods no deben crear ramas de producto 2.x, 3.x o 4.x. La versión de aplicación solo cambia cuando se prepara una compilación real y probada.

Para este trabajo no se modifica versionName ni versionCode. La rama parte de Minefade 1.0.2 / versionCode 40. Cuando se integre y pruebe, el responsable de la publicación decidirá el siguiente patch de la misma línea, no una segunda versión paralela.

### 5.2 Un paquete canónico

Todas las nuevas exportaciones producen:

- Extensión .mfmod.
- Contenedor ZIP.
- manifest.json con format = "MFMod".
- format_version = 1.
- API declarada mediante api.min/api.max.
- Tabla exacta de archivos, tamaños y SHA-256.

Los presupuestos específicos coinciden con lo que consumen los subsistemas: JSON 1 MiB; RML/RCSS 512 KiB; MFModel/TTF/OTF 8 MiB; WAV/OGG 4 MiB; RGBA/PNG/WebP 2 MiB; gameplay.mfmod 32 KiB.

Los nombres antiguos .mfmod2 y .mfmod3 quedan como señales para reconocer importaciones históricas, no como objetivos de exportación.

### 5.3 Un validador y un instalador

Rust es la autoridad de estructura, límites, hash, dependencias, seguridad de rutas e instalación. La validación de datos de dominio en Java/C++ puede seguir comprobando que una entidad, textura o receta concreta sea consumible por ese subsistema; eso no debe crear otro formato de paquete ni una tercera definición del manifiesto.

El instalador trabaja mediante staging y sustitución controlada. Un paquete no debe quedar parcialmente instalado si falla la validación.

### 5.4 Un runtime de contenido

El runtime C++ debe aceptar únicamente carpetas instaladas MFMod v1:
- Leer el manifiesto canónico.
- Verificar la instalación con Rust antes de consumir datos.
- Consultar .enabled.
- Resolver dependencias y orden de carga.
- Registrar contenido.
- Rechazar versiones/formats distintos sin intentar ejecutarlos como un segundo formato.

Los paquetes históricos pasan por el adaptador Android y se convierten antes solo cuando sus datos y el rango engine declarado son compatibles con Minefade 1.0.2. Si un paquete exige 2.2.x o 2.4.x, se rechaza; no se fuerza un cambio de versión para aparentar compatibilidad. La ruta de carga normal no debe conocer detalles internos de MFMod2 o MFMod3.

### 5.5 Un solo estado de activación

El archivo .enabled situado en la raíz de una instalación canónica es la fuente de verdad. Los subsistemas de contenido, ajustes, sonido y UI deben usar el mismo contrato.

No se debe mezclar:
- .enabled = true en un archivo,
- enabled=false en el payload de configuración,
- otra preferencia de Java,
- un estado separado de C++.

El campo antiguo enabled solo se usa al convertir los ajustes heredados; la instalación canónica usa .enabled. Las rutas locales/ se rechazan de forma coherente en Rust y en el creador hasta que Android y el runtime tengan soporte real de localización.

### 5.6 Herramientas de creación únicas

La implementación de esta rama establece tools/mfmod.py como creador/validador canónico.

Los puntos de entrada históricos tools/mfmod2.py y tools/mfmod3.py se mantienen como adaptadores de compatibilidad para no romper llamadas antiguas, pero delegan al mismo generador v1. Los nuevos paquetes deben terminar en .mfmod; las herramientas no deben crear salidas .mfmod2 o .mfmod3.

## 6. Cambios preparados en la rama de consolidación

Los siguientes cambios están preparados en feature/mfmod-single-runtime-1.0.2:

| Área | Cambio |
|---|---|
| C++ ModContentRegistry | Elimina la detección y carga directa de MFMod v3; usa manifiesto v1, .enabled y verificación de integridad Rust. |
| C++ Engine | Los ajustes de jugabilidad empaquetados solo se admiten si el paquete supera la verificación MFMod v1; se elimina la lectura directa del archivo plano como runtime. |
| Java SoundEffects | Los overrides de sonido comprueban manifest MFMod v1 y .enabled en vez de leer el antiguo enabled del payload. |
| tools/mfmod.py | Creador y validador único, alineado con Minefade 1.0.2 y los límites de Rust. |
| tools/mfmod2.py / tools/mfmod3.py | Adaptadores que delegan al creador canónico; dejan de generar formatos separados. |
| Pruebas | Añade regresiones para el runtime único, conversión histórica, extensión .mfmod y activación de sonido. |
| Documentación | Reescribe las instrucciones para Minefade 1.0 y marca las especificaciones antiguas como históricas. |

Esta tabla describe cambios en una rama; no afirma que ya se hayan integrado en main ni que exista un APK probado.

## 7. Ruta de evolución sin crear otro sistema

### Fase A — cerrar la consolidación

1. Ejecutar el conjunto de pruebas Python.
2. Compilar Rust, JNI/C++ y la aplicación Android.
3. Importar un archivo plano antiguo, un paquete .mfmod2 y uno .mfmod3.
4. Confirmar que los tres se convierten a una instalación MFMod v1.
5. Confirmar que todos quedan desactivados por defecto y que .enabled controla contenido, ajustes, audio y UI.
6. Arrancar mundos nuevos y mundos que ya tenían paquetes instalados.
7. Verificar hashes, dependencias, conflictos y fingerprint de mundo.
8. Probar en Android real la importación, activación, desactivación, carga y cierre seguro de interfaces.

### Fase B — mejorar el renderer sin código ejecutable

La mejor extensión visual debe ser declarativa y estar conectada al renderer real:

- Materiales con propiedades validadas: opacidad, transparencia, emissive, doble cara, cutout y capa de render.
- Parámetros de iluminación y material dentro de rangos definidos.
- Texturas, atlas, UVs y niveles de detalle controlados.
- Modelos y animaciones con límites de huesos, cubos, keyframes y memoria.
- Culling y límites de instancias para no permitir que un mod bloquee el dispositivo.
- Perfil de memoria GPU por paquete y degradación controlada si falta una textura.

No se debe permitir que un mod inyecte shaders GLSL arbitrarios o bibliotecas nativas directamente al proceso. Si más adelante se permite personalización de shaders, debe ser mediante plantillas o parámetros permitidos por el renderer, con validación y pruebas por dispositivo.

### Fase C — UI extensible de forma segura

En lugar de reemplazar menús enteros para cambiar un texto, añadir operaciones tipadas:
- replace_text
- set_style
- show / hide
- set_image
- tooltip
- posición y tamaño dentro de límites
- clases de estilo permitidas
- acciones del juego mediante una lista cerrada de comandos y parámetros validados

El parche debe aplicarse a IDs estables del runtime, detectar conflictos entre mods y volver a la UI original si un documento falla. La pantalla principal, selección de mundos, ajustes y HUD deben migrar por etapas a un contrato común.

### Fase D — más gameplay en la misma API

Añadir componentes y eventos declarativos que el motor soporte realmente:
- item.use y item.equip.
- block.place y block.interact.
- crafting.completed.
- entity.spawn y entity.defeated.
- Loot tables verificadas.
- Componentes de salud, daño, movimiento y atributos de entidades.
- Recetas, estaciones y drops con referencias comprobadas.

Cada evento debe tener contexto tipado, acciones permitidas y topes de CPU/memoria. No convertir los mods en ejecutables arbitrarios.

### Fase E — creación y mantenimiento dentro del juego

- Creador visual de paquete con plantillas.
- Editor de bloques, items, recetas, modelos y RML.
- Previsualización antes de instalar.
- Validación local equivalente al validador Rust.
- Vista de dependencias, conflictos, capacidades y memoria estimada.
- Exportación única .mfmod.
- Copias de seguridad del mod y huella del mundo antes de actualizar.
- Mensajes de error que expliquen qué archivo/campo no pasó la validación.

## 8. Versionado y compatibilidad a largo plazo

La regla debe ser simple:

- El juego se mantiene en Minefade 1.0.x.
- Los paquetes nuevos son MFMod v1.
- La API inicia y permanece en 1 mientras las mejoras sean compatibles.
- Cada mod conserva su propio SemVer.
- Una ampliación compatible no necesita nuevo format_version ni otro runtime.
- Un cambio incompatible debe declararse mediante el rango api del manifiesto y migrarse con un adaptador en el mismo cargador.
- No se elimina un adaptador antiguo hasta verificar que los paquetes instalados ya se hayan convertido y exista una copia de recuperación.

Evitar ramas paralelas no significa dejar de versionar correctamente: significa versionar cada contrato por separado y no duplicar el motor.

## 9. Lista de validación antes de integrar

### Paquetes e integridad

- [ ] Archivo ZIP .mfmod con manifest MFMod v1.
- [ ] Rechazo de rutas absolutas, traversal, duplicados y symlinks.
- [ ] Rechazo de código ejecutable.
- [ ] Verificación de tamaño, ratio, hash e índice exacto.
- [ ] Instalación transaccional y estado inicial desactivado.
- [ ] Dependencias, conflictos y orden determinista.

### Contenido y runtime

- [ ] Bloque con textura RGBA, colisión y drop.
- [ ] Item, arma, herramienta y armadura.
- [ ] Receta y estación.
- [ ] Entidad y modelo.
- [ ] Bioma y estructura determinista.
- [ ] Evento block.break/drop_item.
- [ ] Override de sonido.
- [ ] Documento RML y cierre.
- [ ] Ajustes de jugabilidad heredados.
- [ ] Múltiples mods con namespaces distintos y conflicto explícito.

### Mundo y rendimiento

- [ ] Huella de mods guardada por mundo.
- [ ] Mundo advierte ante paquete ausente o hash distinto.
- [ ] No reemplazar contenido desconocido silenciosamente.
- [ ] Memoria y tiempos de carga medidos con paquetes grandes.
- [ ] Dispositivo Android real probado en ARM64.
- [ ] Crash y tombstone guardados para cada fallo.

## 10. Estado y límites de esta auditoría

Esta auditoría es estática y se basa en la rama principal Minefade 1.0.2 y los cambios propuestos en la rama de consolidación. No equivale a una compilación exitosa, una prueba de integración completa ni una prueba en un teléfono.

Antes de integrar se deben comprobar:
- Compilación Rust y C++ con el NDK configurado.
- Pruebas automatizadas completas.
- Importación y migración de archivos reales.
- Carga de un mundo con cada tipo de contenido.
- Estado del audio/UI al activar/desactivar mods.
- Persistencia y compatibilidad de los mundos existentes.
- Rendimiento y estabilidad en ARM64.

No se debe publicar el resultado ni elevar versionCode hasta que esas comprobaciones terminen.
