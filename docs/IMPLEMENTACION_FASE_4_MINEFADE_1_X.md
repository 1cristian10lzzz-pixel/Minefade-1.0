# Implementación inicial de la Fase 4 — Minefade 1.x

**Versión candidata:** 1.1.18 / versionCode 67  
**Repositorio:** 1cristian10lzzz-pixel/Minefade-1.0  
**Rama:** work/minefade-1x-ten-phase-plan-phase1

## Alcance implementado

- Se extrajo a Rust el tick portátil de supervivencia: agotamiento, gasto de hambre, regeneración, inanición y enfriamiento de daño.
- Actividad diferenciada: inactividad, caminar, correr y agacharse tienen tasas diferentes. Correr consume más que caminar y agacharse reduce el gasto.
- El FFI valida punteros, normaliza NaN/infinitos y limita cada paso a 50 ms.
- La regeneración exige hambre suficiente, resta una unidad de hambre y no revive a un jugador con salud cero.
- La inanición devuelve daño cada ocho segundos; C++ lo aplica por la ruta común de armadura, mensajes y muerte.
- Se añadieron pruebas Rust para tasas de actividad, regeneración, inanición, modo pacífico, datos no finitos y delta excesivo.

## Compatibilidad preservada

- El sidecar `.survival` mantiene la misma magia, versión, longitud y campos de salud/hambre.
- MFVOX001–004, IDs de bloques, IDs de inventario, persistencia de armadura/durabilidad y MFMod v1 no cambian.
- Java continúa como adaptador Android; colisiones, detección de cactus/caídas, rendering y HUD mantienen sus subsistemas existentes.
- Los chunks guardados no se regeneran.

## Corrección de validación Android

El diagnóstico de 1.1.16 confirma que el APK se instaló, arrancó, entró al mundo, compiló y enlazó el shader, abrió/cerró el mapa y activó la pausa. El test falló por una carrera: consultó logcat inmediatamente después de `HUD action received: pause`, antes de que llegara `HUD pause state: visible=1 paused=1`. La nueva prueba espera ese marcador por separado, igual que al reanudar.

## Pendiente para cerrar la Fase 4

- Completar alimentos/nutrición mediante definiciones de contenido, además de cocción/cultivos donde el catálogo lo permita.
- Mejorar línea de visión, balance de daño, loot y estados de combate de entidades.
- Probar intercambios con falta de espacio, guardado interrumpido, reapertura y mundos de versiones previas.
- Medir y validar en dispositivos físicos Adreno/Mali; SwiftShader no representa rendimiento de una GPU móvil.

La fase sigue **en desarrollo**. La aprobación del código y APK depende del CI completo de este SHA; la validación física permanece separada.


## Persistencia de objetos soltados — 1.1.18

El contenido de `DroppedItemSystem` ahora se serializa a `.drops`, separado de MFVOX y de `.survival`. Cada registro conserva posición, velocidad, ID, cantidad y edad para reanudar la física sin reiniciar el movimiento.

El encabezado tiene magic `MFDROP1`, versión 1 y un máximo de 2.048 registros. La carga exige tamaño exacto, archivo regular sin enlace simbólico, valores finitos y rangos acotados. `Restore` usa un vector temporal y solo intercambia el estado si todos los registros son válidos; un archivo corrupto no aplica datos parciales ni modifica el estado cargado. Los IDs de mod por encima del rango vanilla se conservan aunque el mod no esté activo temporalmente.

La escritura usa el writer atómico endurecido (temporal, fsync, rename y fsync de directorio). Las pruebas nativas verifican restauración, rechazo de infinitos/edades negativas y conservación del snapshot anterior ante datos inválidos.

La Fase 4 sigue abierta: faltan nutrición amplia, cocción/cultivos, inventario prolongado y equilibrio de combate.
