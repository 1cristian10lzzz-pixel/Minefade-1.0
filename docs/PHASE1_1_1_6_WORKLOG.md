# Registro de trabajo — Fase 1 de Minefade 1.1.6

**Repositorio:** `1cristian10lzzz-pixel/Minefade-1.0`  
**Versión base:** Minefade 1.1.5 · Android `versionCode 54`  
**Commit base:** `6229a4bfad84f5c6f666f29e7466fb25dacca572`  
**Rama de actualización:** `work/minefade-1.1.6-phase1-complete-2026-12-22`  
**Versión candidata:** Minefade 1.1.6 · Android `versionCode 55`

## Cambios de esta fase

### Corregido en Android

- La pantalla principal ya no muestra un diálogo de cierre anterior vacío cuando Android no devuelve ningún cierre anómalo. Antes `previousProcessExitReport()` devolvía `""`, pero `MainActivity` comprobaba solo `!= null`.
- Los informes auténticos de cierre, ANR o señal nativa se muestran con su traza. Al cerrar o copiar el informe, se guarda el timestamp reconocido; el mismo incidente no vuelve a bloquear el menú en cada apertura.
- El reconocimiento se realiza contra `ApplicationExitInfo` y conserva la traza nativa acotada a 4 MiB y el historial de etapas. No se descartan los informes reales.

### Corregido en validación Android

- El smoke test ya no busca el texto inglés obsoleto `Got it`.
- Si aparece el diálogo legítimo `Diagnóstico del cierre anterior`, el test guarda los textos visibles en `dist/emulator-previous-exit-diagnostic.txt`, pulsa el botón localizado de cierre (`CERRAR` o su alternativa reconocida) y comprueba que el diálogo desaparece.
- Si no hay diagnóstico, no realiza toques innecesarios. Si aparece un diagnóstico que no puede cerrar, falla y conserva la pantalla, jerarquía y logcat para investigar.

### Funciones existentes que se conservan en la base

- Un esquema principal de control táctil con manejo multitáctil y liberación de punteros cancelados.
- HUD RmlUi con fallback Android; pausa, inventario, fabricación, chat, controles y selector de mundos.
- Minimapa compacto como textura 32×32, caché de superficie por revisión de chunk, orientación desacoplada de la reconstrucción del mapa y ocultación detrás de paneles.
- Guardado MFVOX temporal con sincronización antes del reemplazo; sidecar HUD con escritura sincronizada.
- Núcleo Rust, motor C++/GLES, JNI Android y catálogo de contenido existentes.

## Integridad del contenido

Esta fase no renumera IDs ni cambia la semántica de los bloques, objetos, entidades, biomas o recetas. No cambia MFVOX001–004, sidecars, semilla/generador de mundos, formato MFMod ni estructura de los recursos. No elimina assets ni introduce un segundo gestor de mods. Java continúa siendo el host Android necesario; no se retira código del motor sin sustituto verificado.

## Verificación requerida antes de cerrar

1. `python3 -m pytest -q tests`.
2. `bash tests/run-world-tests.sh` (Rust y C++).
3. `assembleRelease` con la clave de producción persistente; verificar certificado, `versionCode 55`, `versionName 1.1.6`, ABI y `debuggable=false`.
4. Instalar esa misma APK Release en el emulador.
5. Completar crear mundo, entrada a partida, pausa, reanudar, guardar/salir, volver a abrir el mundo, sin perder datos.
6. Probar una actualización sobre instalación previa respaldada y una prueba física en Android ARM.

**Estado inicial de esta rama:** el workflow #1204 había pasado pruebas Python, Rust, C++, compilación, firma y verificación de APK; falló únicamente en el recorrido de entrada al mundo porque el test buscaba `Got it` y la UI real mostraba el diálogo localizado. El nuevo código corrige la causa del diálogo vacío y actualiza el test para el caso de informe real.

**No declarar fase cerrada ni APK distribuible hasta que la nueva ejecución del workflow complete el smoke Android.**
