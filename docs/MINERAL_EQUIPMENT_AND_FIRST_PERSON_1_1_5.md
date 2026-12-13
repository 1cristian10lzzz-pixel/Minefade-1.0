# Minefade 1.1.5 — mejora de equipo mineral y vista en primera persona

Esta actualización amplía el catálogo nativo sin cambiar IDs de bloques ya existentes.

## Contenido añadido
- Cuatro armaduras completas: carbón, amatista, cuarzo y netherita (16 piezas).
- Objetos sueltos no colocables: fragmento de carbón, pepitas de cobre/hierro/oro, fragmentos de diamante/esmeralda/amatista, cristal de cuarzo y chatarra de netherita.
- Iconos procedurales RGBA de 16×16 con transparencia y paletas diferenciadas; los drops minerales se dibujan como piezas pequeñas facetadas, no como cubos.
- Vista en primera persona: colores de los nuevos materiales, geometría compacta para pepitas/fragmentos y mejoras de volumen de mano, nudillos y puño de manga.

## Compatibilidad y límites
Los nuevos elementos se agregan después de los IDs estables existentes y se marcan como formas no colocables; no se convierten en bloques. Esta modificación añade su representación y catálogo, pero no afirma que existan recetas, estadísticas de armadura, durabilidad o efectos defensivos completos: esos sistemas requieren integrar y probar el ciclo de inventario/equipamiento del motor.

## Validación
La canalización Android regenerará el catálogo de forma determinista y ejecutará las pruebas Python, Rust/C++ y el arranque del emulador. La versión no se considerará lista para instalar hasta que el flujo completo termine correctamente.
