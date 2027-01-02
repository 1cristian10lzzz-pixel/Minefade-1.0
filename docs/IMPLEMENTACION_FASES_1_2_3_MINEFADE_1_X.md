# Implementación de las fases 1, 2 y 3 — Minefade 1.x

**Repositorio:** 1cristian10lzzz-pixel/Minefade-1.0  
**Rama:** work/minefade-1x-ten-phase-plan-phase1  
**Base comprobada:** 1.1.15 / versionCode 64.  
**Candidata de esta actualización:** 1.1.17 / versionCode 66.  
**applicationId conservado:** com.minefade.nativeengine.

## Protección de contenido y continuidad

No se sustituye el árbol de Minefade 1.x por otra línea. Se mantienen los IDs de bloques, assets, formatos MFVOX001–004, MFMod v1 y el mismo identificador Android. Los chunks que existen en un guardado se cargan desde el almacenamiento; solo un chunk que todavía no está guardado puede entrar al generador actual. Si un chunk persistido falla al leerse, el gestor lo reintenta y no lo reemplaza con terreno recién generado.

No se eliminan implementaciones de Java/C++ que aún actúan como adaptadores Android, backend GLES o fallback de seguridad. La migración a Rust sigue siendo gradual y respaldada por pruebas.

## Fase 1 — controles, HUD, minimapa, pausa y partidas

### Mejoras conservadas y ampliadas

- Se mantiene el lote multitáctil en el hilo GL, el seguimiento de IDs de puntero y la cancelación de estados transitorios al pausar.
- La pausa libera minería, sprint, comida, ataque y botones mantenidos antes de guardar. Android espera confirmación del guardado y no abandona el mundo silenciosamente si falla.
- El minimapa incremental conserva revisión del mundo, textura de 64×64 y preferencias validadas; el editor HUD aplica un único layout compartido y confirma la escritura persistente.
- Los ajustes de mundo se guardan mediante una sola sustitución atómica de world.json. El sidecar antiguo de modo solo se consulta cuando el catálogo anterior no tiene gameMode.
- La lectura del catálogo está limitada a 16 KiB y consume el archivo completo. Las rutas se canonicalizan dentro del directorio de mundos.
- **Endurecimiento añadido:** se rechazan enlaces simbólicos en la carpeta del mundo, el catálogo, la carpeta/destino de migración heredada y la raíz de exportación.
- La exportación omite entradas simbólicas. El borrado recursivo usa Os.lstat y Os.remove: elimina el enlace, no atraviesa el destino. Esto evita que borrar un mundo pueda recorrer accidentalmente archivos de otro mundo.
- Se añaden regresiones estáticas para los guardas de symlink y el orden seguro de borrado/exportación.

### Estado real

La ejecución Android del commit base 1.1.15 sí pasó compilación Release, firma, verificación de versión/ABI y los smoke tests de inicio y entrada a mundo en emulador. Para esta candidata 1.1.17 hay que repetir el workflow tras el commit final. No se ha ejecutado una actualización in-place sobre un teléfono físico ni una prueba de almacenamiento deliberadamente lleno; esos puntos no se dan por certificados.

## Fase 2 — renderer Rust 2.0 y streaming

### Mejoras conservadas y cobertura

- Meshing greedy por secciones verticales con halo; snapshots inmutables y validación de revisiones de chunk/cuatro vecinos antes de publicar resultados.
- Invalidación por sección y por borde; mallas opacas y transparentes se reemplazan como pareja para evitar que una malla vieja reaparezca.
- Cola de generación/meshing con límite de workers, deduplicación y prioridad por distancia/dirección de cámara.
- Uploads GPU acotados por tiempo, cantidad y bytes. El búfer de transparencia ordenada se limita a un máximo de 25% del presupuesto de residencia y 24.000 triángulos; la capacidad de reserva no crece por encima del presupuesto.
- Se endureció el FFI del mesher de chunk contra overflow de coordenadas y se añadieron pruebas de overflow y normales hacia fuera para las seis caras.

### Validación disponible y pendientes

En el commit base 1.1.15, CI ejecutó correctamente Python, Rust, C++ nativo, Clippy, diagnósticos estáticos C++, Android lint, compilación Release y el arranque/entrada al mundo en el emulador. El trabajo Miri quedó cancelado y no se presenta como aprobado. Siguen pendientes GPU físicas Adreno/Mali, mediciones p50/p95/p99 de frame-time y memoria, y revisión visual en dispositivos reales. La nueva candidata debe pasar otra vez la suite completa sobre su propio SHA.

## Fase 3 — generación, biomas y estructuras

### Arquitectura unificada ya existente

El único sampler activo de chunks nuevos es Rust. Usa ruido determinista por coordenadas de mundo, clima por temperatura/humedad, continentes, erosión y crestas; biomas heredados y variantes añadidas; corredores de ríos y costas compartidos en coordenadas globales; cuevas/túneles/cámaras, acuíferos y lava profunda; vetas minerales por profundidad; vegetación, árboles propios y estructuras recortadas a los chunks vecinos.

El metadato antiguo de generación no selecciona un generador diferente. Los chunks guardados siguen siendo voxels persistidos y no se vuelven a generar.

### Cambios de esta tanda

- Los FFI de muestreo por chunk y construcción de volumen verifican el rango completo de coordenadas de mundo antes de exponer buffers mutables o limpiar el volumen de salida.
- La carga de snapshots de estructura ahora valida todos los rangos first_block + block_count y los offsets de anclaje antes de escribir ruinas o bloques. Un paquete de mod inválido falla sin dejar una estructura a medio colocar ni cambiar el chunk.
- Se añadieron pruebas Rust con sentinelas para confirmar que coordenadas extremas no modifican buffers de columnas, ruido o voxels.
- Se añadió una regresión que fuerza una ubicación donde el algoritmo colocaría una ruina y comprueba que un offset inválido es rechazado antes de escribir cualquier bloque.
- Se amplían las pruebas Python de integración para proteger la prevalidación del FFI y confirmar que los chunks persistidos se cargan antes de generar terreno nuevo.

### Lo que aún falta para cerrar la fase 3

- Ejecutar los tests de este commit en CI y revisar cualquier salida de Miri/UB checks.
- Ejecutar golden seeds y comparar mallas/voxels entre órdenes de carga distintos; medir tiempo de generación y p95 durante exploración en teléfonos ARM modestos.
- Verificar visualmente transiciones entre biomas, ríos y costas, distribución real de mineral, cuevas conectadas y estructuras en fronteras con cargas de chunks asíncronas.
- Comprobar en dispositivo físico que guardar y reabrir no altera los chunks históricos ni crea huecos entre regiones antiguas y nuevas.

No se marca la fase como certificada solo por añadir el código o por pasar un build.

## Validación de la actualización 1.1.17

La canalización oficial .github/workflows/android-apk.yml debe producir una Release no depurable, firmada con el certificado persistente. Debe verificar versionCode 66, versionName 1.1.17, ABI, firma, instalación y recorrido de arranque/entrada a mundo/pausa/reanudación/guardado en emulador.

La APK 1.1.15 del commit anterior no es el artefacto de esta actualización y no debe instalarse como si incluyera estos cambios. La APK 1.1.17 solo se distribuye cuando el workflow del SHA final termina correctamente. Las pruebas físicas en ARM siguen siendo una comprobación aparte.

## Comandos de validación

```sh
python3 -m pytest -q tests
bash tests/run-world-tests.sh
cargo fmt --manifest-path rust-core/Cargo.toml -- --check
cargo test --manifest-path rust-core/Cargo.toml
cargo clippy --manifest-path rust-core/Cargo.toml --all-targets -- -D warnings
gradle --no-daemon :app:assembleRelease
```


## Nota de continuidad — candidata 1.1.17

La Fase 4 comienza con una primera migración verificada por contrato: el tick de hambre, agotamiento, regeneración, inanición y enfriamiento se ejecuta en Rust. Los eventos de colisión/caída continúan determinados por el mundo C++; Rust devuelve el daño de inanición y el motor lo aplica por la ruta común de armadura/muerte. El sidecar `.survival` mantiene su versión/campos y los mundos MFVOX anteriores conservan sus datos.

El smoke test de Android espera ahora el marcador nativo de pausa/reanudación después del evento del botón. La candidata anterior alcanzó el mundo y activó la pausa, pero el test consultó logcat antes de que apareciera el segundo marcador.

La Fase 4 sigue abierta: faltan persistencia de objetos soltados, más alimentos/cocción, equilibrio de combate, pruebas prolongadas de inventario y validación física. Esta tanda no se presenta como cierre de la fase.


## Continuidad de las 10 fases — candidata 1.1.18

La Fase 4 amplía la migración a Rust de la supervivencia y ahora persiste drops del mundo en `.drops`; el sidecar se valida y reemplaza atómicamente sin alterar MFVOX. Las fases 1–3 mantienen sus correcciones de guardado, renderer y generador único; Fases 5–9 conservan sus sistemas actuales de IA/navegación, fluidos Rust, MFMod v1, LAN y UI RmlUi; Fase 10 continúa retirando lógica portable de C++/Java solo tras pruebas de equivalencia.

**Candidata actual:** 1.1.18 / versionCode 67. Ninguna fase se considera cerrada solo por tener parte de su código implementada.
