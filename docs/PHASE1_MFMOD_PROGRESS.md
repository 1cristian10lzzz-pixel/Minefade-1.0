# MFMod — consolidación del sistema único

Este documento sustituye las notas históricas de migración. La implementación vigente está definida en `docs/MFMOD_V1_SPEC.md`.

## Contrato único

- Un solo archivo importable: `.mfmod`, ZIP con `format: "MFMod"` y `format_version: 1`.
- Un solo validador e instalador Rust; Java solo entrega el URI y presenta los errores.
- Un solo runtime nativo C++ para registrar bloques, objetos, recetas, entidades, biomas, estructuras, eventos y recursos ya soportados.
- Dependencias y orden de carga resueltos por Rust.
- Fingerprint y mapa estable de IDs persistidos por mundo.
- No se admiten archivos planos, `.mfmod2`, `.mfmod3`, manifiestos v2/v3 ni migración automática. Los autores deben reconstruir sus paquetes con la especificación actual.
- Los paquetes antiguos no se borran automáticamente del almacenamiento, pero quedan fuera del listado, la activación y el runtime. No se cambia ni elimina contenido de mundos guardados.

## Cambios de esta consolidación

- Importador Android: acepta exclusivamente `.mfmod` canónico y delega en `importModV1`.
- Biblioteca de mods: solo descubre directorios con manifiesto MFMod v1 válido.
- Se retiraron rutas Java de importación v2/v3, conversores automáticos, lectores de archivos planos y validadores instalados heredados.
- Registro nativo: solo reconoce manifiestos v1 y marcador `.enabled`.
- ABI Rust: se retiró el verificador instalado v3; permanece un solo verificador de integridad v1.
- Se retiraron `tools/mfmod2.py`, `tools/mfmod3.py`, sus pruebas y las especificaciones conflictivas de paquetes antiguos.

## Pendiente de certificación

- Ejecutar pruebas Python, Rust, C++ y Android tras la consolidación.
- Probar importación, rechazo con errores accionables, activación/desactivación, dependencias, recursos, rollback y huella por mundo.
- Probar dos dispositivos LAN con idénticos paquetes y comprobar que una diferencia de huella rechaza la sesión.
- Entregar APK firmado solo después de instalación y arranque verificados.

No se declara terminado el sistema MFMod hasta superar estas pruebas.
