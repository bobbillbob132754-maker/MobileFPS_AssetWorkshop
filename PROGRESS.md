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


## 30 December 2026 — Active FIX candidate: lower front grille

- New preview branch: `preview/front-lower-grille-2026-12-30`
- Candidate commit: `46a637cdf94880fb1897c449ce702959da26d40b`
- Candidate model SHA: `226f70a1c542d5717f5d271ea3ac8e5cbdb71f7e`
- Scope: lower front grille only. Two mirrored horizontal strips are reassigned from armour to metal; occupied voxel geometry is unchanged.
- Data checks: 1,112 → 1,113 stored tokens (token split/material reassignment only); 19,573 occupied cells before and after; zero occupancy differences; 42 front material cells changed; rear/top/left/right orthographic projections unchanged; no malformed or out-of-bounds tokens.
- Candidate deployment is HTTP 200 at https://obsidian-circuit-voxel-gt-preview-9sg4cqwho-new-project-d9d8.vercel.app/?_vercel_share=vSI87RBylpN7g2nEhXY4YIEKSKzDabst. **Not yet approved for review:** the exact 3D rendering and rotate/zoom controls could not be tested because the browser session restarted and no browser was available. Do not call the candidate visually verified.
- Not published. Main viewer/model and protected detailed GLB are unchanged.
- Next: complete exact-deployment visual and interaction checks before sharing this as a review-ready preview. Spoiler remains a separate subsequent fix.


## 30 December 2026 — 3D review outcome: front grille candidate rejected

- Preview branch `preview/front-lower-grille-2026-12-30` was visually tested in Chromium after the user asked for a proper 3D check before moving to the spoiler.
- Candidate loaded with 2,212 mirrored placements; main baseline loaded with 2,210. Both rendered one canvas with HTTP 200, no console/page errors and no failed resource requests in the matched local exact-file test. Orbit drag and wheel zoom changed the view.
- Main and candidate were captured at matched front camera positions using identical viewer HTML, viewport and lighting. The candidate altered 3,574 front-view pixels and only 2,299 in the default view. Close inspection found the change too subtle: the grille remained dark and the reference's distinct bumper band / grille structure was still not reproduced. Candidate rejected.
- The Reset view button did not return to the starting camera after orbit on either baseline or candidate; both use the same main viewer HTML, so this is a pre-existing viewer-control issue, not caused by the grille change.
- Candidate voxel source was restored on the preview branch to the exact main blob SHA `79ae4e08a1b2820fd322b0e4727eb878b26145e5`. No front candidate remains active. No spoiler work started; no main viewer/model or protected GLB change; nothing published.
- Next: complete a stronger reference-led front bumper/grille design before moving on to the spoiler. Real phone/touch and formal fit score remain untested.


## 30 December 2026 — Environment lighting preview

- **Scope:** Viewer lighting only. No voxel geometry, material definitions, model tokens, camera framing, floor, grid, controls or protected GLB were edited.
- **Starting baseline:** Main viewer SHA `ff45660e77f7bf1782d1145230f761f71e6b16a7`; voxel model SHA `79ae4e08a1b2820fd322b0e4727eb878b26145e5`. The model part counts remain a462, b16, c86, d82, e5, f97, g69, h243, i29, j23 (1,112 stored tokens; 2,210 mirrored placements).
- **Lighting changes:** Replaced the strong blue key/rim balance with a neutral hemisphere and warm-white key, added neutral side fill and warm front fill, reduced the blue rim, and added a small shadow bias. A follow-up refinement raised hemisphere intensity 2.45→2.85, side fill 1.45→1.85 and front fill 0.85→1.25. Tone mapping and exposure were left unchanged.
- **Preview source:** Branch `preview/environment-lighting-2026-12-30`, latest commit `e9bb74bb90bae6b85f394bb202ca7e1e71ec990a`; viewer blob SHA `200c4593f5682238a040e6e5d3d5d337f96cd9e1`; model blob SHA `79ae4e08a1b2820fd322b0e4727eb878b26145e5` (same as main).
- **3D verification:** Exact final Vercel preview opened in Chromium at 1280×800. The voxel model rendered in the default three-quarter view and in a rotated front/top angle. Mouse drag changed the orbit; wheel input changed the camera distance. The same model on main was opened at the same viewport for a visual lighting comparison: main had a strong blue cast; the preview is more neutral, with warmer highlights and clearer wheel/side details. The front/top view remains dark in the black body areas; this is not claimed as fully solved.
- **Regression:** The model JSON is identical to main, so stored tokens, part counts, mirrored geometry and shape are unchanged. No car geometry was changed. This was a lighting-only viewer adjustment.
- **Not checked:** Full seven-view quantitative screenshot comparison, physical Android touch/pinch, and reset-view behaviour. The previous check found reset-view did not restore the camera on the shared viewer implementation; this lighting pass did not modify that control.
- **Preview deployment:** READY deployment `dpl_4LU3XaVHYzCBiP3D9cnWxnsoWxyH`. Direct interactive preview: https://obsidian-circuit-voxel-gt-preview-lxr3vdu47-new-project-d9d8.vercel.app/?_vercel_share=x0E84adKMx9ccTbkEXwEOt743k3SbYbH
- **Published:** No. No files copied to main; live site and protected GLB unchanged.
- **Next:** User reviews whether this lighting is clear enough for the front bumper/grille reconstruction. Keep lighting separate from the next front-geometry FIX.


## 30 December 2026 — FIX attempt: front bumper and grille depth

- **Target:** Reconstruct the front bumper/grille as one fascia feature, using the approved five-view and front three-quarter references. The rear spoiler, side circuits, roof, wheels, tyres, windows and other body areas were outside scope.
- **Changes on this preview branch:** Added a one-voxel recessed backing behind the centre grille; split and recessed the inner grille backing at x=11 and x=12–20; added a narrow vertical grille side rail and a third horizontal grille slat around the existing centre badge; changed the upper bumper's front-facing strip from dark metal to chrome so it joins the existing lower chrome strip as a more substantial two-row bumper band. The lighting viewer remains unchanged from the approved lighting preview.
- **Exact source edits:** armour token `a996231` was split into `a996131` and `b995131`; `ca96911` moved to `ca95911`. Metal part added `b996131` and `ca96911`, and moved `5798i11` to chrome part b. No other source tokens were changed.
- **Part counts:** a 462→463, b 16→17, g 69→70; c 86, d 82, e 5, f 97, h 243, i 29 and j 23 unchanged. Total stored tokens 1,112→1,115. Mirrored placements 2,210→2,216.
- **Geometry integrity:** Occupied cells 19,573→19,597 (+24 backing/frame cells; zero removed). Overlapping occupied cells remained 2→2. All tokens are seven characters and within the 45×29×100 grid. No stray geometry was added outside the front fascia. The protected detailed GLB was not edited.
- **Orthographic regression:** Before/after material-projection cell differences: front 59, rear 0, top 35, left 0, right 0. Front and top differences are confined to the new fascia depth; rear and both side projections are unchanged. These are projection-difference counts, not reference-fit scores. No numeric outline/inner-line fit score was measured.
- **3D preview checks:** Exact final deployment opened in Chrome at 1280×800. The model loaded and reported 2,216 mirrored blocks. Front three-quarter and near-front views were visually inspected; a side view was inspected. Orbit drag, wheel zoom and Reset view were exercised. Matched default-view and close-view screenshots were compared with the lighting baseline; the candidate shows the added grille slat/frame and brighter, thicker bumper band. The result is a review candidate, not a claim of exact 1:1 reference fit.
- **Not checked:** Physical Android touch/pinch; formal seven-camera screenshot set; exact rear three-quarter screenshot on the final deployment; browser console audit; reference overlay/difference image and numeric fit score. No real-phone test was performed.
- **Preview deployment:** READY deployment `dpl_F6RCBh4UdUPLk4QzTQkn7t87btTj`. Verified interactive preview: https://obsidian-circuit-voxel-gt-preview-8brhoksjv-new-project-d9d8.vercel.app/?_vercel_share=xqKPjxPhVtlRNUSUTUCKa7FZLr1N7spd
- **Published?:** No. Work remains on `preview/front-bumper-grille-depth-2026-12-30`; main viewer/model, live site and protected GLB remain unchanged.
- **Next:** User reviews the front bumper/grille preview. Do not begin spoiler work until the front fascia is accepted.


## 30 December 2026 — Saved working checkpoint

- **Checkpoint branch:** `checkpoint/current-look-2026-12-30`, created from the reviewed working branch `preview/front-bumper-grille-depth-2026-12-30` at source commit `b8aab45d0c6bc26e7d288c8e615c77efd997feb1`.
- **Saved appearance:** Preserves the current neutral/warm studio lighting and the current front bumper/grille candidate exactly as they stood when the user asked to save the look.
- **Meaning of approval:** The user is happy to preserve this appearance as a working baseline and continue improving other parts. This is not a claim that the entire car is finished or that the bumper is a perfect reference match.
- **Preservation:** No model, viewer, reference, renderer, workflow or GLB file was edited to create this checkpoint. The protected detailed GLB and live main branch remain unchanged.
- **Publication:** Not published. No files copied to main's web-viewer folder.
- **Next:** Start any further part-specific work on a new preview branch based on this checkpoint. Keep this branch unchanged as the rollback point.


## 30 December 2026 — Full-body overhaul Prototype 02 visual regression (REJECTED)

- **Branch/scope:** `experiment/full-body-overhaul-2026-12-30` only. The saved checkpoint, main viewer/model, main progress record, live site and protected GLB were not changed.
- **Reference views:** Generated and inspected self-contained five-view overlays for the checkpoint and Prototype 02, plus a blue/red silhouette difference map. The overlays use separate estimated panel scales; they are not pixel-perfect calibrated measurements.
- **Seven-view check:** Compared front, rear, top, left side, right side, front three-quarter and rear three-quarter with matching projection/camera settings for each checkpoint/candidate pair. The two three-quarter renders are fixed oblique software renders, not camera-calibrated to the perspective references.
- **Visual result:** Rejected. Prototype 02 expands/smooths the body shell around the cabin and sides, obscures rear tail-light and rear-deck detail, reduces visible glass/tyre surfaces, and reads more slab-like than the checkpoint. Rear red tail-light faces are fully occluded in the diagnostic.
- **Grid visibility diagnostic:** Armour side-facing exposed faces 2,602 → 5,019 (+92.9%); armour top-facing 7,949 → 6,715 (-15.5%); tyre top-facing 1,422 → 1,036 (-27.1%); glass side-facing 336 → 233 (-30.7%); chrome front/nose 117 → 86 (-26.5%); red tail-light rear-facing 37 → 0 (-100%); tyre rear-facing 1,394 → 1,106 (-20.7%). These are exposed-face counts from the voxel occupancy diagnostic, not image-fit scores.
- **Overlays:** `experiments/full-body-overhaul/checkpoint-five-view-overlay.svg`, `prototype-02-five-view-overlay.svg`, and `prototype-02-difference-overlay.svg`; the approved five-view image is embedded in each. Difference legend follows the project convention: red = candidate-only/extra; blue = checkpoint-only/missing. Counts: 822 red candidate-only and 400 blue checkpoint-only projected cells across five views (not unique 3D voxels).
- **Renderer finding:** The top-projection indexing error in `tools/render_orthographic.py` was corrected on main after the user approved keeping the QC methods, then tested on both models.
- **Keep/reject:** Prototype 02 was rejected and its model JSON was later deleted at the user's request. The report and visual comparison evidence remain. No preview was deployed; no publish occurred.
- **Not checked:** Android touch/pinch, browser console, calibrated angled-camera fit, exact pixel silhouette score, and live viewer.
- **Next:** Stop this shell-generation approach after Prototype 01 failed connectivity and Prototype 02 failed whole-car visual regression. Wait for a different user-authorised approach rather than creating Prototype 03 automatically.


## 30 December 2026 — User decision: preserve QC methods and discard failed body prototypes

- **Discarded on this experiment branch:** Prototype 01 JSON, Prototype 02 JSON and the one-off Prototype 02 builder script. Their designs are not retained as future targets. The audit and comparison artifacts remain as historical evidence.
- **Kept in the experiment folder:** Reference overlays, corrected difference-map evidence, research notes and full test history.
- **Kept on main for future use:** `tools/voxel_regression_audit.py`, `tools/five_view_panel_layout.example.json`, and the corrected `tools/render_orthographic.py`. The master `AI_PROMPT.md` now makes occupancy, mirror, overlap, exposed-face and projection-difference checks reusable quality gates.
- **Verification:** The audit was run on checkpoint versus Prototype 02 before its deletion; it reported 11,963 added cells, 10,566 removed cells and IoU 0.2862. An identical-model self-test returned zero geometry/projection differences and IoU 1.0. Reference overlays and a difference PNG were generated. The corrected orthographic renderer generated both contact sheets.
- **Calibration warning:** The example five-view panel coordinates are approximate only. They must be remeasured before any accurate reference-fit claim.
- **Scope:** No checkpoint, live viewer, main model or protected GLB geometry was changed. The main edits are support scripts, a calibration example, master instructions and progress notes only. No website deployment was triggered.
- **Next:** Use the retained regression tools in future candidate work. Do not restart the rejected cross-section shell method unless a different approach is authorised.
