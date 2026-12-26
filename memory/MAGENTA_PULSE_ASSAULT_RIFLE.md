# WPN-001 — Magenta Pulse Assault Rifle

## Authoritative reference and end goal — 2026-12-26

The user's uploaded 1536×864 rifle image (SHA-256: c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe) is the 1:1 visual end goal for this asset. This is a new weapon reference supplied directly in chat; it is not GitHub Issue #6, which belongs to VEH-001 supercar work. Do not substitute either the car reference or the Issue #5 gallery for this rifle.

The hero view shows a long, angular, voxel assault rifle in dark plum / burgundy / black, with a hot-magenta energy identity. Key silhouette and parts: long stepped barrel and handguard; layered upper rail and iron front sight; multiple bright segmented energy rings around the forward handguard; raised top optic / receiver module; compact bolt/ejection detail; tall vertical box magazine; sharply angled pistol grip with stepped texture; skeletal angular stock; bright muzzle-energy core and floating pink pixel cubes. The image uses a warm ivory tiled studio and a high three-quarter hero camera. The reference is a single hero view, so front/side/rear/top camera coverage must be inferred from the visible geometry and documented rather than represented as additional reference views.

## Production direction

- Asset name: **Magenta Pulse Assault Rifle**; asset ID WPN-001; type weapon; branch asset/magenta-pulse-assault-rifle.
- Base commit: 98de4d573adbffcfa3b1b0f2f2f3e44efb5a2b83 on vfx/emerald-energy-refinement.
- Car preservation: branch backup/pre-magenta-rifle-2026-12-26 points to that exact base commit. The live vfx/emerald-energy-refinement branch is not to be changed by rifle work.
- Use Python + Blender as the source of truth. Create a new standalone builder and outputs under assets/weapons/magenta_pulse_assault_rifle/; never overwrite existing builders or assets.
- Build grid-aligned square-faced voxel geometry from a uniform fine grid. Use exposed-face culling and material/object batching; do not use remesh, voxel filters or post-export edits.
- Keep the editable Blender project and exported GLB. Provide distinct pivotable objects named Body, Mag, Slide, and Trigger, with their pivots at functional animation locations, plus an empty MuzzlePoint at the barrel tip. Additional named sight/rail/handguard objects are acceptable where they improve animation and audit clarity.
- Preserve enough small block geometry for sharp sight, rail, grip, stock and energy-ring construction. Snapdragon 8 Elite Gen 5 is the target; do not remove detail early to satisfy low-end budgets. Use batching and restrained Godot effects instead.
- Keep the rifle package isolated from VEH-001 and VEH-002. Do not change active game scenes or switch the showroom to the new rifle until the user explicitly approves the completed asset.
- Stage 1 is neutral-grey geometry only. Show front, side, rear, top and hero three-quarter views, reference comparison / outline where the single source image supports them, and a Godot 4.8 Mobile 360 showroom MP4. Views not directly present in the source must be labelled inferred.
- After Stage 1 approval, make one coordinated full-asset Stage 2 pass: maroon/black layered materials, hot pink emissive inlays and segmented rings, muzzle glow, floating pixel cubes, optic and functional details, plus Godot runtime animation for energy pulses and muzzle flash. Keep glow controlled so every voxel edge remains readable.
- Before acceptance, inspect the full comparison set and list any remaining weaker points against the source image. Do not call it finished until the obvious silhouette, proportion, layering and presentation gaps have been corrected.

## Stage tracking

### Stage 0 — reference, branch and isolation
- Reference image identified and hashed; GitHub issue #6 explicitly excluded as the car reference.
- Backup branch and asset branch created from the same verified base commit.
- Still pending: store the uploaded source raster in the repository and create the requested Git tag. The available GitHub connector does not expose tag creation; the backup branch is a recovery pointer, not a Git tag.

### Stage 1 — neutral geometry baseline

- Historical baseline was validated by workflow 51960974086: 75,368 vertices, 18,842 faces, eight mesh objects, nine GLB nodes and bounds 2.142 × 0.450 × 0.954 m. The Godot 4.8 Mobile/Vulkan showcase and 24-second turntable passed. This is a useful engineering baseline, not the accepted final art.
- The neutral-grey hero render revealed missing reference-defining materials, emissive energy, floating pixel effects and camera composition. Do not treat the old Stage 1 preview as representative of the target asset.

### Stage 2 — coordinated reference-matched final art rebuild

- User explicitly directed that WPN-001 be brought to the attached 1536×864 reference (SHA-256 c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe). This supersedes the previous wait-for-Stage-1-approval gate: build the complete visual target as one coordinated pass, while retaining user visual approval as the final acceptance gate.
- The builder blender/build_magenta_pulse_assault_rifle.py now procedurally builds a uniform 18 mm voxel assembly with exposed-face culling, separate functional parts, material batches, segmented magenta collars, burgundy armour, machined/gunmetal layers, optic energy, integrated channels/glyphs, muzzle plasma and batched floating pixels. Hero camera is tuned toward the reference's diagonal muzzle-left / stock-right composition.
- The new validation checks the required Body/Mag/Slide/Trigger/MuzzlePoint nodes, multi-material GLB export, emissive PBR materials, dimensions, mesh batches and five 1600×900 review renders. The Godot showcase adds controlled glow and subtle emissive pulsing.
- Workflow "Build WPN-001 Magenta Pulse Rifle — Reference-Matched Final Art" regenerates Blender, validates the GLB and renders, imports it in Godot 4.8, then captures a 24-second Mobile/Vulkan turntable and commits the generated model package to the isolated rifle branch.
- Visual quality is not yet accepted. Inspect the newly generated hero render against the original reference, especially barrel/fore-end length, the three energy rings, optic/crystal, magazine/grip proportions, skeletal stock silhouette, pink channel placement and muzzle VFX. If the render differs, correct the whole relevant assembly parametrically and rerun the full gate. Do not claim 1:1 until the image comparison supports it and the user approves.
- Keep WPN-001 separate from VEH-001, VEH-002 and VFX-001. Do not switch the showroom main scene or touch the car/VFX branches.

### Final acceptance

- Required: generated Blender project, Godot-ready GLB, five clearly labelled views, geometry/material audit, successful Godot 4.8 Mobile import/showcase, full 360° video, visual comparison against the exact reference, user approval, then target Fold performance profiling.
- Status remains in_progress until those gates are completed.

_Last updated: 2026-12-26. Repository truth and workflow results supersede this note if they later differ._
