# MFMod v3 — documento histórico de migración

Este documento se conserva únicamente como referencia para identificar paquetes antiguos. **MFMod v3 no es un formato que se deba crear o cargar directamente en el runtime actual.**

El repositorio Minefade 1.0 utiliza una sola ruta de ejecución: paquete ZIP .mfmod, manifest.json, format = "MFMod", format_version = 1 y API 1. Los paquetes antiguos con extensión .mfmod3 se importan mediante el convertidor Android y se transforman a la estructura canónica MFMod v1. Después de la conversión, C++ no debe mantener un cargador v3 separado.

La documentación anterior de Minefade 2.4.x y sus rangos de motor ya no describe la línea activa del juego. La versión verificada de la rama principal durante esta revisión es Minefade 1.0.2 (versionCode 40).

## Contenido que puede reconocerse en un paquete histórico

Los paquetes v3 se usaron para empaquetar:
- Configuración antigua en data/gameplay.mfmod.
- Definiciones de bloques, objetos, recetas, entidades, biomas y estructuras.
- Sonidos y documentos de interfaz RML/RCSS.
- Recursos RGBA, modelos y archivos de audio.

Que un archivo histórico contenga una definición no demuestra que todas sus capacidades tengan runtime. La integración actual y sus límites se describen en docs/MFMOD_V1_SPEC.md.

## Migración

1. Seleccionar el archivo antiguo desde el gestor de mods.
2. El importador reconoce el formato y valida su estructura y los recursos.
3. Convierte el contenido admitido a un paquete MFMod v1.
4. Valida el paquete convertido con la autoridad de paquetes Rust.
5. Instala el paquete en estado desactivado.
6. El jugador activa el paquete canónico desde el gestor.

La migración no debe ejecutar código del archivo ni permitir acceso fuera de la carpeta privada del mod.

## Crear paquetes nuevos

No uses herramientas o comandos antiguos con salida .mfmod2 o .mfmod3. La herramienta única de creación es:

    python3 tools/mfmod.py create MOD_SOURCE paquete.mfmod --engine-min 1.0.0 --engine-max 1.0.99
    python3 tools/mfmod.py validate paquete.mfmod

Los antiguos puntos de entrada tools/mfmod2.py y tools/mfmod3.py se mantienen solo como compatibilidad de comandos; delegan en el mismo creador canónico y no deben emitir paquetes v2/v3.
