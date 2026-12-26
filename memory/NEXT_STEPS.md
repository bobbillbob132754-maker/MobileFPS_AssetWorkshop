# Current direction override — 2026-12-26

The user wants substantial coordinated whole-asset improvements toward Issue #6, not small isolated cosmetic changes. Keep the supercar's full exterior in scope and cockpit/interior parked. Preserve the four wheel pivots, reusable Godot scene/controller and gameplay/boost authority.

## Current checkpoint — V15.1 royal-blue voxel exterior

- Active branch: `vfx/emerald-energy-refinement`; generated model commit `22025e6c138fe2044b9dbbc04299a11aa80826ad`.
- Blender source/builder path: `blender/build_emerald_supercar.py`. Workflow `51926193062` passed generation, GLB hierarchy/geometry validation, preview validation, artifact upload and generated-file commit. Review artifact `17904235360`.
- Audit: one unified static exterior `BLOCKS` remesh, octree depth 7, grid unit 0.07 m; 75,794 vertices, 80,966 faces, 22 mesh batches, 18 materials, 27 GLB nodes, four named wheel pivot nodes, 80 emissive voxel cubes; dimensions 3.4332 × 1.5793 × 6.3125 m.
- GLB SHA-256 `59c0f201ffd3d708a125d37bac212075759891d7a62ec04333d7fc7c1d64897f`; editable Blender file SHA-256 `661c42513136eb301d1db4349191c1195eea467771fc6eb6f167b4aeeaaebb35`.
- PBR verified from the exported GLB: royal blue Metallic 0.70 / Roughness 0.25 / Clearcoat 0.80; navy trim Roughness 0.40; blue/cyan/magenta emissive strengths 18/16/16; red/orange tailbar 30. Wheel hubs now use non-emissive blue metal while magenta stepped rim pixels remain.
- V15.1 Godot workflow `51926218736` passed scene/code validation, showcase, drive test, deterministic physics, device-profile smoke, 13 captures and VFX audit, but it checked out before the generated GLB commit and therefore reviewed the previous V15 GLB. Its Android artifact `17904140954` is likewise pre-V15.1-model. The next registry-triggered workflow must import/test the exact V15.1 GLB and produce a matching arm64 profile APK.
- Visual inspection of the V15.1 Blender render confirms the blue body, dark navy louvres, white markings and red/orange rear light. Cyan and magenta emission is still strong; cyan pixels bloom toward white. Review the exact V15.1 Godot images after CI before any further emission adjustment.
- Keep VEH-001 `in_progress`. Formal user approval against Issue #6 and actual target-phone FPS/frame-time/thermal/battery profiling remain outstanding.

## Current work queue

1. **Update registry and continuity docs** with the V15.1 Blender audit, GLB/.blend hashes, artifact ID and honest validation scope. Registry path triggers the exact-GLB Godot/Android rerun.
2. **Validate the exact V15.1 GLB in Godot 4.8.** Confirm import/parse, startup, front/side/rear/top and detail captures, four wheel pivots, drive test and deterministic physics regression. Inspect the newly generated 13-image review set, not the pre-commit V15 captures.
3. **Verify the matching Android arm64 diagnostic APK.** Confirm package ID, SHA-256, archive/signature/ABI and upload artifact. This remains a profiler package, not a game release.
4. **Visual review against Issue #6.** Ask for the user's approval only after the exact GLB has been captured. Keep the next pass whole-asset and prioritise major reference-level gaps over tiny trim additions.
5. **Target-device profiling.** User installs/runs the matching diagnostic APK on the Snapdragon 8 Elite Gen 5 phone, shares the copied profile report and separately observed thermal/battery behaviour. CI export is not handset performance evidence.
6. Continue VEH-002 and VFX-001 approval/integration gates after the supercar checkpoint is stable.

## Standing release gates

- Godot target: 4.8 stable, Mobile renderer.
- Keep the Blender `.blend`, generated GLB, reusable scene, scripts and complete install manifest consistent.
- Preserve all four named wheel pivots and keep gameplay acceleration/boost authority in the vehicle controller; VFX remains visual only.
- Audit resource paths, scene/script links, transforms, bounds, materials, pivots, collision and install/uninstall behaviour.
- Record exactly what ran and passed. Keep unrun checks explicitly pending.
- Keep `main` and `asset/voxel-police-car` untouched. No force-pushes, branch deletions or history rewrites.
