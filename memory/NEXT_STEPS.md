# Current direction override — 2026-12-26

The user wants substantial coordinated whole-asset exterior improvements toward Issue #6, not small isolated cosmetic changes. Keep the cockpit/interior parked. Preserve all four wheel pivots, the reusable Godot vehicle scene/controller and gameplay/boost authority.

## Latest build pipeline state — V15 VOXEL attempt

- Active branch: `vfx/emerald-energy-refinement`; branch HEAD before these memory updates was `b27458dd0437662e8d908a1a3c93cace3ec691b7`. The protected branches remain unchanged: `main` at `cb5c1438dc34bce0c7b1e7f9aa1cb69bec464d17`, and `asset/voxel-police-car` at `844b84f38d41646db9b73432304fc509b7e95d44`.
- Latest builder source commit: `8fd99265a4c4cd259e95bdc916104cf1402d6ed3` (`blender/build_emerald_supercar.py`). It includes the direct Python mesh-data merge replacing the crashing second `bpy.ops.object.join()`, plus the Blender 4.0 property correction `remesh.adaptivity = 0.0`. VOXEL size remains 0.07 m.
- Earlier run `51931481495` proved the manual merge and BVH construction work: 42,222 vertices, 42,260 faces, 12 material slots, then `V15_VOXEL_STAGE=source_bvh_ready`. It failed at the unsupported `voxel_adaptivity` property, before remeshing.
- Latest run `51932305776` uses source commit `8fd99265`. At the latest check GitHub still reports the `build-glb` job and Blender generation step as `in_progress`; the step started at 10:07:28 UTC. No artifacts have been published and the live job log endpoint is not yet available. Do not claim the corrected remesh, GLB, preview or audit has passed until it completes.
- Do not trigger another builder edit while this run is genuinely active: the workflow has `cancel-in-progress: true` for this branch. If the job remains active beyond its configured 45-minute timeout or returns no progress, inspect its final status/logs and diagnose the hang before deciding whether a source change should supersede it.
- The accepted model remains V15.1 until a new build produces and passes its own audit. Keep the old V15.1 sizes, hashes, dimensions and validation history as historical data; do not infer new metrics.

## Whole-vehicle exterior revision brief

Use `memory/EXTERIOR_REDESIGN_BRIEF.md` as the coordinated visual and modelling specification. The next pass must correct the overall material identity, connected exterior construction, embedded energy treatment and complete studio presentation together. It is not a request for unrelated one-feature patches.

## Immediate work queue

1. Check workflow `51934104268` and inspect the V16 Blender build log, audit, generated GLB and warm-ivory preview. Confirm the BLOCKS remesh, new material names, real PBR palette audit, four pivots, bounds and mesh density.
2. If generation passes, inspect the V16 preview against the V15.1 BLOCKS comparison. Confirm that the whole exterior reads as a low/wide voxel coupe, the side armour is connected, the door/sill/rear-quarter has real structure, emerald is dominant and glow does not wash out the steps.
3. Verify GLB v2, hierarchy, exactly four pivots, geometry/material counts, dimensions, editable .blend, hashes and CI artifact. Record actual values.
4. Update registry and project READMEs/memory only from verified V16 results. The V15 VOXEL trial remains a rejected technical experiment, not an accepted asset revision.
5. Run Godot 4.8 against the exact V16 GLB: import/parse, startup, standalone/integrated showcases, drive test, deterministic physics, device-profile smoke test, all 13 captures and package audit. Inspect all four principal vehicle directions.
6. Verify matching Android arm64 diagnostic build. User visual approval and real Galaxy Z Fold FPS/frame-time/thermal/battery measurements remain independent release gates.

## Standing release gates

- Godot 4.8 stable, Mobile renderer.
- Keep editable Blender source, generated GLB, reusable scenes, scripts and complete install manifest consistent.
- Preserve all four named wheel pivots and keep gameplay acceleration/boost authority in the vehicle controller; VFX remains visual only.
- Audit resource paths, scene/script links, transforms, bounds, materials, pivots, collision and install/uninstall behaviour.
- Record exactly what ran and passed. Keep unrun checks explicitly pending.
- Keep `main` and `asset/voxel-police-car` untouched. No force-pushes, branch deletions or history rewrites.
