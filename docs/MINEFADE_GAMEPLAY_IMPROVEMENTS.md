# Minefade — mejoras solicitadas de gameplay y presentación

Base: `release/1.0.3-phase1`, derivada de la Release 1.0.2. MF-003 (caras fantasma) permanece cerrado por confirmación del usuario.

## Implementado en este cambio
- Cactus: soporte válido, perímetro horizontal libre, rotura automática al colocar un bloque a su lado.
- Romper un segmento de cactus elimina también todos los segmentos superiores.
- Generación de cactus separada dentro de cada chunk y sin columnas en los bordes, evitando adyacencias entre chunks generados en paralelo.
- Daño por espinas al rozar el volumen de contacto, con cooldown de 0,75 s; se respeta el modo creativo y el cálculo de armadura.
- Pruebas C++ de soporte, adyacencia y rotura en cadena.
- Barra de vida con el mismo tono rojo que el corazón.

## Trabajo pendiente
1. **Textura y modelo del cactus:** rehacer el atlas con píxeles nítidos, espinas laterales y top/bottom diferenciados; el ID 99 y sus referencias de atlas deben mantenerse.
2. **Chat funcional:** conectar el botón HUD al chat de partida con historial, entrada de texto, comandos, envío/recepción LAN y estado offline explícito; no fingir que un mensaje local fue enviado a otros jugadores.
3. **Pausa/ajustes:** asegurar Ajustes en el HUD RmlUi y en el fallback Android; añadir pestañas de vídeo, controles, interfaz, audio y accesibilidad con persistencia.
4. **Inventario JEI:** 36 slots a la derecha en 9 columnas; catálogo de recetas a la izquierda con búsqueda, categorías, ingredientes y botones conectados al sistema CraftRecipe. Craftear mesa y usarla al mirarla/tocarla.
5. **Mesa de trabajo:** rehacer textura/modelo conservando ID, recetas y compatibilidad de mundos.
6. **Agua/lava:** ticks de propagación, fuentes, niveles, caída, cascadas derivadas, interacción y límites de trabajo; separar simulación de animación y mantener guardado determinista.
7. **Altura -72 a 288:** migrar coordenadas, almacenamiento de chunk, malla, raycast, colisiones, estructuras, guardado y carga como un único cambio de formato versionado; no basta con cambiar una constante.
8. **Terreno/biomas:** ampliar biomas y variantes solicitadas (sabana, taigas, tundras, playas, ríos, océanos por temperatura/profundidad, pantanos, junglas, montañas, bosques, badlands, champiñones y más), mejorar biomas actuales y añadir tintes de césped/hojas por clima.
9. **Flores:** modelos y texturas diferenciadas, variantes y distribución por bioma; evitar cruces en X genéricas.
10. **Minimapa:** ajustes persistentes de activar/desactivar, circular/cuadrado, escala, posición, tamaño, opacidad y mejor muestreo de terreno/agua.
11. **Entorno:** sol, luna, nubes, lluvia, rayos/truenos y ciclo día/noche integrados con clima/bioma.
12. **Pantallas de carga:** animación y progreso medido para inicio, conexión, creación/carga de mundos y multijugador; nunca mostrar porcentajes inventados.
13. **Marca:** mostrar solo Minefade en la pantalla previa al juego, sin el número de versión en el nombre visible.

## Criterios obligatorios antes de APK
- Conservar applicationId, firma JKS, ARM64/ARM32, IDs de bloques, assets, inventario, cofres, entidades, estructuras, mods y mundos.
- Abrir, guardar y volver a abrir mundos creados en 1.0.2.
- Ejecutar pruebas C++/Rust/Python, validar firma con apksigner e instalar sobre 1.0.2 sin desinstalar.
- Verificar chat, pausa, ajustes, inventario, crafteo, minimapa y cactus en emulador y dispositivo Android físico.
- No publicar APK hasta que CI genere el artefacto y todas las verificaciones anteriores pasen.
