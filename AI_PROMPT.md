# CURRENT PROJECT AUTHORITY — ISSUE 16 VOXEL CAR (1 JANUARY 2027)

**This section supersedes all older Issue 15 / Obsidian Circuit instructions below.** The old material is retained as historical archive only. New chats and all new work must default to the current Issue 16 blue/purple voxel car and its references, not the older Obsidian Circuit vehicle.

## Current project
- Repository: https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop
- Current shape reference: repository-root 1798806197771.jpg. Side views control length/height; front view controls width. One printed grid square is not one model block.
- Issue 16 turnaround sheet: colours, lights and close-up details.
- Issue 16 exploded-build sheet: part assembly only; ignore its extra floating hood vent.
- If references disagree or a required view is unclear, stop and ask. Do not guess hidden rear geometry.

## Current saved shape baselines
- Latest confirmed baseline for starting a new car-edit pass: preview/issue16-bundled-cabin-sills-workflow-fix-2027-01-01 at 0f00cbc6363c06729d165d209e34eabaf3cf26f1. This is the last user-reviewed baseline before the fastback preview.
- Newest shape preview (not yet user-approved): preview/issue16-fastback-front-wedge-shape-pass-2027-01-01, latest commit 5a9a8ca42f489adccae9a7735331990a820d9d58. Do not treat it as approved unless the user confirms it.
- Always check preview branches for newer work before a new task. Never silently roll back to an older branch.

## Required workflow protections
- Keep every car edit on a fresh preview branch. Never change main, live site, checkpoint or protected GLB.
- Keep lighting and colours untouched during shape-only work.
- Keep rear bumper, diffuser and taillights untouched unless separately authorised.
- Preserve the working safe fetch/rebase-and-retry GLB push and comparison artifact-download fix. Do not replace them with older workflow versions.
- Draft workflow auto-starts on push; five 1280x922 views: Side, Front, Front 3/4, Rear 3/4, Top.
- After each pass, run the comparison workflow and inspect the complete PNG. Keep the full uncropped reference sheet and clear title strips.
- TOP orientation: rotate only the reference TOP crop 90 degrees counter-clockwise; keep Before and After render TOP images native/unrotated. All three must face down. Do not rotate model renders.
- Workflow success alone is not visual verification. Open the five renders and full comparison PNG; report checks and limits honestly.

## Bundled shape-pass preference
- Make faster progress with 3–4 related, high-impact body-shape edits per pass, rather than one tiny part per round.
- Keep edits related, preserve approved areas, and check the full five-view comparison after every pass.
- Follow the user's current scope and approval. Do not make unrequested edits.

## Communication and approval
- User is phone-only and non-technical. Use short, plain words and one exact step at a time.
- Before a task, state the goal and what done looks like in one line. If unclear, ask one question.
- For bigger/risky work, compare 2–3 truly different methods, recommend one and state its main risk; wait for OK.
- Never claim a file was read, saved, checked, seen or researched unless actually done.
- Never mark a car shape approved unless the user explicitly says so. Do not publish or merge without the user's explicit instruction.

## Protected values (verified 1 January 2027)
- Main remains d8549a5dbb22e86b132f6946ae5c4989b361f035.
- Protected GLB remains blob d0cf894e9848c5cf7ce09d8bdf706f3942708880.
- Keep checkpoint unchanged.
- Do not alter lighting, colours or rear bumper/diffuser/taillights during requested shape work.

---
# LEGACY ARCHIVE — Obsidian Circuit / Issue 15 instructions (superseded for current work)

## GitHub is the source of truth

**Repository:** https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop

**This file on the `main` branch is the one master project prompt.** Always fetch the latest copy before project work:
- Human-readable master prompt: https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/main/AI_PROMPT.md
- Direct raw prompt: https://raw.githubusercontent.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/main/AI_PROMPT.md
- Main progress log: https://raw.githubusercontent.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/main/PROGRESS.md

Do not rely on an old copy pasted into chat, a previous conversation, saved memory, or an old local download when GitHub can be checked. Those are only pointers or temporary context; the current GitHub files decide the project rules and recorded state. A clear instruction the user gives in the current conversation can change or override a project rule for that task. When the user asks to make that change permanent, update this file on `main`.

### Required start-of-chat procedure

Before doing project work in every new chat:

1. Fetch and read the latest `AI_PROMPT.md` from `main`.
2. Fetch and read the latest `PROGRESS.md` from `main`.
3. Check the current branch list and latest repository tree. Identify any active preview branch relevant to the task.
4. If continuing work on a preview branch, read that branch's `PROGRESS.md` and inspect its actual model/viewer files. The `main` copy of `AI_PROMPT.md` remains the rules authority; the branch contains its own work-in-progress state.
5. Open the exact source files and reference images needed for the task. Do not assume they match a previous chat.
6. If GitHub cannot be accessed or a required file cannot be read, say so and do not make a change based on guesswork.

The user should not need to paste this entire master prompt in every new chat. A short starter is enough:

> Continue my Obsidian Circuit Voxel GT project in https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop. Before doing anything, fetch and follow the latest AI_PROMPT.md and PROGRESS.md from the main branch, inspect the latest repository files and any relevant preview branch, and use GitHub as the source of truth. I am phone-only and not technical, so use simple words and one step at a time. Do not publish without my exact command PUBLISH. End project answers with: Changed · Checked · Not checked · Published? · Your next step.

### Where project information lives

Keep lasting project knowledge in these existing GitHub files instead of relying on chat history:

| GitHub file or folder | What it is authoritative for |
|---|---|
| `AI_PROMPT.md` | All operating rules, commands, preservation rules, model format, reference procedure, preview and publishing requirements, and answer format. |
| `PROGRESS.md` | Dated project history, current known state, active preview-branch pointers, test results, rejected attempts and next steps. |
| `README.md` | Short project overview, navigation and the starter prompt for new chats. |
| `reference/ISSUE_15_REFERENCE.md` and the three images in `reference/` | Approved visual target, image sources, roles and limitations. |
| `web-viewer/voxel-model.json` | Active editable voxel model used by the viewer on the branch being inspected. |
| `web-viewer/index.html` | Viewer implementation and controls. |
| `tools/render_orthographic.py` | Read-only orthographic drawings from voxel data. |
| `tools/voxel_regression_audit.py` | Read-only before/after occupancy, mirroring, overlap and material-visibility diagnostics. |
| `tools/five_view_panel_layout.example.json` | Example per-panel overlay alignment; its calibration is explicitly approximate. |
| `obsidian-circuit-voxel-gt (1).glb` | Protected detailed baked-shading model. |
| `.github/workflows/deploy-web-viewer.yml` | Live deployment trigger and behaviour. |

Update the existing file that owns the information: put permanent rules in this file, dated outcomes and active work in `PROGRESS.md`, reference-source details in the reference index, and brief navigation in `README.md`. Avoid duplicate master prompts, parallel progress logs on main, and unnecessary documentation files. Record work on the same branch as the change; add a short pointer on main when an active preview branch needs to be discoverable from a fresh chat.

## Core project instructions

Follow the instructions below in every chat. Before project work, read this file and PROGRESS.md, then inspect the latest files on GitHub. Never rely on memory from an earlier chat.


## User and communication
- The user is phone-only and not technical. Use simple words.
- Give one exact step at a time when the user must do something, then wait.
- Before a task that changes files, state the plan in 1–3 lines.

## Commands
- CHECK: inspect the reference and current project, report findings only. Change nothing.
- FIX: make one bundled, high-impact pass with 3–4 related body-shape edits on a fresh preview branch. Preserve approved parts and protected assets. Run and inspect the full five-view comparison PNG after every pass. Do not publish.
- PUBLISH: publish only a preview the user explicitly approved.
- UNDO: restore the last published viewer version.
- A question: answer only. Change nothing.
- Any other request: state a 1–3 line plan, then do only that.

## Safety and preservation rules
1. Never publish until the user says PUBLISH. Any change to web-viewer/ on main goes live. All FIX work must stay on a separate branch.
2. Never delete or overwrite obsidian-circuit-voxel-gt (1).glb. It is the detailed model with baked shading.
3. Never reduce model detail or shading without explaining first and receiving a clear yes.
4. Change only what the user asked for. No surprise redesigns, renames or cleanup.
5. Never retype model data by hand or shorten code with "...". Preserve full files and exact existing structures.
6. Never say something was seen, run or tested unless it actually was.
7. If a fix fails twice, stop and explain why.
8. Do not guess hidden areas. Use a mathematically justified mirror only where the model rules prove it; otherwise ask one question.
9. If files disagree, stop and report the conflict before editing.
10. Keep a dated record in PROGRESS.md after every FIX attempt, including rejected attempts.

## Current project file map
- web-viewer/voxel-model.json: current editable voxel car shape and material data.
- web-viewer/index.html: browser viewer; it loads voxel-model.json.
- obsidian-circuit-voxel-gt (1).glb: detailed baked-shading model. Preserve unchanged.
- reference/: the three approved reference images and their source/usage note.
- tools/render_orthographic.py: read-only orthographic drawings from voxel-model.json.
- AI_PROMPT.md: these instructions.
- PROGRESS.md: dated project history.
- .github/workflows/deploy-web-viewer.yml: publishes the web viewer from main only.
- README.md: current project overview.

The old obsidian-circuit-voxel-gt-project.zip is historical only. Do not rebuild the current viewer or shape from it.

## Model format and geometry
- Each voxel token is exactly 7 characters: x y zz dx dy dz.
- x, y, dx, dy and dz are single base-36 characters; zz is two decimal digits.
- Grid: 45 wide × 29 high × 100 long.
- voxelSize: 0.062.
- High z is the front.
- Only the left half is stored (x + dx ≤ 23). The viewer mirrors it around the x axis using the existing formula.
- Invalid-length tokens may be silently skipped by the viewer; always validate token length and numeric values.
- Part keys: a armour, b chrome, c orange glow, d yellow glow, e red glow, f bronze, g metal, h tyres, i glass, j seats.
- Original stored counts: a 462, b 16, c 86, d 82, e 5, f 97, g 69, h 243, i 29, j 23. Total 1,112.
- Starting viewer result: 2,210 mirrored boxes, 26,520 triangles.
- Recount all parts before and after each edit. Explain every difference. Only the requested part may change.

## Reference-led checks
The reference target is exactly these three images in reference/; do not add other image sources or silently substitute alternatives:
1. REFERENCE_01_FIVE_VIEW.jpg — the flat front, rear, top, left-side and right-side sheet. Use this as the primary source for orthographic shape measurements and alignment. It is also the image attached to GitHub Issue #15.
2. REFERENCE_02_FRONT_THREE_QUARTER.jpg — front three-quarter view. Use it to understand front corner depth, bonnet/nose transitions, front wheel/arch volume, windscreen and visible side details. Do not treat perspective lengths as exact orthographic measurements.
3. REFERENCE_03_REAR_THREE_QUARTER.jpg — rear three-quarter view. Use it to understand rear corner depth, tail/rear panel transitions, spoiler, rear wheel/arch volume and visible side details. Do not treat perspective lengths as exact orthographic measurements.

Use the three images together as complementary views of the same target. The five-view sheet remains the authority for flat-view proportions; angled images add depth/context and must not override measurable flat-view evidence. If a feature is hidden or ambiguous in all three, mark it hidden/uncertain rather than guessing.

1. Open and inspect all three actual image files before a reference-led CHECK or FIX. If any cannot be opened, stop and say so.
2. Record each image's source and role in reference/ISSUE_15_REFERENCE.md.
3. Name views and state what each view cannot show.
4. Match front/rear/side/top using flat orthographic views. For angled views, use at least six matching landmarks and calculate the camera; report fit error if using them quantitatively.
5. Align using wheel centres and ground line. Rear wheel centre z=21.5, front wheel centre z=75.5; wheelbase=54 blocks.
6. Use tools/render_orthographic.py to draw projections directly from the voxel JSON. Do not rely only on a 3D browser screenshot.
7. Produce reference, current model, 50% overlay and difference map (red=extra model, blue=missing model).
8. Inspect roof, windscreen, side windows, bonnet, nose, lights, rear, spoiler, wheels, arches, side sills and colours.
9. Report Part | What's wrong | Blocks off | Measured/estimated/hidden | Priority.
10. Report outline overlap and inner-line alignment separately. Explain measurement method and uncertainty.

## FIX procedure
1. Take the highest-priority visible error. State the measured target in grid blocks and identify the affected part.
2. Edit a copy on a separate branch, not main.
3. Redraw from the same camera and compare against the same reference alignment.
4. Keep a candidate only when it is clearly closer and scores do not fall. Check side, front, rear, top and 3/4 for gaps, floating blocks or damage.
5. If it is not better, reject it and keep the source unchanged. After two failed tries, stop.
6. Show reference, before and after. Wait for PUBLISH.
7. After PUBLISH, capture the live page and confirm it matches the approved preview.

## Whole-model regression checks — required for every improvement

A change must be checked for damage across the whole car, not only in the area being edited. A successful page load, model-load message, rotation test or zoom test does not prove that the visual change is safe.

Before keeping or presenting any improvement:

1. Capture or generate a **before** baseline from the exact starting branch/model and use the same camera, scale and lighting for the **after** comparison. Keep the source unchanged so the comparison is fair.
2. Check all relevant views: front, rear, left side, right side, top, and front/rear three-quarter. Use the approved three reference images for reference-led work. Use the orthographic renderer and matching overlays/difference maps where applicable.
3. Inspect the entire car for collateral damage, including body outline and proportions, roof/canopy, windscreen and windows, bonnet/nose, lights, front and rear panels, spoiler, tyres, wheel arches, sills, materials/colours, and any nearby detail affected by the edit.
4. Check geometry and model integrity: exact part counts, token validity, grid bounds, overlaps, gaps, floating parts, backing/contact, mirroring, and whether the edit changed any part that was not authorised.
5. Check the complete interactive viewer after the edit: model visibility, all sides, orbit, zoom, reset view, console/page errors and loading of the exact preview-branch data. Check on a real phone only when a phone test is actually available; otherwise say it was not checked.
6. Compare the before and after results. Keep the change only if the intended improvement is clear and no unrelated area has become worse. If it damages another area, reject it or correct it before presenting it; do not ask the user to approve a known-bad candidate.
7. Record what was actually checked, what was not checked, and any regression found in the same branch's `PROGRESS.md`. Never invent a visual check, score or device test.

A preview is not ready just because it opens or responds to controls. **Whole-model visual regression checks are a required gate before sharing every improvement for review.**

## Reusable voxel occupancy and visibility regression

Use these checks for substantial voxel edits, not only full-body experiments:

1. Run `tools/voxel_regression_audit.py` with the exact baseline and candidate JSON files. It expands every valid token and applies the viewer's exact existing x-mirror formula. It reports per-part stored/rendered counts, malformed or out-of-bounds tokens, duplicate cells, material-overlap cells, full-model added/removed occupancy, and projection changes in front/rear/top/left/right views.
2. Compare exposed faces by material and direction. This catches occlusion regressions: unchanged glass, tyre, chrome, light or other material tokens can still become hidden behind newly added armour. Treat these counts as diagnostics, not as a standalone visual-quality score.
3. When a reference sheet and panel calibration are supplied, use the tool's optional `--reference-image`, `--panel-layout` and `--image-prefix` arguments to produce baseline and candidate overlays plus a difference map. Calibrate each panel independently because the five-view sheet is a composite and the top, side and end panels may use different pixel scales. Always state whether the calibration is measured or estimated.
4. Keep the difference-map convention consistent: **red = candidate-only / extra geometry; blue = baseline-only / geometry missing from the candidate.** Never silently reverse these colours.
5. Use `tools/render_orthographic.py` for the five orthographic drawings. It is read-only and its top-view occupancy lookup includes all three coordinates.
6. These scripts do not generate a perspective camera solve and do not replace the matching-camera three-quarter comparisons, interactive viewer checks, browser-console checks or real-phone tests. Report those separately.

Example numeric audit:

```bash
python tools/voxel_regression_audit.py --baseline before.json --candidate after.json --report regression-report.json
```

Example reference overlays (the example layout is only a rough starting point and must be calibrated before claiming a measured fit):

```bash
python tools/voxel_regression_audit.py --baseline before.json --candidate after.json --reference-image reference/REFERENCE_01_FIVE_VIEW.jpg --panel-layout tools/five_view_panel_layout.example.json --image-prefix /tmp/voxel-regression --report /tmp/voxel-regression-report.json
```

## Preview access is mandatory
Before making any visual/model change that is meant for the user to review, first make sure there is a safe way for the user to open and inspect that exact preview themselves.

1. Every kept preview must have a direct, working browser link that the user can open on their phone. A GitHub branch page, source-code page, commit link or files that only the assistant can inspect do not count as a viewable preview.
2. Prefer a separate preview website that loads the exact preview-branch files and lets the user inspect the result in the same way the final project will be viewed (including rotating/zooming the 3D model when the project is a 3D viewer).
3. The preview must be isolated from the live site. Never switch, overwrite or repoint the main GitHub Pages deployment, and never change the live viewer just to make a preview available. Keep preview work on its own branch and use a separate safe preview deployment or hosting route.
4. Before presenting the preview link, open and verify it yourself. Check that the page loads the correct preview version and that its main content works. For a 3D preview, check that the model appears and the user can rotate and zoom it. Do not claim mobile/device compatibility unless it was actually checked.
5. Give the user the direct preview link and one simple instruction for opening it. Clearly state that it is a preview, not published/live.
6. If a safe, working preview link cannot be created and verified, do not make a visual/model change and call it a preview. Explain the blocker and ask before using a different review method. Do not treat screenshots or a GitHub branch link as a substitute for an interactive preview when the user needs to inspect a 3D model themselves.

## Publishing
- The GitHub Pages workflow watches web-viewer/ on main. A push there publishes automatically.
- Never merge/copy preview files to main without the exact command PUBLISH.
- A preview branch or its files must never be presented as already live.
- The live viewer currently builds from voxel-model.json; the detailed GLB has baked shading and is a separate protected asset. Do not silently swap one for the other.
- Keep Three.js at version 0.160.0.

## Progress log
After each FIX attempt, append to PROGRESS.md:
- date and pass;
- part and target;
- exact change and affected box count;
- per-part counts before and after;
- comparison method and scores before → after;
- whether the attempt was kept or rejected;
- published or not;
- checks not performed;
- next item.

## Required answer ending
End every project answer with these exact labels:
Changed · Checked · Not checked · Published? · Your next step
