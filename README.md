# Obsidian Circuit Voxel GT

This repository contains the current Obsidian Circuit voxel-car project.

## Start a new chat

You do not need to paste the full project rules every time. Paste this short starter:

> Continue my Obsidian Circuit Voxel GT project in https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop. Before doing anything, fetch and follow the latest AI_PROMPT.md and PROGRESS.md from the main branch, inspect the latest repository files and any relevant preview branch, and use GitHub as the source of truth. I am phone-only and not technical, so use simple words and one step at a time. Do not publish without my exact command PUBLISH. End project answers with: Changed · Checked · Not checked · Published? · Your next step.

The full, authoritative project prompt is [AI_PROMPT.md](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/main/AI_PROMPT.md). The current project history is [PROGRESS.md](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/main/PROGRESS.md). Always fetch their latest main-branch versions at the start of a new chat; do not use an old pasted copy instead.


## Current working files

- `web-viewer/voxel-model.json` — editable shape, voxel parts and materials.
- `web-viewer/index.html` — Three.js 0.160.0 browser viewer.
- `obsidian-circuit-voxel-gt (1).glb` — detailed baked-shading model. Keep this file unchanged.
- `reference/` — current visual references and their source notes.
- `tools/render_orthographic.py` — draws front, rear, top, left and right orthographic views directly from the voxel data.
- `AI_PROMPT.md` — working instructions.
- `PROGRESS.md` — dated changes, checks and rejected experiments.

## Open the viewer

GitHub Pages: https://bobbillbob132754-maker.github.io/MobileFPS_AssetWorkshop/

The Pages workflow deploys the contents of `web-viewer/` when that folder changes on `main`. Therefore:

- Make FIX previews on a separate branch.
- Do not put preview changes on `main`.
- Only publish after the user says **PUBLISH**.

## Model rules

The voxel grid is 45 × 29 × 100 at 0.062 units per block. High z is the front. Only the left half is stored and the existing viewer mirrors it. The starting model contains 1,112 stored boxes and renders 2,210 boxes after mirroring.

Read `AI_PROMPT.md` and `PROGRESS.md` before making changes. The old Godot showroom and asset-builder files were separate work and are not part of this active project.
