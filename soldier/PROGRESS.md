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

- Preview branch final saved commit: `c2218604a328f639d87daef72e9c5ad71434a0f2` (three commits ahead of baseline; all changed paths are inside `assets/characters/voxel_soldier_fresh/`).
- Phone-sized comparison board was rendered and visually checked in this session. It shows the original sheet with front, side, back and top draft views.
- No live hosted preview was created. The branch contains the viewer source, and the comparison board is attached in the ChatGPT response.
