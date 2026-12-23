# Minefade 1.1.7 — registro de implementación de fases 1, 2 y 3

- Repositorio: 1cristian10lzzz-pixel/Minefade-1.0
- Rama: work/minefade-1.1.7-phases1-3-2026-12-23
- Base: 014a6c76847ca69d2638d242f119d3b0e2dcfb83
- Versión candidata: 1.1.7, Android versionCode 56
- No es una Release hasta que CI produzca y valide el APK firmado.
- Seguridad Rust: `zip` fijado en 9.10.1, por encima de las versiones afectadas por advisories ZIP; la lectura de nombres del archivo maneja errores explícitamente.

## Fase 1 — experiencia y persistencia
- Se conserva la corrección del diálogo de diagnóstico vacío y el smoke test que usa los textos reales localizados.
- El guardado nativo MFVOX mantiene fsync del archivo y del directorio antes de confirmar.
- WorldManager sincroniza también el directorio tras reemplazar world.json; errores de escritura dejan una entrada de Logcat y devuelven false, sin borrar el archivo anterior por un fallo previo al rename.
- Se añade una regresión de durabilidad del catálogo de mundos.
- Pendiente: completar el smoke de todas las acciones táctiles y validar físicamente actualización sobre instalación previa respaldada.

## Fase 2 — renderer
- El camino Rust de malla opaca ahora permite compilar cada chunk en seis secciones de 16 bloques.
- Cada sección usa halo 18x18x18: un bloque en las seis caras, incluyendo arriba/abajo, para no emitir caras internas ni dejar caras faltantes en y=15/16.
- C++ empaqueta las seis salidas en el mesh de chunk ya existente; la API de malla completa se conserva para pruebas y fallback.
- Se mantiene el guardado de revisión de chunk + cuatro vecinos antes de publicar un resultado asíncrono.
- Pruebas Rust cubren costuras verticales y validación FFI.
- Pendiente: caché de secciones dirty, upload GPU por sección y perfilado real de FPS/memoria en ARM.

## Fase 3 — terreno, biomas y estructuras
- Se crea generación v7; el sampler v4 conserva la clasificación climática v3 y aplica erosión, crestas y cortes de río deterministas; el builder v7 amplía cámaras/túneles 3D y habilita entradas de cueva solo en tierra firme.
- Los mundos v1–v6 siguen seleccionando sus generadores originales.
- Vegetación v7 calcula anclajes en coordenadas globales; cada chunk coloca solo la porción de tronco/copa que le corresponde, eliminando copas cortadas por fronteras.
- Estructuras MFMod v7 usan offsets de anclaje de chunk vecino; se comparten los bloques del snapshot y cada chunk coloca únicamente su porción local. Los offsets se limitan a ±23 bloques y anclajes vecinos ±1 chunk.
- Pruebas cubren árboles y estructuras que cruzan una frontera, continuidad de muestreo en coordenadas negativas/positivas y determinismo del volumen con ruido de cuevas/minerales.
- Pendiente: validar capturas visuales de biomas/estructuras, densidad de cuevas/minerales y tiempos de generación en ARM.

## Integridad
- No se eliminan IDs, recursos ni mundos.
- No se modifica el formato MFVOX ni se migra ningún mundo existente automáticamente.
- No se retira Java/C++ sin sustituto Rust probado.
- El runtime de mods no se duplica: la política MFMod v1 permanece como objetivo único; las rutas antiguas todavía requieren la fase 8 de retirada.

## Gates obligatorios
1. Todas las pruebas Python.
2. Tests Rust, C++ y ABI.
3. Android Release firmada con certificado persistente, versionCode 56, versionName 1.1.7 y ABI esperadas.
4. Instalación/arranque en emulador, entrada a mundo, pausa/reanudar, guardar/salir y reabrir.
5. ZIP con APK, SHA-256 y evidencia de firma.
6. Prueba física en Android ARM para cerrar rendimiento/táctil.
