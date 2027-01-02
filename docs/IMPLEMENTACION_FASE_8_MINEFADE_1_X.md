# Implementación de la Fase 8 — límites de entrada LAN

**Versión candidata:** 1.1.19 / versionCode 68  
**Repositorio:** 1cristian10lzzz-pixel/Minefade-1.0  
**Rama:** work/minefade-1x-ten-phase-plan-phase1

## Cambio

- Se incorpora un lector de líneas acotado para el transporte TCP. Máximo: 4.096 caracteres por mensaje.
- El límite se aplica al handshake HELLO y a los flujos de mensajes del cliente y del anfitrión.
- El lector deja de acumular datos en un String ilimitado con `BufferedReader.readLine()`; lee incrementalmente y aborta con `IOException` cuando excede el máximo.
- Se conserva el framing newline UTF-8 del protocolo v4 y se limpia el CR final para compatibilidad CRLF.
- El diario host de 16.384 cambios sigue intacto. `Peer.sendBatch` envía cada edición de bloque como una línea separada; por eso el tamaño del snapshot no se confunde con el tamaño de una línea.

## Compatibilidad y seguridad

No se modifica la gramática ni los campos del protocolo, la identidad de jugador, la huella MFMod, las ABI Rust ni los formatos MFVOX. Los clientes de la misma versión siguen usando el protocolo v4. Una línea demasiado grande se trata como conexión inválida y se cierra mediante la ruta de limpieza ya existente.

## Pruebas añadidas

- El handshake usa el lector limitado.
- El loop de host y de cliente usan el mismo lector.
- Se verifica que no queden llamadas a `readLine()` sin límite.
- Se comprueba el máximo y la excepción al excederlo.
- Se mantiene el test de sincronización de snapshots antes de mensajes live.

## Pendiente

Probar reconexiones con el diario completo, Wi-Fi con pérdida/latencia, ocho jugadores y dos dispositivos físicos. La fase 8 sigue abierta hasta demostrar autoridad del host y sincronización sin divergencias en hardware real.
