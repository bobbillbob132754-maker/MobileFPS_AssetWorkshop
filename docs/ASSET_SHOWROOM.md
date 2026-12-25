# Emerald Vault Asset Showroom

The project starts in `scenes/asset_showroom.tscn`. It recreates the premium Emerald Mechanical Watch presentation language: dark charcoal room, checker-pattern display floor, warm gold structural accents, emerald emissive lighting and a raised rotating product plinth.

## Browsing

- The left panel reads the asset library from `registry/ASSET_REGISTER.csv`.
- Choose a category, then tap an asset card to load its registered root scene.
- The right panel shows its ID, category, status and description.
- Use REFRESH CATALOGUE after adding a new registry row while the showroom is already open.
- Drag in the 3D area to orbit. Pinch or use the zoom slider to zoom. Desktop mouse drag and wheel zoom are also supported.
- FRONT / SHOWCASE / REAR provide camera presets. RESET returns to the default view. AUTO ROTATE turns the plinth.

## Adding an asset

1. Create a self-contained reusable scene in the matching `assets/<category>/<asset_name>/` folder.
2. Ensure its root node inherits Node3D (Node3D, CharacterBody3D, RigidBody3D, etc.).
3. Include all required scripts and resources in the repository, using `res://` paths.
4. Add a CSV row with these columns:
   `asset_id,category,status,root_scene,source_file,validation_notes,display_name,description`.
5. Use singular category values such as `vehicle`, `weapon`, `character`, `prop`, `environment` or `vfx`.
6. Run Godot 4.8 import and scene validation, then inspect the asset in the showroom.

New rows with valid root scene paths are discovered at startup or with REFRESH CATALOGUE. No showroom script edits are needed just to register another asset.

## Current catalogue item

`VEH-001` is the Emerald Circuit Supercar. It is generated from native Godot mesh primitives by `scripts/vehicles/emerald_supercar_procedural.gd`, so it does not rely on external GLB files or imported textures. Its body panels, canopy, side circuitry, lights, rear aero, four tyres, tread blocks, alloy rims and emerald wheel hubs are generated under the reusable vehicle scene.

## Validation status

Static source, project path and registry checks have been performed. Godot 4.8 is not installed in the authoring environment, so engine parsing, runtime rendering, input interaction and Android performance profiling are still outstanding. The registry remains `in_progress` until those checks are completed.
