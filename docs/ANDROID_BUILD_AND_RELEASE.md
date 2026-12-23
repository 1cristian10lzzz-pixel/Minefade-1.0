# Compilación Android y política de lanzamientos

## Versión Android

`versionCode = 55` · `versionName = 1.1.6`

La base del salto 1.1.6 es el estado posterior a Minefade 1.1.5, workflow Android #1127, revisado en el commit `6229a4bfad84f5c6f666f29e7466fb25dacca572`. La rama de trabajo de esta actualización es `work/minefade-1.1.6-phase1-complete-2026-12-22`. El código Android aumenta de 54 a 55; nunca se reutiliza un código menor.

## Compilación remota automática

El repositorio usa GitHub Actions para compilar el juego. Cada push a `main`, `work/**`, `release/**` o la rama de herramientas ejecuta la misma cadena:

1. Regeneración determinista de recursos.
2. Pruebas Python, Rust y C++.
3. Verificación del almacén de firma persistente.
4. Una única compilación `assembleRelease`.
5. Verificación del certificado, versión, ABI y `debuggable=false`.
6. Instalación de esa misma APK firmada en el emulador.
7. Publicación del artefacto firmado cuando pasan las pruebas de Android.

No existe una ruta de creación ni publicación de APK de depuración. El variant `debug` de Android está deshabilitado. Si faltan secretos o falla la validación del keystore, la compilación se detiene sin generar un APK sin firmar.

La APK Release se construye para `arm64-v8a`, `armeabi-v7a` y `x86_64`. Las tres ABI están en el mismo archivo; el emulador instala ese mismo APK, no otra compilación diferente.

El flujo está en `.github/workflows/android-apk.yml`. También se puede iniciar desde Actions mediante `workflow_dispatch`. El job de compilación usa permisos de contenido de solo lectura. El job que crea un borrador de prerelease conserva el permiso de escritura separado y solo se ejecuta desde ramas `release/**`.

El runner configura JDK 17, Android SDK Platform 36, Build Tools 36.0.0, NDK 28.2.13676358, CMake 3.22.1, Rust stable con targets Android y Gradle 9.6.0. Los generadores se ejecutan en modo reproducible: dos pasadas deben producir los mismos hashes.

## Artefactos

Después de verificar el paquete se guarda un candidato firmado para diagnóstico del pipeline. Solo se publica el artefacto de distribución `Minefade-1.1.6-SIGNED-RELEASE` cuando el smoke test Android de inicio, pausa/reanudación, mundo y estabilidad termina correctamente.

El ZIP de Release contiene el APK firmado, su suma SHA-256 y la evidencia de firma. Los símbolos nativos completos se conservan por separado en `Minefade-1.1.6-NATIVE-SYMBOLS`; son archivos de diagnóstico, no APK de depuración. Los registros del emulador se guardan en `Minefade-1.1.6-emulator-diagnostics`.

## Cómo descargarlo desde Android

1. Abre el repositorio Minefade 1.0 en GitHub.
2. Entra en **Actions**.
3. Abre la última ejecución de **Minefade 1.x Android validation and signed release**.
4. Baja hasta **Artifacts**.
5. Descarga `Minefade-1.1.6-SIGNED-RELEASE`, extrae el APK y ábrelo desde el gestor de descargas.

Si falla el smoke test, no se publica el artefacto final. Revisa los registros y el ZIP de diagnósticos.

## Requisitos declarados por el proyecto

- JDK 17.
- Android SDK Platform 36 y Android Build Tools 36.0.0.
- Android NDK `28.2.13676358`.
- CMake 3.22.1.
- Gradle 9.6.0.
- Rust stable + Cargo.
- Targets Rust Android `aarch64-linux-android`, `armv7-linux-androideabi` y `x86_64-linux-android`.
- Conexión a GitHub durante CMake para descargar FreeType 2.13.3 y RmlUi 6.3 (FetchContent).

## Versionado, firma y transición desde builds antiguas

El módulo conserva `applicationId = com.minefade.nativeengine` y `versionName = 1.1.6`. Esta actualización usa `versionCode = 55`. Todas las APK Release de Minefade deben conservar el mismo certificado de producción; no regeneres el keystore ni reduzcas el versionCode.

Para la firma, GitHub Actions necesita estos cuatro secretos en **Settings > Secrets and variables > Actions**:

- `MINEFADE_RELEASE_KEYSTORE_BASE64`
- `MINEFADE_RELEASE_STORE_PASSWORD`
- `MINEFADE_RELEASE_KEY_ALIAS`
- `MINEFADE_RELEASE_KEY_PASSWORD`

El almacén JKS y sus valores se conservan fuera del repositorio. Nunca los subas a Git ni los imprimas en logs. El workflow verifica el hash del almacén y el alias antes de usarlo.

**Importante para instalaciones existentes:** las APK anteriores de validación fueron firmadas con el certificado Android Debug, distinto del certificado de producción. Android no permite instalar esta primera APK Release encima de una instalación cuyo certificado sea distinto. Antes de sustituir una instalación de validación, exporta los mundos desde el menú del juego y guarda esos archivos fuera de los datos privados de la aplicación. No desinstales la versión antigua hasta confirmar que los mundos exportados están respaldados. Después de la migración inicial, las siguientes APK Release podrán instalarse encima sin desinstalar, siempre que mantengan el mismo certificado, `applicationId` y un `versionCode` mayor.

## Criterios antes de una Release estable

1. Las pruebas Python, Rust y C++ deben pasar.
2. La APK Release debe verificarse con `apksigner`, llevar el certificado persistente y no ser debuggable.
3. Deben estar presentes las tres ABI publicadas.
4. Debe instalarse y abrirse en el emulador Android usando exactamente la APK Release.
5. Debe probarse la apertura, guardado y reapertura de un mundo existente.
6. Deben comprobarse avatar, inventario, HUD, controles táctiles, pausa y reanudación.
7. Deben probarse agua/transparencia, shaders, carga de chunks y recreación de Surface/EGL.
8. El multijugador LAN debe probarse entre dos dispositivos.
9. La descripción del Release debe incluir cambios, fallos corregidos, pruebas, ABI, versionCode/versionName y limitaciones.

## Construcción manual

Con Android SDK/NDK, JDK 17, Rust y el keystore persistente instalado localmente, exporta las variables de firma indicadas en el workflow y ejecuta:

```bash
python3 tools/generate_audio.py
python3 tools/generate_block_catalog.py
./build-release.sh
```

Salida esperada: `app/build/outputs/apk/release/app-release.apk`.
