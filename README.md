# MobileFPS Asset Workshop

A standalone **Godot 4.8 project** for creating, testing, and packaging reusable assets for MobileFPS. This repository is independent of Gameproject and StarterCity; neither is modified here.

## Open
1. Install Godot 4.8 stable.
2. Clone/download this repository.
3. Import this folder's `project.godot` in Godot Project Manager.
4. Press F5 to run the configured preview scene.

The project uses the Mobile renderer and a 1280×720 landscape preview stage with lighting, floor, pedestal, camera, and an asset anchor.

Read the visual target in [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md) before producing assets. It defines the high-detail voxel / pixel-block 3D look shown in the uploaded vehicle, motorcycle, soldier, and weapon references, including layered mechanical geometry, dark graphite materials, and vivid emissive energy details. The preview stage uses a warm studio backdrop and tiled display platform.

## Categories
Weapons, characters, vehicles, props, environments, and VFX live under `assets/`. Blender source and exports are kept under `blender/`.

Create and validate one distinct asset at a time. Prioritise high visual quality, clean reusable scenes, intentional geometry/materials, mobile-conscious performance, and verified dependencies. Follow `docs/ASSET_PIPELINE.md` and update `registry/ASSET_REGISTER.csv` before marking an asset ready.
