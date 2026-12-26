# Current Work Queue — 2026-12-26

## VEH-001 — Issue #6 blue supercar V2

The blue four-view image in GitHub Issue #6 is authoritative and overrides the old graphite/emerald palette for this vehicle. Its top-right view wins when views disagree.

### Stage 1: plain block shape only
- Keep the V1 model and its builder untouched.
- Create new V2 builder, editable Blender project and GLB from scratch. Use one consistent grid cube size, square faces, left/right mirroring, hidden-face culling and static material batching. No old body reuse, remesh or voxel filter.
- Preserve exactly four named wheel pivots and the current controller/boost contract.
- Save the Issue #6 raster in the repository and split it into four panels.
- Render fixed front, side, rear, top and front-three-quarter views with reference side-by-sides and outline overlays. Label side/top as inferred views.
- Upload renders and audits from a V2-only workflow. Do not switch active scenes/models before user approval.
- No paint, lights, glow, particles, holograms or decorative effects before approval.

### Stage 2: only after geometry approval
- Add the royal-blue/black/grey-white/cyan/pink/red/orange/purple palette and detailed stepped exterior assemblies.
- Add animated wheel rings, side strips, headlights, roof/mirror lights, floating cubes, roof hexagons, rear bar and exhaust.
- Recolour the Godot boost. Verify runtime animation and Godot renderer output. Ask whether to retain the rear reactor.
- Record a Godot Movie Maker showcase at each stage, inspect frames before delivery, and state renderer and recording machine.

## Parallel fixes
2. Set handheld orientation to sensor landscape (4).
3. Replace Button-driven touch control with touch-index tracking for simultaneous drive/steering/boost; retain responsive controls at different screen sizes.
4. Follow behind the car's heading with a smoothed chase camera.
5. Deduplicate touch/emulated-mouse gestures, ignore UI-originated drags and do not orbit during pinch.
6. Add a touch-friendly Back to Project control to the police test scene and validate the install manifest.
7. Align docs, script comments, registry and memory with the real code and the V1/V2 separation.

Run Godot 4.8 Mobile import/startup/scene tests and report each result against its exact commit. Do not claim handset FPS/thermal/battery testing or visual approval without evidence. Keep main and asset/voxel-police-car untouched.