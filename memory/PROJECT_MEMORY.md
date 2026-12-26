# MobileFPS Project Memory

_Last verified: 2026-12-26_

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
- Current accepted generated-model checkpoint remains V15.1 `BLOCKS`; V17 is the active Issue #6 body-shape source pass, not yet accepted or validated. V15.1 model commit `22025e6c138fe2044b9dbbc04299a11aa80826ad` has 75,794 vertices, 80,966 faces, 22 mesh batches, 18 materials, 27 nodes, 4 wheel pivots, 80 emissive voxel cubes and bounds 3.4332 × 1.5793 × 6.3125 m. V17 builder source commit `8243c2a5beaf00928f04d9b365cc2995dec6c281` replaces the lofted centre hull with a single indexed exposed-face 0.07 m grid mesh, moves the four preserved wheel pivots to a 2.62 m track, opens the wheel wells in the grid, widens static body surfaces by 7%, lifts the cockpit/roof profile, increases rear-deck louvre density and thickens the supported rear wing. It explicitly uses `white_headlight` on the outer headlamp pixels to satisfy the exported material audit. V17 Blender/GLB/preview/audit and exact-GLB Godot validation are pending; do not treat this source commit as an accepted visual result. Keep the existing graphite/carbon/gunmetal + emerald/mint material values and warm ivory tiled studio stage unchanged.
- V15.1 Godot review/presentation code run `51926218736` passed, but it started before the new GLB commit and used the previous V15 model. Registry-triggered Godot 4.8 and Android arm64 reruns against the exact generated V15.1 GLB remain the current validation gate. User visual approval and real target-device profiling remain pending.
- V14 complete exterior source: `6feba31242fa4504b48e4b1c00064a31e225de8d`. This adds a coordinated pale-titanium/carbon armour package across the bonnet, fascia, shoulders, doors, roof, rear wing, rear corners and diffuser while retaining the graphite and emerald/mint identity.
- First V14 Blender build: run `51855461629` succeeded and generated model commit `23da39af20c45cae4d9c5f6faa1f8d681551cafe`. Audit: 58,406 vertices, 60,134 faces, 26 mesh batches, 12 exported materials and four wheel pivots; bounds 3.446 × 1.5639 × 6.1865 m. The first audit exposed the duplicate-name suffix `pale_titanium_armour.001`.
- Builder cleanup: commit `05a0af1e9e0601031b45187d88b8fea48577a001` removes the duplicate pale-titanium material declaration. Corrected rebuild run `51919326454` passed and generated output commit `e0f04c57147d42d365ebbdd3ffa8dd08800810aa`; artifact `17900903513`. The final audit retains 58,406 vertices, 60,134 faces, 26 batches, 12 materials, four pivots and 3.446 × 1.5639 × 6.1865 m bounds. The material is now `pale_titanium_armour` without a `.001` suffix.
- V14 Godot 4.8 validation run `51920002760` passed import/parse, startup, standalone VFX showcase, integrated supercar reference showcase, drive test, deterministic physics regression, device-profile smoke test, all 13 exterior/effect captures and reusable VFX/package audit. Review artifact `17900802482` (SHA-256 `83882ffe3968760d911ce2b353e814e1cec5ba19d5f073ac595d4ff1792f7549`). The dependent Android arm64 diagnostic APK build also passed; artifact `17900314093`, APK 31,319,166 bytes, package `com.mobilefps.emeraldprofile`, SHA-256 `dfba9b19404c7d5218fbfd1b370f19b39b660cba5f01ffcecd328133bf8b68a6`. ZIP integrity, apksigner, package ID, arm64-only ABI and `libgodot_android.so` checks passed. This diagnostic build is not real handset performance data.
- Default branch: `main`, last verified at `cb5c1438dc34bce0c7b1e7f9aa1cb69bec464d17`.
- Other working branch: `asset/voxel-police-car`, last verified at `844b84f38d41646db9b73432304fc509b7e95d44`.
- The working branches remain separate. Do not delete either branch or rewrite history.
- Keep `main` untouched unless the user explicitly directs otherwise.
- Do not create a substitute `development` branch merely because an older discussion used that name. The verified active baseline remains the VFX branch above.

## 2026-12-26 — V17 generated build review and V18 Issue #6 refinement

- V17 builder source commit `8243c2a5beaf00928f04d9b365cc2995dec6c281` and generated model commit `48979473b9e4f4747d821edb6d21a375a7ab6aea` are on `vfx/emerald-energy-refinement`. Blender generation, GLB hierarchy/geometry validation and 1920×1080 preview validation all passed in Actions run `51938083142`; review artifact `17907998058`.
- V17 audit: 22,346 occupied 0.07 m hull cells, 9,154 exposed source quads, 81,912 vertices, 88,626 faces, 19 mesh batches, 15 materials, four named wheel pivots and dimensions 3.7697 × 1.8537 × 6.3834 m. Wheel track is 2.62 m.
- The user supplied the actual 1536×1024 four-view Issue #6 reference image in conversation. Visual comparison shows V17 is not accepted: its rendered silhouette is too flat/elongated and visually cluttered; cockpit/roof glass is obscured by an oversized solid roof panel; front nose reads too square; wheel-arch flare is insufficient; overlapping roof/deck louvre banks make the upper body too busy. Technical validation is not visual approval. V15.1 remains the last accepted visual checkpoint.
- V18 source commit `94f4dfc640638d4c8ec03576a116f800546bc809` increases voxel wheel-arch shoulder flare, removes the oversized solid canopy roof shell/inset and overlapping legacy cooling rows, restores a compact smoked roof-glass panel with stepped edge rails/cross-braces, and creates one distinct nine-row rear fastback louvre bank behind the cockpit. Existing Emerald Circuit graphite/carbon/gunmetal + emerald/mint palette, warm ivory tiled stage, and exactly four wheel pivots are preserved.
- V18 source commit `94f4dfc640638d4c8ec03576a116f800546bc809` triggered Actions run `51939694862` (run 53). Checkout has passed; dependency installation was in progress at the last check. Generated preview/audit, exact-GLB Godot validation and visual comparison against the supplied reference are pending. Do not call V18 complete until the preview is reviewed. VEH-001 remains `in_progress`; `main` and `asset/voxel-police-car` remain untouched.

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
