# WPN-002 — Emerald Chronometer Assault Rifle

## Authoritative visual direction

- GitHub Issue #11 holds the source MP4 reference.
- GitHub Issue #12 holds five still frames extracted by the user from that clip.
- The stills establish the visual language: ornate circular clockwork, layered bronze/brass rings, toothed gearwork, index markers, spokes/hands, bright emerald/mint energy, luminous vortex-like effects, and a premium dark mechanical finish.
- The requested output is a **recognisable FPS firearm**, not a clock or portal prop. Translate the source style into the gun's receiver, handguard and energy systems while retaining a clear firearm silhouette and functional weapon anatomy.

## Production direction

- Asset ID: **WPN-002**.
- Asset name: **Emerald Chronometer Assault Rifle**.
- Working branch: `asset/emerald-chronometer-assault-rifle`.
- Geometry baseline: WPN-001 Magenta Pulse Assault Rifle from `asset/magenta-pulse-assault-rifle`.
- Use Python + Blender as the source of truth. Keep the original WPN-001 builder and asset unchanged.
- Preserve the long barrel and muzzle, stepped handguard, upper rail, optic, receiver, trigger, removable magazine, angled pistol grip and open stock. A viewer must read it as a gun immediately.
- Style translation: deep emerald enamel, shadow-green/black gunmetal recesses, aged and polished brass, mint emissive inserts and controlled bloom.
- Integrate the clockwork into the receiver side: exposed toothed brass ring, index markers, eight-spoke rotor, four smaller satellite cogs, two clock hands and bright mint core. Keep the assembly within the receiver envelope rather than replacing the gun's silhouette.
- Retain three segmented energy collars along the fore-end. Add brass retention clips, emerald energy conduits, muzzle plasma, floating voxel fragments and restrained energy trails.
- The inner rotor and hands are separate pivoted Blender objects with animation tracks intended for glTF export.
- Target detailed fine-grid square-faced voxel construction, exposed-face culling and logical mesh batching. Do not simplify prematurely for low-end devices; the target device is Snapdragon 8 Elite Gen 5. Validate performance after visual quality is established.

## Source and output paths

- `blender/build_emerald_chronometer_assault_rifle.py` — authoritative Blender Python builder.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.blend` — editable Blender project, pending automated generation.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.glb` — Godot-compatible glTF 2.0 export, pending automated generation.
- `previews/weapons/emerald_chronometer_assault_rifle/` — eight camera renders and machine-readable audit, pending automated generation.
- `.github/workflows/build-emerald-chronometer-assault-rifle.yml` — isolated Blender build, audit, artifact upload and Godot 4.8 import workflow.

## Validation and acceptance

- Required firearm components: Body, Mag, Slide, Trigger and MuzzlePoint.
- Required chronometer components: ChronoGearBacking, ChronoGearOuter, ChronoGearTeeth, ChronoIndexMarkers, ChronoRotor, ChronoSatelliteGears, ChronoHands and ChronoCore.
- Validate GLB structure, mesh/material counts, emerald emissive materials and the presence of the chronometer parts.
- Import into Godot 4.8. The active game scene and active showroom must remain unchanged until the user approves the completed asset.
- Passing an automated geometry/export test does not prove visual acceptance. Review hero, side, front, rear and top renders; identify any remaining silhouette, proportion, layering or readability gaps; refine before calling it finished.
- Never describe the result as a 1:1 reconstruction of the MP4 unless it has actually been compared against the video. The available still frames are the current style reference.

## Progress

### Stage 0 — reference and isolation
- Issue #11 video and Issue #12 five still frames identified.
- Dedicated branch created from the WPN-001 working branch. `main`, WPN-001 and the existing vehicle/VFX assets are not targeted for modification.
- Builder, asset README and dedicated workflow committed to the WPN-002 branch.

### Stage 1 — Blender generation and import
- Builder now carries the WPN-001 firearm geometry into WPN-002, changes the palette to emerald/mint/brass, adds the receiver-mounted chrono gear assembly, satellite cogs and clock hands, and exports animation-enabled GLB.
- Latest Actions build is run **52115349938**, on head commit `ee49160ac5f7b3c6151e5bc2aa69dbca74a75c03`. At the time of this note, the Blender build step is still running; generated .blend/.glb/previews have not yet been confirmed committed.
- Earlier run 52114459653 was cancelled during Blender generation when the build inputs changed; its later validation/export/Godot steps were skipped. Do not treat it as a successful build.
- Current outcome is pending. Update this note only after checking the actual workflow step conclusions, generated files and branch HEAD.
