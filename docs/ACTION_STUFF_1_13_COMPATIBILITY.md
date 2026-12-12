# Action Stuff 1.13: auditoría de compatibilidad con Minefade 1.1.5

## Resultado de la inspección

El archivo proporcionado se abrió y validó sin modificarlo. El manifiesto declara formato 3, versión 1.1.68, motor mínimo 1.26.40 y capacidad PBR. Incluye tres subpacks: Custom Experience, Vanilla Experience y Full Experience.

El contenedor tiene 1.146 entradas ZIP y 176 archivos brarchive. Se validaron 20.569 miembros internos y sus documentos JSON. El inventario completo contiene 9.761 PNG, 217 TGA, 9.629 JSON, 958 OGG y 3 archivos MATERIAL.

Definiciones encontradas en el conjunto completo:
- 3.654 clips de animación.
- 1.052 controladores de animación.
- 1.352 controladores de renderizado.
- 4.586 definiciones de geometría.

Son cifras del pack completo, no recursos que deban cargarse simultáneamente.

## Compatibilidad real con Minefade 1.1.5

Minefade ya dispone de un formato nativo MFModel v1 y del compilador tools/mfmodelc.py. El cargador C++ valida límites de huesos, cubos, materiales, clips, pistas, claves y estados. El evaluador interpola traslación, rotación con slerp y escala, y mezcla transiciones entre estados.

El compilador existente admite un subconjunto explícito de geometría Bedrock: huesos y jerarquía, pivotes, rotaciones, cubos, UV por cara, locators, canales de traslación/rotación/escala y estados de controlador. No es un importador completo del formato Bedrock.

Por tanto, no se puede copiar el pack directamente a assets y esperar que el motor lo interprete. Se necesita conversión por entidad/modelo a MFModel, con adaptación de texturas, UV, materiales y animaciones. Las expresiones y controladores Bedrock sin equivalente en el runtime deben traducirse a estados/transiciones nativos o implementarse aparte.

## Decisiones para las fases siguientes

1. Usar Vanilla Experience (SP1) como primera referencia, sin mezclar variantes de los tres subpacks.
2. Elegir una entidad de prueba y convertir solo su geometría, textura y clips necesarios.
3. Mapear los canales Bedrock a los canales MFModel, conservando tiempos e interpolación.
4. Tratar PBR, materiales, partículas, flipbooks y render controllers como tareas separadas. El renderer actual no debe asumir que son compatibles solo porque el pack los incluya.
5. Validar y limitar tamaño, referencias y datos antes de que lleguen al hilo de renderizado.

## Archivos añadidos en esta fase

- tools/mfbrarchive.py: lector del contenedor brarchive con validación de tabla, rutas, tamaños, duplicados y JSON.
- tests/test_mfbrarchive.py: pruebas con contenedores sintéticos, sin copiar recursos del pack al repositorio.

El pack original no se añade al repositorio ni al APK en esta fase. El archivo proporcionado queda como entrada de trabajo para la conversión de la fase 2.

## Ejecución

python3 tools/mfbrarchive.py "/ruta/Action Stuff 1.13.mcpack" --output action-stuff-inventory.json
python3 -m pytest -q tests/test_mfbrarchive.py
