# Minefade — plan definitivo de mejora en cinco fases

**Base de trabajo:** Minefade 1.1.5, rama `release/1.1.5-repository-refresh`, versionCode 54.  
**Repositorio principal:** `1cristian10lzzz-pixel/Minefade-1.0`.  
**Regla principal:** conservar todo el contenido, comportamiento compatible y partidas de la versión anterior. Ninguna fase se considera terminada solo porque compile.

## Principios obligatorios para las cinco fases

1. Trabajar sobre la rama de versión vigente y revisar el diff antes de integrar. No reemplazar `main` con una rama de trabajo ni sobrescribir cambios recientes.
2. Mantener IDs existentes de bloques, objetos, entidades, biomas, recetas, texturas y módulos. Los IDs nuevos se asignan sin colisiones y se documentan en el catálogo.
3. Versionar los cambios de generación y formato de mundo. Los mundos antiguos deben seguir abriéndose con sus reglas originales; las migraciones deben ser explícitas, transaccionales y reversibles.
4. No retirar una ruta Java/C++ existente hasta que su sustituto Rust haya pasado pruebas funcionales, de rendimiento y compatibilidad.
5. Mantener pruebas de regresión para cada arreglo. Una actualización no puede borrar características que ya funcionaban.
6. Medir rendimiento en dispositivos Android modestos y no aceptar optimizaciones que produzcan errores visuales o de juego.
7. Entregar en cada actualización el APK construido y su ZIP descargable, con versión, tipo de compilación y SHA-256 claramente identificados.

---

## Fase 1 — Controles, minimapa, guardado y estabilidad

### Controles táctiles
- Unificar el esquema táctil en una sola distribución coherente, tomando Minecraft como referencia.
- Rehacer el joystick/cruceta y conectar movimiento, salto, agacharse, atacar, romper, colocar, usar objetos, inventario, chat, perspectiva y pausa con sus acciones reales.
- Sustituir letras y emojis por iconos vectoriales consistentes; añadir estados normal, pulsado, deshabilitado y accesible.
- Evitar que un toque se propague a dos controles; definir prioridades entre joystick, cámara, botones y gestos.
- Añadir zonas táctiles configurables, escalado por densidad, márgenes seguros y prevención de solapamientos en distintas relaciones de pantalla.
- Incorporar respuesta háptica opcional y un modo para ajustar tamaño/opacidad de controles.

### Minimap y HUD
- Minimap transparente, sin panel blanco, correctamente anclado al área segura y centrado en el jugador.
- Alcance de 64 bloques en cada dirección (128×128 de área representada), con orientación, jugador y lectura clara sin tapar la vista.
- Botón de perspectiva con icono vectorial de ojo, sin texto; opción de ocultarlo.
- Actualización incremental del minimapa: no recalcular el mapa entero cada frame.
- Coordenadas y minimapa con interruptores independientes.

### Pausa, mundos y persistencia
- Reparar pausa/reanudación, cierre, guardado manual y automático, salida al menú y reapertura de mundos.
- Guardado atómico mediante archivo temporal, sincronización y renombrado; conservar copia anterior válida hasta confirmar el nuevo guardado.
- Recuperación después de cierre forzado, falta de memoria o interrupción durante escritura.
- Guardar inventario, posición, hora, entidades, contenedores, cambios de bloques y ajustes del mundo de forma consistente.
- Mostrar estado de guardado y errores recuperables; no declarar guardado completado antes de confirmar escritura.

### Criterios de salida
- Prueba automatizada de cada botón individual y combinaciones multitáctiles.
- Abrir, jugar, pausar, reanudar, guardar, forzar cierre, reabrir y verificar que no se pierda progreso.
- Probar minimapa en 64 bloques, rotación, escalado y diferentes resoluciones.
- Cero regresiones bloqueantes en el menú principal, mundos, inventario y HUD.

## Fase 2 — Terreno, vegetación, biomas y renderizador

### Terreno, bloques y vegetación
- Cambiar la textura superior de hierba por césped claramente vegetal y separar correctamente caras superiores, laterales e inferiores.
- Crear variantes de flores con modelos, geometría, texturas e iconos coherentes.
- Rediseñar hojas manteniendo el estilo visual anterior, con volumen visual, transparencias correctas, sombras y variantes.
- Ampliar familias de árboles: especies, alturas, copas, troncos, madera, tablones, escaleras, losas, vallas, puertas, brotes y recetas.
- Incorporar biomas nuevos con paletas, vegetación, árboles, clima y distribución característicos.
- Mejorar biomas existentes mediante el mismo sistema de datos, sin duplicar lógica entre generadores.
- Integrar ramas o paquetes de biomas solo tras comparar commits, reconciliar archivos y verificar IDs y recetas contra la rama principal.

### Renderer Rust 2.0
- Corregir la generación de caras visibles, caras internas y caras obstruidas; invalidar las mallas afectadas cuando se rompe, coloca o modifica un bloque.
- Usar revisiones por chunk y halo de vecinos para descartar resultados asíncronos obsoletos.
- Separar malla opaca, transparente, cutout y emisiva; ordenar correctamente transparencias y evitar caras duplicadas.
- Revisar greedy meshing, frustum culling, face culling, occlusion culling y LOD con pruebas de equivalencia visual.
- Corregir normales, winding, UV, atlas, iluminación por vértice y límites verticales de chunks.
- Crear pruebas de cavidades, bloques elevados, límites entre chunks, iluminación, agua, hojas, flores y cambios repetidos de bloques.
- Mantener una ruta de respaldo mientras la ruta Rust no haya demostrado equivalencia.

### Carga y rendimiento del mundo
- Cola de generación y mallas con prioridades por distancia y dirección de cámara.
- Presupuesto por frame para generación, subida de buffers y destrucción de recursos; evitar picos al explorar.
- Cancelar trabajos de chunks que ya no son relevantes y limitar trabajos simultáneos.
- Reutilizar buffers y memoria temporal; evitar asignaciones por bloque y copias completas de chunks.
- Generación determinista por semilla y versión, con límites de memoria CPU/GPU.

### Criterios de salida
- Sin caras fantasma tras romper/colocar bloques repetidamente.
- Comparación visual de escenas de referencia y pruebas de límites de chunks.
- Regeneración de catálogo y atlas determinista.
- Mundos antiguos conservan el algoritmo de generación que les corresponde.

## Fase 3 — Jugador, objetos, entidades y combate

### Jugador y animación
- Mejorar modelo, textura, proporciones, rig y animaciones.
- En primera persona, eliminar únicamente el cubo grande de la mano y conservar mano y muñequera.
- En tercera persona, mostrar correctamente el objeto equipado y su orientación.
- Animaciones de caminar, correr, saltar, caer, atacar, recibir daño, nadar y morir; transiciones suaves y sin saltos de pose.
- Balanceo de cámara y mano configurable por separado.

### Objetos y equipamiento
- Mejorar modelos e iconos de herramientas, armas, armaduras y objetos sostenidos.
- Física de objetos soltados con gravedad, colisión, fricción, reposo y recogida consistente; sin giros infinitos ni escalas desproporcionadas.
- Corregir el tamaño y punto de anclaje de cada objeto en suelo, mano e inventario.
- Evitar duplicación o pérdida de objetos al guardar, recoger, intercambiar o cerrar el mundo.

### Entidades, transporte y combate
- Mejorar IA de entidades con navegación, obstáculos, persecución, huida y actualización a distancia reducida.
- Permitir cargar animales pacíficos agachándose y tocando la entidad.
- Permitir cargar jugadores, con ajuste independiente por mundo para desactivarlo.
- Mejorar detección de impactos, alcance, cooldowns, invulnerabilidad temporal, knockback, daño y animaciones.
- Separar simulación de entidades cercanas y lejanas para ahorrar CPU sin romper comportamiento.
- Guardar correctamente estado, salud, equipo, posición y montura de entidades.

### Criterios de salida
- No se pierden ni duplican objetos en las pruebas de inventario y guardado.
- Animaciones sin desincronización con el estado de movimiento.
- Combate y carga de entidades probados en límites, pendientes y situaciones multitáctiles.

## Fase 4 — Agua, fluidos, natación y efectos ambientales

### Agua y fluidos
- Mejorar texturas, transparencia, profundidad visual, reflejos aproximados, iluminación, espuma y movimiento.
- Diferenciar superficie, volumen, orillas y zonas sumergidas; evitar que el agua parezca únicamente una lámina con ondas.
- Implementar simulación de fluidos por celdas con actualizaciones locales y límites de trabajo por tick.
- Definir interacciones con terreno, fuentes, caída, contención y propagación sin bloquear el hilo de renderizado.
- Recoger y colocar líquidos exclusivamente con cubos; eliminar la interacción directa con el bloque para recogerlos.
- Mantener estados de fluidos y recipientes compatibles con partidas existentes.

### Natación
- Sistema de movimiento para superficie, flotación, inmersión, nado y salida del agua.
- Animaciones y efectos al entrar, caer, sumergirse, bucear y nadar.
- Transiciones estables entre caminar, saltar, caer, flotar y nadar; controlar cámara, velocidad y resistencia.
- Efectos de burbujas, salpicaduras, sonido y visibilidad submarina con opciones de calidad.

### Rendimiento y criterios de salida
- Actualización por regiones afectadas, no simulación completa del mundo cada frame.
- Límites de fluidos activos, distancia de simulación y presupuesto por tick.
- Pruebas de cascadas, piscinas, cubos, límites de chunk, guardado/carga y FPS durante exploración.
- No afirmar que existe simulación física si solo hay un shader de oleaje.

## Fase 5 — Ajustes, interfaces, integración y Release

### Interfaces
- Rediseñar menús, inventario, pausa, ajustes, mundos, logros y pantallas de módulos con jerarquía visual, navegación clara, iconografía vectorial y animaciones discretas.
- En la interfaz de mundos, colocar los módulos junto al botón de salir y añadir un buscador entre salir y los módulos.
- El buscador debe filtrar mundos por nombre y logros por nombre, según la sección activa.
- Añadir estados vacíos, carga, error, confirmación y accesibilidad; navegación táctil consistente.

### Ajustes del mundo y gráficos
- Distancia de renderizado de chunks de 2 a 16.
- Activar/desactivar niebla, nubes, luna y sol.
- Activar/desactivar minimapa y coordenadas.
- Mostrar días jugados.
- Elegir perspectiva de cámara y activar/desactivar el botón de perspectiva.
- Límite de FPS con cuatro opciones seleccionables mediante barra o control segmentado.
- Activar/desactivar balanceo de cámara y mano al caminar/correr.
- Activar/desactivar carga de jugadores en cada mundo.
- Guardar, restaurar y aplicar ajustes inmediatamente; distinguir ajustes globales de ajustes por mundo.

### Integración técnica y calidad
- Revisar dependencias nativas, ABI arm64-v8a/armeabi-v7a y carga de bibliotecas Rust.
- Mantener Java solo como capa Android necesaria hasta que cada sustituto Rust esté probado; no eliminarlo por objetivo estético si Android requiere interoperabilidad.
- Añadir diagnóstico de crashes nativos, ANR, memoria, GPU, fallos de carga y errores de guardado, con logs rotativos y sin datos personales.
- Validar rendimiento con métricas de FPS, frame time p50/p95, memoria, tiempo de entrada al mundo y pausas de generación.
- Pruebas de compatibilidad de partidas, IDs, ajustes, módulos, recursos y versiones.
- Pruebas de instalación/actualización sobre versión anterior, primer arranque, entrada al mundo, pausa, guardado y reapertura.
- Compilación Release firmada con la misma clave de publicación y verificación de package, versionCode, versionName, ABI y certificado.

---

## Flujo GitHub Actions — APK y ZIP recuperables

### Orden obligatorio
1. Compilar APK (Release firmado en rama release; APK de validación en ramas de trabajo/PR).
2. Verificar que el APK existe, que el paquete y la versión son los esperados y que la firma es válida.
3. Crear un ZIP que contenga el APK y su suma de comprobación.
4. Probar la integridad del ZIP y calcular SHA-256 del APK y del ZIP.
5. **Subir inmediatamente el APK y el ZIP como artefacto independiente.**
6. Continuar después con emulador, arranque, entrada al mundo, pausa, guardado y pruebas de estabilidad.
7. Si las pruebas posteriores fallan, conservar el artefacto temprano y subir también los diagnósticos.
8. Evitar cancelaciones automáticas de compilaciones activas; las nuevas ejecuciones deben esperar en cola.
9. Mantener artefactos con nombres explícitos que distingan Release firmado de Debug/validación. No etiquetar un APK Debug como Release.
10. Publicar Release final solo cuando todas las validaciones requeridas pasen. El artefacto temprano es para pruebas, no una certificación de estabilidad.

### Condiciones para aceptar una actualización
- El APK y el ZIP se descargan del mismo commit y contienen el mismo APK.
- El ZIP pasa `unzip -t`; los SHA-256 coinciden.
- La firma y el identificador de paquete son correctos.
- Las pruebas críticas de regresión pasan.
- El diff confirma que no se han borrado assets, IDs, recetas, mundos, funciones ni ajustes anteriores sin migración.
- Los fallos posteriores a la compilación no eliminan el artefacto ya publicado.

## Estado de partida y pendientes conocidos

- La rama de trabajo de Minefade 1.1.5 ya contiene trabajo de controles/HUD, renderer Rust y biomas, pero debe integrarse con revisión de diferencias y pruebas.
- El minimapa documentado en el trabajo previo es de 32×32; esta hoja de ruta exige ampliar a 64 bloques de alcance.
- El trabajo de biomas debe reconciliarse con la rama de versión antes de integrarse.
- La simulación física de fluidos y la validación visual en dispositivo Android real siguen siendo criterios pendientes, no funciones que deban darse por terminadas por tener shaders.
- La compilación APK no equivale a una prueba completa de juego: la estabilidad de entrada a mundo, guardado y reapertura sigue siendo obligatoria.
