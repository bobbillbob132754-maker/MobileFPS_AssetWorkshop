# Voxel Soldier — Progress

## Project rules
- Repository: `bobbillbob132754-maker/MobileFPS_AssetWorkshop`.
- Saved soldier baseline branch: `asset/voxel-soldier`.
- The saved baseline was created from `main`; do not merge soldier work into `main`.
- Make every experiment on a new `preview/soldier-(change)` branch created from `asset/voxel-soldier`.
- Update `asset/voxel-soldier` only after the user explicitly approves a preview.
- Keep the new soldier in its own folder. Leave all older soldier files and `temp/issue-10-v18-vfx` untouched.
- Do not modify the car or its files.

## Starting point
- On 2026-12-31, created `asset/voxel-soldier` from `main` at commit `3b25dffd84fcec5e2ff146e9c1107ef63c0f6892`.
- The new design must start fresh from the user's new reference sheet, not from the old V18 soldier.
- The new reference sheet was not present in the available conversation or Library search when this note was written.
- No soldier geometry has been created or approved yet.

## First modelling stage
- Wait for and inspect the new reference sheet.
- Build only the base shape, using outline carving.
- Keep body parts separate, with joints and parts suitable for later rigging.
- Compare only views actually present on the sheet; do not guess missing views.
- Stop and show the base-shape preview for user approval before adding colour, lighting or small details.

## Approval log
- 2026-12-31: User approved the branch/folder isolation rules, but has not approved any model geometry.


## Reference sheet received
- 2026-12-31: User supplied the new soldier reference sheet (1536 × 864 JPG) in the ChatGPT conversation.
- Views visible: full-body front, side, rear/three-quarter side and back; a top detail panel; close-ups of the helmet, chest, limbs and backpack/crystals.
- Added `assets/characters/voxel_soldier_fresh/REFERENCE_SHEET.md` to `asset/voxel-soldier` to record the view inventory and comparison rule.
- The original JPG has **not** been committed as a binary file because the available GitHub write action accepts text/base64 only and the image transfer was not completed. Keep using the attached original in this conversation; do not claim the repository contains the image copy.
- No model geometry was created or approved.


## Base shape draft — 2026-12-31
- User uploaded the authoritative reference sheet to `assets/characters/voxel_soldier_fresh/1798397085495.jpg` on `asset/voxel-soldier`.
- Confirmed the image file exists and retrieved its image data from GitHub; visually opened it and confirmed it matches the sheet supplied in chat.
- Latest soldier baseline at start of work: `asset/voxel-soldier` commit `9d18f31b32afdd85fe16217e31619f9d2cfc895a`.
- Created `preview/soldier-base-shape` from that latest baseline.
- Built a first untextured base shape from 40 separate box blocks: helmet, neck, torso, chest plate, pelvis, backpack, shoulders, upper/lower arms, hands, hips, thighs, knees, shins, ankles and boots.
- Added `base-shape.json` as the editable model source and `preview.html` as an interactive Three.js viewer with front/side/back/top camera controls.
- Generated and visually inspected a phone-sized comparison image with the user's sheet beside front, side, back and top views.
- No colours, lighting, crystals, glowing symbols, pouches, weapon, or small details were added.
- The reference sheet contains no clear full-body top view. The top model view is therefore a view of the draft geometry only; full-body top proportions cannot yet be checked against the sheet.
- Draft is not approved. Stop here for user review; do not update `asset/voxel-soldier`.

- Preview branch final saved commit: `ec74116da5cc5596c9ff047416abcbc8a6fae29f` (four commits ahead of baseline; all changed paths are inside `assets/characters/voxel_soldier_fresh/`).
- Phone-sized comparison board was rendered and visually checked in this session. It shows the original sheet with front, side, back and top draft views.
- No live hosted preview was created. The branch contains the viewer source, and the comparison board is attached in the ChatGPT response.


## Outline-carve redo — 2026-12-31
- User explicitly rejected the previous draft and asked whether it was truly outline-carved. Honest answer: it was 40 hand-placed blocks, not traced outlines.
- Re-read `soldier/MISTAKES.md` and `SHAPE_CHECK_SKILL.md`. Applied the relevant method: trace real edges in matching views, do not guess missing views, and keep separate parts.
- Redid the geometry on the same `preview/soldier-base-shape` branch as requested. No other branch was changed.
- Traced front and side pixel polygons separately for 19 body parts: helmet, neck, torso, backpack, pelvis, left/right shoulders, upper arms, forearms, hands, thighs, shins and boots.
- `outline-carve.json` stores those traced contours and the pixel-to-model mapping.
- Updated `preview.html` to intersect each part's front and side silhouette and carve a 0.075-unit voxel grid. Each part is rendered as its own instanced mesh.
- Replaced `base-shape.json` with method metadata and marked the old 40-block draft as superseded.
- Created and visually inspected a phone-sized comparison image showing the reference sheet above front, side, back and top orthographic voxel projections.
- Back view is the rear camera projection of the carved geometry. The reference does not contain a full-body top orthographic view, so the top view is not reference-verified.
- This is still a draft. No approval is recorded. Do not update `asset/voxel-soldier`.
- The interactive viewer source is saved, but no live hosted preview has been created or tested.


## Automatic reference pipeline — 2026-12-31
- Created `preview/soldier-auto-pipeline` from the latest `asset/voxel-soldier` commit (`982f2833019191e536855786777f300ab8d5feb6`).
- Re-read soldier mistakes and shape-check notes. The shape skill file contains car-only steps; applied only the relevant rules: use actual sheet edges, do not guess missing views, and stop when a view cannot be aligned.
- Inspected the existing root `cut_outlines.py`; it used hard-coded crop rectangles. Added a soldier-folder copy that estimates the page-grey background, flood-fills border-connected background, removes pink/magenta pixels, detects full-body panels from connected-component geometry, and identifies the compact overhead panel from the lower detail row.
- Added voxel carving using front, side and back silhouette masks, with the top-down mask constraining upper-body depth/width.
- Added a GitHub Actions workflow on the preview branch. It runs on new image/script pushes or manual dispatch, installs Pillow/NumPy/SciPy, generates the comparison PNG, outline overlay, masks, voxel NPZ and report, then commits outputs to the same preview branch.
- The workflow uses a public repository and a standard GitHub-hosted runner. No external AI or paid service is used. No paid service was enabled.
- First workflow test was triggered against the committed soldier reference sheet. At the time of this note, the run is still being checked; do not claim success until the job and generated files are verified.
- This is an automation draft, not an approved soldier model. Manual review is still needed for view identification, mask quality, top-view alignment, and voxel shape quality.


## Automatic pipeline test result — 2026-12-31
- First run `53023411908` failed on a voxel array axis mismatch. Fixed the side-mask indexing and logged the cause.
- Second run `53023485668` succeeded. It detected the front, side, rear-side, back and top panels from the actual 2688 × 1512 reference sheet.
- The first top-panel candidate was a lower close-up panel. Corrected selection to use the leftmost qualifying compact panel in the lower detail row; the next run selected the actual overhead/top panel at box `[50, 1134, 443, 1415]`.
- Final run `53023600910` succeeded. It removed 287,744 pink/magenta pixels, carved 240,017 occupied voxels on a 96 × 180 × 72 grid, and saved 11 separate part masks with overlap at the joints.
- Generated and committed to this preview branch: `soldier_comparison.png`, `soldier_outline_overlay.png`, `mask_front.png`, `mask_side.png`, `mask_rear_side.png`, `mask_back.png`, `mask_top.png`, `soldier_voxels.npz`, and `report.json`.
- Visually opened both PNGs. The detected top mask matches the sheet's bottom-left overhead panel. The outline overlay follows the four full-body figures and the top panel. This is a successful test on this one sheet only, not proof it will handle every sheet layout.
- Still needs a human: verify the panel labels on each new layout; check that pink removal has not erased wanted non-crystal pink parts; review the top-view alignment and depth mapping; inspect voxel gaps/overlaps and armour block shapes; adjust body-part cut heights/widths; and make/validate a rig-ready export. The current part bands are rough automatic splits, not a finished rig.
- No soldier model has been approved. No changes were made to `asset/voxel-soldier`, `main`, car files, or the old soldier versions.


## User-requested mask and voxel render fixes — 2026-12-31
- User did not approve the prior draft. Fixed pink handling so pink pixels enclosed by the body outline are kept, while pink outside the outline is removed. The filled outline is used only for classification; no background pixels are added to the mask.
- Removed small disconnected specks from the whole sheet and again inside each detected view.
- Added a mask-hole gate. It fails with a clear `MASK HOLE WARNING` for large compact holes in the central body area; it does not fill open gaps between arms, torso and legs.
- Torso depth now uses the no-arm profile (`rear_side`); arm depth uses the arm-visible profile (`side`).
- Limited the overhead/top mask to the upper 58% of the soldier so it does not cut off hips, shins or boots.
- Added front, side, back, top and front-corner voxel PNGs.
- Latest Actions run `53025501947` succeeded. Report shows 284,346 occupied voxels, no large body-core holes, and 9,868 occupied voxels in the final eight height rows (boots reach the bottom).
- Visually opened the final comparison and voxel-view board. The flat orthographic projections are present and the boots reach the bottom. The front-corner view is still too sparse/wire-like to count as a good solid 3D view, and a few detached flecks remain near the upper silhouette. These are not resolved.
- No changes were made to `asset/voxel-soldier`, `main`, car files or old soldier versions. No approval is recorded.


## Angled arm isolation and Blender surface export — 2026-12-31
- User confirmed `preview/soldier-auto-pipeline` is the newest working branch and that no model version is approved. Continued on that same branch; did not change `asset/voxel-soldier`, `main`, car files, old soldier files, or checkpoints.
- Re-read this file, `soldier/MISTAKES.md`, and `SHAPE_CHECK_SKILL.md`. The shape skill is car-only; only general safeguards about using real views and not guessing were relevant.
- Updated `cut_outlines.py` to align the arm-visible side panel with the no-arm side panel, compare their original RGB pixels, save a side-view difference overlay, and use that difference to constrain arm depth. The no-arm profile is used for torso depth.
- Split each front-view arm along its own principal angle into upper arm, forearm and hand masks, with one-voxel overlap at joints.
- Added an arm-depth guard. On Actions run `53026232677`, the Python carving stage completed: side silhouette IoU 0.9439, RGB-difference pixels 1,353, isolated arm-depth pixels 1,954, maximum arm depth 32 voxels versus a 72-voxel full side-profile span. The guard passed. This is a numeric check only; the new arm-difference overlay was not committed or visually reviewed.
- Added `render_soldier_blender.py` to create an exposed-face cube surface, export `soldier_surface.glb`, and render front, side, back, top, front-corner and back-corner views. Added a phone-sized six-view board script and wired Blender into the free GitHub Actions job.
- First Actions failure: run `53026067206` completed Python carving but failed when generated files were pushed during a concurrent source update. Added a fetch/rebase step to the workflow; this race fix has not been verified.
- Second Actions failure: run `53026232677` completed Python carving and installed Blender 5.0.1, but Blender's bundled Python did not include NumPy. The render step failed before GLB export or image rendering.
- Rewrote the Blender script to read the boolean NPY data inside the NPZ using Python's standard library, removing the NumPy dependency. Commit: `e95e0b1cbbbf5544824430363df871d0cf81fa2e`. This correction has not been run.
- Project rule says to stop using a tool after two failures. Therefore no more Actions runs were started. No new GLB, six-view render board, or visually inspected image from this revision is available.
- No geometry is approved. Keep the branch as an unapproved experiment; do not update `asset/voxel-soldier`.


## Official Blender build test — 2026-12-31
- User authorised exactly one test of a new method. Created `preview/soldier-official-blender-4-5-16` from the newest `preview/soldier-auto-pipeline` work; no saved baseline or car files changed.
- Changed only the Actions workflow's Blender install/render step and its branch filter. It downloads the official Blender 4.5.16 Linux x64 archive from download.blender.org, checks `import bpy; import numpy` inside Blender, then runs the existing renderer. The carving script and renderer source were not changed.
- Actions run `53027046252` completed carving successfully. NumPy preflight passed: `BLENDER_NUMPY_IMPORT_OK 4.5.16 LTS 1.26.4`. GLB export also completed in the runner.
- Rendering then aborted because the runner lacked the system graphics library `libEGL.so.1`; the job exited with code 134. The save step was skipped. No six-view board or saved GLB is available on the branch, and no image was visually inspected.
- This was the one authorised test. Stop here; do not rerun or fix unless the user separately authorises another attempt. No geometry is approved and `asset/voxel-soldier` remains unchanged.


## Three.js voxel viewer — 2026-12-31
- User requested the existing Three.js viewer approach, with the newest saved carved voxels loaded and no carving changes.
- Read the soldier notes and checked soldier branches. Newest carved voxel data remains on `preview/soldier-auto-pipeline`; saved report records 284,346 occupied voxels on a 96 × 180 × 72 grid. The failed Blender run did not replace those saved outputs.
- Created isolated branch `preview/soldier-threejs-voxel-viewer` from `preview/soldier-auto-pipeline`.
- Added `assets/characters/voxel_soldier_fresh/preview.html`, using Three.js 0.160.0 and OrbitControls like the existing repository viewer. It reads the saved `generated/soldier_voxels.npz` in the browser and builds an exposed-face surface mesh. It does not call the carving script or alter voxel data.
- Removed Blender installation and rendering steps from the soldier workflow. Carving script and generated NPZ are unchanged. Blender source files were left untouched but are no longer called by the workflow.
- Updated the soldier README with the viewer details.
- Git-linked Vercel project creation failed because the GitHub login connection was missing. Used an isolated inline Vercel deployment instead, containing only the viewer HTML and saved NPZ. Deployment ID `dpl_5BQY2ZdKPqNwReJZb4yze2GpBuRb`, URL `https://mobilefps-soldier-preview-8pnqjmvvw-new-project-d9d8.vercel.app`, state READY. This is a separate project; the repository's live site and `main` were not changed.
- The deployment was confirmed READY, but an actual browser screenshot/phone-size visual inspection was not available in this session. Do not claim visual inspection. User must check the phone preview.
- Geometry remains unapproved. No changes were made to `asset/voxel-soldier`, `main`, car files, protected assets or checkpoints.
