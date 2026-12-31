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
