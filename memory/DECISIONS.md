# Durable Decisions and Working Rules

## VEH-001 Issue #6 override — 2026-12-26

For the supercar only, the blue four-view image in Issue #6 supersedes every earlier graphite/emerald palette and art-direction note. The separately attached 1536×1024 raster was checked against the 1248×832 Issue #6 image; the four views and composition match. Use the top-right front-three-quarter panel as the tie-breaker where views disagree.

Target royal/electric blue stepped body; black trim, louvres, wing and tyres; dark smoked cockpit; grey-white stepped V bonnet/fender stripes; cyan headlights; a red square nose light; magenta/pink wheel rings and side strips; a full-width red/pink tail bar; orange exhaust cube trails with a purple/blue centre trail; animated pink/blue floating cubes; blue hexagonal roof holograms; small red/pink roof markers; illuminated mirrors; and a grey tiled studio. Glow must not erase the grid-block edges.

V2 Stage 1 is plain neutral-grey geometry only. Create it from scratch in a new Blender Python builder and new V2 output files. Use one consistent grid-aligned cube size, bilateral mirroring, flat square faces, exposed-face culling and material-based static batching. Do not use the police-car or existing supercar body geometry, remesh modifiers, voxel filters or post-export edits. Preserve exactly four named wheel pivots and the existing controller/boost contract. Do not switch live scenes/models until the user approves the completed shape.

Stage 1 review uses fixed front, side, rear, top and front-three-quarter cameras, side-by-side references and outline comparisons. The Issue #6 sheet has front, front-three-quarter, rear-three-quarter and rear panels, but no true side or top orthographic views; infer those two from the top-right panel and symmetry and label the inference. Add the palette, lights, effects and animated Godot runtime only after approval. Ask separately whether the rear reactor should remain because it is not shown in Issue #6.

These are the project's standing decisions. Change them only when the user explicitly revises the direction.

## Project boundaries and branch safety

- MobileFPS is a separate project and repository. Never place its files inside Gameproject or StarterCity, and do not modify those projects while working here.
- Work from `vfx/emerald-energy-refinement` unless the user selects another branch.
- Preserve `asset/voxel-police-car` as a separate historical/working branch.
- Keep `main` untouched unless explicitly requested.
- No force-pushes, branch deletions or history rewrites.
- Before writing: verify repository identity, branch name and current HEAD. After writing: verify the commit and changed paths.

## Engine and asset delivery

- Target Godot 4.8 stable and the Mobile renderer.
- Prefer glTF 2.0 binary (`.glb`) for Blender-to-Godot interchange unless a specific asset needs another format.
- Keep editable sources (for example `.blend` and Python builder scripts) alongside or clearly associated with the engine-ready package. Avoid competing duplicate sources.
- Each asset should have a clear reusable root scene, stable asset ID, descriptive snake_case names, intentional origins/pivots/transforms, clean material assignments and complete dependencies.
- Keep install manifests complete and relative to the project root. Never silently overwrite a destination project's files.
- Use `registry/ASSET_REGISTER.csv` to register assets for the showroom. Keep its status and validation notes accurate.

## Art direction

- The required style is premium, intricately modelled voxel / pixel-block 3D — not a generic low-poly blockout, smooth photoreal-only PBR, comic-book illustration or cel shading.
- Use consistent stepped geometry, strong silhouettes, connected panel systems, layered armour/bodywork and intentional large/medium/small detail.
- Differentiate graphite, carbon, gunmetal, alloy, rubber, glass and energy materials. Keep bevels controlled and geometric edges readable.
- Use asset-specific emissive identities. Emerald/mint suits the current supercar/reactor; red/blue are part of police emergency lighting; magenta/violet and amber may suit other asset families.
- Emissive patterns should follow panel contours and functional systems. Use bloom carefully so it does not erase the pixel pattern.
- Studio previews should use a warm ivory/pale-beige environment, tiled plinth, controlled reflections, soft contact shadows, and a clear three-quarter / isometric product view. For important vehicles, capture front, front three-quarter, rear three-quarter and rear views.
- The 12-image Issue #5 gallery is a visual refinement benchmark. The black-and-white police muscle-car reference specifically calls for detailed body panels, bumper/grille, wheels, door/livery construction, glazing and red/blue emergency lighting.
- The Issue #6 four-view car reference is the primary silhouette/construction target for the Emerald Circuit Supercar, with its emerald energy palette retained.

## Visual quality and mobile optimisation

- Do not reduce visual ambition simply because this is a mobile project. The user's Snapdragon 8 Elite Gen 5 device gives room to prioritise high-detail assets.
- Optimise implementation rather than deleting important visible detail: merge static geometry by material, share materials, use instancing/MultiMesh, texture atlases, sensible LODs and simplified collision.
- Keep genuinely articulated, animated, modular or independently material-controlled pieces separate.
- Avoid one scene node/draw call per tiny voxel, random cube clutter, excessive transparent overdraw, unnecessary shadow casting, and hidden shader costs.
- Test at actual gameplay scale and profile on the user's target handset before claiming the package is performance-validated.

## Required engineering audit

Before delivery or marking an asset ready, inspect:
- file/resource paths and case sensitivity;
- all external dependencies and package manifests;
- node paths, script attachments, signals, identifiers, class/function/variable names;
- scene hierarchy, root types, animation/pivot references and runtime logic;
- mesh bounds, scale, origin, pivot, orientation and collision;
- UVs, material slots, texture references and export portability;
- naming consistency and install/uninstall behaviour.

Run Godot 4.8 import, editor/headless checks and relevant scene/runtime smoke tests where available. Record exact outcomes and anything not run. Never claim an unrun test passed. Keep assets `in_progress` or `blocked` until the required gates are genuinely complete.

## Whole-asset modelling workflow (explicit user direction)

- Treat each vehicle as one complete, coherent asset. Do not make the normal workflow a chain of isolated tiny upgrades or stop after one local feature looks better.
- Before a major revision, assess the entire asset from all useful views and at realistic showcase scale: silhouette, stance, proportions, front, side, rear, roof/greenhouse, wheel assemblies, body panel continuity, aero, materials, emissive effects and presentation.
- Convert those observations into one integrated art-direction / modelling brief. Group related geometry, material, lighting and VFX changes into a cohesive revision that improves the whole vehicle together.
- Intermediate commits/builds are allowed for source safety and validation, but they are checkpoints—not separate definitions of completion. The user-facing acceptance review is the complete vehicle across all views, not a single new component.
- Use the Issue #6 four-view vehicle reference and the Issue #5 quality gallery as whole-asset standards. Retain Emerald/graphite identity. Cockpit/interior work stays parked until the user changes scope.
- Keep engineering discipline: source-to-GLB audit, complete scene/resource checks, Godot 4.8 import/runtime, multi-angle renders, and target-device profiling before calling the full asset finished.

## Workflow and documentation

- Read `docs/ART_DIRECTION.md`, `docs/ASSET_PIPELINE.md`, `docs/PROJECT_RULES.md` and the relevant asset README before making substantial changes.
- Build one distinct reusable asset at a time.
- Keep editable source, engine-ready exports, previews and package documentation consistent.
- Update this memory folder and the asset registry after meaningful milestones. Preserve historical context with dated work-log entries.
- Do not reuse another repository's `AGENT_MEMORY.md`; MobileFPS has its own `memory/` folder.
