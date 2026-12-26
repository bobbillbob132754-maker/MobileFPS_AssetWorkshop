# MobileFPS Project Memory

## VEH-001 Issue #6 override — 2026-12-26

For the supercar only, the blue four-view image in Issue #6 supersedes every earlier graphite/emerald palette and art-direction note. The separately attached 1536×1024 raster was checked against the 1248×832 Issue #6 image; the four views and composition match. Use the top-right front-three-quarter panel as the tie-breaker where views disagree.

Target royal/electric blue stepped body; black trim, louvres, wing and tyres; dark smoked cockpit; grey-white stepped V bonnet/fender stripes; cyan headlights; a red square nose light; magenta/pink wheel rings and side strips; a full-width red/pink tail bar; orange exhaust cube trails with a purple/blue centre trail; animated pink/blue floating cubes; blue hexagonal roof holograms; small red/pink roof markers; illuminated mirrors; and a grey tiled studio. Glow must not erase the grid-block edges.

V2 Stage 1 is plain neutral-grey geometry only. Create it from scratch in a new Blender Python builder and new V2 output files. Use one consistent grid-aligned cube size, bilateral mirroring, flat square faces, exposed-face culling and material-based static batching. Do not use the police-car or existing supercar body geometry, remesh modifiers, voxel filters or post-export edits. Preserve exactly four named wheel pivots and the existing controller/boost contract. Do not switch live scenes/models until the user approves the completed shape.

Stage 1 review uses fixed front, side, rear, top and front-three-quarter cameras, side-by-side references and outline comparisons. The Issue #6 sheet has front, front-three-quarter, rear-three-quarter and rear panels, but no true side or top orthographic views; infer those two from the top-right panel and symmetry and label the inference. Add the palette, lights, effects and animated Godot runtime only after approval. Ask separately whether the rear reactor should remain because it is not shown in Issue #6.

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

## 2026-12-26 — V17 generated review, V18 attempt and V19 roof/deck cleanup

- V17 builder source commit `8243c2a5beaf00928f04d9b365cc2995dec6c281` and generated model commit `48979473b9e4f4747d821edb6d21a375a7ab6aea` are on `vfx/emerald-energy-refinement`. Blender generation, GLB hierarchy/geometry validation and 1920×1080 preview validation passed in Actions run `51938083142`; review artifact `17907998058`.
- V17 audit: 22,346 occupied 0.07 m hull cells, 9,154 exposed source quads, 81,912 vertices, 88,626 faces, 19 mesh batches, 15 materials, four named wheel pivots and dimensions 3.7697 × 1.8537 × 6.3834 m. Wheel track is 2.62 m.
- The user supplied the actual 1536×1024 four-view Issue #6 reference image. V17 is visually rejected: its silhouette reads too flat/elongated and cluttered; the glasshouse is hidden by overlapping roof/deck geometry; the nose is too square and the arch flare insufficient. Technical validation is not visual approval. V15.1 remains the last accepted visual checkpoint.
- V18 source commit `94f4dfc640638d4c8ec03576a116f800546bc809` increased voxel wheel-arch shoulder flare, added compact smoked roof glazing, and introduced a separate fastback louvre bank. However, inspection found its cleanup list missed legacy V8/V9/V10/V14 canopy crowns, roof rails/spines, roof louvres and multiple rear-deck panels; the 9-row replacement bank therefore did not yet remove all duplicated roof layers.
- V18 Actions run `51939694862` (run 53) remained reported `in_progress` at Blender generation, with no artifacts and no retrievable live job logs. Treat it as a stalled/unverified build; do not treat V18 as generated or accepted.
- V19 builder source commit `7cf99793b8c4698fcdeccf11f501711090c1283d` removes the legacy V8/V9/V10/V14 roof/deck layers by their object-name prefixes, while retaining the V9 front/rear/side glasshouse and four wheel pivots. It preserves the V18 compact smoked roof panel, increases the fastback louvre bank to 11 rows extending rearward behind the cabin, and retains the strengthened V17 grid arch flare. Palette, ivory tiled stage and wheel pivots are unchanged.
- V19 Actions run `51940097108` (run 54) is now running. Checkout passed; Blender/rendering dependency installation is in progress. Blender generation, generated preview/audit, exact-GLB Godot validation and comparison against the four-view reference remain pending. VEH-001 stays `in_progress`; `main` and `asset/voxel-police-car` remain untouched.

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
