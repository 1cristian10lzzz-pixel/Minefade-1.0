# Minefade 1.0.x — plan de cierre de las mejoras de la guía

**Base de trabajo:** `main` (Minefade 1.0.2, commit `ee1cef57b25fa56812659751b717177300eb8cdb`).  
**Rama:** `work/phase1-2-completion`.  
**Regla:** no modificar `main`, no cambiar el applicationId ni el certificado, no borrar ni regenerar chunks existentes y no crear un segundo runtime de mods.

Este documento separa lo que ya existe de lo que todavía necesita implementación y pruebas. No marca como completado un trabajo que solo compila.

## Fase 1 — seguridad de mundos, guardado y ciclo de vida Android

### Ya existe en ramas de trabajo anteriores (no asumir integrado en main)
- Compatibilidad de lectura de mundos MFVOX001–004.
- Guardado con archivo temporal y respaldo en las rutas revisadas de las ramas 1.1.5.
- Pruebas nativas para preservar bloques de mundos antiguos y rechazar archivos corruptos.
- Instrumentación de etapas de carga y pruebas automatizadas de creación/entrada/reentrada en ramas posteriores.

### Pendiente de portar y verificar sobre la línea 1.0.x
1. Comparar y portar selectivamente la secuencia segura de carga: datos, spawn, mesh CPU, upload GPU y activación de UI.
2. Mantener OpenGL en el hilo EGL; añadir cancelación y liberación idempotente de recursos parciales.
3. Añadir recuperación al siguiente arranque usando ApplicationExitInfo, logcat y clasificación crash/OOM/ANR/EGL/JNI.
4. Fortalecer el guardado: flush/fsync, validación del temporal, rename atómico, backup recuperable y recuperación de .tmp/.bak.
5. Validar inventario, posición, sidecars y datos de mods antes de aplicar un guardado.
6. Probar fallos inducidos: archivo truncado, checksum incorrecto, disco lleno, cierre forzado durante escritura y permisos denegados.
7. Automatizar 20 ciclos de crear/entrar/pausar/guardar/salir/reabrir y 10 interrupciones forzadas.
8. Ejecutar la matriz en emulador y dispositivo ARM real. La emulación x86_64 no sustituye esta prueba.

**Cierre obligatorio:** mundos nuevos y antiguos abren sin pérdida; los cierres interrumpidos recuperan el último guardado válido; cero crash/ANR en la matriz acordada. No publicar APK antes de ello.

## Fase 2 — renderer, chunks, streaming y memoria

### Ya existe en ramas de trabajo anteriores (no asumir integrado en main)
- Generación determinista y versionada.
- Pipeline de generación asíncrona con deduplicación y límite de trabajos.
- Caché de mallas por chunk, revisiones y dirty invalidation.
- Greedy meshing opaco y geometría transparente separada.
- Pruebas de límites X/Z, oclusión de bloques parciales, LOD/frustum y publicación asíncrona.
- Regresión de edición repetida en bordes de chunks.

### Pendiente
1. Auditar y portar las mejoras de meshing al HEAD de main sin copiar ramas enteras ni sobrescribir cambios posteriores.
2. Dividir el trabajo de malla por secciones 16×16×16 con snapshots inmutables y halo de vecinos.
3. Crear un oráculo de caras visibles que compare mesher de referencia y greedy mesher para seis direcciones, coordenadas negativas, esquinas, túneles, cavidades y bloques parciales.
4. Separar SOLID/CUTOUT/TRANSLUCENT/FLUID y no ocultar caras cuando la oclusión sea incierta.
5. Rechazar resultados de mesh obsoletos por epoch/revisión; publicar malla vacía para borrar geometría vieja.
6. Mantener pool de workers persistente, cola acotada, cancelación, backpressure y upload exclusivamente en EGL.
7. Implementar almacenamiento regional con índice, checksums y journal/copy-on-write; carga bajo demanda y caché LRU con presupuesto.
8. Persistir chunks dirty antes de expulsarlos; nunca descartar cambios no guardados.
9. Recuperar escrituras regionales interrumpidas y migraciones sin regenerar voxels antiguos.
10. Medir p50/p95/p99 de generación, meshing, upload y frame time, junto a RAM Java/nativa/GPU.
11. Perfilar ARM64 en al menos un dispositivo Mali y uno Adreno si están disponibles; registrar modelo, Android, ABI, renderer y condiciones térmicas.
12. Probar exploración prolongada, coordenadas negativas y mundos cercanos al límite de 4096 chunks.

**Cierre obligatorio:** cero diferencias en el oráculo geométrico; ninguna malla obsoleta visible; memoria y colas acotadas; chunks dirty nunca perdidos; métricas comparables con la base.

## Fase 3 — juego completo, contenido, mods y LAN

Se deja para después de cerrar las fases 1 y 2:
- ampliar supervivencia, combate, IA, pathfinding, loot y persistencia de entidades;
- completar biomas, estructuras multi-chunk, dimensiones y fluidos;
- ampliar MFMod v1 con hooks tipados, capacidades, scopes, recommends/suggests, lockfile y rollback;
- LAN autoritativa, handshake de versiones/mods, sincronización de chunks y reconexión;
- UI, accesibilidad y contenido de ejemplo end-to-end;
- migración gradual de sistemas a Rust con ABI C versionada.

## Reglas comunes de integración
- Mantener una sola línea Minefade 1.0.x, un solo paquete MFMod v1 y un solo runtime.
- Los formatos MFMod históricos solo se admiten como importación/conversión; no como runtimes paralelos.
- No ejecutar JAR/DEX/SO/APK arbitrarios de mods.
- No cambiar generationVersion ni el formato de mundo sin migración reversible y pruebas golden.
- Mantener la firma, applicationId y ABIs de distribución.
- Ejecutar Python, Rust y C++; compilar APK ARM64/ARMv7; verificar firma; instalar sobre la versión anterior; crear/guardar/reabrir mundos; adjuntar logs y artefactos.
- Una fase solo se marca completa cuando pasa sus criterios de cierre; documentación o compilación por sí solas no bastan.

## Estado inicial de esta rama
Esta rama contiene el plan y la matriz de aceptación. No afirma que las fases 1 y 2 estén implementadas ni aprobadas. La implementación debe ser selectiva, con commits pequeños y pruebas por subsistema.
