# Minefade Omega — Fase 1

Paquete de contenido MFMod v3 para Minefade 1.1.x (base examinada: 1.1.5).

- 5 bloques: piedra áurica, dos menas cristalinas, vidrio de obsidiana y musgo luminiscente.
- 5 objetos: aether en bruto, lingote, fragmento, pico Omega y espada Omega.
- 4 recetas de fundición y fabricación.
- 1 bioma declarativo y 1 estructura declarativa.
- 5 texturas RGBA 16×16 propias (reutilizadas para iconos en esta primera entrega).

Se instala desactivado. No contiene scripts ni código ejecutable. Namespace: minefade_omega.

Construcción desde la raíz del repositorio:

    python3 tools/mfmod3.py create mods/minefade-omega dist/Minefade_Omega_1.0.0.mfmod3 --engine-min 1.1.5 --engine-max 1.1.99 --version 1.0.0 --description "Expansion de contenido Minefade Omega"
    python3 tools/mfmod3.py validate dist/Minefade_Omega_1.0.0.mfmod3 --engine-version 1.1.5
    python3 -m pytest -q tests/test_mfmod3.py

Criaturas, modelos animados y sonidos integrados quedan para fase 2, tras verificar sus interfaces runtime.
