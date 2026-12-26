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

### Stage 1 — plain neutral-grey geometry
- Status: in progress — Stage 1 builder, standalone Godot showcase scene, GLB/pivot/render validator and CI workflow are committed on `asset/magenta-pulse-assault-rifle`. CI attempt `51956589028` reached the first Cycles render but the hosted Blender package lacked OpenImageDenoiser; attempt `51957381830` then exposed that the runner is Blender 4.0.2, which does not provide `BLENDER_EEVEE_NEXT`. Source now targets Blender 4.0 `BLENDER_EEVEE` with TAA/GTAO; current retry `51957521649` is in the Blender build step. No `.blend`, `.glb`, preview, audit, or Godot validation has been accepted yet.
- Approved: none.
- Known weaknesses: not yet assessed; source currently provides only a single three-quarter hero view.
- Current source: `blender/build_magenta_pulse_assault_rifle.py`; review scene: `scenes/magenta_pulse_rifle_stage1_showcase.tscn`; validation: `tools/validate_magenta_pulse_rifle_stage1.py`; workflow: `.github/workflows/build-magenta-pulse-rifle-stage1.yml`.
- Next: complete the current Blender build, inspect all five geometry renders and audit data, then complete Godot 4.8 Mobile import and the 360-degree review capture. Keep Stage 2 blocked until explicit Stage 1 approval.

### Stage 2 — materials and runtime effects
- Status: blocked until explicit Stage 1 approval.
- Next: coordinated colour/detail/emissive/VFX pass after approval.

_Last updated: 2026-12-26. Repository truth and workflow results supersede this note if they later differ._
