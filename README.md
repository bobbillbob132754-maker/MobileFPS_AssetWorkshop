# MobileFPS Asset Workshop

A standalone **Godot 4.8 project** for creating, previewing and packaging reusable MobileFPS assets. This repository is independent of Gameproject and StarterCity; neither is modified here.

## Open the showroom
1. Download or clone this repository.
2. Open its root `project.godot` in Godot 4.8 stable.
3. Press F5. The project opens directly into the **Emerald Vault** showroom.

## Browse and inspect assets
- Select a category and asset from the left-hand library.
- Drag in the 3D area to orbit the displayed asset.
- Pinch to zoom on touchscreens, or use the zoom slider / mouse wheel.
- FRONT, SHOWCASE, REAR and RESET provide camera presets.
- AUTO ROTATE turns the display platform slowly.
- Press REFRESH CATALOGUE after a new asset has been registered while the showroom is open.
- The right panel shows the selected asset's name, category, status and description.
- OPEN FILE LOCATION opens the source folder (and copies its path to the clipboard).
- INSTALL TO GODOT PROJECT asks you to choose the destination project's `project.godot` and copies the asset's manifest files without overwriting existing files.
- TEST ASSET launches the asset's test scene. BACK TO PROJECT returns to the destination project's configured main scene.
- UNINSTALL FROM PROJECT removes unchanged files from the last tracked installation and preserves files you have edited.

## Adding future assets
The showroom reads `registry/ASSET_REGISTER.csv` at startup. To add an asset, place its reusable Godot scene under `assets/` and add a row with its category, status, root scene path, display name and description. It will appear in the library automatically. Keep each new asset in its own folder with any scripts and resources it needs.

The first catalogue item is **VEH-001 — Emerald Circuit Supercar**. Its reference-led model is supplied as a glTF 2.0 binary statically referenced by the vehicle scene, with an editable Python mesh generator; extract `Emerald_Circuit_Supercar_Model_Overlay.zip` into the project root before testing the updated asset. It follows the high-detail voxel / pixel-block target: tapered stepped graphite armour, sloped smoked canopy, gold mechanical gearwork, mint pixel circuitry, illuminated turbine-style wheels, rear spoiler and diffuser.

The **TEST ASSET** action opens a dedicated front three-quarter reference showcase on a warm cream tiled plinth. Use its **OPEN DRIVE TEST** button to enter the separate touch/keyboard driving scene. The car also has a Godot-driven animated rear reactor with three segmented orbital tracks, rising energy helixes, pulsing hood and side circuits, floating energy motes, and a staged boost sequence with cube sparks, expanding ground shockwave and segmented exhaust ribbons. Its default VFX tier is **Ultra** (adjustable in the scene through `effects_quality`). In the drive test press **Shift** or the on-screen **BOOST** control to trigger the charge and burst; keep **Drive** held during the burst to use the extra acceleration.

## Showroom guide

See [docs/ASSET_SHOWROOM.md](docs/ASSET_SHOWROOM.md) for the catalogue format, viewing controls and how to register future assets.

## Art direction and pipeline
Read [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md) and [docs/ASSET_PIPELINE.md](docs/ASSET_PIPELINE.md) before adding assets. The project uses the Godot Mobile renderer and a dark emerald / gold studio inspired by the Emerald Mechanical Watch showcase.

Asset status remains `in_progress` until Godot 4.8 import, interaction and target-device performance tests have been completed.
