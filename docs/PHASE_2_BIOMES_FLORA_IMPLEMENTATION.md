# Minefade 1.x — Phase 2: biomes, flora and wood families

## Implemented in this branch

- Added three appended biome IDs: Redwood Forest (32), Autumn Forest (33) and Alpine Grove (34). Existing IDs 0–31 are unchanged.
- Added terrain generation version 6. Version 1, 2 and 5 sampling paths remain available for older worlds; version 6 layers the new climate classification on top of V2 rather than rewriting old terrain.
- Added distinct deterministic tree silhouettes: tall narrow redwoods, broader autumn canopies and compact alpine crowns. The native C++ fallback follows the same new biome IDs.
- Added three biome-specific grass blocks with their own green turf/soil textures and connected them to the Rust terrain surface stage.
- Added three complete wood families with dedicated logs, stripped logs, planks, leaves, saplings, stairs, slabs, fences, fence gates, doors, trapdoors, buttons, pressure plates and signs.
- Added crafting recipes for planks and the full set of buildable wood pieces, with ingredient validation and crafting-table requirements.
- Reworked the procedural grass atlas: green turf on the top face, brown soil on the side and a separate green cap.
- Reworked leaf textures with irregular clusters, darker canopy pockets and thin vein highlights.
- Added deterministic flower-specific sprite patterns and species-keyed 3D flower silhouettes. Tall and clustered flower families receive different stem heights, bloom widths and extra bloom layers.
- Added regression assertions for stable biome IDs, versioned terrain selection, block ID stability and procedural atlas rules.

## Compatibility rules

- Do not reorder the original biome IDs or block catalog IDs.
- Existing world generation versions 1–5 remain selectable and unchanged.
- New terrain is generated with version 6 only for new worlds.
- The 342 original blocks and 97 synthetic items retain their previous IDs.
- The 48 new blocks are appended after all existing content at IDs 439–486.
- No existing inventory slots, recipes, mod IDs or save payload layouts are removed.
- The atlas remains generated from the committed source catalog and must pass the deterministic regeneration test.

## Still outstanding before Phase 2 can be approved

1. Connect biome-specific tint maps to the terrain renderer for vegetation that shares a base texture.
2. Add sapling growth rules and validate natural growth, drops and replanting for the three new wood families.
3. Replace the remaining generic cross-plant fallback for non-flower plants and validate every flower variant against its source registry entry.
4. Add in-game visual regression captures for all 35 biome IDs, tree canopy silhouettes, flower placement, chunk boundaries and negative coordinates.
5. Run the complete GitHub Actions workflow: deterministic atlas generation, Python tests, Rust unit tests, native C++ smoke tests, Android build, install, launch, world entry and save/reload checks.
6. Generate and inspect the updated atlas preview and compare it with the previous committed atlas before approving the APK.

## Appended wood and grass families

The generator appends 45 wood-family blocks after all 342 legacy source blocks and 97 existing synthetic items, preserving their numeric IDs. These occupy IDs 439–483 and include, for each of Redwood, Autumn and Alpine: log, stripped log, planks, leaves, sapling, stairs, slab, fence, fence gate, door, trapdoor, button, pressure plate, standing sign and wall sign. Three biome-specific grass blocks occupy IDs 484–486.

## Release gate

This branch is not a finished APK release until all CI steps pass and the resulting APK is installed and tested on Android. Do not merge a failed build or replace the previous working artifact.
