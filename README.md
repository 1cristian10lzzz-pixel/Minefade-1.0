# Minefade 1.0

Repositorio principal y exclusivo de la línea **Minefade 1.x**. La base de desarrollo y distribución vigente se mantiene en la línea 1.1.5; no se debe reemplazar por código de otra línea histórica sin una migración revisada.

## Estado actual

- Versión Android de referencia: **1.1.6** (`versionCode 55`).
- `applicationId`: `com.minefade.nativeengine`.
- Motor: Android + C++20/OpenGL ES 3 + núcleo Rust integrado por C ABI.
- Sistema de mods en consolidación: MFMod v1 es el formato canónico del runtime; los creadores deben actualizar sus paquetes a esa API.
- Rama de referencia: `release/1.1.5-repository-refresh`.
- Auditoría y plan maestro: [Auditoría completa y plan de cinco fases](docs/AUDITORIA_COMPLETA_MINEFADE_1_1_5_PLAN_5_FASES.md).
- Estudio de referencias aportadas: [Referencias técnicas y licencias](docs/REFERENCIAS_TECNICAS_CODIGO_APORTADO.md).

## Base de trabajo y continuidad

La rama `main` y la línea `release/1.1.5-repository-refresh` tienen historial divergente. No usar `main` como base de las mejoras 1.1.5 hasta reconciliar el historial. La rama `work/1.1.5-complete-audit-five-phases` parte del commit `083a32f15866d4d4d05435c7b8d0523852a2b3b9` y añade la auditoría, sin modificar `main` ni eliminar ramas existentes.

Las revisiones de biomas V6 y controles táctiles siguen siendo ramas/PR separados. No se fusionan automáticamente: primero deben reconciliarse con la base 1.1.5 y volver a pasar CI.

## Compilación y validación

El flujo oficial es [android-apk.yml](.github/workflows/android-apk.yml). Ejecuta generación determinista de recursos, pruebas Python, Rust y C++, compilación Android, verificación de paquete/firma y pruebas de arranque/entrada al mundo en emulador.

La ejecución #845 del PR de biomas pasó la compilación, las pruebas Python/Rust/C++ y el arranque del emulador; llegó a `WORLD_ENTRY_READY`, pero falló al comprobar la acción táctil de pausa. Por tanto, no se declara validada la interacción completa ni se publica como Release estable.

El APK de validación 1.1.5 aportado está firmado con certificado Android Debug y está marcado `debug-validation-only`. Es un candidato de pruebas, no un APK Release distribuible ni una actualización garantizada sobre instalaciones firmadas de producción.

## Reglas del repositorio

- Mantener aquí únicamente el código y los recursos necesarios para Minefade 1.x.
- No sobrescribir el motor con otra línea histórica.
- No borrar código, assets, pruebas, IDs ni documentación anterior sin comprobar dependencias y compatibilidad.
- No retirar una implementación Java/C++ hasta que su sustituto Rust pase pruebas equivalentes e integración Android.
- No guardar claves privadas, contraseñas ni secretos de publicación en Git.
- Mantener una única canalización Android oficial.
- Conservar el mismo `applicationId` y certificado de firma para actualizaciones instalables.
- Incrementar `versionCode` en cada APK nuevo; no reutilizar códigos publicados.
- Toda modificación de generación de mundo debe conservar versiones anteriores o tener migración explícita.

## Plan de trabajo

1. Consolidación 1.1.5, estabilidad y protección de datos.
2. Renderer 2.0 en Rust y rendimiento móvil.
3. Mundo 2.0: biomas, vegetación, fluidos y estructuras.
4. Jugabilidad, entidades, animaciones e interfaces.
5. Mods, LAN, migración final de Java y lanzamiento.

Cada fase exige pruebas de regresión y comparación con la versión anterior. No se entrega una APK como completa si falla la preservación de mundos, contenido o firma.
