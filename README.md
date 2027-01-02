# Minefade 1.0

Repositorio principal y exclusivo de la línea **Minefade 1.x**. No importar código, assets ni flujos desde Minefade 2.0/2.x.

## Estado actual

- Versión candidata de esta actualización: **1.1.19** (`versionCode 68`), continuando sobre la base 1.1.15 (`versionCode 64`); la última release publicada que sirve de base es 1.1.5 (`versionCode 53`).
- `applicationId`: `com.minefade.nativeengine`.
- Motor nativo: Java/Android + C++/OpenGL ES + Rust.
- Sistema de mods activo: **un único MFMod v1**. Se retiraron los importadores, verificadores, registro nativo y herramientas v2/v3, además de la importación de archivos planos. Los paquetes antiguos quedan archivados y no se cargan ni migran automáticamente; sus archivos no se borran. Los autores deben reconstruir sus mods con `docs/MFMOD_V1_SPEC.md`.
- Rama de trabajo actual: `work/minefade-1x-ten-phase-plan-phase1` (derivada de `work/1.1.12-phases1-3-completion`).  
- Auditoría completa y hoja de ruta consolidada de cinco fases: `docs/AUDITORIA_Y_PLAN_5_FASES_MINEFADE_1_1_9.md`.

## Compilación y validación

El flujo oficial es [android-apk.yml](.github/workflows/android-apk.yml). Ejecuta generación determinista de recursos, pruebas Python, Rust y C++, compilación Android, verificación de paquete/firma y prueba de entrada y reentrada a un mundo en emulador.

Una compilación no se considera validada solo porque el APK se haya generado. Para publicar una Release deben pasar también las pruebas de arranque, entrada al mundo, minimapa, pausa/reanudación, guardado y reentrada.

**Última validación de la base anterior:** el workflow Android #1650 pasó Python, Rust, C++, compilación y verificación de firma; el test de entrada al mundo falló al buscar el selector inglés `Got it`, mientras la interfaz mostraba el diálogo localizado de diagnóstico. La candidata 1.1.15 incorpora el cierre durable del catálogo de mundos, meshing Rust por secciones verticales con pruebas de caras, máscaras de trabajo sin asignaciones temporales, generación actual con ríos y costas continuos, cuevas más conectadas y anclas de árboles/estructuras estables entre chunks; los bloques guardados de mundos antiguos se conservan y todas las zonas nuevas usan un único generador actual. La compilación de distribución debe validarse en el workflow del commit final; no se declara una APK distribuible mientras las pruebas Android no concluyan correctamente.

**Compatibilidad de mundos:** MFVOX001–004 siguen siendo legibles. Los chunks guardados no se regeneran; al abrir una partida antigua, el metadato se normaliza y todo chunk nuevo se crea con el generador actual. No hay selección de generadores antiguos por partida.

## Implementación de fases 1, 2 y 3

Cambios, pruebas y pendientes: [docs/IMPLEMENTACION_FASES_1_2_3_MINEFADE_1_X.md](docs/IMPLEMENTACION_FASES_1_2_3_MINEFADE_1_X.md). El commit anterior 1.1.15 superó la validación Android y el arranque/entrada al mundo en emulador; esta actualización 1.1.16 requiere repetir CI sobre su SHA final. Miri y pruebas físicas ARM/Mali siguen sin certificarse.

## Plan maestro de 10 fases

La hoja de ruta ampliada y sus criterios de aceptación están en [docs/PLAN_MAESTRO_10_FASES_MINEFADE_1_X.md](docs/PLAN_MAESTRO_10_FASES_MINEFADE_1_X.md). La Fase 1 reutiliza y endurece los controles, HUD, minimapa, pausa y guardado; incorpora defensa contra enlaces simbólicos al migrar, exportar, leer y borrar mundos. La validación de esta actualización depende del CI del SHA final y de pruebas físicas. No se considera distribuible ninguna APK candidata sin esos resultados.

## Plan consolidado de cinco fases

1. **Controles, HUD, minimapa, pausa y guardado.** Ya se agrupan los eventos multitáctiles, se limpian punteros/controles al pausar y los sidecars de mundo se reemplazan con escritura durable y atómica. Falta cerrar las pruebas de ciclo de vida, restauración y guardado en Android.
2. **Renderer 2.0, chunks, terreno, biomas y estructuras.** Se conserva el mesher Rust por secciones, la validación de caras y un solo generador para chunks nuevos de mundos antiguos y nuevos. Faltan pruebas ARM/Mali, blending de bordes entre terreno guardado y nuevo y correcciones visuales adicionales.
3. **Jugador, objetos, entidades, supervivencia y combate.** Hay movimiento, combate Rust, mitigación de armadura, durabilidad y navegación local; faltan IA completa, loot tables, equilibrio y pruebas de sesiones largas.
4. **Agua, fluidos, natación, clima y ambientes.** Agua/lava usan lotes Rust con snapshots y reacciones en seis caras. Faltan niveles, recipientes, persistencia avanzada, lluvia, nieve y clima.
5. **Interfaces, ajustes, mods, LAN y migración final a Rust.** El único contrato activo de mods es MFMod v1 con verificación de integridad y rango SemVer desde Rust. Faltan terminar interfaces, replicación LAN autoritativa, más sistemas Rust y retirar Java solo después de validar sustitutos.

Las cinco fases siguen en desarrollo; no se declara completada ninguna por tener solo una parte implementada. El ABI nativo actual es 8. La actualización se etiqueta como candidata 1.1.16 / versionCode 65; solo se distribuirá el APK del SHA que vuelva a pasar firma, ABI, instalación y recorrido Android.

## Reglas del repositorio

- Mantener aquí únicamente el código y los recursos necesarios para Minefade 1.x.
- No sobrescribir el motor con Minefade 2.0/2.x.
- No borrar código, assets, pruebas ni documentación técnica de 1.x sin comprobar antes sus dependencias.
- No guardar claves privadas, contraseñas ni secretos de publicación en Git.
- Mantener una única canalización Android oficial para evitar builds duplicados con números de versión obsoletos.
- Conservar el mismo `applicationId` y certificado de firma para actualizaciones instalables sobre versiones anteriores.

## Trabajo pendiente prioritario

1. Cerrar la validación Android de la fase 1 y confirmar el recorrido completo de mundo/pausa/guardado.
2. Medir y corregir el renderer/streaming en dispositivos ARM, sin regresiones de caras ni chunks.
3. Completar catálogo y contenido de terreno, biomas, entidades, animaciones, combate, agua y clima.
4. Completar el runtime único MFMod v1 y el multiplayer LAN autoritativo.
5. Publicar APK/ZIP solo después de pasar todas las pruebas de firma, emulador y dispositivo.


Una ejecución CI anterior de 1.1.13 detectó pruebas Python que aún exigían coordenadas fijas y metadatos 1.1.11/60; se han actualizado para validar los límites táctiles reales de RmlUi, los contratos actuales del minimapa/navegación y la versión leída desde Gradle. La compatibilidad del ejemplo MFMod v1 se amplió a la línea 1.1.x. La siguiente ejecución debe confirmar estas correcciones antes de generar una APK.


### Correcciones adicionales de renderizado y entrada — candidata 1.1.15

- Android obtiene ancho, alto, tamaño de celda, número de tiles y SHA-256 del atlas desde `minefade_block_catalog.json`, el mismo manifiesto del que se genera el header nativo. Se elimina la dimensión fija que dejó el atlas de 414 bloques mientras el generador ya producía un catálogo mayor.
- El atlas se valida por longitud y SHA-256 antes de enviarlo al JNI; si sus píxeles están dañados, el fallback se genera con exactamente las dimensiones del manifiesto.
- La textura del minimapa conserva sus dimensiones GPU reales y usa `glTexImage2D` cuando el tamaño cambia; mantiene `glTexSubImage2D` solo cuando la asignación ya coincide.
- El smoke test traduce los límites de RmlUi desde el origen real de `GLSurfaceView` a coordenadas absolutas de pantalla, incluyendo los insets de Android en horizontal.


### Minefade 1.1.15 — correcciones y mejora de simulación

- Android carga el atlas a partir del manifiesto generado y compara longitud y SHA-256 antes de entregarlo al motor nativo; los iconos de inventario y el atlas de reserva usan esa misma distribución.
- El minimapa detecta si cambió el tamaño GPU y reasigna el almacenamiento antes de copiar píxeles; ya no hace una subcopia de 64×64 dentro de una textura que todavía mida 32×32.
- El cierre del mapa y los botones HUD se miden desde el origen real de GLSurfaceView, no desde el origen de la ventana, para compensar insets Android.
- El escaneo de fluidos usa un cursor rotatorio y un presupuesto máximo por tick, evitando reiniciar siempre en la misma esquina del área cercana al jugador.
- Se corrige un fallo del smoke test de pausa que impedía validar una APK que había instalado y arrancado correctamente.

Esta candidata conserva applicationId, firma persistente, IDs de bloques, MFVOX y MFMod v1. La validación final de Android sigue siendo obligatoria antes de distribuir el APK.

- El selector de clima y el calendario de lluvia/tormenta/rayos se ejecutan en Rust mediante un estado C ABI versionado; C++ sigue dibujando los efectos y consume el evento de trueno, sin mover ni guardar el estado meteorológico en MFVOX.

- La prueba Android de pausa usa ahora el rectángulo real que entrega RmlUi y el origen de la superficie GL; deja de aproximar el botón por una posición fija de la barra superior.


### Minefade 1.1.15 — diagnóstico seguro de guardado MFMod

- La validación del sidecar `.modids` registra el motivo exacto del rechazo y su origen (archivo previo, bloque guardado, inventario o armadura). No borra ni sobrescribe un mapa anterior si está corrupto o entra en conflicto.

- Corregido el guardado de mundos recién creados: la ausencia normal del sidecar `.modids` ya no se confunde con un enlace simbólico. La comprobación anti-symlink sólo se aplica si el archivo existe; los archivos previos inválidos siguen preservándose.


### Minefade 1.1.15 — HUD RmlUi limpio

- Sustituidos los glifos Unicode ausentes por etiquetas ASCII legibles en los controles táctiles, mapa, inventario, perspectiva y barras de estado; conservados IDs, callbacks y zonas táctiles.
- Eliminadas declaraciones RCSS que la versión de RmlUi no soporta (sombras de texto, transiciones, `inherit`, `stretch` como valor de justificación y radio porcentual) y una asignación de `background-image: none` que generaba advertencias. El menú de pausa y el mapa mantienen su estructura y callbacks.


## Última actualización de fases 1–3

La implementación incremental se registra en docs/IMPLEMENTACION_FASES_1_2_3_MINEFADE_1_X.md. Se mantiene la compatibilidad MFVOX y el generador único de chunks nuevos; la eliminación segura de enlaces simbólicos protege el guardado de mundos y las estructuras de mods se validan completamente antes de alterar voxels. No se cambian los IDs de bloques ni el applicationId.


## Fase 4 — jugador, inventario y supervivencia

En 1.1.17 el cálculo de hambre, agotamiento, regeneración, inanición y enfriamiento de daño pasa a Rust. Caminar, correr y agacharse tienen un gasto distinto. C++ conserva colisiones, presentación HUD y adaptadores Android; el sidecar existente y MFVOX no cambian. El smoke test espera el marcador nativo de pausa/reanudación después del evento de toque, evitando falsos fallos por lecturas de log demasiado tempranas.

Informe: [docs/IMPLEMENTACION_FASE_4_MINEFADE_1_X.md](docs/IMPLEMENTACION_FASE_4_MINEFADE_1_X.md).


### Fase 4 — persistencia de objetos soltados

La candidata 1.1.18 guarda y restaura objetos tirados mediante el sidecar versionado `.drops`. Cada registro conserva posición, velocidad, ID, cantidad y edad. La carga valida tamaño exacto, archivo regular sin enlace simbólico, valores finitos y rangos; la restauración es transaccional. Los IDs de mods desconocidos se conservan para no perder drops cuando un paquete no está activo temporalmente. MFVOX y `.survival` no cambian.


### Fase 8 — límite de entrada del transporte LAN

La candidata 1.1.19 limita cada línea TCP entrante a 4.096 caracteres antes de parsearla. Las ediciones del diario de reconexión siguen enviándose en líneas individuales, por lo que se mantienen hasta 16.384 cambios recientes sin permitir que un solo mensaje crezca sin límite.

Detalle: [docs/IMPLEMENTACION_FASE_8_MINEFADE_1_X.md](docs/IMPLEMENTACION_FASE_8_MINEFADE_1_X.md).
