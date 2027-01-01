# Ejecución de las fases 1 y 2 — Minefade 1.x

**Base Android:** 1.1.15 / versionCode 64.  
**Rama aislada:** `work/minefade-1x-ten-phase-plan-phase1`.  
**Regla de publicación:** no cambiar todavía el versionCode ni entregar APK hasta validar el SHA final y su firma persistente. Los cambios se aplican sobre la línea 1.x; no se importa Minefade 2.x.

## Fase 1 — estabilidad, controles, HUD, minimapa y partidas

### Cambios realizados en esta tanda
- Se corrigió una escritura dividida de ajustes: `updateWorldSettings` ahora publica todos los ajustes mediante una sola sustitución atómica y durable de `world.json`. Ya no actualiza `world.json` y `world.mfworld.mode` como dos transacciones separadas.
- El sidecar binario `world.mfworld.mode` queda como compatibilidad de lectura exclusivamente para catálogos antiguos que no tengan `gameMode`. Un sidecar obsoleto ya no puede pisar los ajustes modernos tras un cierre interrumpido.
- La lectura de `world.json` comprueba el tamaño máximo y consume el archivo completo en un bucle; no supone que una única llamada a `FileInputStream.read` complete la lectura.
- Las rutas de mundo se canonicalizan y se restringen al directorio de mundos antes de leer o escribir.
- Se rechaza un enlace simbólico en `world.json.tmp` para impedir que el escritor siga un temporal manipulado fuera del directorio del mundo.
- Se añadieron regresiones para atomicidad de ajustes, recuperación del sidecar antiguo, fsync/rename, límites de rutas, temporales simbólicos y lecturas parciales.
- Se conserva el trabajo anterior: lote multitáctil en el hilo GL, cancelación de punteros al pausar, guardado durable del mundo y sidecars, minimapa incremental, editor de HUD y recuperación de contexto EGL.

### Verificación pendiente
- Ejecutar todos los tests Python, Rust y C++ del commit final.
- Ejecutar el APK Release firmado en emulador: instalación, primer arranque, crear mundo, entrar, mover/atacar/minar, abrir/cerrar mapa e inventario, pausar/reanudar, guardar, salir y reabrir.
- Probar en Android ARM físico; CI/emulador no sustituye esta comprobación.
- Verificar que una actualización sobre la instalación anterior conserva firma, mundos, sidecars, ajustes y mods.

**Estado Fase 1:** código endurecido y pruebas añadidas; todavía no certificada.

## Fase 2 — renderer Rust 2.0 y streaming de chunks

### Arquitectura preservada y revisada
- Rust produce las mallas opacas; C++ conserva el adaptador OpenGL ES y el hilo EGL propietario.
- Meshing greedy por secciones verticales de 16 bloques, con halo de un bloque para vecinos horizontales y verticales.
- Los snapshots de chunks son inmutables para los workers; el resultado solo se publica si coinciden las revisiones del chunk fuente y de sus cuatro vecinos.
- La edición de bloques invalida únicamente las secciones necesarias, incluyendo la sección vecina cuando se edita en un límite vertical; los cambios de borde invalidan chunks adyacentes.
- Los uploads GPU están limitados por número de chunks, bytes, tiempo y presupuesto de memoria; se priorizan chunks cercanos y se desalojan los lejanos.
- Opacos y transparentes se sustituyen como pareja; una malla vieja no puede volver a mostrar bloques que ya fueron retirados.
- La visibilidad por frustum usa AABB conservadoras; ante cámara o bounds inválidos, Rust deja el chunk visible para evitar desapariciones.
- Se mantienen el formato MFVOX y los bloques/IDs existentes. La generación de chunks ya guardados no se rehace.

### Cambios de esta tanda
- Se endureció el FFI del mesher de chunk completo: ahora valida que multiplicar las coordenadas de chunk por 16 no desborde antes de construir vértices absolutos. El mesher de secciones ya tenía esa validación.
- Se añadieron pruebas Rust para rechazar coordenadas extremas en el FFI y comprobar que las seis normales de las caras de una sección apuntan hacia fuera.
- Se añadieron checks de integración Python para evitar que se retire accidentalmente esta validación o sus pruebas.

### Verificación pendiente
- Ejecutar `cargo test`, `cargo fmt --check`, el build Release Rust y el binario de pruebas C++.
- Ejecutar las regresiones de caras fantasma, caras faltantes, cavidades, bloques parciales, vecinos de chunk, límites verticales, coordenadas negativas y ediciones rápidas.
- Compilar GLES y ejecutar en GPU Adreno y Mali; comprobar transparencias, atlas, pérdida/restauración de EGL y presión de memoria.
- Medir p50/p95/p99 de frame time, coste de meshing, bytes de upload y memoria residente. No se anotan FPS inventados ni resultados de dispositivos no probados.

**Estado Fase 2:** endurecimiento del FFI y cobertura geométrica añadidos sobre el renderer existente; falta la batería completa de CI y pruebas físicas. No se afirma que el renderer 2.0 esté terminado.

## Comandos de validación oficial

```sh
python3 -m pytest -q tests
bash tests/run-world-tests.sh
cargo fmt --manifest-path rust-core/Cargo.toml -- --check
cargo test --manifest-path rust-core/Cargo.toml
gradle --no-daemon :app:assembleRelease
```

La canalización `.github/workflows/android-apk.yml` sigue siendo la fuente oficial para la APK firmada y las pruebas de arranque/entrada al mundo. Solo el artefacto del SHA final que pase todos los pasos se podrá distribuir.
