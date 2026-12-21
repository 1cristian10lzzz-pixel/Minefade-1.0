# Publicación Android firmada — Minefade 1.x

## Reglas obligatorias

- `applicationId`: `com.minefade.nativeengine`.
- Aumentar `versionCode` en cada actualización.
- Generar y distribuir solo `assembleRelease`.
- El variant Android `debug` está deshabilitado; no se debe reintroducir una tarea que produzca `app-debug.apk`.
- Cada APK distribuida usa el mismo keystore privado de producción.
- No subir el keystore ni sus contraseñas a Git, Issues, logs o artefactos públicos.
- Verificar la firma con `apksigner` y conservar el SHA-256 del certificado de producción.

## Secrets requeridos por el workflow

El pipeline de Minefade 1.x utiliza estos cuatro secretos de GitHub Actions:

1. `MINEFADE_RELEASE_KEYSTORE_BASE64`: almacén persistente JKS codificado en Base64.
2. `MINEFADE_RELEASE_STORE_PASSWORD`: contraseña del almacén.
3. `MINEFADE_RELEASE_KEY_ALIAS`: alias de la clave.
4. `MINEFADE_RELEASE_KEY_PASSWORD`: contraseña de la clave.

El workflow verifica el hash esperado del JKS, su alias y la contraseña antes de compilar. Si algún dato falta o no corresponde al keystore persistente, el pipeline falla antes de crear una APK. Nunca se debe recuperar un build fallido generando un APK sin firma.

Los secretos no se pueden leer de vuelta desde GitHub. Mantén una copia cifrada de respaldo del keystore y sus credenciales fuera del repositorio.

## Compatibilidad de actualización

Las instalaciones antiguas de validación fueron firmadas con el certificado Android Debug. La APK Release firmada con el certificado persistente de producción usa otra identidad criptográfica y Android rechazará instalarla encima de la aplicación antigua.

Antes de realizar esa migración inicial, exporta cada mundo desde el juego y guarda los archivos exportados fuera de los datos privados de la aplicación. No desinstales la versión de validación hasta haber comprobado los respaldos. Después de instalar la primera Release, las actualizaciones futuras conservarán los datos si mantienen el mismo `applicationId`, certificado y un `versionCode` superior.

La primera APK Release establece la identidad estable de producción. No cambies ni regeneres el keystore en siguientes actualizaciones.

## ABI y validación

Cada APK Release contiene `arm64-v8a`, `armeabi-v7a` y `x86_64`. El emulador instala el mismo archivo Release que se distribuye, para evitar que las pruebas se ejecuten sobre una compilación distinta.

## Verificación obligatoria

1. `apksigner verify --verbose --print-certs`.
2. Confirmar `debuggable=false`.
3. Confirmar las tres ABI.
4. Registrar SHA-256 del APK y del certificado.
5. Instalar la Release en el emulador y ejecutar el recorrido de inicio, pausa/reanudación y mundo.
6. Validar en Android físico la actualización, el guardado y la reapertura de mundos.
