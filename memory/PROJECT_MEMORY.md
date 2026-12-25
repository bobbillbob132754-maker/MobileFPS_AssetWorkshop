# MobileFPS Project Memory

_Last verified: 2026-12-25_

## Project identity

- Project: **MobileFPS Asset Workshop**
- Repository: [bobbillbob132754-maker/MobileFPS_AssetWorkshop](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop)
- Purpose: a standalone Godot asset library for creating, previewing, validating and packaging reusable MobileFPS assets.
- Engine target: **Godot 4.8 stable**.
- Renderer: **Godot Mobile renderer**.
- Main project file: `project.godot`.
- Configured main scene: `res://scenes/asset_showroom.tscn` (Emerald Vault showroom).
- Asset catalogue: `registry/ASSET_REGISTER.csv`.
- Project is independent of the older Gameproject and StarterCity projects. Do not nest this repository in either one or modify those projects as part of MobileFPS work.

## Current branch and repository state

The current working baseline is **`vfx/emerald-energy-refinement`**.

- Branch URL: [vfx/emerald-energy-refinement](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/vfx/emerald-energy-refinement)
- Latest exterior geometry source commit: `27904f6d3fa3f0ab9f9ff2969bf494af328a628a` — adds layered stepped armour over all four wheel arches.
- Latest builder/audit correction: `54659e2bde306b9a5608163ad999dda7cf00da9a` — measures world bounds using actual transformed mesh vertices after the previous over-fender build failed its old AABB-based height check.
- Recent refinements also include `40d9972e55b57ad66a0bc8fb1f2c8b4b104f7735` (seats the hood V armour flush into the bonnet) and `b37c7ca7260722a265d31b1257aadd18e222842d` (faceted emerald hood V armour and sculpted headlamp brows).
- The latest over-fender source has not yet produced an accepted generated model; see `ASSET_STATUS.md` for the current rebuild and validation state.
- Default branch: `main`, last verified at `cb5c1438dc34bce0c7b1e7f9aa1cb69bec464d17`.
- Other working branch: `asset/voxel-police-car`, last verified at `844b84f38d41646db9b73432304fc509b7e95d44`.
- At the last comparison, the police-car branch was 43 commits ahead of main. The VFX branch was 97 commits ahead of main and 54 commits ahead of the police-car branch. The merge base of VFX and police-car was the police-car branch HEAD, so VFX carries that work plus subsequent refinements and VFX/supercar additions.
- The two working branches are preserved. Do not delete either branch or rewrite history.
- Keep `main` untouched unless the user explicitly directs otherwise.
- Do not create a substitute `development` branch merely because an older discussion used that name. The verified active baseline is the VFX branch above.

## User's durable production priorities

- The user wants the asset quality benchmark prioritised. Their device is a Snapdragon 8 Elite Gen 5 phone; do not prematurely simplify geometry, materials, VFX or asset density based on low-end mobile assumptions.
- Still use sound production techniques and validate performance on the actual target device. The goal is high visual quality with efficient implementation, not unbounded object/draw-call inflation.
- The user values detailed, copyable status and honest validation reporting.
- Build reusable asset types as separate, self-contained packages. The project direction includes weapons, characters, vehicles, props, environments and VFX; work through distinct asset types one at a time unless asked otherwise.
- The quality benchmark is the user's Emerald Watch showcase and the reference galleries recorded in the art-direction documentation.

## Repository map

- `project.godot` — Godot 4.8 Mobile project configuration.
- `scenes/asset_showroom.tscn` — main Emerald Vault catalogue/showroom.
- `scenes/` — asset showcases and test scenes.
- `assets/vehicles/` — reusable vehicle packages.
- `assets/vfx/` — reusable visual-effect packages.
- `scripts/vehicles/` — vehicle runtime/controller scripts.
- `blender/` — shared Blender workspace and guidance.
- `godot/` — additional Godot test/integration project content used by the police interceptor package.
- `registry/ASSET_REGISTER.csv` — asset catalogue and install manifests.
- `docs/ART_DIRECTION.md` — primary visual authority.
- `docs/ASSET_PIPELINE.md` — required production pipeline.
- `docs/ASSET_SHOWROOM.md` — showroom and install/test behaviour.
- `docs/PROJECT_RULES.md` — separation, quality and verification rules.
- `memory/` — this project's continuity records.

## Key current asset packages

- VEH-001 — Emerald Circuit Supercar: `assets/vehicles/emerald_circuit_supercar/`
- VEH-002 — Voxel Police Interceptor: `godot/assets/vehicles/voxel_police_car/`, with its GLB and stage integration under `godot/`.
- VFX-001 — Emerald Reactor & Boost FX: `assets/vfx/emerald_reactor/`

See [ASSET_STATUS.md](ASSET_STATUS.md) for per-asset detail and validation gates.

## Reference collections

- [Issue #5 — 12-image workshop reference gallery](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/issues/5): overall visual-quality benchmark and police interceptor reference.
- [Issue #6 — supercar reference](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/issues/6): four-view construction/presentation target for the Emerald Circuit Supercar.
- The repository's `docs/ART_DIRECTION.md` records how these references translate into geometry, material, emissive and presentation requirements.
