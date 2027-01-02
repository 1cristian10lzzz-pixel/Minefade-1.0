# Aether: Reinos de la Aurora — Minefade 1.1.17

Esta entrega contiene únicamente contenido de mod y un perfil gráfico. No modifica código del juego, pantallas, importadores, MainActivity, Rust core ni renderizador.

## Error corregido en el paquete

El manifiesto declaraba el ID `aether_aurora_realms`, pero los recursos usaban `aether:`. MFMod v1 exige que cada ID de contenido local use el mismo namespace que `manifest.id`. Ahora todos los bloques, objetos, recetas, biomas, estructuras, eventos y referencias usan `aether_aurora_realms:`. El índice de recursos se ha regenerado y cada archivo lleva tamaño y SHA-256 correctos.

## Contenido

- 7 bloques, incluidos hielo estelar y vidrio de aurora translúcido.
- 12 objetos, con herramienta, arma, armadura completa, fragmentos y esencia estelar.
- 10 recetas.
- 2 biomas declarativos: Gruta de la Aurora y Bosque de Cristal.
- 2 estructuras: Santuario de la Aurora y Observatorio Celeste.
- 4 eventos `block.break` con drops limitados.
- 29 texturas RGBA 16×16.
- Ajustes opcionales de gameplay, desactivados por defecto.

## Shader Aurora Boreal

Perfil Shader Profile v1. Activa las ondas de agua, animación de lava y viento de hojas; ajusta la exposición a 1.18 y mantiene tone mapping ACES. Se limita a opciones declarativas del shader GLES3 integrado; no contiene ni ejecuta GLSL arbitrario.

## Importación y alcance de validación

El archivo `.mfmod` es un ZIP canónico con `manifest.json` en la raíz. Ha pasado pruebas de integridad ZIP, hashes, tamaños RGBA, namespaces, referencias cruzadas y rangos del formato MFMod v1; el perfil pasa los límites del validador Shader Profile v1.

**Límite de verificación:** la conexión de GitHub disponible no mostraba todavía una rama o commit de Minefade 1.1.17. El manifiesto exige exactamente 1.1.17, pero no puedo certificar compatibilidad con cambios internos que no estén publicados en la revisión accesible. Tampoco se ha ejecutado la importación dentro del juego en un dispositivo.