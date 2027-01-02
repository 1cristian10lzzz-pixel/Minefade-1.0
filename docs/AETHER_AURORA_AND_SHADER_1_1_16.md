# Aether: Reinos de la Aurora + Minefade Aurora Boreal

Actualización de contenido para Minefade 1.1.16. Se entrega como dos formatos importables que ya reconoce el motor 1.x: un único paquete **MFMod v1** (`.mfmod`) y un perfil **Shader Profile v1** (`.mfshader`).

## Mod Aether: Reinos de la Aurora

El paquete contiene 29 recursos de datos/arte, incluyendo 22 texturas RGBA originales de 16×16 píxeles:

- 5 bloques: mena prismática, cristal de aurora, piedra rúnica antigua, aeterita pulida y musgo luminiscente.
- 9 objetos: fragmentos de cristal, lingote de aeterita, polvo rúnico, pico, hoja y cuatro piezas de armadura.
- 7 recetas, incluida la fundición del lingote, herramientas y armadura.
- El bioma Gruta de la Aurora y el Santuario de la Aurora.
- 2 eventos `block.break` con drops declarativos de probabilidad limitada.
- Un módulo opcional de ajustes moderados para velocidad, salto, minería, recogida, ritmo del día y población. Está desactivado por defecto.

El paquete se instala desde el menú Mods mediante el selector de archivos. Después de importarlo, actívalo allí y abre un mundo. El formato incluye manifiesto, límites, rutas seguras, hashes SHA-256 y referencias namespaced.

## Shader Profile: Minefade Aurora Boreal

Importa `Minefade-Aurora-Boreal.mfshader` desde **Ajustes → Shaders → Importar shader**. El perfil activa las ondas de agua, animación de lava y viento de hojas; eleva el tono luminoso y usa tone mapping ACES. El viento se limita a 0.075 y la exposición a 1.10, dentro de los rangos del formato.

**Límite técnico importante:** `.mfshader` v1 es un perfil de parámetros del shader GLES3 que ya está integrado en Minefade. No contiene ni ejecuta GLSL arbitrario, no reemplaza los programas nativos y no carga bibliotecas o scripts. El renderizador mantiene sus rutas principal y fallback.

## Compatibilidad y conservación

- Un solo sistema activo: MFMod v1. No se reintroducen importadores antiguos ni formatos alternativos.
- Los paquetes antiguos archivados no se activan ni se convierten automáticamente. Sus creadores deben reconstruirlos según `docs/MFMOD_V1_SPEC.md`.
- No se borran mundos, IDs existentes, texturas base ni contenido anterior. Los identificadores nuevos usan el namespace `aether:`.
- El perfil de shader es independiente del mod y se puede restablecer al perfil integrado de Minefade.

## Validación

`tests/test_aurora_mod_pack.py` verifica el manifiesto, versión del motor, hashes, recursos RGBA, referencias entre bloques/objetos/recetas/bioma/estructura/eventos, el módulo gameplay y el perfil shader con los validadores oficiales del repositorio. El workflow Android ejecuta además la suite completa Rust/C++/Python, compila el APK Release, valida la firma/ABI y ejecuta los smoke tests Android antes de considerar distribuible el APK.
