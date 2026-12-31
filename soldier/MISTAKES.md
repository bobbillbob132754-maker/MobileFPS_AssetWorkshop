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
