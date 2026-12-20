# Compilación Android y política de lanzamientos

## Compilación remota automática

No necesitas computadora ni Android Studio para generar el APK. El repositorio usa GitHub Actions para ejecutar la compilación en servidores de GitHub.

El flujo está en `.github/workflows/android-apk.yml` y se ejecuta:
- En cada pull request dirigido a `main` (pruebas y APK de validación antes de integrar).
- Al recibir cambios en `main`, `release/**` y `work/**`.
- Al crear un tag que empiece por `v`.

Las ramas `work/**` publican un APK debug candidato después de las pruebas de código y la verificación del paquete, pero antes del smoke test del emulador. Si falla el emulador, se conservan el APK y el SHA-256 para inspección. El candidato no es un Release estable ni está firmado para actualizar una instalación de producción.
- Cuando se inicia manualmente desde la pestaña Actions.

El job de compilación usa permisos de solo lectura. El job separado que crea borradores de prerelease recibe permiso de escritura únicamente en tags `v*`. Los generadores se ejecutan en modo de verificación: si producen diferencias, CI falla y pide actualizar los recursos en el mismo commit; no modifica `main` con commits bot fuera de la revisión probada.

El runner configura JDK 17, Android SDK Platform 36, Build Tools 36.0.0, NDK 28.2.13676358, CMake 3.22.1, Rust stable con targets Android y Gradle 9.6.0. Ejecuta primero las pruebas Python y Rust/C++. Los PR y pushes normales producen un APK debug de validación; los tags `v*` producen un APK release firmado con la clave persistente, para `arm64-v8a` y `armeabi-v7a`.

El APK debug candidato se conserva durante 90 días. Los logs de emulador se publican por separado incluso cuando falla el smoke test.

## Cómo descargarlo desde Android

1. Abre el repositorio Minefade 1.0 en GitHub.
2. Entra en la pestaña **Actions**.
3. Abre la ejecución más reciente llamada **Minefade Android APK**.
4. Baja hasta **Artifacts**.
5. Descarga `Minefade-1.1.5-APK-CANDIDATE` y comprueba que es un APK debug de validación, no una actualización firmada de producción.

El APK candidato se publica antes del emulador. Una ejecución puede quedar fallida por el smoke sin perder el archivo de validación. Revisa primero el paso fallido y sus logs.

## Requisitos declarados por el proyecto

- JDK 17.
- Android SDK Platform 36 y Android Build Tools 36.0.0.
- Android NDK `28.2.13676358`.
- CMake 3.22.1.
- Gradle 9.6.0.
- Rust stable + Cargo.
- Targets Rust Android `aarch64-linux-android` y `armv7-linux-androideabi`.
- Conexión a GitHub durante CMake para descargar FreeType 2.13.3 y RmlUi 6.3 (FetchContent).

## Versionado y firma

El módulo conserva `applicationId = com.minefade.nativeengine`. La versión actual Minefade 1.1.5 en Main usa `versionName = 1.1.5` y `versionCode = 56`; la línea anterior de Main usaba `versionCode = 40`. El APK oficial Minefade 1.1.5 (SHA-256 `9f9a04712d3f2c672c60c19dfcb865aad0a00d26863cdae5132087ecadb2b0d3`) se generó desde el commit `bba1cff855509fe7a6dceea2b2052ec79986dbf8` con versionCode 55. Esta actualización mantiene 1.1.5 y avanza a versionCode 56. El versionCode 56 es monotónico y permite actualizar desde la compilación 40, siempre que el certificado coincida.

Los APK de PR, `work/**` y validación normal son debug y no se deben usar como actualizaciones de producción. Los tags `v*` generan `app-release.apk`, firmado con la clave privada persistente del proyecto y con `debuggable=false`.

Para activar la firma, añade estos cuatro secretos en GitHub: **Settings > Secrets and variables > Actions > New repository secret**:
- `MINEFADE_RELEASE_KEYSTORE_BASE64`
- `MINEFADE_RELEASE_STORE_PASSWORD`
- `MINEFADE_RELEASE_KEY_ALIAS`
- `MINEFADE_RELEASE_KEY_PASSWORD`

El almacén PKCS#12 y los valores correspondientes se entregan al propietario del proyecto por separado. Nunca los subas a Git ni los muestres en logs. No regeneres la clave para próximas versiones: todas deben conservar el mismo certificado y `applicationId = com.minefade.nativeengine`. Si pierdes el almacén privado, no podrás firmar una actualización compatible sobre las instalaciones existentes.

Los tags `v*` crean un borrador de prerelease firmado. Antes de declarar estable, prueba instalarlo encima de la versión anterior, abrir/guardar mundos y validar el juego en Android físico.

## Criterios antes de una Release estable

1. Las pruebas Python, Rust y C++ deben pasar.
2. El APK debe compilar para las ABI publicadas y verificarse con `apksigner`.
3. Debe instalarse y abrirse en Android real.
4. Debe probarse la apertura, guardado y reapertura de un mundo existente.
5. Deben comprobarse avatar, inventario, HUD, controles táctiles y tercera persona.
6. Deben probarse agua/transparencia, shaders, carga de chunks, pausa y recreación de Surface/EGL.
7. El multijugador LAN debe probarse entre dos dispositivos.
8. Registrar dispositivos, GPU, logs y métricas; no inventar cifras de rendimiento.
9. La descripción del Release debe incluir cambios, fallos corregidos, pruebas, ABI, versionCode/versionName y limitaciones.

## Construcción manual

Si alguien dispone de Android SDK/NDK, JDK, Rust y Gradle 9.6.0, puede ejecutar desde la raíz:

```bash
gradle --no-daemon :app:assembleDebug
```

Salida esperada: `app/build/outputs/apk/debug/app-debug.apk`.
