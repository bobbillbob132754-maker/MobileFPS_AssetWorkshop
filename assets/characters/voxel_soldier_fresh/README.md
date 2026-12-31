# Fresh Voxel Soldier

This folder is reserved for the new armoured voxel soldier with pink crystals.

- Starting point: fresh build from the user's new reference sheet.
- Do not copy or edit the older soldier assets.
- First stage: base shape only, built by outline carving with separate body parts and joints.
- No colour, lighting or small-detail pass until the base shape is approved.

**Current status:** reference sheet received in the ChatGPT conversation. A view inventory is saved in `REFERENCE_SHEET.md`; the original JPG is not yet committed as a binary file. No model geometry has been created.


## Automatic reference-sheet pipeline
- Workflow: `.github/workflows/soldier-auto-pipeline.yml`.
- Script: `cut_outlines.py` in this folder. It replaces the old fixed-crop approach with background-connected segmentation and automatic view detection.
- On a new image push to this folder, GitHub Actions selects the most recently committed JPG/PNG, detects the four tall body views and the compact overhead panel, removes pink/magenta regions, and writes the comparison and voxel data to `generated/`.
- Outputs: `soldier_comparison.png`, `soldier_outline_overlay.png`, four view masks, `soldier_voxels.npz`, and `report.json`.
- The workflow commits generated outputs only to the current preview branch. It does not edit the saved soldier branch.
- Uses a standard GitHub-hosted Ubuntu runner and free Python packages (Pillow, NumPy, SciPy). No AI API, paid model, Vercel deployment, or paid service is used.
- This is an experimental first pass. View grouping and the top-panel match need human review on varied reference sheets.


## Latest test
- Workflow run: `53023600910` — successful on the committed reference JPG.
- It detected four full-body views and the lower-left overhead view without fixed crop rectangles.
- It saved 240,017 voxels and 11 rough overlapping body-part masks.
- Review is still required before using the result as a model. The automatic splits are not a rig-ready skeleton or finished armour design.


## Latest visual review
- Latest run: `53025501947` succeeded.
- Pink inside the enclosed body outline is retained; outside pink is trimmed. The script does not fill background gaps in the output mask.
- The hole gate checks for large compact body-core holes and fails with a clear warning.
- Torso depth uses the no-arm profile; arms use the arm-visible profile.
- Top-view constraint is limited to the upper 58% so the boot bottoms are not clipped.
- Five PNGs are generated: front, side, back, top and front-corner voxel views.
- Known remaining issues: the front-corner image still looks sparse/wire-like rather than like a solid voxel soldier, and a few detached flecks remain. Do not treat this draft as approved.


## Three.js phone preview — 2026-12-31
- Added `preview.html`, based on the existing Three.js 0.160.0 + OrbitControls approach already used in this repository.
- It loads the saved `generated/soldier_voxels.npz` directly in the browser, reads the voxel array, and builds an exposed-face surface mesh. It does not rerun or alter carving.
- Removed Blender installation and rendering from the soldier Actions workflow. The carving step and its source are unchanged.
- This remains an unapproved visual preview. No geometry changes are approved.
