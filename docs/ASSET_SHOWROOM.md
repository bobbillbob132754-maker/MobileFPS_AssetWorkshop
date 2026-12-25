# Emerald Vault Asset Showroom

The project starts in `scenes/asset_showroom.tscn`. It recreates the premium Emerald Mechanical Watch presentation language: dark charcoal room, checker-pattern display floor, warm gold structural accents, emerald emissive lighting and a raised rotating product plinth.

## Browse and inspect

- The left panel reads the asset library from `registry/ASSET_REGISTER.csv`.
- Choose a category, then tap an asset card to load its registered root scene.
- The right panel shows its ID, category, status and description.
- REFRESH CATALOGUE reloads the register while the showroom is open.
- Drag in the 3D area to orbit. Pinch or use the zoom slider to zoom. Desktop mouse drag and wheel zoom are also supported.
- FRONT / SHOWCASE / REAR provide camera presets. RESET returns to the default view. AUTO ROTATE turns the plinth.

## Asset file actions

Each catalogue entry can expose file actions through additional CSV columns:

- **OPEN FILE LOCATION** opens the source asset folder using the platform file handler and copies the absolute path to the clipboard.
- **INSTALL TO GODOT PROJECT** opens a file picker. Select the destination project's root `project.godot`; the showroom copies only the files listed in that asset's `install_files` manifest, preserving their relative paths. Existing destination files are never overwritten; the install stops and reports the conflicting path.
- **TEST ASSET** launches the registered `test_scene`. A test scene should include clear controls and a route back to the destination project's configured main scene.
- **UNINSTALL FROM PROJECT** removes files from the last tracked install only when their current hashes still match the original installed copies. Modified files are preserved. Install records are stored in `user://asset_installations.cfg`.

The install manifest is a semicolon-separated list of paths relative to the source project root. Include the reusable scene, all scripts, and every required resource. Do not list unrelated files. Use one install root per project and ensure all resource dependencies remain under the listed relative paths.

## Adding an asset

1. Create a self-contained reusable scene in the matching `assets/<category>/<asset_name>/` folder.
2. Ensure its root node inherits Node3D (Node3D, CharacterBody3D, RigidBody3D, etc.).
3. Include all required scripts and resources in the repository, using `res://` paths.
4. Add a CSV row with these columns:
   `asset_id,category,status,root_scene,source_file,validation_notes,display_name,description,install_files,test_scene`.
5. Use singular category values such as `vehicle`, `weapon`, `character`, `prop`, `environment` or `vfx`.
6. For each asset, provide a tested standalone scene in `test_scene` and a complete semicolon-separated dependency list in `install_files`.
7. Run Godot 4.8 import and scene validation, then inspect the asset in the showroom.

New rows with valid root scene paths are discovered at startup or with REFRESH CATALOGUE. No showroom script edits are needed just to register another asset.

## Current catalogue item

`VEH-001` is the Emerald Circuit Supercar. It is generated from native Godot mesh primitives by `scripts/vehicles/emerald_supercar_procedural.gd`, so it does not rely on external GLB files or imported textures. Its body panels, canopy, side circuitry, lights, rear aero, four tyres, tread blocks, alloy rims and emerald wheel hubs are generated under the reusable vehicle scene.

The test scene is `scenes/emerald_supercar_drive_test.tscn`. Desktop controls are WASD / arrow keys and Space to brake. Touchscreen devices receive press-and-hold steering, drive, reverse and brake buttons. BACK TO PROJECT returns to the destination project's configured main scene.

## Validation status

Static source, project path and registry checks have been performed. Godot 4.8 is not installed in the authoring environment, so engine parsing, runtime rendering, input interaction and Android performance profiling remain to be completed. The registry remains `in_progress` until those checks are completed.
