# Obsidian Circuit Voxel GT — Progress

## 30 December 2026 — Shape Pass 01: canopy / upper windscreen

- **Change recorded:** The upper canopy / roof and upper windscreen edge were lowered by one grid step (0.062 model units) in the preview voxel data. The previous edit reported 49 affected voxel boxes across the relevant body/glass/roof details. Bonnet, wheels, arches, side sills, rear spoiler and materials were reported unchanged.
- **Voxel counts:** 1,112 stored boxes before → 1,112 after. Per-part counts remain: a 462, b 16, c 86, d 82, e 5, f 97, g 69, h 243, i 29, j 23. The current viewer's mirror rule creates 1,098 mirrored copies, for 2,210 rendered boxes total. No malformed tokens or out-of-grid boxes were found in the current JSON.
- **Comparison score:** Not measured → not measured. No aligned orthographic reference/model overlay or outline/inner-line score was produced for this pass.
- **Published?:** Yes, the pass is already on the live viewer from an earlier deployment before this approval-only workflow was established. It was not explicitly approved with the command PUBLISH under the current rules; record it as already live, not as an approval.
- **Checks recorded now:** Current web-viewer/index.html reads web-viewer/voxel-model.json; Three.js remains at 0.160.0. The detailed obsidian-circuit-voxel-gt (1).glb remains present and its Git blob SHA is unchanged (d0cf894e9848c5cf7ce09d8bdf706f3942708880).
- **Not checked:** A repeatable same-camera reference overlay, outline overlap score, inner-line score, Godot/Blender import, and device/mobile rendering.
- **Next item:** Wait for a user CHECK or FIX command. Before further shape work, resolve the known live-viewer appearance mismatch: the live viewer currently builds from voxel JSON and therefore does not show the detailed GLB's baked shading. Ask whether to restore the detailed GLB view or add shading to the voxel-built view.

## 30 December 2026 — FIX attempt: tyre-only size correction (not kept)

- **Target:** Reduce the side-view tyre envelope toward the Issue #15 reference while preserving the supplied wheel centres (rear z=21.5, front z=75.5) and the 54-block wheelbase.
- **Preview tests:** Tested tyre-part (h) compression on y/z together (10% and 20%), then checked each axis separately. The 20% compression opened obvious bright inner/body material arcs around the tyres. The more modest 10% compression still revealed those arcs. Separate-axis tests also revealed the same underlying material conflict.
- **Comparison:** The local side-mask overlap estimate for the 10% combined compression fell from approximately 80.1% to 77.5% using one fixed alignment/mask method in this attempt. This is a rough diagnostic score, not directly comparable with the earlier 63.7% CHECK score, which used a different overlay calculation. The candidate was rejected because it was not a clean visual improvement and introduced visible gaps.
- **Voxel counts:** 1,112 stored boxes before → 1,112 in the rejected local preview. Part h remained 243 boxes; all other part counts were unchanged. Mirror output remained 2,210 boxes. No source model changes were kept.
- **Changed / published:** No model source, viewer, materials, or detailed GLB changed. No preview branch was created because no candidate passed the checks. Nothing was published.
- **Next item:** A tyre-only size change is not safe while the surrounding body/arch and inner wheel components remain as currently modelled. Review the wheel-arch armour (part a) as its own one-part fix, or clarify whether a coordinated tyre-and-arch correction is allowed in one pass.


## 30 December 2026 — Repository cleanup

- **Scope:** Removed 44 tracked files from the active `main` branch after checking the repository tree, current project instructions, README, Godot project configuration, asset registry, scene/resource links, scripts, Blender baseline workflow, and current web-viewer workflow.
- **Reason:** The removed files belonged to the separate retired Godot showroom / unrelated asset-builder and VEH-002 work. The current Obsidian voxel car workflow reads only `web-viewer/voxel-model.json` through `web-viewer/index.html`, with GitHub Pages deployment through `.github/workflows/deploy-web-viewer.yml`.
- **Preserved:** The current viewer files, deployment workflow, `.gitignore`, updated `AI_PROMPT.md`, this `PROGRESS.md`, updated root `README.md`, orthographic rendering tool, Issue #15 reference source note, and the detailed `obsidian-circuit-voxel-gt (1).glb`.
- **Protected GLB check:** Its blob SHA remains `d0cf894e9848c5cf7ce09d8bdf706f3942708880`; it was not changed or deleted.
- **Backup:** Created branch `backup/pre-obsidian-cleanup-2026-12-30` at the pre-cleanup commit `bd094f3c725ffca39ea8379f2c22e0e069a29c2f`. The backup retains all 52 pre-cleanup tracked files.
- **Live viewer:** The `web-viewer/` file SHAs and deployment workflow SHA are unchanged. No Pages workflow run was triggered by the cleanup commit.
- **Reference note:** `reference/ISSUE_15_REFERENCE.md` records the exact Issue #15 attachment URL. The image itself remains hosted on Issue #15; it has not been added as a binary file inside the repository.
- **Not checked:** The old ZIP archives and screen recordings were not unpacked/viewed individually; they were removed from active `main` because no current-project dependency references them. They remain intact on the backup branch.
- **Next item:** Continue the Obsidian car FIX workflow on a separate preview branch only. Do not publish without the explicit command `PUBLISH`.


## 30 December 2026 — Three-image reference target registered

- **Main-branch upload inspected:** Found three JPG files at the repository root: `1798634455710.jpg`, `1798637060574.jpg` and `1798637062101.jpg`.
- **Image roles confirmed visually:** The first is the five-view sheet (front, rear, top, left and right). It visually matches the five-view image already attached to Issue #15. The second is a front three-quarter view. The third is a rear three-quarter view.
- **Reference organisation:** Moved the three existing image blobs unchanged into `reference/` as `REFERENCE_01_FIVE_VIEW.jpg`, `REFERENCE_02_FRONT_THREE_QUARTER.jpg` and `REFERENCE_03_REAR_THREE_QUARTER.jpg`. The root-level timestamp-named copies were removed as part of the move; no image content was edited or recompressed.
- **Instructions:** Updated `AI_PROMPT.md` to define exactly these three files as the complete reference target and explain which views govern measurements versus depth interpretation. Updated `reference/ISSUE_15_REFERENCE.md` into the reference index with each source, role and limitation.
- **Workflow protection:** Only reference images and documentation were changed. No `web-viewer/` files, deployment workflow, voxel data or protected GLB were changed. The Pages workflow triggers only for `web-viewer/**` or its workflow file, so this reference-only commit does not trigger a viewer deployment.
- **Not checked:** No model comparison, overlay, geometry measurement or viewer rendering was performed; this was reference registration only.
- **Next item:** Use all three registered images for the next user-requested CHECK or FIX. Do not change the model unless the user requests it.

## Active preview branch pointer — 30 December 2026

- **Branch:** [preview/orange-side-circuit-detail-2026-12-30](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/preview/orange-side-circuit-detail-2026-12-30)
- **Latest preview-branch commit:** [73ef6163b41ed3c0f1513b98df2fd01432854715](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/commit/73ef6163b41ed3c0f1513b98df2fd01432854715).
- **Candidate status:** Orange side-circuit inlay face mapping is corrected. All 33 stored-side and all 33 mirrored-side inlays have inward body backing. Voxel JSON is unchanged; 2,210 solid mirrored blocks and 66 flush inlays render.
- **Whole-model regression:** Matched seven-view before/after comparison completed (front, rear, left, right, top, front three-quarter, rear three-quarter). Differences are confined to the intended inlay trace/edge projection; front and rear images are identical. See the branch `PROGRESS.md` for pixel-difference counts and integrity checks.
- **Orthographic tool:** Fixed a top-projection indexing typo in `tools/render_orthographic.py` on the preview branch and successfully generated all five orthographic projections.
- **Interactive preview:** [Open the corrected phone-friendly 3D preview](https://obsidian-circuit-voxel-gt-preview-gg5mzhtgn-new-project-d9d8.vercel.app/?_vercel_share=OBkAIGmNSEH3WXeqcYXdSdXv6bQRcgTD). The share link expires 6 January 2027 at 15:44:56 UTC. The exact deployment passed HTTP load, model load, orbit, zoom, reset and mobile-size browser emulation checks. A physical phone test was not performed.
- **Publication:** Not merged to `main`; not published. Main's live viewer/model and the protected detailed GLB remain unchanged.
- **Next step:** User reviews the interactive preview. Wait for the exact command `PUBLISH` before copying any viewer changes to main or starting the next visual/model change.


## 30 December 2026 — Latest preview review rejected

- The user reviewed preview branch `preview/orange-side-circuit-detail-2026-12-30` and identified visible model defects: stray projecting pieces, an incomplete/missing front bumper and grille, and a missing or inadequate rear spoiler.
- The preview is rejected and must not be published. This supersedes the earlier "ready for user review" status.
- Reopened all three approved references and the exact preview. The reference images clearly show the front bumper/grille and a separate rear spoiler; the current preview does not reproduce these adequately.
- The previous multi-view pixel-difference check compared two versions of the same already-incomplete voxel model; it did not establish reference accuracy. The earlier claim that all those model features remained intact was not a valid reference-fit conclusion.
- Source check: main vs preview JSON differs by 33 added orange part-c tokens only; all other voxel parts are identical. The latest viewer-only commit did not alter voxel JSON. The precise source of each projecting piece is not yet identified.
- No model/viewer source was changed in this review. Protected GLB and live site remain untouched. Next: a new reference-led, one-part-at-a-time FIX after user instruction; map protrusions and restore front fascia and rear spoiler with orthographic overlays and full-model regression checks.


## 30 December 2026 — FIX attempt: lower front grille bars (candidate not visually verified)

- **Target:** The front orthographic reference shows a lower central grille/intake below the main bumper. In the starting voxel projection this area was a plain dark armour face. This pass targets only the lower front face; it does not attempt the rear spoiler or stray side/rear geometry.
- **Exact change:** On the front-facing surface at z=98/96, reassigned two horizontal 21-cell mirrored centre strips from part a (armour) to part g (metal), using the existing x-mirror rule. The existing outer bumper/support pieces were left unchanged. Stored tokens changed by splitting the original long armour token and moving the matching centre-strip token to part g. No new occupied grid cells were created.
- **Counts:** Before: a462, b16, c86, d82, e5, f97, g69, h243, i29, j23 (1,112 stored tokens). After: a461, b16, c86, d82, e5, f97, g71, h243, i29, j23 (1,113 stored tokens). The count increase is one additional compressed token caused by splitting a long row and reassigning material, not extra occupied geometry.
- **Geometry validation:** Full 45×29×100 mirrored occupancy was compared before/after. Occupied cells: 19,573 → 19,573; occupancy differences: 0. Only material changes: 42 front surface cells, all part a → part g. Front orthographic projection changes: 42 cells; rear, top, left-side and right-side projection changes: 0 cells each. Malformed tokens: 0; out-of-bounds tokens: 0. Existing overlap-cell count under this validation method: 2 before and 2 after.
- **Correction during attempt:** An initial trial token had an incorrect base-36 height field. It was detected by the occupancy comparison and corrected in the next commit before the candidate deployment was created. The malformed intermediate state is not in the deployed candidate.
- **Image check:** Opened all three approved reference images. Generated a front-most orthographic material projection from the original and candidate model JSON. The candidate shows two flush horizontal metal strips in the lower front area. This is a data-derived orthographic image, not a rendered 3D viewer screenshot and not a measured reference-fit score.
- **Preview deployment:** Candidate data is present in deployment `dpl_3GyR4YwxfyRhNdYaTswUUNf15fvL`, HTTP 200. Share URL: https://obsidian-circuit-voxel-gt-preview-9sg4cqwho-new-project-d9d8.vercel.app/?_vercel_share=vSI87RBylpN7g2nEhXY4YIEKSKzDabst. However, the browser session restarted without Chromium; the available local browser was blocked from navigating to the deployment. The rendered 3D appearance, orbit, zoom and reset have **not** been verified on the exact deployment. Therefore this is not yet a review-ready preview.
- **Kept / published:** Candidate source is retained on this separate preview branch pending visual verification. Not merged to main and not published. Main/live viewer and protected GLB remain unchanged.
- **Not checked:** Live 3D appearance and interactions on the exact deployment; real phone/touch; quantified fit against the front reference; all three-quarter view visual comparison. No claim of a finished front bumper/grille restoration is made.
- **Next:** Obtain a working browser session for the exact candidate deployment and inspect front, rear, both sides, top and front/rear three-quarter. Keep only if the lower grille is visibly closer and the whole car remains undamaged. Do not combine the spoiler repair with this pass.


## 30 December 2026 — 3D verification: lower front grille candidate rejected

- **Exact files tested:** Used the branch candidate model and the same `web-viewer/index.html` as main. Candidate deployment `dpl_3GyR4YwxfyRhNdYaTswUUNf15fvL` had previously returned HTTP 200 and displayed 2,212 mirrored placements. It was also opened and inspected in Chromium. Additional matched-camera tests used local copies downloaded from the exact main and preview-branch raw Git files, so baseline and candidate used the same viewer code, viewport (1280×800), lighting and camera movement.
- **3D load / interaction:** Baseline loaded 2,210 mirrored blocks; candidate loaded 2,212; both produced one canvas, HTTP 200, no page/console errors and no failed requests on the local exact-file comparison. Drag-to-orbit and wheel zoom visibly changed the rendered view. A close front view was captured. No physical-phone test was performed.
- **Matched visual comparison:** The 3D front-camera comparison changed 3,574 pixels above the comparison threshold; the default-camera comparison changed 2,299 pixels. The close-up side-by-side inspection showed the changed front strips remain very dark and subtle. They do not create the clear grille opening or silver bumper band shown in the approved front reference. The candidate therefore does **not** count as a successful bumper/grille restoration.
- **Reset control finding:** After orbiting, the `Reset view` button did not restore a screenshot matching the starting view on either the baseline or candidate copy. This is a pre-existing viewer-control defect because both copies use the identical main-branch `index.html`. It is not caused by the grille-model edit. Do not claim Reset passed.
- **Geometry / preservation:** The candidate edit changed material assignment on 42 front-facing cells only; occupied voxel positions were identical before and after. Rear/top/left/right orthographic material projections were unchanged. No spoiler, wheels, windows, side panels or protected GLB edits were made.
- **Decision:** Reject the grille candidate. Restored `web-viewer/voxel-model.json` on this preview branch to the exact main-branch source blob (`79ae4e08a1b2820fd322b0e4727eb878b26145e5`). The candidate deployment remains only as a test artifact and must not be approved or published. No merge, no main web-viewer change and no Pages deployment.
- **Not checked:** Real phone/touch, formal reference-fit score and physical export.
- **Next:** Do not proceed to the spoiler yet. The front end needs a more substantial reference-led reconstruction of the grille and bumper; the Reset control should be addressed separately if requested. Start a fresh single-part FIX only after deciding the appropriate front-end geometry, and run the same full-car checks.
