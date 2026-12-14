# Estudio de las referencias técnicas aportadas para Minefade

**Archivo analizado:** \`codigo.zip\` (17 archivos ZIP internos)  
**Objetivo:** extraer técnicas de arquitectura, renderer, LOD y optimización que puedan adaptarse al motor Android de Minefade.  
**Regla:** usar las referencias como estudio técnico; no copiar código ni recursos sin comprobar licencia, atribución, compatibilidad y obligaciones de distribución.

## 1. Referencias principales y aplicación posible

| Proyecto | Tecnología/objetivo observado | Qué estudiar para Minefade | Restricción |
|---|---|---|---|
| Minerust | Motor voxel experimental en Rust, wgpu, streaming asíncrono, GPU arenas, culling por compute e indirect rendering | Scheduler, descriptores compactos, streaming y separación entre CPU/GPU | MIT; su backend wgpu no se puede trasladar directamente a GLES |
| Sodium 0.9.2 / sodium-dev | Optimización del renderer de Minecraft, construcción de chunks, reducción de micro-stutter | Pipeline de meshing, caches, orden de tareas, invalidación y medición | PolyForm Shield; no copiar ni redistribuir código sin revisión específica de los términos |
| voxel-engine | Motor voxel C++20/OpenGL 4.6, binary greedy meshing, secciones compactadas, workers y draw batching | Greedy meshing, secciones, paletas, jobs y reducción de draw calls | MIT; su objetivo Linux/OpenGL 4.6 no equivale a Android GLES |
| SmartEntityOptimizer | Priorización visual de entidades según distancia, dirección y densidad | Reducir frecuencia de actualización visual de entidades lejanas sin cambiar su IA ni colisiones | MIT; adaptar con pruebas para que no afecte combate ni interacción |
| Iris | Infraestructura de shader packs y compatibilidad | Separación entre perfiles de shader, validación y fallbacks | LGPL-3.0; revisar obligaciones antes de reutilizar código |
| Caustica | Renderer experimental de ray tracing/Vulkan para Minecraft | Ideas de materiales, iluminación y separación de render passes | LGPL-3.0-or-later según LICENSE.md; no es un backend viable para la GPU móvil objetivo |
| Fluorite | Fork de Caustica con cambios de loader y atmósfera/volumétricos | Investigación de atmósfera, scattering y perfiles visuales | LGPL-3.0-or-later; revisar dependencias y licencia |
| ImmediatelyFast | Optimizaciones de render/UI | Agrupación de operaciones y reducción de trabajo por frame | LGPL-3.0 |
| Meshelium | LOD y renderizado de grandes distancias | Jerarquía de detalle y selección de LOD por distancia | LGPL-3.0 |
| Voxy | LOD de terreno para Minecraft | Solo estudiar conceptos de representación lejana | Licencia indica “All rights reserved. Do not redistribute”; no copiar ni portar código |
| Radiance | Proyecto de renderizado gráfico | Investigar ideas generales de iluminación y materiales | GPL-3.0; no integrar código sin decidir explícitamente el cumplimiento de copyleft |
| Fornax | Herramientas/renderer Minecraft | Referencia secundaria para organización y render | MIT según LICENSE del archivo aportado |
| MinecraftSourcesGenerator / mcsrc / decompiler | Herramientas de obtención/lectura de fuentes | Comprender estructuras de datos y flujos para análisis, no incluir código de Minecraft | Verificar licencia de cada repositorio y no distribuir fuentes propietarias de Minecraft |

## 2. Adaptaciones técnicas recomendadas

### A. Pipeline de chunks
- Separar generación de terreno, construcción de mesh, validación de revisión y subida GPU.
- Usar workers persistentes con colas limitadas; evitar lanzar una tarea nueva por cada chunk/frame.
- Cancelar trabajo cuando el jugador se aleja o cambia la prioridad.
- Publicar una malla solo si la revisión del chunk y de sus vecinos sigue siendo válida.
- Mantener visible la malla anterior si la nueva construcción o subida falla.

### B. Mesh y memoria
- Usar secciones verticales y paletas de bloques para reducir memoria y el coste de reconstruir un chunk entero.
- Aplicar greedy meshing por material, cara y atributos de luz; no fusionar caras con materiales o iluminación incompatibles.
- Usar máscaras de cobertura para formas parciales.
- Agrupar buffers y controlar subidas por bytes y tiempo de frame.
- Medir draw calls, bytes residentes, mallas pendientes, tiempo de CPU y GPU.

### C. LOD
- Mantener voxels completos cerca del jugador.
- Crear niveles intermedios con segmentos verticales/materiales, no solo una altura por columna.
- Seleccionar LOD mediante árbol espacial y distancia a cámara.
- Mantener continuidad de bordes entre niveles y no ocultar estructuras/agua importantes.
- Evitar usar el LOD lejano para colisiones o interacción.

### D. Entidades
- Priorizar entidades cercanas, hostiles, seleccionadas por la mira o en combate.
- Reducir solo la frecuencia de actualización visual de entidades lejanas; no modificar su simulación autoritativa, hitboxes ni drops.
- Mantener transiciones de animación suaves al cambiar de nivel de prioridad.

### E. Shaders y efectos
- Crear perfiles GLES escalables: bajo, medio y alto.
- Mantener fallbacks para GPUs sin extensiones específicas.
- No asumir Vulkan ray tracing, DLSS, OMM o SER en Android.
- Separar agua, transparencias, emisión, iluminación y postprocesado para medir cada coste.

## 3. Compatibilidad de plataforma

Minefade 1.1.5 utiliza OpenGL ES 3.x y dispositivos Android ARM. Las referencias de Vulkan ray tracing, OpenGL 4.6, DLSS, SER y compute pipelines de escritorio no se pueden copiar directamente. Las ideas que sí pueden transferirse deben reimplementarse con GLES 3 y Rust/C++ nativo, verificando extensiones y memoria en dispositivos reales.

La prioridad no es perseguir el máximo efecto gráfico. Es evitar caras incorrectas, pausas al generar chunks, artefactos de transparencia, cierres y calentamiento excesivo.

## 4. Licencias y limpieza del repositorio

- MIT y BSD no eliminan la obligación de conservar avisos de copyright/licencia cuando se reutiliza código.
- LGPL requiere conservar avisos y cumplir sus condiciones de redistribución y modificación de bibliotecas.
- GPL exige revisar el impacto de distribución del trabajo combinado.
- PolyForm Shield y “All rights reserved” requieren revisión específica; no asumir que permiten incorporar el código a un APK comercial.
- No se incorporó código fuente de estos proyectos en Minefade durante este estudio.
- Se deben mantener las referencias y sus licencias fuera del APK; solo se añadirá código tras una revisión legal/técnica concreta.

## 5. Archivo Action Stuff 1.13.mcpack

El archivo aportado es un paquete de recursos de Minecraft Bedrock con \`format_version: 3\`, \`min_engine_version: 1.26.40\`, capacidad PBR y tres subpacks. No es un módulo del motor nativo Minefade ni un paquete Java para la línea Android 1.x. No debe copiarse directamente al runtime Minefade. Su compatibilidad y cualquier reutilización de recursos deben tratarse por separado y respetar la documentación de compatibilidad y los derechos del autor.

## 6. Decisión

La combinación más útil para Minefade es:
1. Minerust y voxel-engine para arquitectura Rust/C++ y streaming.
2. Sodium e ImmediatelyFast para estudiar rendimiento del pipeline y reducción de trabajo por frame, sin copiar código protegido.
3. Meshelium/Voxy/Distant Horizons como referencias conceptuales de LOD, respetando sus licencias.
4. SmartEntityOptimizer para priorización visual de entidades.
5. Iris y los proyectos de iluminación como referencias de diseño de perfiles y materiales, sin trasladar tecnologías exclusivas de escritorio.

Toda mejora debe medirse con el mismo mundo, semilla, dispositivo, distancia de render y perfil gráfico antes/después.
