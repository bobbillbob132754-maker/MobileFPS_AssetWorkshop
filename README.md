# MobileFPS Asset Workshop

A standalone **Godot 4.8 project** for creating, testing, and packaging reusable assets for MobileFPS. This repository is independent of Gameproject and StarterCity; neither is modified here.

## Open
1. Install Godot 4.8 stable.
2. Clone/download this repository.
3. Import this folder's `project.godot` in Godot Project Manager.
4. Before running the vehicle showcase, install the Emerald Circuit Supercar overlay package as described below.

The project uses the Mobile renderer and a 1280×720 landscape preview stage with warm studio lighting and a tiled display platform.

## Emerald Circuit Supercar — vehicle asset

The first vehicle is a modular voxel-style graphite supercar with emerald circuitry, separate wheel assemblies, a CharacterBody3D vehicle scene, a lightweight arcade controller, and a drive-test scene.

**Install the asset package:** download `Emerald_Circuit_Supercar_Godot_Asset.zip` from the asset delivery and extract its contents directly into this repository's root folder. Keep the internal folders intact and allow the included preview scene and scripts to overlay their existing paths. Do not extract it into a new nested subfolder. After extraction, open the project and press F5 for the studio showcase; open `scenes/emerald_supercar_drive_test.tscn` to test driving.

The archive is an overlay package, not a complete replacement for this repository; it intentionally does not include `project.godot`.

## Art direction and pipeline

Read [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md) before producing additional assets. It defines the high-detail voxel / pixel-block 3D look: layered mechanical geometry, dark graphite materials, and vivid emissive energy details. Follow [docs/ASSET_PIPELINE.md](docs/ASSET_PIPELINE.md). The supercar remains registered as `in_progress` until Godot 4.8 runtime and target-device testing are complete.

## Categories

Weapons, characters, vehicles, props, environments, and VFX live under `assets/`. Blender source and exports are kept under `blender/`. Create and validate one distinct asset at a time, prioritising high visual quality, clean reusable scenes, intentional geometry/materials, mobile-conscious performance, and verified dependencies.
