# Voxel Soldier — Mistakes and Prevention

This file is for the new soldier project only. Do not copy car-only mistakes here unless they directly apply to soldier modelling.

## Current known issues
- No new soldier geometry has been built yet.
- The new reference sheet is not currently available in the conversation or Library search. Do not guess its shape or dimensions.
- Older soldier versions exist elsewhere in the repository. They are comparison-only and must remain untouched.

## Prevention rules
- Start the new saved branch from `main`, not from an old soldier branch.
- Make each experiment on a new `preview/soldier-(change)` branch from `asset/voxel-soldier`.
- Never update the saved branch until the user explicitly approves the preview.
- Keep all new soldier files in the new soldier folder.
- Build one type of change per round: big shapes first, then colour/lighting, then small details.
- Use outline carving and separate body parts/joints suitable for rigging.
- Compare front, side, back and top only where matching reference views are supplied. Never invent missing views.
- Treat the first model as a draft. Inspect for holes, missing parts, merged limbs and mismatched sides.
- Do not claim visual checks unless the actual screenshots were opened and inspected.
- Log the cause, fix and prevention for every failure.
- Do not touch the car, old soldier files, protected assets, live site or `main`.


## Base shape draft notes — 2026-12-31
- The uploaded reference JPG was initially only recorded in notes; the user later uploaded the actual image into the soldier folder. Prevention: check the soldier folder's recursive file tree before asking for a reference again.
- The image data was retrievable from GitHub and visually inspected after decoding the base64 response. Its appearance matches the sheet in the conversation.
- The reference sheet has a small top-detail panel, not a clear full-body top orthographic view. Prevention: show a model top view if requested, but label it as draft-only and do not claim it is validated against a full top reference.
- First comparison render had an incorrect top-view framing and separated boot/ankle shapes. Fixed the top-view bounds and adjusted the boot block so the feet connect more closely to the ankles. Re-rendered and visually inspected the phone-sized board.
- The current base shape is a first draft, not approved. Do not add colour, crystals, symbols or small details before user review.


## Outline-carve correction — 2026-12-31
- Cause: the first draft was built from 40 manually positioned boxes instead of traced silhouettes. This did not follow the required outline-carving method.
- Correction: rejected the hand-block geometry as the model source; traced front and side outlines for 19 separate body parts and intersected them to carve a fine 0.075-unit voxel grid.
- Prevention: before any future shape task, verify that the model data contains traced outline contours and a carving/grid method, not just hand-authored box positions. Compare the output against the sheet before showing it.
- Limits: the single side view is used as the side-depth outline for matching left/right parts. There is no full-body top reference, so top-view geometry must not be described as reference-verified.


## Automatic pipeline implementation — 2026-12-31
- Existing `cut_outlines.py` used fixed crop rectangles and was tied to an external local file path. That cannot support arbitrary uploaded sheets in Actions.
- Replaced the fixed-crop approach in the soldier-folder copy with grey-background estimation plus border-connected background segmentation and component-based panel detection.
- Prevention: do not assume one fixed sheet layout. Detect candidate panels by geometry and fail with a clear message when the expected full-body or top view cannot be identified.
- Remaining known risk: a different sheet layout, non-grey background, touching panels, strong grey shadows, or fragmented subject silhouettes may confuse automatic segmentation. Human review is still required before model approval.
- First Actions test is in progress; record the final result and any failure cause/fix after the run completes.


## First Actions test failure — 2026-12-31
- Cause: the side mask is stored as image rows (height) by columns (depth), but the voxel loop indexed it as depth by height. The carve step tried to place a 180 × 96 slice into a 72 × 96 voxel slice.
- Fix: changed side-mask indexing to read the current height row, producing a 72 × 96 depth/width slice.
- Prevention: assert and log all projection array dimensions before assigning voxel slices; run the complete GitHub Actions test after any indexing change.


## Automatic pipeline follow-up — 2026-12-31
- A first successful run still chose a lower close-up as the top view because it was the largest lower-page component. This was a wrong panel classification.
- Fix: select the leftmost qualifying compact component in the lower detail row, which is the overhead/top panel on this reference sheet. Re-ran the full workflow and verified its bounding box is the bottom-left panel.
- Prevention: treat automatic view labels as provisional. Keep panel boxes in `report.json` and make the comparison show the original sheet alongside the extracted silhouettes so a person can catch a wrong classification.
- Current risk: the lower-left heuristic is not layout-independent; future sheets with a different arrangement may need a better panel classifier or a person to label the top panel.


## Mask cleanup and 3D render correction — 2026-12-31
- First revised run failed because the old hole checker remained below the new checker and overrode it. It treated enclosed limb gaps as mask holes.
- Fix: removed the obsolete duplicate function. The active check now flags only large, compact holes in the central body region; tall/open gaps between limbs are reported but not filled.
- Pink handling now fills holes only in a temporary outline used to decide whether pink is inside the body. It does not add background pixels to the mask, so open limb gaps remain open.
- A first successful render showed that applying the overhead mask to all heights cut the lower body and that square resizing distorted the front/side/top projections. It also showed the isometric vertical axis was reversed.
- Fix: limit the overhead mask to the upper 58% of the height, preserve projection aspect ratios, and correct the isometric vertical axis. Broadened the pink colour range and remove small components again after each panel crop.
- Prevention: inspect the actual 3D view PNGs, not only the masks or successful job status. Verify foot-bottom occupancy and all five views before reporting success.


## Final visual review of mask/voxel fixes — 2026-12-31
- The first front-corner renderer used a portrait canvas that made the figure too small in the comparison board. Changed the canvas to square and reran. The figure is larger, but the front-corner render remains sparse and wire-like because the current voxel volume/projection is not rendering as a solid-looking model.
- Remaining issue: detached flecks are still visible around the upper silhouette even after component filtering. The filter threshold alone is not enough to separate every floating crystal fragment from body detail.
- Prevention: do not call a successful workflow a successful 3D model. Inspect the actual corner image and treat it as failed until a solid, recognisable volume is visible. A more reliable depth reconstruction or surface renderer is still needed.


## Arm isolation and Blender render failures — 2026-12-31
- Cause 1: the first side-view comparison used binary silhouettes only. The arm-visible and no-arm profiles had IoU 0.9439 and only 32 extra silhouette pixels, so silhouette subtraction alone did not isolate the arm.
- Fix attempted: compare aligned original RGB pixels as well as silhouettes. Latest Python run reported 1,353 RGB-difference pixels and 1,954 isolated arm-depth pixels. The arm-depth guard passed at 32 voxels maximum, within the side-profile limit. The difference overlay was created only on the runner and was not saved to the branch because a later step failed.
- Prevention: inspect the RGB-difference overlay before trusting the isolated arm; colour changes from armour shading can be mistaken for arm pixels. The current result has not had that visual review.
- Cause 2: Blender 5.0.1 uses its own Python and did not have NumPy, even though NumPy was installed for the separate Python carving step.
- Fix attempted: replace NumPy use in `render_soldier_blender.py` with standard-library NPZ/NPY reading using `zipfile`, `struct` and `ast`. Commit `e95e0b1cbbbf5544824430363df871d0cf81fa2e`; not tested.
- Prevention: keep the Blender script independent of packages installed only into the system Python, and add a small Blender preflight that verifies the NPZ shape and GLB export operator before building the full mesh.
- Cause 3: the first Actions run's generated-output push was rejected because a direct source commit arrived while the job was running.
- Fix attempted: add a fetch/rebase step before saving outputs. This has not been verified and may need care if tracked generated files are already modified in the runner.
- Prevention: avoid concurrent branch writes while an output job is saving; use a safe queue/commit strategy and confirm the job pushes its outputs before treating them as saved.
- Stop rule: Actions has failed twice in this task (push race, then Blender NumPy import). Per project rules, stop using Actions for further retries in this task. Do not claim the Blender renders or GLB exist until a later, separately authorised test succeeds.


## Official Blender build render failure — 2026-12-31
- Cause: the official Blender 4.5.16 Linux archive includes a working bundled Python/NumPy (preflight passed with NumPy 1.26.4), and GLB export completed, but the GitHub runner did not have the system graphics library `libEGL.so.1` needed by the render step.
- Exact failure: `Couldn't open libEGL.so.1: libEGL.so.1: cannot open shared object file: No such file or directory`; Blender then aborted with exit code 134.
- Outcome: no six-view render board was made; the workflow save step was skipped, so no GLB or images were saved to the preview branch. Do not claim a visual inspection.
- Prevention for a future separately authorised attempt: check the official Blender build's runtime graphics-library requirements on the runner and verify required system libraries before rendering. Do not rerun this workflow without fresh user approval.
- The user authorised one test only. Stop after this failure.


## Three.js preview deployment fallback — 2026-12-31
- Cause: Vercel Git-linked project creation was rejected because the GitHub login connection was not present for the connected Vercel account.
- Fix: did not retry the same Git-link method. Created a separate Vercel project using an inline deployment containing only the viewer HTML and the already-saved voxel NPZ. Deployment reached READY. This did not change the existing live site or repository main branch.
- Prevention: before relying on Git-linked Vercel previews, confirm the GitHub login connection is set up. If it is not, use an explicitly isolated inline preview deployment only when the user has requested a tappable preview.
- Viewer check limit: Vercel reported READY, but no browser screenshot was available, so do not claim the Three.js page was visually inspected. User phone review is still needed.
