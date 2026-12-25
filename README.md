# Minefade 1.0

Repositorio principal y exclusivo de la línea **Minefade 1.x**. No importar código, assets ni flujos desde Minefade 2.0/2.x.

## Estado actual

- Versión Android candidata de esta continuación: **1.1.9** (`versionCode 58`); la última release publicada que sirve de base es 1.1.5 (`versionCode 53`).
- `applicationId`: `com.minefade.nativeengine`.
- Motor nativo: Java/Android + C++/OpenGL ES + Rust.
- Sistema de mods objetivo: **una sola versión MFMod v1**. El código actual todavía acepta rutas heredadas v2/v3 (importadores Java, verificador Rust v3 y registro C++ v3); su retirada completa está pendiente de la Fase 8. No se deben ampliar: cuando cambie la API, el creador tendrá que actualizar su mod.
- Rama de implementación actual: `work/minefade-1.1.8-phase1-2-complete`.  
- Auditoría completa y hoja de ruta consolidada de cinco fases: `docs/AUDITORIA_Y_PLAN_5_FASES_MINEFADE_1_1_9.md`.

## Compilación y validación

El flujo oficial es [android-apk.yml](.github/workflows/android-apk.yml). Ejecuta generación determinista de recursos, pruebas Python, Rust y C++, compilación Android, verificación de paquete/firma y prueba de entrada y reentrada a un mundo en emulador.

Una compilación no se considera validada solo porque el APK se haya generado. Para publicar una Release deben pasar también las pruebas de arranque, entrada al mundo, guardado y reentrada.

**Última validación de la base anterior:** el workflow Android #1204 pasó Python, Rust, C++, compilación y verificación de firma; el test de entrada al mundo falló al buscar el selector inglés `Got it`, mientras la interfaz mostraba el diálogo localizado de diagnóstico. La línea 1.1.9 incorpora el cierre durable del catálogo de mundos, meshing Rust por secciones verticales con pruebas de caras, máscaras de trabajo sin asignaciones temporales, generación actual con ríos y costas continuos, cuevas más conectadas y anclas de árboles/estructuras estables entre chunks; los bloques guardados de mundos antiguos se conservan y todas las zonas nuevas usan un único generador actual. La compilación de distribución debe validarse en el workflow del commit final; no se declara una APK distribuible mientras las pruebas Android no concluyan correctamente.

**Compatibilidad de mundos:** MFVOX001–004 siguen siendo legibles. Los chunks guardados no se regeneran; al abrir una partida antigua, el metadato se normaliza y todo chunk nuevo se crea con el generador actual. No hay selección de generadores antiguos por partida.

## Fase 3 en curso

Combate, mitigación de armadura, movimiento en agua/lava y scheduler de chunks con prioridades y descarte de trabajos de ventanas antiguas. La validación de sesiones largas y rendimiento ARM/Mali sigue pendiente.

## Fase 4 iniciada — simulación de fluidos

El agua y la lava se calculan en Rust mediante un lote de snapshots inmutables; C++ confirma las ediciones tras completar el lote. Se conserva un respaldo por celda y el ABI nativo queda en la versión 8. El único verificador MFMod v1 recibe la versión SemVer del motor desde Gradle y rechaza paquetes fuera de su rango antes de que el registro nativo los active. La validación CI y el perfil en dispositivos reales siguen pendientes.

## Fase 5 prevista — acabado visual

Iluminación, materiales de agua, niebla, texturas y coherencia de las interfaces; sin duplicar renderizadores ni exceder el presupuesto móvil.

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
