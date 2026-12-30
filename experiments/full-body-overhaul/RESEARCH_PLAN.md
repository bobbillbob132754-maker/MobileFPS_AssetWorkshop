# Full-body overhaul experiment — research and test plan

**Status:** Prototype 02 failed the seven-view whole-car visual regression and is rejected. Two prototype gates have now failed (Prototype 01 connectivity; Prototype 02 visual preservation). No interactive preview has been deployed.  
**Branch:** `experiment/full-body-overhaul-2026-12-30`  
**Starting point:** Saved checkpoint `checkpoint/current-look-2026-12-30` at `ebef26ef1b3b4c47d88c4bd5478829656545a627`.  
**Purpose:** Test a genuinely different full-body reconstruction method without changing the saved working appearance or the normal project progress record.

## Scope and protection

- This is an isolated experiment, not a replacement for the current car.
- Keep `checkpoint/current-look-2026-12-30` unchanged as the control and rollback point.
- Do not edit `main`, the current preview branch, the checkpoint branch, or the normal `PROGRESS.md` for this experiment.
- Do not alter, overwrite, merge, or use the protected `obsidian-circuit-voxel-gt (1).glb` as the shape source.
- Use only the three approved images in `reference/`. The five-view image controls orthographic shape; front/rear three-quarter views guide corner depth.
- Keep the existing viewer, lighting, dimensions, voxel size, part system and mirror rule stable during the first shape test.
- Any visible candidate must use a separate interactive preview deployment. Never publish without the exact command `PUBLISH`.

## Research decision

**Recommended method: reference-constrained parametric cross-sections, converted directly into the existing voxel grid.**

The proposed builder will define a sequence of cross-sections along the car's length. Each section describes the half-width and vertical outline at that point. Section profiles will be interpolated into one continuous, closed body volume, then sampled at the exact existing voxel grid. The result will be compressed into valid rectangular voxel tokens without hand-editing token strings.

Use the five-view sheet to constrain front, rear, top and side outlines. Use the two angled references to guide front and rear corner depth and transitions. Keep uncertain hidden areas explicit rather than inventing detailed geometry.

### Why this method

- Profile/loft modelling is designed to create a solid transition through multiple cross-sections. The FreeCAD documentation describes lofting between sketches and recommends consistent segment counts and ordering for better control: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/PartDesign_AdditiveLoft.md
- It allows measurable control of the silhouette and body volume while remaining reproducible and easy to compare against the reference views.
- Sampling the closed volume directly onto the existing voxel grid avoids a freehand sequence of token edits and keeps the output compatible with the current viewer.

## Approaches researched

### 1. Directly edit the existing voxel tokens

**Decision:** Do not use as the main full-body method.

This is suitable for small local adjustments, but a whole-body redesign would involve many interdependent boxes and material assignments. That makes it difficult to maintain a coherent surface and to understand which edits caused an unintended gap or projection.

Keep this approach for small corrections after a body candidate exists.

### 2. Intersect the reference silhouettes / voxel carving

**Decision:** Use as an outer-shape constraint and diagnostic, not as the final body by itself.

Open3D supports voxel carving from depth maps and silhouettes. Its triangle-mesh voxelization method, however, marks voxels intersected by triangles (a surface representation); it does not automatically give a filled solid. See: https://www.open3d.org/docs/latest/tutorial/geometry/voxelization.html

Silhouette intersection also has a fundamental limitation: concave surface features that do not affect any silhouette cannot be recovered from silhouettes alone. Laurentini's visual-hull paper explains this limitation: https://doi.org/10.1109/34.273735

Therefore, silhouette carving can enforce the visible outer envelope, but it cannot by itself reconstruct important recessed details such as wheel arches, window recesses and front/rear openings.

### 3. Parametric cross-section / loft reconstruction

**Decision:** Recommended foundation.

Build a closed body from ordered sections placed at meaningful longitudinal positions: nose, front axle region, bonnet/cabin transition, windscreen, roof, rear cabin, rear axle region and tail. The exact station positions and profile shapes must be measured from the references, not guessed.

Keep each section's point order and profile structure consistent. This reduces twisting and invalid transitions. Use the orthographic masks as hard constraints, then use the angled references for depth that cannot be read from flat views.

After the main shell matches, add the wheel-arch cuts, glass, lights, bumpers, grille, spoiler and other features as separately identified components.

### 4. Sculpt/remesh a mesh and convert it to voxels

**Decision:** Optional comparison tool only; not the authoritative conversion path.

Mesh-first sculpting can be useful for viewing broad forms, but generic voxelization can create only a shell unless a separate filling or carving step is used. Open3D documents this distinction and its separate carving workflow: https://www.open3d.org/docs/latest/tutorial/geometry/voxelization.html

Blender's voxel remesh also changes the mesh topology and can discard associated mesh data layers, so it should never be run destructively on the protected asset or the current model: https://docs.blender.org/manual/en/5.3/sculpt_paint/sculpting/tool_settings/remesh.html

A mesh may be used as a temporary shape-design aid, but the final grid occupancy must be explicitly filled, sampled and validated.

### 5. Photogrammetry / Structure-from-Motion

**Decision:** Not suitable for the supplied reference set.

COLMAP's workflow expects overlapping views of the same object, repeatable image features, similar lighting and each area visible in multiple images. Its guidance recommends that each object area be visible in at least three images: https://colmap.github.io/tutorial

The current reference set is a composite orthographic five-view sheet plus two perspective reference images, not a set of overlapping photographs with known capture poses. A standard photogrammetry reconstruction would therefore be poorly grounded. We should calibrate the existing orthographic and angled views directly instead.

### 6. AI image-to-3D generation

**Decision:** Do not use as the source of truth.

The released Hunyuan3D-2.1 shape checkpoint takes one reference image per object; a batch of separate images is not multi-view conditioning: https://github.com/tencent-hunyuan/hunyuan3d-2.1

Hunyuan3D-1.0 generates additional views from a single input and reconstructs from those generated views: https://github.com/Tencent-Hunyuan/Hunyuan3D-1

These systems may be useful for optional visual inspiration, but generated geometry can infer unseen areas and cannot be treated as measured vehicle geometry. That conflicts with this project's requirement not to guess hidden areas.

## Proposed experiment stages

1. **Reference registration:** Open and inspect all three actual approved images. Crop the five orthographic views individually. Align their wheel centres, ground line, scale and the known 54-block wheelbase to the existing 45 × 29 × 100 grid. Calibrate the two three-quarter views from at least six visible landmarks each if they are used quantitatively.
2. **Baseline capture:** Capture the checkpoint at fixed front, rear, left, right, top, front three-quarter and rear three-quarter cameras. Keep the viewer, lighting and camera settings fixed for fair comparison.
3. **Outer shell prototype:** Generate only the main body volume from measured cross-sections. Do not add decoration or change material colours during this first test.
4. **Voxel conversion:** Sample the closed volume at the existing 0.062 voxel size and grid dimensions. Apply the existing half-width storage and mirror rule only after checking that the reference supports symmetry.
5. **Feature pass:** Add wheel arches, windows, nose, tail and major body openings as separate operations. Keep grille, bumper, spoiler, lights and other details identifiable so they can be inspected independently.
6. **Data checks:** Validate all seven-character tokens, numeric coordinates, grid limits, part counts, occupied-cell overlaps, mirror output, connected components, gaps, floating pieces and unintended edits.
7. **Reference comparison:** Produce the front/rear/side/top orthographic projections, aligned overlays and difference maps. Score outer silhouette separately from inner detail alignment. Report measured versus estimated areas and mark hidden areas uncertain.
8. **Whole-car regression:** Compare all seven camera views against the saved checkpoint and inspect the complete car for collateral damage. A good load or working orbit/zoom is not enough.
9. **Review preview:** Only after checks pass, deploy that exact experiment branch to a separate interactive viewer. Verify it loads and rotate/zoom work before sharing the link. Real Android touch testing must be reported separately if it is not performed.

## Success criteria

The experimental body should not replace the current model merely because it looks different. It must show a measurable improvement against the approved references in the intended views, preserve all unedited components, keep the exact grid/model format, contain no malformed or out-of-bounds tokens, and have no unexplained gaps or floating pieces.

If the full-body candidate is worse or introduces collateral damage, reject it and keep the saved checkpoint untouched.


## Current experiment state

Prototype 02 is a geometry candidate only. Do not deploy it for review or merge it into the saved checkpoint until orthographic projections, aligned reference overlays, difference maps and whole-car regression checks have been completed. The rear wheel-arch inner surface remains a separate face-connected region behind the tyre clearance and must be visually inspected.


## Final experiment decision — 30 December 2026

Prototype 02 failed the seven-view visual regression. Its JSON and one-off builder were deleted at the user's request; keep only the audit history and comparison evidence. Do not deploy, merge, or publish it. Stop the current shell-generation method after the two failed prototype gates; wait for a different user-authorised approach. Reusable occupancy/visibility regression methods are preserved on main. The saved checkpoint, main viewer, live site and protected GLB remain untouched.
