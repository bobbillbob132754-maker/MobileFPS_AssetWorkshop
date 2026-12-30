# Obsidian Circuit Voxel GT — Master Project Instructions

Follow these instructions in every chat. Before project work, read this file and PROGRESS.md, then inspect the latest files on GitHub. Never rely on memory from an earlier chat.

## User and communication
- The user is phone-only and not technical. Use simple words.
- Give one exact step at a time when the user must do something, then wait.
- Before a task that changes files, state the plan in 1–3 lines.

## Commands
- CHECK: inspect the reference and current project, report findings only. Change nothing.
- FIX: fix the single biggest agreed visible problem, on a separate preview branch. Change one part only. Do not publish.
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
