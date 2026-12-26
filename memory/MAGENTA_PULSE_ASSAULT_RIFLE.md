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

- User directed WPN-001 to match the attached 1536×864 reference (SHA-256 c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe). The Stage 1 approval wait is superseded: build the complete visual target in coordinated passes, retaining visual review/user approval as the acceptance gate.
- Builder blender/build_magenta_pulse_assault_rifle.py generates a uniform 18 mm voxel assembly with exposed-face culling and 24 logical mesh batches. The model contains burgundy/shadow-plum armour, gunmetal/black/machined metal, three segmented energy collars, optic and lens energy, integrated receiver/stock/magazine channels, muzzle plasma and floating pixel details. Editable Blender .blend and Godot GLB are maintained from the Python/Blender source of truth.
- First final-art pass completed and was technically validated: 144,192 vertices, 36,172 faces, 24 mesh objects, 25 GLB nodes, 24 GLB meshes, 10 PBR materials (four emissive), bounds 2.395 × 0.474 × 1.230 m, GLB 3.93 MB. Godot 4.8 import/showcase smoke test and 24-second Mobile/Vulkan turntable passed in run 51964537568.
- The image-space comparison was upgraded to use both full reference silhouette components (dark geometry and muzzle-side light), HSV dark/pink segmentation, all significant rendered components, PCA principal angle/extent and a red/teal overlap overlay. This avoids the earlier single-largest-component false score.
- Second camera/material pass generated and validated in run 51966592802: 144,192 vertices, 36,172 faces, 24 mesh objects, 2.392 × 0.474 × 1.230 m bounds; Blender build and reference validator both passed. The comparison measured reference axis -14.007°, rendered axis +8.872°, bbox IoU 0.9452, mask IoU 0.3075, major extent ratio 0.996 and minor extent ratio 1.0213. This identified the camera-roll sign error and an image centering offset; no user visual approval should be inferred from the technical pass.
- Run 51966592802 failed only in generated-file persistence because git rm was asked to remove legacy Stage 1 paths that were absent from the checkout. No generated output was committed by that failed run. Workflow cleanup is now changed to git rm --ignore-unmatch. The camera correction was recalculated from the measured roll response: the next hero roll is approximately -3.879° (not +19°), orthographic scale 2.6931, with a small camera target recentering. Godot showcase roll is aligned to -3.9°.
- Current corrected generation/persistence run: 51967428656. Required next checks: confirm Blender geometry and comparison pass, commit the .blend/.glb/five views/audit/overlay, then confirm Godot 4.8 import, Mobile/Vulkan 360° video, artifact upload and branch HEAD verification. Inspect the new hero render against the exact image before deciding further geometry changes.
- Do not claim 1:1 until the image-space overlay and visual comparison support it and the user approves. Keep WPN-001 isolated from VEH-001, VEH-002 and VFX-001; do not switch the showroom main scene.

### Third-pass findings and coordinated refinement — 2026-12-26

- Corrected camera pass completed successfully in workflow 51967428656. Blender generation, GLB/PBR/pivot validation, silhouette comparison, generated file persistence, Godot 4.8 import/showcase smoke test, Mobile/Vulkan 24-second turntable, artifact upload and branch HEAD verification all passed.
- Hero reference fit from the corrected render: target PCA axis -14.007°, render -13.907°; target major/minor extents 1263.8/578.36 px, render 1232.78/578.37 px; bbox IoU 0.9517; full mask IoU 0.4563; rendered silhouette centroid [802.49,417.35] vs target [862.5,429.58]. The angle is now correct and vertical extent matches, but the overlap and mass distribution still require geometry changes.
- Orthographic review exposed concrete component gaps: the forward assembly sits too far left/reads overextended; magazine and grip hang too low and are oversized; the optic is too bulky/tall; bright grip glyphs contradict the dark textured reference grip; energy collars and receiver conduits are too disconnected; and the stock's lower brace needs a stronger triangular sweep.
- Coordinated next pass is committed in the Blender source: non-destructive integer-grid remapping shortens the fore-end toward the receiver while preserving the 18 mm grid and separate pivots; the magwell shifts with the magazine; magazine and grip are raised/shortened; optic moved rearward and shortened; stock lower brace strengthened; continuous fore-end energy conduit and connected collar stems added; magazine glow becomes a continuous stepped stripe; grip ribs are dark non-emissive; handguard vents/receiver fasteners/stock hardware added; emissive strengths reduced so edges remain visible.
- Godot Mobile showcase bloom is further restrained for legibility. This is a structural/material iteration, not yet approved final art. Inspect the new hero render and comparison overlay after the next successful workflow.
- Current full build/test run: workflow #34, run id 51969178642. The preceding commits in this sequence were superseded by this queued run; its head includes the coordinated geometry pass and emission refinements.
- Continue using the exact reference for proportion checks. Do not claim 1:1 until the rendered component placement/energy paths and full silhouette visibly match and the user approves.


### Hybrid hard-surface geometry redesign — 2026-12-26

- The user reviewed the proportion-adjusted Stage 2 hero image and explicitly said the rifle still looked too blocky; the remaining source voxel-grid primary construction is the cause. Do not treat the incremental voxel remapping as sufficient.
- Run #34 (51969178642) completed Blender geometry validation and persistence, and Godot 4.8 import/showcase smoke test passed. The new proportion pass improved full silhouette mask IoU from 0.4563 to 0.5179, with PCA axis -13.859° vs target -14.007°, but bbox IoU is 0.8789 and vertical extent is still only 0.8162 of target. The new render still reads as stacked rectangular construction. Its full Mobile/Vulkan turntable remains the final running stage at time of this note.
- Next geometry source revision replaces primary structural voxels with a hybrid hard-surface assembly: extruded, bevelled armour profiles for receiver/handguard/magazine/grip/optic/butt components; turned barrel and muzzle hardware; low-profile fasteners, precision chamfered controls and tapered rails; and circular-section skeletal stock/guard struts. Three separated rounded-square/superellipse magenta energy collars replace the large square hoops. Retain small pixelated muzzle particles, glyph accents and energy streaks as the distinctive visual signature.
- Functional named nodes Body, Mag, Slide, Trigger and MuzzlePoint remain; attachment pivots remain separate. Preserve the isolated rifle package and existing showcase scene; do not change the main/root showroom or any car assets/branches.
- Validator is revised for Stage 3 hybrid geometry: retain material/emission, node, pivot, bounds, five view and reference-mask tests; lower the voxel-derived vertex/face minimums and raise the expected mesh batch count to reflect the more detailed multi-part hybrid model.
- This is a substantive geometry redesign, not a final acceptance milestone. The generated hero image and mask/bounds comparison must be inspected after the next workflow. Do not claim 1:1 or finished until user approval.

### Final acceptance

- Required: generated Blender project, Godot-ready GLB, five clearly labelled views, geometry/material audit, successful Godot 4.8 Mobile import/showcase, full 360° video, visual comparison against the exact reference, user approval, then target Fold performance profiling.
- Status remains in_progress until those gates are completed.

_Last updated: 2026-12-26. Repository truth and workflow results supersede this note if they later differ._


### Additional three-angle reference supplied — 2026-12-26

- The user supplied a second 1536×864 image showing the exact same Magenta Pulse Assault Rifle from front-left three-quarter, side, and rear-right three-quarter views. SHA-256: `04065b30a40f925318143017b480f014b050d698715e89217ada4b4b22c88c49`. It is an additional angle sheet for the same design, not a replacement design and not an unrelated weapon.
- This resolves the earlier single-view uncertainty for the major depth/side construction: the receiver remains compact; the handguard is a stepped layered voxel assembly with three bright segmented energy hoops; the top rail and optic are built from small stacked blocks; the magazine and pistol grip are separate, sharply angled, stepped assemblies; and the stock has a solid upper cheek shell plus a visibly open triangular lower frame and butt section.
- Important style correction from the Run #36 review: do **not** interpret “less blocky” as “make the rifle smooth/rounded”. The reference itself is voxel-styled. The unwanted blockiness is coarse, undifferentiated massing. Target a fine-grained, deliberately layered stepped-voxel construction: smaller bevel-free square-faced armour tiers, recessed dark mechanical channels, inset panel borders, narrow rail teeth, layered magazine/stock plates, and sharply stepped transitions. Reserve cylinders/rounded geometry only for genuinely cylindrical hardware if present in the reference; preserve square segmented energy collars and crisp pixel effects.
- Stage 3 hybrid hard-surface geometry is a useful technical prototype but is not the correct final art direction. Its smooth armour shells, rounded energy rings, large smooth optic and circular-section stock struts depart from the supplied three-angle reference. Next coordinated geometry pass should restore a fine voxel-grid primary construction and use the new side/rear views to correct depth, magazine cant, stock triangulation, and the spacing/section of the three energy hoops.
- Run #36 completed successfully: Blender build and validation, GLB package persistence, Godot 4.8 import/showcase smoke test, Mobile/Vulkan turntable recording, review artifact upload and committed package verification all passed. This is technical success only; visual acceptance remains pending. The Run #36 mask IoU was 0.5229 and bbox IoU 0.9542; the image-space fit alone does not override the visible style mismatch.
- The uploaded multi-angle raster is currently available in the conversation as `/mnt/data/572867.jpg`; the hash above records its identity. Do not claim the binary raster has been committed into the repository unless a later repository tree check confirms it.



### Stage 4 — fine-grained voxel reconstruction and three-angle validation — 2026-12-26

- The user clarified that the supplied front-left / side / rear-right image shows the same WPN-001 design from additional angles. It is not a different weapon and does not authorize a smooth redesign.
- Stage 3 smooth hard-surface geometry is retained as a technical experiment, but is not the current visual direction. Restore square-faced, exposed-face-culled voxel construction and increase refinement through smaller stepped layers, inset borders, mechanical channels and deliberate panel separation.
- New working grid: 9 mm. Existing 18 mm silhouette structures are represented as 2×2×2 fine-grid occupancy to preserve their world dimensions; armour tiers, channels, magazine/grip/optic details and segmented square energy-coil accents use individual 9 mm cells.
- Preserve the long stepped barrel, compact receiver, three square segmented magenta hoops, vertical magazine and sharply angled grip, raised compact optic, open triangular stock with solid upper cheek/butt, and crisp floating muzzle pixels. Do not round the energy hoops or replace the voxel stock with cylindrical struts.
- Builder exports direct review cameras for front-left three-quarter, side and rear-right three-quarter, in addition to the original hero and inferred orthographic views. The additional direct-view reference is the user's 1536×864 image, SHA-256 `04065b30a40f925318143017b480f014b050d698715e89217ada4b4b22c88c49`.
- The 9 mm grid retains exposed-face culling, logical material batching, the Body/Mag/Slide/Trigger functional nodes and MuzzlePoint. Neighbor culling must operate in the mapped voxel coordinate set.
- This stage is pending Blender generation, reference-fit review, Godot 4.8 Mobile/Vulkan import and turntable, and user visual approval. Automated validation does not establish final visual acceptance.


### Stage 4 refinement pass — finer massing and energy details — 2026-12-26

- Run #42 (51973423803) completed successfully on source commit `c18929f04a515bdad713db21b6c8a20fc694c58c`; the workflow persisted Blender `.blend` and Godot GLB outputs, eight reference/technical renders, a full review bundle, Godot 4.8 import, and a 24-second 1280×720 Mobile/Vulkan turntable. The workflow-created package commit is `9693d4d34d330fde269fd3642b27ee7d2397600a`.
- Run #42 technical validation: 581,768 vertices, 145,566 faces, 33 mesh objects, 33 GLB meshes, 10 GLB materials, all required pivots, 8 renders, and successful Godot import. Hero silhouette mask IoU was 0.4802; bbox IoU was 0.9517.
- Visual review of all three supplied angles found that the asset remains too coarse despite the fine grid: the butt/cheek and receiver carry broad undifferentiated masses, only three thick energy bars are visible, the optic is oversized, and the white muzzle core blooms into a large square blob. Automated completion is not visual acceptance.
- The next coordinated revision keeps the square-faced voxel style while replacing coarse masses with smaller stepped panels: slim the stock rails/butt and cheek tiers, shorten the magazine and pistol grip, compact the optic, split broad handguard plates into upper/lower skins, replace the three thick bars with five narrow broken-segment square collars, add discrete 9 mm side inlays/mechanical channels, and reduce emissive strengths so the construction stays legible. Preserve Body/Mag/Slide/Trigger/MuzzlePoint and their pivots; keep the showcase isolated from the vehicle branches.
- The README render count and view inventory are corrected to eight. The next build must be compared visually against the original references before any final/accepted label.

### Run #43 technical completion and visual review — 2026-12-26

- Run #43 (51976131425) completed successfully. Source commit: 343f6cbc51b011103b7a32354472d7af2d9c3fca; workflow package commit: f3e29e7fa2fabf9cfebd1d3591ac11a971355e01.
- Technical audit: 9 mm grid, 509,560 vertices, 127,514 faces, 35 mesh objects / GLB meshes, 10 materials, eight 1600×900 renders, valid pivots and emissive materials. GLB size 14,618,940 bytes; Blender file size 26,048,888 bytes.
- Hero-mask IoU improved from Run #42's 0.4802 to 0.5128; bounding-box IoU moved from 0.9517 to 0.9428. The automated fit is useful for tracking, but the contact sheet still shows large continuous plate areas and a stock/receiver silhouette that is too blocky against the supplied references.
- Godot 4.8 Mobile/Vulkan import passed with 35 mesh parts and 10 emissive materials. CI produced a 24-second, 1280×720, 30 fps H.264 turntable (720 frames) using llvmpipe. This verifies the showcase/render path, not performance on the user's Fold device.
- The 111.5 MB final review artifact and 21.5 MB Blender package were uploaded. Visual approval remains pending; do not call WPN-001 final/accepted based on green CI alone.

### Next coordinated voxel refinement — supersedes the five-collar Run #42/43 trial

- The references show three distinct square segmented energy collars. The five-collar experiment reads as repeated side bars rather than three clear hoops, so restore three separated square frames with broken luminous runs and visible corner nodes.
- Replace long uninterrupted handguard side skins with short armour stations spaced around the collars, and hollow the handguard spine to expose negative-space channels. Preserve the 9 mm grid, crisp square faces and functional pivots.
- Segment receiver cheeks into smaller stepped armour tiles; split the stock cheek into short upper tiers and reduce the butt block. Thin the triangular stock braces without closing the negative-space opening.
- Narrow the magazine and angled pistol grip, open a genuine window through the optic housing, pull detached-looking detail strips onto the shell surfaces, and reduce muzzle/diamond energy bloom.
- Keep WPN-001 isolated. Do not touch the supercar branch or shared showroom. Regenerate all eight views and the Vulkan turntable, then visually compare against the references before claiming acceptance.

### Run #44 technical completion and visual review — 2026-12-26

- Run #44 (`51979036133`) completed successfully. Source commit: `9062b0b1a0e32dc4c8e44f85289775380abade23`; workflow-generated package commit: `6335af90cb028bd92a9d47fe83e6c5a790814171`.
- Technical audit: 9 mm grid, 477,592 vertices, 119,522 faces, 35 mesh objects / GLB meshes, 10 GLB materials, eight 1600×900 renders, valid required pivots and emissive materials. GLB size 13,551,696 bytes; Blender file size 24,530,408 bytes.
- Hero-mask IoU was `0.5079` (down from Run #43's `0.5128`); bounding-box IoU was `0.9226` (down from `0.9428`). Rendered silhouette centre is 122.84 px left of reference centre. The direct views show improved handguard panel separation and a restored three-collar layout, but the receiver chassis still reads as a continuous slab and the stock butt/cheek remain too heavy. The camera framing is also misaligned.
- Godot 4.8 import and showcase smoke test passed with 35 mesh parts and 10 emissive materials. Mobile/Vulkan produced a valid 24-second 1280×720 30 fps H.264 turntable (720 frames). CI uses llvmpipe software Vulkan; this is a pipeline check, not a performance test on the user's Fold.
- Blender artifact size 20,983,603 bytes; full review artifact size 111,330,750 bytes. All workflow steps and committed package verification passed. User visual approval remains pending.

### Next coordinated voxel refinement — receiver cage, stock taper and camera fit

- Replace the two continuous receiver body blocks with a ribbed open chassis: a narrow central spine, upper/lower rails, and front/rear crossmembers. Keep a clear side window through the receiver; break lower cheek armour into shorter stepped plates with visible gaps and preserve the moving Slide and Trigger pivots.
- Reduce the butt block height and depth and break the cheek/upper stock rail into short stepped panels. Preserve the open triangular lower stock frame and the three square segmented energy collars.
- Retain the separated handguard armour stations; improve their depth and micro-step contrast without making the design smooth or rounded. Keep the narrowed magazine/grip, open optic, 9 mm base grid, and 35-part modular export where possible.
- Refit the hero orthographic camera using the Run #44 audit: suggested orthographic scale `2.5605`, roll `-4.209°`, and shift the camera framing to the right by about 123 px. Update the camera record in the audit to match the actual render setup.
- Regenerate all eight views and the Mobile/Vulkan turntable. Judge visual progress from all three supplied angles and the overlay, not from CI green alone. Never claim final/accepted until user approval.
