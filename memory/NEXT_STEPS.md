# Current direction override — 2026-12-26

The user wants substantial coordinated whole-asset exterior improvements toward Issue #6, not small isolated cosmetic changes. Keep the cockpit/interior parked. Preserve all four wheel pivots, the reusable Godot vehicle scene/controller and gameplay/boost authority.

## Latest build pipeline repair — V15 source / fixed VOXEL remesh

- Active branch: `vfx/emerald-energy-refinement`.
- Latest builder source commit: `daa4f432969ef79c60252c11ab3daf6bf4a91f6f` (`blender/build_emerald_supercar.py`).
- The new path uses Blender `VOXEL` remesh, 0.07 m voxel size and zero adaptivity, with a one-piece static body and four separate wheel assemblies.
- Blender runs `51929849930` and `51930788587` both failed with exit code 139 at the second whole-body `bpy.ops.object.join()` call, before remeshing/export. The traceback places the crash in Blender 4.0.2's object-join operator after per-material batching had succeeded.
- Commit `daa4f432` replaces that second join with direct Python mesh-data assembly. It applies source world transforms, preserves per-face material indices/slots, corrects face winding for negative transforms, and keeps the source BVH/material restoration and 0.07 m VOXEL remesh.
- Run `51931481495` proved the direct merge works: 42,222 vertices, 42,260 faces and 12 materials were assembled, then the source BVH was built. It failed next because Blender 4.0.2 names the RemeshModifier property `adaptivity`, not `voxel_adaptivity`.
- Commit `8fd99265` fixes the property to `remesh.adaptivity = 0.0`; the voxel size stays 0.07 m. This matches the Blender 4.0 Python API.
- Latest Blender run: `51932305776`, against builder commit `8fd99265`. Check its completion and audit before any further asset edits. No generated model, preview or audit from the corrected run is confirmed yet.
- The last accepted asset files and measurements remain the V15.1 checkpoint recorded in `ASSET_STATUS.md` and the registry. Do not overwrite those historical measurements with assumptions about the new build. Only update the registry and asset documentation after inspecting the actual generated audit and preview.
- The inspected V15.1 render has a strong low-wide voxel silhouette and dense front construction, but it visibly diverges from `docs/ART_DIRECTION.md`: royal-blue bodywork and cyan/magenta/red-orange energy on a dark-navy stage instead of graphite/emerald identity and warm ivory tiled presentation. Cyan highlights bloom toward white. The V15.1 design is not recorded as user-approved. Carry this into the next full-vehicle art-direction pass after the exact VOXEL model has been generated and reviewed in Godot: palette/material hierarchy, controlled emissives, warm studio staging, and connected side/door/rear armour together.

## Immediate work queue

1. Check run `51931481495` and inspect its log. Confirm whether the manual mesh merge reaches `V15_VOXEL_STAGE=manual_merge`, source BVH creation and VOXEL remesh.
2. If Blender generation passes, verify GLB v2 header, node hierarchy, exactly four wheel pivots, geometry/material audit and 1920×1080 preview. Inspect the complete rendered asset; do not infer quality from a successful process exit.
3. Verify the generated `.blend` and GLB are committed to this branch. Record exact sizes, hashes, metrics and artifact IDs.
4. Update `registry/ASSET_REGISTER.csv`, the root and asset READMEs, `ASSET_STATUS.md`, `PROJECT_MEMORY.md`, and this work queue using only verified new output values.
5. Run Godot 4.8 validation against the exact generated GLB: import/parse, startup, standalone and integrated showcases, drive test, deterministic physics, device-profile smoke test, all 13 exterior/detail/VFX captures and package audit.
6. Inspect the new Godot review captures against Issue #6 as a complete vehicle. Prioritise silhouette, stance, front/side/rear construction, wheel integration, panel continuity, materials and lighting together.
7. Verify the matching Android arm64 diagnostic artifact. Real handset FPS/frame-time/thermal/battery measurements and explicit user visual approval remain separate release gates.

## Standing release gates

- Godot 4.8 stable, Mobile renderer.
- Keep editable Blender source, generated GLB, reusable scenes, scripts and complete install manifest consistent.
- Preserve all four named wheel pivots and keep gameplay acceleration/boost authority in the vehicle controller; VFX remains visual only.
- Audit resource paths, scene/script links, transforms, bounds, materials, pivots, collision and install/uninstall behaviour.
- Record exactly what ran and passed. Keep unrun checks explicitly pending.
- Keep `main` and `asset/voxel-police-car` untouched. No force-pushes, branch deletions or history rewrites.
