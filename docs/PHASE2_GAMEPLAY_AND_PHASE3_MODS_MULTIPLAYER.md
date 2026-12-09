# Nota histórica — fases antiguas de jugabilidad, mods y multijugador

Este documento describe hitos de una arquitectura anterior y contiene referencias a versiones de Minefade y formatos MFMod que ya no se deben usar como instrucciones de desarrollo actuales.

La línea activa del repositorio es Minefade 1.0.x. No se debe abrir una segunda línea de runtime ni mantener varios cargadores de mods.

Para el estado real, las capacidades que están conectadas al motor y la arquitectura unificada, consulta:

- docs/MFMOD_V1_SPEC.md — contrato técnico canónico del paquete y API.
- docs/MODDING_SYSTEM_AUDIT_AND_ROADMAP.md — auditoría del código actual, cambios de consolidación y siguientes tareas.

Los archivos MFMod antiguos siguen siendo entradas de migración cuando el importador los reconoce. No son formatos de ejecución independientes. La creación de paquetes nuevos debe usar únicamente tools/mfmod.py y la extensión .mfmod.

No uses las referencias a Minefade 2.0, MFMod v2, MFMod v3 o engine 2.2.x/2.4.x de la documentación histórica como objetivos del runtime actual.
