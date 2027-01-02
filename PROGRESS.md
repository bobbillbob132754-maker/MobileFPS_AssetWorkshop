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
## 30 December 2026 — Candidate 05: forward roof and upper glass meet

- **User request:** Extend the roof farther forward and raise the upper glass so it meets the roof. This is a focused continuation of Candidate 04; the earlier Candidate 03 roof change is not reused.
- **Model change:** Added one full-width armour roof strip across the stored half-width x=7–22, y=27, z=49–55 (mirrored by the existing viewer); extended the glass across z=55–58 with a stepped upper edge: y=25–26 at z=55, y=24–25 at z=56, y=23–24 at z=57, and y=22 at z=58. Existing roof and glass cells were retained. The raised hood hardware and all other car areas were left alone.
- **Source:** Candidate 05 commit `7f68cefdbe6bdea63cce6754e4109521a64c1364`; model blob SHA `badb7c11f5a122fed8422e4fb621b8019e0f7c43`. Version `1.0-body-shape-mask-carve-candidate-05-forward-roof-glass-meet`.
- **Counts and integrity:** 1,112 → 1,117 stored tokens; mirrored placements 2,210 → 2,220. Full occupancy 19,579 → 20,013 cells (+434, zero removed). Armour part a adds 217 full-grid cells; glass part i adds 217. Parts b,c,d,e,f,g,h,j are unchanged. Zero malformed tokens and zero out-of-bounds boxes. The 14 pre-existing cross-material overlap cells are identical before and after; no new overlap cells.
- **Five-view orthographic regression:** Projection masks: front +12 cells, rear +12, left +14, right +14, top unchanged. No baseline-only/missing projection cells. The side projection was inspected directly at matching scale. These are geometry masks, not reference-fit scores.
- **Exposed-face check:** Glass front/rear faces each +62, left/right +7, bottom unchanged; its top-facing count drops by 31 because the new roof intentionally covers the upper edge. Armour top-facing count +217. These counts confirm where the added roof and glass contact but are not appearance scores.
- **3D comparison:** Candidate 04 and Candidate 05 were rendered with the same viewer, default camera, viewport and lighting, then compared side-by-side. The change stays at the forward roof/windscreen junction; front fascia, wheels, arches, side circuit, rear and spoiler remain visually unchanged in the matched full-car view. Candidate 05's local Three.js viewer loaded and reported 2,220 mirrored blocks. Exact final-deployment interaction checks are recorded after the deployment is verified.
- **Not checked:** Physical Android display/touch; formal seven-camera screenshot suite and calibrated three-quarter reference fit. No claim of exact reference match.
- **Publication:** Preview branch only. Main model, root main PROGRESS.md, checkpoint, live Pages site and protected GLB remain unchanged. Not published.
- **Next:** User reviews the isolated Candidate 05 phone-friendly preview before any further model work.

 
### Candidate 05 — deployed preview verification (30 December 2026)

- **Deployment:** READY Vercel preview `dpl_9Ljg62qmqETYFHd2wjcJQQujjAp5` at `https://obsidian-circuit-voxel-gt-preview-i6pn8hra9-new-project-d9d8.vercel.app/`. The two viewer files were uploaded directly from the preview branch after Vercel's Git-source lookup returned `git_info_fail`. The deployment has no production alias; it belongs to the separate preview project.
- **Access:** Temporary review link: `https://obsidian-circuit-voxel-gt-preview-i6pn8hra9-new-project-d9d8.vercel.app/?_vercel_share=Jh442adXqdLMlO2DJf29rt1woUBdldVl` (expires 31 December 2026 at 22:41:28 UTC).
- **Exact-deployment browser check:** HTTP 200; viewer canvas present; status reports 2,220 mirrored blocks; fetched model version is Candidate 05 with 1,117 stored tokens and part counts a464,b17,c86,d82,e5,f97,g70,h243,i30,j23. Orbit drag and wheel zoom changed the rendered canvas. No console errors or failed requests.
- **Phone-size layout check:** At 412×915 CSS pixels the same deployment continued to load, and the canvas filled the viewport. This is browser viewport emulation/resizing only, not a physical Android touch/pinch test.
- **Integrity re-check:** Main model SHA remains `79ae4e08a1b2820fd322b0e4727eb878b26145e5`; checkpoint model SHA remains `80584bd5d3237df8c094f6893bdc253d10329cfd`; protected GLB SHA remains `d0cf894e9848c5cf7ce09d8bdf706f3942708880`.
- **Final limitations:** No calibrated seven-camera 3D comparison, physical-phone test or formal reference-fit score. The matched 3D screenshot comparison used the same default camera/lighting; five orthographic masks were audited separately.
- **Publication:** Not published. Main/live, checkpoint and protected GLB unchanged.
## 31 December 2026 — Candidate 06: upper cabin side-window gap fill

- **Target:** Fill the two side-profile gaps at the upper and forward edge of the cabin glass. This continues from the user-approved Candidate 05; it does not reshape the roof or alter the wheel arches.
- **Edit:** Added 8 cuboid tokens to glass part `i`, representing 27 missing side-profile cells on each mirrored side (54 full-grid cells total). The filled profile covers z=49–61 and y=18–26 in the exact viewer grid. The new cells join the existing side-glass panels; no new floating glass component is created.
- **Source:** New isolated branch `preview/cabin-window-gap-fill-2026-12-31`, model blob SHA `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`, model version `1.0-cabin-window-gap-fill-candidate-06`. Candidate 05 branch remains unchanged.
- **Part counts:** Candidate 05 → Candidate 06: a464→464, b17→17, c86→86, d82→82, e5→5, f97→97, g70→70, h243→243, i30→38, j23→23. Total stored boxes 1,117→1,125; mirrored placements 2,220→2,236.
- **Voxel integrity:** Full occupied cells 20,013→20,067 (+54, zero removed); malformed 0; out-of-bounds 0; cross-material overlap cells 14→14. All eight non-glass parts are byte-for-byte unchanged. Global six-face connected-component count remains 121; glass component count remains 8. The two larger mirrored side-glass components each grow 98→125 cells, showing the additions connect into existing panels.
- **Gap check:** The binary side silhouette had 44 enclosed empty cells per side before the change. The 27 targeted cabin cells per side are now filled, leaving 17 side-profile openings per side around bumper/wheel/trim zones. The targeted cabin region z=48–62, y=17–27 now has zero silhouette gaps. Those remaining openings were not filled because their positions align with wheel clearance and lower trim/recesses.
- **Five-view regression:** Front 0 changed cells; rear 0; top 0; left side +27; right side +27. No cells were removed from any projection. The five-view comparison shows the new glass confined to the side-window outline. Front fascia, bumper, bonnet, wheels, arches, sills, rear and spoiler are unchanged in model data.
- **3D regression:** Candidate 05 and 06 were rendered locally from the same viewer and 1024×640 viewport. Matched default, orbit, zoom and rear-three-quarter camera gestures were captured. The default/orbit/zoom difference counts were 701/590/910 pixels respectively, localized to the cabin/window area and minor transparent-glass shading; matched rear-three-quarter comparison was also captured. Both model loads had HTTP 200, one canvas, no console errors and no failed resource requests. The exact deployed preview is still to be checked after deployment.
- **Not checked:** Physical Android touch/pinch; calibrated 7-camera reference score; actual material appearance on the user's phone.
- **Publication:** New branch only. Main model, Candidate 05 branch, checkpoint, live site and protected GLB unchanged. Not published.
- **Next:** Deploy Candidate 06 to the isolated Vercel preview and verify the exact deployed model plus orbit/zoom before sharing it.

 
### Candidate 06 — isolated deployment verification (31 December 2026)

- **Deployment:** READY preview `dpl_FfWUR8CT5VoNURZPuzrnSC9NpFCx` at `https://obsidian-circuit-voxel-gt-preview-cxwod1sw2-new-project-d9d8.vercel.app/`. The two exact viewer files were uploaded from this branch to the separate Vercel preview project. No production target or alias was assigned.
- **Review link:** `https://obsidian-circuit-voxel-gt-preview-cxwod1sw2-new-project-d9d8.vercel.app/?_vercel_share=E8wXd7uVaLKB4wMJDdYmvXbN145s3kI1`, expires 31 December 2026 at 23:29:43 UTC.
- **Exact deployment check:** Page HTTP 200; model endpoint HTTP 200; exact version `1.0-cabin-window-gap-fill-candidate-06`; 1,125 stored tokens with part counts a464,b17,c86,d82,e5,f97,g70,h243,i38,j23; status reports 2,236 mirrored placements. Orbit drag and wheel zoom changed the rendered model. No console errors and no failed requests.
- **Phone-size viewport:** Resized browser to 412×915 CSS pixels; viewer continued loading and canvas filled the viewport. This is responsive viewport emulation, not a physical Android touch test.
- **Known viewer control:** Reset view did not restore the initial camera after orbit/zoom. The viewer source SHA is unchanged from Candidate 05 (`200c4593f5682238a040e6e5d3d5d337f96cd9e1`); this is an existing viewer-control limitation, not introduced by the glass-only model change.
- **Integrity:** Model edit is confined to glass part i. Main model, Candidate 05 branch, checkpoint, live site and protected GLB remain unchanged. Nothing published.

 
### Candidate 06 — close cabin side inspection (31 December 2026)

- Re-opened the exact Candidate 06 deployment and confirmed its HTML still returns HTTP 200. A fresh live Three.js render could not be started in the available browser session because Chromium failed to create a WebGL context; this is a test-environment limitation, not evidence of a viewer/model regression.
- To inspect the exact deployed geometry, generated close side-biased and side/front-three-quarter software projections from the deployed Candidate 06 model data, with glass temporarily highlighted in blue for diagnostic visibility only. This highlight is not a material edit.
- **Finding:** The upper side glass meets the roof edge; the side-window panel and descending front windscreen form a continuous connected glass region. The voxel-stepped edges are visible at close range, but there is no detached glass piece or obvious open hole through the cabin side.
- **Geometry check:** Cabin side silhouette region z=48–62, y=17–27 contains zero enclosed empty cells. Glass component count remains 8; the 54 new mirrored cells attach to existing glass. Glass-to-armour face contacts increased from 190 to 210. No model files changed during this inspection.
- **Limit:** The diagnostic projection verifies geometry and outline only. Because WebGL could not be created in this session, the exact live viewer's transparent-glass shading and optical appearance were not freshly re-verified. No changes or deployment were made.


## 31 December 2026 — Studio lighting and material pass 01

- **Starting point:** Candidate 06 on `preview/cabin-window-gap-fill-2026-12-31`, commit `6fa6f5e26e71a13432704fc341315182a80e7c5d`. New isolated branch: `preview/studio-lighting-material-pass-2026-12-31`.
- **Scope:** Viewer lighting and the existing material definitions only. No voxel geometry, part assignment, camera controls, floor/grid, protected GLB, checkpoint, Candidate 06 branch or main viewer/model was edited.
- **Viewer change:** Added Three.js r160 `RoomEnvironment` and PMREM-generated scene reflections for metallic surfaces; replaced the earlier broad lighting with a warm key, neutral fill, warm front fill and cool rear rim; reduced exposure 1.15→1.0. Per-material environment intensity is supported by the viewer.
- **Material change:** Refined graphite paint, chrome, bronze, gunmetal, tyres, glass, seats and the three emissive accent colours. The existing dark graphite / bronze / gunmetal identity and orange/yellow/red light accents are retained.
- **Model version:** `1.1-studio-lighting-material-candidate-01`; model blob SHA `25f75879196e5be717b6a6e6d0292c35166bfba4`. Viewer blob SHA `c8f2235a26876219d85c1bcf8d3de1ecb729121d`.
- **Geometry integrity:** The complete `vox` object is identical to Candidate 06. Stored part counts remain a464,b17,c86,d82,e5,f97,g70,h243,i38,j23; total 1,125 tokens and 2,236 mirrored placements. All voxel tokens were checked for seven-character length and grid bounds; zero invalid tokens.
- **Branch comparison:** Exactly two files changed from Candidate 06: `web-viewer/index.html` and `web-viewer/voxel-model.json`. No geometry file, progress record outside this branch, or GLB changed.
- **Deployment:** READY isolated Vercel deployment `dpl_9xHzMdJwxqzgYpQ6E5ypnaJhuiRv`, URL `https://obsidian-circuit-voxel-gt-preview-79ysatta0-new-project-d9d8.vercel.app/`. Temporary share URL `https://obsidian-circuit-voxel-gt-preview-79ysatta0-new-project-d9d8.vercel.app/?_vercel_share=WDvx9zbb7njLp1VePKx2ZCJVzsevz21K`, expiry 1 January 2027 08:22 UTC. Deployment has no production alias.
- **HTTP verification:** Hosted page and `voxel-model.json` both returned HTTP 200. The served viewer source includes the new RoomEnvironment and studio lights; the served model reports the expected version and unchanged geometry counts.
- **Not checked:** Actual WebGL render, full seven-view visual comparison, orbit/zoom on this deployment, browser console, physical Android appearance/touch, and material appearance under the new environment. The available Vercel browser desktop repeatedly closed before navigation/render could be completed. HTTP 200 is not treated as proof of a correct 3D render.
- **Outcome:** Saved as an isolated first-pass candidate, not yet approved for visual review. No publication. Main/live, Candidate 06, checkpoint and protected GLB remain unchanged.
- **Next:** Complete an actual browser/WebGL render and matched whole-car before/after checks before asking the user to judge or approve this lighting/material pass.


### Verification update — 31 December 2026

- **Actual hosted 3D render:** Completed in Chromium headless with SwiftShader. Page HTTP 200; canvas 1280×900; WebGL context created successfully; hosted model version read as `1.1-studio-lighting-material-candidate-01`.
- **Runtime checks:** No page errors, no console errors, no failed requests. Orbit drag and wheel zoom were attempted; before/after rendered screenshots had different SHA-256 hashes, confirming the view changed.
- **Full-car geometry regression:** Fetched Candidate 06 baseline and compared the complete `vox` objects; exact equality. Counts remain 1,125 stored boxes and 2,236 mirrored placements. Malformed tokens 0; out-of-bounds tokens 0.
- **Five orthographic views:** Rendered front, rear, top, left and right from both Candidate 06 and Candidate 01 using the existing read-only orthographic renderer. A temporary test-only copy corrected a pre-existing top-projection indexing error; repository renderer was not changed. Occupied-pixel masks are identical across all five views (702,984 occupied pixels; silhouette XOR 0). Colour pixels differ as expected from material changes.
- **Visual inspection:** The actual hosted page screenshot shows the car rendered in the new lighting environment. This confirms the scene is visible, but is not a calibrated colour/material quality assessment.
- **Still not checked:** Seven separately captured camera-angle screenshots, real Android GPU/browser appearance, and touch controls on a physical phone. WebGL test used software SwiftShader, not the user's device GPU.
- **Deployment:** Still READY, isolated, and has no deployment aliases. Share link is temporary. No production alias or publication.
- **Outcome:** Runtime and full-car geometry integrity checks passed. Candidate is ready for the user's visual review as an experimental lighting/material pass; appearance is not yet user-approved.


## 31 December 2026 — Material realism / satin finish pass 01

- **Starting point:** Studio lighting and material pass 01, branch `preview/studio-lighting-material-pass-2026-12-31`, model version `1.1-studio-lighting-material-candidate-01`.
- **New isolated branch:** `preview/material-realism-satin-pass-2026-12-31`.
- **Scope:** Material properties only in `web-viewer/voxel-model.json`. Viewer lighting, studio reflection environment, Three.js setup, camera, floor/grid and all geometry remain unchanged. Viewer blob SHA is identical to pass 01: `c8f2235a26876219d85c1bcf8d3de1ecb729121d`.
- **Changes:** Reduced the body paint clearcoat from 0.85 to 0.16; increased body roughness 0.30→0.46 and eased environment intensity 1.0→0.62 for a satin graphite finish. Chrome remains metallic but is less mirror-like (roughness 0.24, environment 0.95). Bronze is less glossy (roughness 0.42, clearcoat 0). Gunmetal is darker and softer (roughness 0.42, environment 0.72). Tyres and seats are more matte; window reflections are restrained. Existing orange/yellow/red emissive accent colours and intensities remain.
- **Model version:** `1.2-material-realism-satin-candidate-01`; model blob SHA `4e9d8ad4100a8076b7b7929a909c274019331f66`.
- **Part counts:** Unchanged from Candidate 06 and pass 01: a464,b17,c86,d82,e5,f97,g70,h243,i38,j23; total 1,125 stored boxes and 2,236 mirrored placements.
- **Geometry and orthographic regression:** Full `vox` objects compare exactly equal. All expanded occupancy cells compare equal. Front/rear/top/left/right occupancy masks all report zero changed cells. Malformed/out-of-bounds voxel tokens: 0. Material values checked: no invalid colour, metalness, roughness, clearcoat, opacity or environment-intensity values.
- **Hosted preview:** READY isolated deployment `dpl_GE11igbxTcA3vxYH6r6RZRQGXBLs` at `https://obsidian-circuit-voxel-gt-preview-6oeebzkz2-new-project-d9d8.vercel.app/`. Page and exact model endpoint both returned HTTP 200; served model version matches 1.2. Deployment has no aliases. Share link: `https://obsidian-circuit-voxel-gt-preview-6oeebzkz2-new-project-d9d8.vercel.app/?_vercel_share=cDMQLOWNWK22IfGY0b0C55exBAzQlMc0`, expiry 1 January 2027 08:39 UTC.
- **Not checked:** A fresh WebGL screenshot of the exact 1.2 material set, matched seven-camera 3D before/after review, physical Android GPU/browser, or physical touch controls. The exact viewer implementation is unchanged from pass 01, whose WebGL render, orbit, zoom, console and network checks passed; however, that prior run does not count as a fresh render/visual confirmation of 1.2's material appearance.
- **Outcome:** Isolated material candidate ready for user appearance review, not approved as final. No publishing. Main model/viewer, Candidate 06, checkpoint and protected GLB remain unchanged.
- **Next:** User checks whether the softer body paint and more restrained metal reflections feel less plastic. If the blocky appearance remains dominant, treat edge/shape shading as a separate issue instead of making materials glossier again.


## 31 December 2026 — Shinier metallic graphite and translucent orange glow pass 01

- **Starting point:** Metallic graphite paint and shadow pass 01, branch `preview/metallic-paint-shadow-pass-2026-12-31`, model version `1.3-metallic-paint-shadow-candidate-01`.
- **New isolated branch:** `preview/metallic-paint-orange-translucent-glow-2026-12-31`.
- **Scope:** Material definitions `a` (body armour/paint) and `c` (orange glow/circuit blocks) only. No viewer source, lighting/shadow configuration, geometry, part assignment, camera, floor, or grid changes.
- **Body paint:** Retained graphite colour `#1d232b`; increased metalness 0.78→0.94; reduced roughness 0.31→0.16; clearcoat increased 0.18→0.48; clearcoat roughness 0.32→0.12; reflection-environment intensity 1.05→1.55. This is deliberately a much shinier metallic graphite treatment.
- **Orange circuit material:** Material `c` (86 stored blocks, existing group only) now uses orange base colour `#ff9a35`, orange emissive colour `#ff6200`, emissive intensity 2.7, `transparent=true`, opacity 0.48, `depthWrite=false`, non-metallic response and restrained environment reflection. The existing viewer constructs `MeshPhysicalMaterial` with transparency based on this flag and disables depth-write for transparent materials. Existing yellow and red accent groups `d` and `e` were left alone. This is emissive/translucent material, not a separate bloom post-processing halo.
- **Model version:** `1.4-metallic-paint-orange-translucent-glow-candidate-01`; model blob SHA `31a75393c22e039c35994d78b3ade991512c3399`.
- **Part counts:** No count changes: a464,b17,c86,d82,e5,f97,g70,h243,i38,j23; total 1,125 stored tokens and 2,236 mirrored placements.
- **Geometry/material audit:** Complete `vox` object is identical to version 1.3. All tokens are length-valid and in grid bounds; malformed 0, out-of-bounds 0. Mirroring count remains 2,236. Only material entries `a` and `c` differ. All material values are valid within the viewer's accepted numeric ranges. Viewer source is byte-for-byte identical to version 1.3 (`0204f363375809cb612b53a10f50286ead6708ba`).
- **Branch diff:** Exactly one file changed from version 1.3: `web-viewer/voxel-model.json`. No other file changed; no geometry, reference, shadow, lighting, checkpoint, Candidate 06, protected GLB, or main viewer/model changes.
- **Hosted verification:** READY isolated deployment `dpl_AmU7in5qv1YK4hEyPQc3cJmHcXF2` at `https://obsidian-circuit-voxel-gt-preview-3yxsp3j39-new-project-d9d8.vercel.app/`; page and model endpoints HTTP 200; served model version 1.4; no deployment aliases. Browser WebGL canvas rendered, model status showed 2,236 mirrored blocks, seven camera positions were captured (front three-quarter, front, side, rear three-quarter, rear, opposite side, elevated), and wheel zoom changed the view. No page errors, console errors or failed network requests. A separate zoomed render visibly showed reflective body highlights and orange circuit detail remaining visible.
- **Comparison limitation:** Seven-view current-render captures are complete. A quantitative before/after screenshot pixel score is not claimed because the initial comparison attempts did not establish sufficiently stable matched camera framing across all angles. Geometry is verified exactly unchanged, and the only edited data is the two authorised material entries.
- **Not checked:** Physical Android GPU/browser and touch behaviour; actual-phone appearance of translucency and reflections; external bloom/halo effect (not implemented).
- **Outcome:** Isolated candidate ready for user review, not a final approval and not published. Main/live site, Candidate 06, checkpoint and protected GLB remain unchanged.
- **Next:** User reviews increased metallic shine and translucent orange emissive blocks. Tune only these material settings based on feedback; do not change geometry.


## 31 December 2026 — Outdoor daylight sky/environment test 01

- **Starting point:** Accepted material preview, branch `preview/metallic-paint-orange-translucent-glow-2026-12-31`, model version `1.4-metallic-paint-orange-translucent-glow-candidate-01`.
- **New isolated branch:** `preview/daylight-sky-environment-2026-12-31`.
- **Scope:** Viewer environment and daylight lighting only. No material values, model JSON, voxel geometry, part assignments, camera controls, protected GLB or main viewer were changed.
- **Environment changes:** Replaced the dark studio background/fog with a physical Three.js `Sky` dome and clear daytime atmospheric scattering; set a 38-degree sun elevation; generated a PMREM reflection environment from matching daylight sky parameters for the existing metallic body paint; replaced the studio key/rim/fill arrangement with a warm-white directional sun, daylight hemisphere fill and a softer cool-sky fill.
- **Ground/presentation:** Replaced the dark studio floor and visible engineering grid with a neutral matte outdoor ground surface. Existing shadow casting/receiving is retained, with the 2048 shadow map and existing tuned shadow camera settings preserved apart from the light's new position and far plane.
- **Preserved model/materials:** Model JSON SHA remains `31a75393c22e039c35994d78b3ade991512c3399`; version remains `1.4-metallic-paint-orange-translucent-glow-candidate-01`. All materials remain byte-for-byte identical, including metallic graphite armour and translucent orange emissive circuit material. Part counts remain a464,b17,c86,d82,e5,f97,g70,h243,i38,j23 (1,125 stored blocks; 2,236 mirrored placements).
- **Viewer blob SHA:** `f629f986186d91eaaa90e1c0e12bc631596764ad`. Viewer uses the existing Three.js 0.160.0 import map and imports `Sky` from the matching addons path.
- **Hosted deployment:** READY isolated Vercel deployment `dpl_3rrTUmw2kQykbBbPiJtfUFEXekDr` at `https://obsidian-circuit-voxel-gt-preview-fuw0milep-new-project-d9d8.vercel.app/`; share URL `https://obsidian-circuit-voxel-gt-preview-fuw0milep-new-project-d9d8.vercel.app/?_vercel_share=O0EXnDz7eN4u7XFGcPDDRY1xB37SQBkP`; no deployment aliases.
- **HTTP/source checks:** Hosted viewer and voxel model endpoints both returned HTTP 200. Served viewer source contains the new `Sky.js` import and daylight environment code. Served voxel model version and material values match version 1.4 exactly.
- **Not checked:** Actual WebGL rendering of the sky, matched seven-view whole-car screenshots, browser console/network errors, orbit/zoom on this exact daylight deployment, and physical Android appearance/touch. The required Vercel browser sandbox could not be resumed because the account's Hobby plan sandbox-usage limit was reached (reset 1 January 2027 UTC). The web retrieval tool also could not access the protected preview. Therefore this deployment is **not yet verified or ready for visual approval**; HTTP 200 alone is not a rendering test.
- **Outcome:** Saved as an isolated environment experiment only. No review-ready claim; not published. Main/live, version 1.4 preview branch, Candidate 06, checkpoint and protected GLB remain unchanged.
- **Next:** After browser testing is available, open the exact deployment, confirm sky renders, inspect the sun/ground shadows, test orbit/zoom and matched seven-view regression before sharing for visual approval. If rendering fails, correct or reject this environment attempt; do not modify the accepted material/model baseline.


### Daylight sky source correction and re-check — 31 December 2026

- Source review identified a clipping-range mismatch in the first environment version: `Sky` dome scale was 450,000 while the viewer camera far plane is 500. A dome of that size could sit beyond the camera's visible range.
- Corrected the sky dome scale to 400 while retaining camera far=500. This keeps the dome within range even with the viewer's 40-unit maximum orbit distance. The daylight sun direction, sky scattering parameters, matching sky-derived PMREM reflections, daylight lighting, matte ground and all material settings remain unchanged.
- New viewer blob SHA: `baf7c1497f9b191a3608a4eda19a9985f381d2f9`; model blob still exactly `31a75393c22e039c35994d78b3ade991512c3399`.
- Static model audit repeated: complete geometry and material data exactly match accepted Version 1.4; counts a464,b17,c86,d82,e5,f97,g70,h243,i38,j23 (1,125 stored; 2,236 mirrored); invalid tokens 0; out-of-bounds 0.
- Corrected preview redeployed as READY `dpl_Ei2eVDyN2gEL1AetG9BN6UMSXG7c`, URL `https://obsidian-circuit-voxel-gt-preview-5iijmfndk-new-project-d9d8.vercel.app/`; protected share link `https://obsidian-circuit-voxel-gt-preview-5iijmfndk-new-project-d9d8.vercel.app/?_vercel_share=EPkTgbiTSTPrPQegrt1HqMOZaXQgtuFw`; no deployment aliases. Hosted page and model endpoints both returned HTTP 200; served viewer contains Sky import, corrected scale and sky-generated PMREM; hosted model v1.4 values match.
- **Actual rendering remains blocked:** The previous Vercel browser sandbox stopped; reopening/creating sandboxes returned the account Hobby usage-limit error (reset 1 January 2027 at 00:00 UTC). Its mapped session command also returned sandbox_stopped. An available local Chromium binary cannot resolve the Vercel host from the execution container; the web browser tool also cannot access the protected preview. No actual sky/WebGL render, console/network, orbit/zoom or seven-view checks were completed for this corrected daylight version.
- **Status:** Keep as an isolated experiment, not review-ready and not approved. No publication; main/live, accepted material branch, Candidate 06, checkpoint and protected GLB unchanged.
- **Next:** Once a browser test route is available, verify the exact corrected deployment renders the sky, metallic paint reflections, orange translucent glow, sunlit ground/shadows, orbit/zoom and full seven-view regression before sharing the preview link for visual review.


### Renderer initialization correction — 31 December 2026

- **Issue found by:** GitHub-hosted Chromium check, run 52950308509. The browser reported `Cannot access 'renderer' before initialization` because the PMREM generator referenced the renderer before it was declared.
- **Fix:** Moved the single WebGL renderer creation/configuration block before PMREMGenerator creation in `web-viewer/index.html`. No lighting values, sky parameters, camera settings, controls, material data or model geometry changed.
- **Viewer blob:** `dd46f799b4d5d91dc22bd9bc096329daa93b4528`. The source order and single renderer declaration were checked.
- **Model:** `web-viewer/voxel-model.json` remains byte-for-byte unchanged at SHA `31a75393c22e039c35994d78b3ade991512c3399`; version 1.4; 1,125 stored boxes / 2,236 mirrored placements.
- **New isolated deployment:** READY `dpl_ABJNudfzkyryw3nGzMBPWZ8MFC1n`; root page and `/voxel-model.json` both returned HTTP 200 and the expected updated viewer/model source. Protected preview: https://obsidian-circuit-voxel-gt-preview-fbptdg28l-new-project-d9d8.vercel.app/?_vercel_share=nr5mDUCiGvkt3Ksb3eleI3XlPdNJhH8c
- **Browser check:** A new GitHub Actions Chromium run has been triggered against the corrected deployment. Its rendering/interaction result is pending; no visual approval is claimed yet.
- **Status:** Isolated fix only, not published. Main/live, accepted Version 1.4 branch, Candidate 06, checkpoint and protected GLB unchanged.


### Daylight viewer correction — successful hosted-browser verification — 31 December 2026

- **Renderer fix:** Moved the single WebGL renderer creation/configuration block before PMREM reflection generation. The original startup ReferenceError is fixed. Viewer source SHA: `dd46f799b4d5d91dc22bd9bc096329daa93b4528`.
- **Exact model preserved:** `web-viewer/voxel-model.json` remains SHA `31a75393c22e039c35994d78b3ade991512c3399`, version `1.4-metallic-paint-orange-translucent-glow-candidate-01`; 1,125 stored blocks / 2,236 mirrored placements. Geometry and material data were not changed for this daylight pass.
- **GitHub-hosted browser test:** Run [52952346139](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52952346139) completed successfully using Ubuntu 24.04, Playwright 1.55 and Chromium 140 with SwiftShader. It served the exact branch files from a temporary local HTTP server, avoiding Vercel SSO and the Vercel browser sandbox. The workflow verified the viewer/model blob SHAs before testing.
- **Actual 3D result:** One WebGL canvas at 1280×800; viewer status reported 2,236 mirrored blocks; no browser console/page errors, failed requests or HTTP failures. Orbit and wheel zoom both changed the rendered screenshot hashes. Captured default, orbit, zoom and seven camera views: front, rear, top, left, right, front three-quarter and rear three-quarter.
- **Screenshot inspection:** Reviewed the captured montage and representative individual images. The full car remains visible across the seven views. Daylight environment shows a soft blue-grey sky, neutral matte ground, sunlight reflections on the graphite body, floor shadows and visible orange accents. This is a clear daylight presentation, not a detailed cloudscape. No obvious collateral geometry defects were introduced; model and material data remain byte-identical to Version 1.4.
- **Test artifact:** [daylight-preview-browser-check](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52952346139/artifacts/18325355716), including seven camera screenshots, orbit/zoom evidence and result JSON. Artifact expires 3 January 2027.
- **Current hosted preview:** READY isolated Vercel deployment `dpl_ABJNudfzkyryw3nGzMBPWZ8MFC1n`, URL `https://obsidian-circuit-voxel-gt-preview-fbptdg28l-new-project-d9d8.vercel.app/`. Protected share: `https://obsidian-circuit-voxel-gt-preview-fbptdg28l-new-project-d9d8.vercel.app/?_vercel_share=nr5mDUCiGvkt3Ksb3eleI3XlPdNJhH8c`. Deployment target is null and aliases list is empty; no production alias/publication.
- **Integrity:** Main viewer SHA remains `ff45660e77f7bf1782d1145230f761f71e6b16a7`; main model SHA remains `79ae4e08a1b2820fd322b0e4727eb878b26145e5`; protected GLB SHA remains `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. These were verified unchanged.
- **Not checked:** Physical Android GPU rendering or physical-device touch controls; no physical phone test is claimed. A calibrated matched before/after pixel score was not produced, as the purpose of this pass was to change only lighting/environment.
- **Outcome:** Daylight experiment is now technically verified and ready for user visual review. Still isolated, not published. Accepted Version 1.4 model, Candidate 06, saved checkpoint, main/live viewer and protected GLB remain unchanged.
- **Next:** User reviews the isolated daylight preview, especially whether the sky, metallic reflections and ground shadows give the desired outdoor look. Wait for exact `PUBLISH` before any production change.


## 31 December 2026 — Daylight Version 1.4 review and colour-only fix request (pre-change)

- **User decision:** Daylight Version 1.4 is not approved. User reports flat, pale-grey graphite paint and brown orange details with too little glow. User authorised a fresh preview for colour and lighting only; shape must not change.
- **Starting files:** Branch `preview/daylight-sky-environment-2026-12-31`; head `4779cd540ae4a9d91c2f2980f8d016edbed8e4ce`; viewer SHA `dd46f799b4d5d91dc22bd9bc096329daa93b4528`; model SHA `31a75393c22e039c35994d78b3ade991512c3399`. Last browser screenshots from Actions run `52952346139`, artifact `18325355716`.
- **Source inspection:** Body material `a`: colour 0x1d1e2b, metalness 0.94, roughness 0.16, environment intensity 1.55. Daylight setup: key 3.2, hemisphere 1.15, sky fill 0.62, ACES exposure 1.0. Orange material `c`: opacity 0.48, emissive intensity 2.7. These are plausible contributors to the reported washed-out look; the cause is not proven until a controlled render comparison.
- **Qualitative reference inspection (not calibrated):** (1) Two large dark openings beside the hood box/front wheel-top area are more exposed than the continuous hood surfaces in the references — likely wrong. (2) Hood box is visibly too plain/grey and lacks the reference's layered dark base, amber/orange band and compact triple-light top — clear visual mismatch, but block offsets are not yet measured. (3) Striped rear glass exists in the right sloped region and looks broadly similar; exact slat spacing and side-frame fit remain unverified, so leave unchanged for now.
- **Method/limits:** Opened all three registered reference images and inspected the seven-view browser artifact. No calibrated five-view overlay, per-panel fit score or block-offset measurement was completed. Findings above are qualitative only. No geometry edits were made.
- **Changed:** Documentation only on `ai-notes`; no car, viewer, model, checkpoint, main/live or protected GLB changes. No new preview branch or deployment has been created yet. Not published.
- **Next:** User selects the colour/lighting approach. Then create a fresh preview branch based on the daylight branch, adjust only material colours/properties and viewer lighting, prove the model JSON geometry is byte-for-byte unchanged, and run full seven-view browser checks before sharing the interactive link. Address the openings and hood box only in a later, separately approved shape pass; do not alter the striped glass without measured evidence.


## 31 December 2026 — Balanced daylight graphite/orange preview pointer (visual test pending)

- **Preview branch:** preview/daylight-graphite-colour-bloom-2026-12-31, based on daylight Version 1.4.
- **User request:** Find why graphite appears pale grey on phone; fix colour and lighting only; preserve shape; show before/after and provide an interactive preview link. Option A was chosen.
- **Cause and fix:** Dark graphite #1d232b was being overpowered by bright sky-only PMREM reflections with environment intensity 1.55, metalness 0.94 and roughness 0.16. Orange group c was opacity 0.48 and emissive intensity 2.7, with no bloom. Candidate keeps graphite base colour, lowers metal/reflection strength and daylight fill, adds a dark lower-ground reflection, enriches orange and adds restrained bloom. Full cause/fix details are in MISTAKES.md.
- **Source:** Viewer SHA f5a4c72e3c69dc313d1ef08be66df3a6d41a2941; model SHA fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8; model version 1.5. Exactly the viewer and voxel JSON files changed from the daylight branch; voxel geometry, grid/mirror and counts remain unchanged (1,125 stored / 2,236 mirrored).
- **Interactive preview:** https://obsidian-circuit-voxel-gt-preview-16xc56lwp-new-project-d9d8.vercel.app/?_vercel_share=Dt45zih1KhXJyrSZjYEAK2wQKSKkAB66 . Vercel READY, isolated target null, no aliases; page and model HTTP 200. Not published. Share link is temporary.
- **Verification:** GitHub Actions matched browser runs 52958048477 and 52958560020 are still in the render step; before/after artifacts are not yet available. Treat visual review as pending. Physical Android GPU, display and touch remain untested.
- **Next:** Inspect matched seven-view before/after and phone-size DPR2 screenshots as soon as the test runner completes. User's appearance approval is still required; do not publish.


### Colour preview verification update — 31 December 2026

- **Baseline screenshot:** Exact daylight baseline front-three-quarter screenshot is available from the earlier verified daylight browser artifact 18325355716 (1280×800). It visibly shows the reported pale blue-grey body. This is the BEFORE image; it is not a new capture.
- **After preview:** Isolated Vercel deployment dpl_8LBZ7hvTryApuj5mKNVVgYYJoJ1f is READY with target null and no aliases. Its viewer and model endpoints returned HTTP 200 with the expected Version 1.5 candidate source. Share link: https://obsidian-circuit-voxel-gt-preview-16xc56lwp-new-project-d9d8.vercel.app/?_vercel_share=Dt45zih1KhXJyrSZjYEAK2wQKSKkAB66 . The link is interactive and phone-accessible, but a fresh after screenshot was not obtained.
- **Browser-test limitation:** Two GitHub Actions runs (52958048477 and 52958560020) passed setup and exact-source preparation, then both stalled at the WebGL rendering step without producing screenshots or results. Per the stop-after-two rule, no more runs through this test route were started. The result is unverified, not a claim that the candidate failed.
- **What is confirmed:** Only the viewer and material/model JSON were changed from the daylight base. The voxel geometry object, grid, mirror and all counts are unchanged. The Vercel deployment is isolated and not published. MISTAKES.md now records the cause, fix and browser test limitation.
- **Not checked:** Matched after screenshots, fresh browser orbit/zoom, actual physical Android display/GPU and touch. Do not describe phone-size testing as a physical phone test.
- **Next:** User can inspect the live interactive preview and report whether the graphite and orange now look right. If more automated verification is needed, first find a materially different route; do not retry the stalled Actions method unchanged.


## 31 December 2026 — Version 1.5 wheel/front-bumper bloom refinement

- User loves Version 1.5 and requested less glow around wheels and front bumper, with paint, orange colour, lighting and shape unchanged.
- New isolated branch: preview/daylight-graphite-wheel-bumper-bloom-2026-12-31, based on Version 1.5 commit 4c6e2ffdf1d288a77909cf31bd94cefb425b6c47.
- One viewer setting changed: UnrealBloomPass threshold 1.08 → 1.22; strength 0.38 and radius 0.22 unchanged. This limits halo to brighter highlights without recolouring the orange material or changing scene lighting.
- Only web-viewer/index.html changed; no model/geometry changes. Commit 572e32a24ca1d3d262b42904261b3190a2f7a0a7.
- Vercel deployment dpl_2uvfdzcbokWz1oYLy8s4BUsUaUqk was INITIALIZING when recorded. Preview link: https://obsidian-circuit-voxel-gt-preview-nbotp4np9-new-project-d9d8.vercel.app/ . Verify ready state and endpoints before handing over.
- No publication. Browser rendering and physical phone checks remain unverified.


### Deployment and source verification — 31 December 2026

- The first Git-linked Vercel deployment attempt failed with `git_info_fail`; it was not used as the preview.
- A separate deployment created directly from the exact GitHub viewer/model files succeeded: **READY**, deployment `dpl_6F9KNCK1rLbB6S7ZNgABxycsdMwD`.
- Final tappable share link: https://obsidian-circuit-voxel-gt-preview-11j4vb2k0-new-project-d9d8.vercel.app/?_vercel_share=n6nS9x8PwoBRNe87N4SffQfRJFI6GBp2 (temporary share link; expires 1 Jan 2027 10:51 UTC).
- Viewer endpoint and `voxel-model.json` both returned HTTP 200. The deployed viewer source contains bloom threshold 1.22.
- Source comparison confirms the only viewer change from Version 1.5 is bloom threshold 1.08 → 1.22. The model JSON is byte-for-byte identical. Paint, orange material, sky and light settings, and all voxel geometry remain unchanged.
- No fresh browser screenshot or physical phone check was completed. Treat the preview as ready to inspect, not visually verified. No publication.


## 31 December 2026 — Measurement paused; hood box and wheel arches only (status)

- User stopped the measuring because it was taking too long. Do not restart it or change the car unless the user later asks. This entry is documentation only.
- Three approved reference images are already stored in `reference/`: five-view orthographic sheet (front/rear/top/left/right), front three-quarter, and rear three-quarter. See `reference/ISSUE_15_REFERENCE.md` for their roles and limits.
- Existing geometry facts: grid step 0.062 model units; rear wheel centre z=21.5; front wheel centre z=75.5; wheelbase 54 blocks.
- Existing rough tyre test: side-mask overlap about 80.1% before and 77.5% after 10% compression; candidate rejected due to worse score and visible material arcs/gaps. An older 63.7% score used a different method and is not comparable. These are not hood-box or arch-fit scores.
- Old grille projection-difference counts (front 59, top 35, other orthographic views 0) compare model versions, not reference accuracy.
- An earlier log says five model orthographic projections were generated, but no saved calibrated reference/model overlay image for the hood box or wheel arches is identified in the current notes. No per-part offsets, arch-opening dimensions or reference-fit scores are recorded. Do not claim they exist.
- Qualitative only: hood box looks too plain/grey versus the reference's layered base, amber/orange band and compact three-light face. Openings above/beside the front wheels look too exposed. Exact block differences remain unknown. Striped rear glass stays out of scope; its exact slat/frame fit remains unverified.
- Trust the registered references and recorded grid/wheel-centre data as source records. Trust the tyre percentages only as a rough within-test comparison. Do not use them as reference-fit proof. Treat hood/arch findings as visual flags only.
- **Faster proposal, not started:** crop only the hood box and front wheel arches from the reference front/top/side views and matching model orthographic projections. Align with the known grid and wheel centres; create one small two-part overlay sheet and record only visible grid-step offsets. Check the hood box first, then arches separately. Use the front three-quarter reference only for depth. Skip whole-car seven-view rendering for this focused check. Mark hidden/ambiguous areas uncertain. Wait for the user to ask before resuming.
- No measuring restarted; no car/viewer/model changes; no preview, checkpoint, main/live or protected GLB changes. No approval or publication.


## 31 December 2026 — Version 1.5 hood-box-only overlay (analysis only)

- User authorised a hood-box-only measurement comparison using the five-view sheet and Version 1.5 front/top views, glow off. No car edits. Other parts expressly out of scope.
- Used Version 1.5 branch `preview/daylight-graphite-colour-bloom-2026-12-31`, model SHA `fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8`; geometry-only projections have no bloom. Opened five-view reference (SHA `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c`) and front three-quarter reference (SHA `df89451812c4cd5be7cbe72edba5921a4b6b098d`), with the angled view used for depth context only.
- Front and top panels align when each is scaled separately to its own grid: about 8.35 px/step front, 6.2 px/step top. Top-view front points left.
- Exact model box: base x=16–28 (13 steps wide), z=68–83 (16 steps long), y=21–24; cap y=25. Three-light row is about 7 steps wide and centred.
- Estimated reference: front lamp row centred and about 7 steps wide; outer base cannot be separated from the hood in the front view. Top footprint about 13 wide ×13 long. Estimated current difference: base about 3 steps too long and centre about 4–5 steps too far rearward; width close. Reference edge estimates ±1 step; not pixel-segmented.
- Overlay saved as `reference/HOOD_BOX_V1_5_OVERLAY.svg` (blob SHA `dc5704d51a8f3ac3d8c0685d7d7379c6368958ba`), self-contained with reference image embedded. Fetched back and checked for embedded image and overlay annotations; not browser-render tested.
- Options offered: A move box forward ~5 steps (quick, leaves excess depth); B shorten by ~3 steps and adjust forward, retaining width/height/lamp row (recommended); C rebuild layered base/band/cap (most work/risk). No option selected or applied.
- No car/model/viewer changes, no new preview branch or deployment, no other-part checks, no publishing.


## 31 December 2026 — Hood-box overlay correction; Option B stopped

- User noticed the green outline cuts through the visible reference hood box and cancelled Option B. No car edit requested; do not build on Option B.
- The Option B recommendation was text only. No hood-fix preview branch or candidate was created (branch search for hood returned none).
- Found the cause: the earlier green rectangle was guessed, not pixel-traced. Main's example panel layout labels its calibration approximate and requiring validation. Retract the earlier 13×13 reference estimate and the claimed 3-step length / 4–5-step position offsets; they are not trustworthy.
- Replaced `reference/HOOD_BOX_V1_5_OVERLAY.svg` with a SUPERSEDED warning. Added `reference/HOOD_BOX_REFERENCE_CROP_RECHECK.svg`, a side-by-side identical top-view crop: clean source and a visual guide on the same crop. The guide is marked approximate and not a grid-calibrated contour.
- **Result:** A trustworthy reference boundary and grid-step size/position difference are still unavailable. The existing calibration has not been independently validated. Do not change geometry based on the former overlay. A later measurement must first validate crop alignment from visible landmarks; if the perimeter merges into hood detail, record it as uncertain and stop.
- Fetched back the new crop and old-file warning; checked that the crop embeds the source image, has both panels and states the limit. External SVG rendering not independently tested.
- No model, viewer, preview branch, checkpoint, main/live or protected GLB changes. No other parts inspected. Not published.


## 31 December 2026 — Hood-box layer measurement from Version 1.5 (analysis only)

- User requested four logical layers: hood recess, ribbed base, neck, and lid with three lights. LEFT SIDE reference used for length/height/location scaled to the recorded 54-block wheelbase; TOP and FRONT used for width. No overlays, no other parts, no edits.
- Source branch `preview/daylight-graphite-colour-bloom-2026-12-31`, Version 1.5 model SHA `fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8`. Model data was read directly; no bloom render used. Front wheel centre z=75.5; rear centre z=21.5; high z is front.
- Reference side wheel-centre spacing is about 420 px, approx 7.8 px/grid step. Visual estimate: lid length ~9 steps, centre ~2 steps ahead of front wheel (z≈77.5), top ~5–6 above hood. FRONT/TOP suggest width ~8±1. Estimates, not exact measurements.
- Current model extents: (1) hood recess is not a separate solid; sparse surrounding armour/trim envelope x15–29, y17–20,z67–84 (15×18×4 bounding span only). (2) Ribbed metal base group g: x16–28,y21–24,z68–83 =13×16×4; centre z75.5. (3) Neck not separately tagged; long support rails x16 and mirrored x28, each 1×14×4, y21–24,z69–82; they overlap the base frame. (4) Lid top plate x17–27,y25,z70–81 =11×12×1, centre z75.5; front light face x19–25,y22–23,z83 =7×2×1. Hood top around y20, current lid top y25 =5 steps above.
- Reference differences (rough): base appears about 9–11W×10–12L×3–4H and centre z≈77.5; current roughly 2–4 wider, 4–6 longer, 0–1 taller, and 2 blocks too far back. Lid about 8W×9L×1; current about 3 wider/longer and 2 blocks too far back; height is within the 5–6 estimate. Recess and neck cannot be compared as separate layers because reference boundaries blend and model has no independent components.
- Confidence: model coordinates high; side/top/front reference estimates medium-low (soft raster edges; about ±1–2 steps); semantic layer split limited by JSON data groups. Do not treat earlier withdrawn 13×13 reference outline or 3/4–5-step offsets as valid; this layer-based analysis supersedes them.
- No overlays or preview sheets created. No car source, viewer, preview branch, checkpoint, main/live or protected GLB changed. Other parts not inspected. No publication.


## 31 December 2026 — Left-side outline comparison page (no car edit)

- User requested a phone-friendly page that overlays the model's flat left-side voxel projection on the registered left-side reference, aligns both wheel centres, colours model-only pixels red and reference-only pixels blue, and has an opacity slider.
- New isolated page branch: `preview/left-side-outline-overlay-latest-2026-12-31`, based on the latest hood-scoop preview branch `preview/hood-scoop-refit-2026-12-31`.
- Added only `left-side-outline-comparison.html`. It loads the registered five-view reference image and the branch's `web-viewer/voxel-model.json`; the comparison uses a pixel mask and flat (z,y) voxel projection. Wheelbase is 54 blocks; model wheel centres z=21.5 and z=75.5 are aligned to visually selected reference centres.
- Isolated Vercel deployment: READY, `dpl_CQauyz3adRCdnda7EHj86oFXXvdk`. Preview URL: https://obsidian-circuit-voxel-gt-preview-dq9m92qr0-new-project-d9d8.vercel.app/left-side-outline-comparison.html?_vercel_share=nbhb2KzHSA08i1jaqrG75AqTnWbGgi1p (share link expiry 1 January 2027 12:42 UTC).
- Verified the page, model JSON and reference image endpoints each returned HTTP 200. The Git-linked deployment route failed with `git_info_fail`; a direct source-file deployment was used instead and succeeded. The failure and workaround are recorded in MISTAKES.md.
- **Not verified:** Actual browser execution/rendering of the canvas overlay and slider; no physical Android test. Reference wheel-centre pixel positions are visually selected, so alignment has small pixel uncertainty. HTTP 200 only confirms files are served.
- **Car protection:** No voxel model, viewer, materials, checkpoint, main/live site or protected GLB was changed. No approval or publication.


## Left-side comparison crop correction — 31 December 2026

- **User-reported issue:** The previous comparison showed the wrong panel (reported as FRONT) instead of the full bottom-left LEFT SIDE panel.
- **Cause found:** The old page used fixed source-image crop pixels (50,575,760,250), without using the image's native dimensions. Those values did not match the actual reference sheet dimensions, so the selected source region was wrong.
- **Correction:** Created isolated branch `preview/left-side-outline-crop-fix-2026-12-31` from the newer Candidate 06 branch `preview/cabin-window-gap-fill-2026-12-31`. The page now crops using native image percentages: x=3%, y=63%, width=46%, height=26%. The whole left-side panel is retained; the model projection is left-facing, and both wheel centres are aligned using the 54-block wheelbase. Voxel rectangles are projected as full rectangles rather than single points expanded by a fixed radius.
- **Model integrity:** The page uses Candidate 06 model blob `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`; it is read-only. No car/model/viewer, main/live, checkpoint or protected GLB file was edited.
- **Deployment:** READY Vercel deployment `dpl_8m5FUJyR3Egb5DgS7FL2DJXFhpRg`, URL `https://obsidian-circuit-voxel-gt-preview-li3kk63ux-new-project-d9d8.vercel.app/left-side-outline-comparison.html`. Page, model and reference image endpoints returned HTTP 200.
- **Not checked:** A live browser canvas screenshot/visual render and slider interaction were not performed. HTTP 200 and source inspection do not prove the rendered overlay is visually correct. Wheel-centre positions are still visually estimated within the correct crop.
- **Next:** User checks the fresh page on phone. If alignment is still off, use a real browser screenshot to calibrate wheel centres before any further claim of fit.


## Left-side wheel-centre and ground-line recalibration — 31 December 2026

- User reported green hub-centre marks sat above the reference wheel hubs and asked whether the thin bottom blue line was ground/shadow.
- Re-opened the original five-view sheet and measured hub centres from the LEFT SIDE panel at approximately front (226,725) and rear (648,725) source-image pixels. These values are mapped through the same native-dimension crop (3%–49% across, 63%–89% down); wheelbase remains 54 blocks.
- Identified the thin line beneath the car as the printed ground/reference baseline, not car geometry. Added a filter for long horizontal runs in the lower crop so it is ignored by the difference mask.
- New isolated page branch: `preview/left-side-wheel-centres-2026-12-31`. The model file is unchanged from Candidate 06 SHA `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`.
- Vercel deployment READY: `dpl_GYyGy2N7Q5fi3JhJ5sJ2L1wCU7c4`; page URL: https://obsidian-circuit-voxel-gt-preview-58cavflxa-new-project-d9d8.vercel.app/left-side-outline-comparison.html. Page, model and reference image endpoints returned HTTP 200.
- **Not checked:** Could not run a live browser screenshot of the rendered overlay or test the slider. The hub coordinates were measured from the source raster and the baseline filter was checked in code, but the actual rendered placement/removal is not visually confirmed. Do not claim full visual verification.
- **Car protection:** No voxel model, viewer, material, main/live, checkpoint or protected GLB file changed. No approval or publication.


## Left-side wheel marks only — 31 December 2026
- **Starting point:** preview/left-side-outline-crop-fix-2026-12-31 (the working li3kk63ux version requested by the user).
- **Cause of broken follow-up:** The previous wheel-mark update tied the model projection's vertical anchor to the converted reference hub Y position. That shifted the model silhouette and caused widespread blue missing-model overlay.
- **Change:** New branch preview/left-side-wheel-marks-only-2026-12-31, commit 3b4db0f6c11804e53acdbe1528d553a7e70f24fd. Kept the old model projection anchors exactly as in the working version. Converted the full-sheet hub pixel coordinates (about x=226 and 648, y=725 on the 1648×928 sheet) into crop coordinates for green guides only. Kept the long ground baseline excluded from the reference mask.
- **Preservation:** Only left-side-outline-comparison.html changed. The voxel model JSON, viewer, car geometry, main/live, checkpoint and protected GLB were not changed.
- **Checks:** Fetched the saved page back and checked the model anchor is still H * 0.673, while marker Y is independently crop-converted. Confirmed the ground-line filter remains present.
- **Not checked:** Could not create a browser screenshot of the finished canvas overlay in this session. The actual rendered blue/red difference and green marker positions therefore remain visually unverified. Do not share a new preview link until a rendered picture is available and checked.
- **User approval:** Not yet reviewed or approved.


## Comparison with separate model wheel-centre dots — 31 December 2026
- **Branch:** preview/left-side-wheel-marks-only-2026-12-31.
- **Commit:** 65f2fead2dac25342b062c7d1689c24bdd0e0460.
- **Page-only change:** Added white dots at the unchanged model wheel-centre projection anchors; green dots/lines continue to show measured reference hubs. Added legend labels. No changes to crop, model projection, red/blue comparison, or ground-line exclusion.
- **Deployment:** Vercel preview dpl_FTVGERnQjqkC3YPdzGN11VJzh6n6, READY. Page, model JSON and reference image returned HTTP 200.
- **Not checked:** Browser-rendered picture not available. User to check on phone and provide screenshot.
- **Car/model:** Unchanged.


## 31 December 2026 — Left-side comparison hub alignment
- Checked all 20 `preview/` branches listed by GitHub. The newest preview commit before this task was `preview/left-side-wheel-marks-only-2026-12-31` at 13:52:40 UTC; no later preview branch had a newer commit. The `ai-notes` current saved-version note remains daylight environment Version 1.4; it is not an approval of the car's appearance.
- Started from `preview/left-side-wheel-marks-only-2026-12-31` at commit `65f2fead2dac25342b062c7d1689c24bdd0e0460` and created `preview/left-side-hub-alignment-2026-12-31`.
- Changed only `left-side-outline-comparison.html`: shifted the whole model drawing down by one model block, keeping the white model hub dots attached; removed the vertical green lines and retained the green reference hub dots.
- Commit: `3bf198bd1e696521ffa93cd1d8353480fdddc85c`. The model JSON remained byte-for-byte unchanged (SHA `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`).
- Vercel deployment READY: `dpl_ERW9AS7MJVU5WzCEwBJEY4MG7zvY`. Share URL: https://obsidian-circuit-voxel-gt-preview-q4ahilu5u-new-project-d9d8.vercel.app/left-side-outline-comparison.html?_vercel_share=6YRYkp8e2j0eL2huMgclRzVtZdzf3A8T
- Page, model and reference endpoints returned HTTP 200. No browser-rendered screenshot or physical phone check was completed. User review is still needed. No car edit or publication.


## 31 December 2026 — Left-side hub alignment r2 (comparison page only)
- **Starting branch:** `preview/left-side-wheel-marks-only-2026-12-31`.
- **New preview branch:** `preview/left-side-hub-alignment-r2-2026-12-31`.
- **Change:** Shifted the complete model drawing down by one model block (one projection scale step). The white model hub dots use the same shifted vertical anchor, so they stay attached to the model. Removed the two green vertical guide lines; kept the green reference hub dots. Updated page wording only.
- **Saved page commit:** `88afe4c04bd9062781baf0c1419f6b3e418bbfa5`. Only `left-side-outline-comparison.html` changed.
- **Model preservation:** Model JSON SHA unchanged: `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`. No car geometry, viewer, main/live, checkpoint or protected GLB change.
- **Checks:** Fetched saved HTML back; confirmed scale is defined before the shifted anchor, the white dots use the model anchor, and green guide strokes are absent. Vercel deployment `dpl_3v8HDJAaFBKCW7MSChNU4TGZ6d2C` is READY. Page, model JSON and reference JPG endpoints each returned HTTP 200.
- **Not checked:** Browser-rendered comparison, visual before/after difference, slider behaviour in a real browser, and physical phone view. No visual score is claimed. User review is still needed.
- **Published:** Preview only; not published to the live site.



## 31 December 2026 — Fine-grid hood scoop experiment

- **User instruction:** Build an isolated scoop-only fine-grid experiment from exact commit `d277e95493e9c4db5ef268fb377aad2b557914f8`, not the unapproved short-base branch. Keep overall width/height and three lights; compare side/front/top to the registered reference.
- **Correct starting dimensions:** Read the refit's saved model and progress data. Base x=17–27 inclusive = 11 wide, z=72–83 = 12 long, y=21–24 = 4 high. Lid = 9×9. The older 13-wide figure was not correct for this refit.
- **New preview branch:** `preview/hood-scoop-fine-grid-2026-12-31`, created from d277e954. Final branch head at report time: `df47877e9c8d880bc90df814056a1ba53ed12f33`.
- **Model change:** Moved only the 10 selected scoop armour/metal source cuboids (3 group-a, 7 group-g) into `fineGrid`, with `unitScale=2/3` and separate renderer support. Base and lid retain their original world-space bounds. Existing three lights, material definitions and all other coarse voxel groups remain unchanged. Fine-grid unit is 0.041333… world units; original car grid remains 0.062. Model version: `1.5-fine-grid-hood-scoop-experiment`. Model content SHA: `bb8212d970b32d970cf0d865e77b715879c5c2e6`.
- **Viewer change:** `web-viewer/index.html` gained separate rendering for `fineGrid.vox` and query-based side/front/top camera framing. Viewer content SHA: `3654efa11398dd33951eb7b8bb46a1cf4cc237bf`.
- **Comparison assets:** Added `web-viewer/hood-scoop-comparison.html`, `scripts/capture_hood_scoop.cjs`, `scripts/crop_hood_reference.py`, and `.github/workflows/hood-scoop-visual.yml`. The workflow is pinned to Ubuntu 24.04 and rebases saved captures onto the latest preview branch.
- **Screenshot test:** GitHub Actions run 52983999997 completed successfully. Captured current/experiment side, front, top and whole-car PNGs at 720×480. Browser check JSON recorded no page errors, console errors or failed requests. Opened the side/front/top current and experiment images, the registered side/front/top crops, and whole-car before/after images.
- **Visual finding:** Whole-car screenshots show no obvious collateral change; model source audit confirms all non-scoop tokens and all material definitions remain unchanged. However, the experiment's side view still looks flatter/boxier than the reference, and faint fine-grid joints show in the top image. The fine-grid conversion has not redesigned the scoop contour. Keep this as an unapproved draft; do not call it a completed reference match.
- **Source checks:** Model JSON parses. 1,115 coarse tokens remain after moving 10 scoop tokens; 688 fine-grid boxes are stored before mirroring. Original material definitions are unchanged. The old scoop boxes' physical volume is preserved within floating-point rounding. No positive-volume overlap between the fine-grid scoop and untouched coarse geometry was found. No obvious missing blocks in whole-car captures.
- **Reference and deployment:** Native reference image is 2688×1512; screenshot crop script scales display coordinates from 1648×928 to native size. Direct-source Vercel deployment dpl_8iBb4bVahstQTy7xddv8iEpBmXLF is READY (target null/no production alias). Share link: `https://obsidian-circuit-voxel-gt-preview-tj1fhy91t-new-project-d9d8.vercel.app/hood-scoop-comparison.html?_vercel_share=EZnSCSUUhJSrHHrOXqaxoKY3fzqhIAjH`; temporary link expires 1 January 2027. Root viewer uses the same share token at `/`. Comparison page, root viewer, model JSON and sample image paths returned HTTP 200.
- **Not checked:** Physical Android screen/GPU/touch, manual pinch/orbit on the phone, hidden underside surfaces, and whether user accepts the profile. Faint top-grid seams and flat side profile remain open.
- **Status:** Preview only. No approval, publication, main/live, checkpoint or protected GLB changes.


## 31 December 2026 — Hood scoop height-origin fix

- User found the V1.7 preview showed only a hollow ring. Diagnosis: fine-grid originY=15.75 buried the replacement geometry. The 23 fine-grid source boxes loaded and mirrored to 46 instances; not skipped/cut, just too low. Base floor world Y0.403 vs hood surface Y1.302.
- Fix on `preview/hood-scoop-height-origin-fix-2026-12-31`: set originY=-6, preserving the approved 9-block base and every scoop part dimension. Base floor now maps to hood top Y1.302. Kept the full car geometry in scoop close-up capture mode; clarified status counter.
- First test run 53008771882 failed because the screenshot script waited for the old text "blocks"; updated the wait text and run 53009262468 passed. Opened side/front/top/whole-car/orbit/zoom screenshots. The front shows three plus lights; side shows the base, neck, cap and rear steps; whole car shows no visible change outside the scoop.
- Preview: https://obsidian-circuit-hood-scoop-rebuild-khextvbvs-new-project-d9d8.vercel.app/?_vercel_share=WhrbHAo39VtVr09VQ7kXwhbY69WH6zA0 (temporary share expiry 1 Jan 2027 16:32:57 UTC). Viewer and model HTTP 200.
- Unchecked: physical Android rendering/touch and hidden underside contact. Not approved/published.


## Hood scoop colour-layer debug — 31 December 2026

- Temporary viewer-only debug mode on `preview/hood-scoop-colour-debug-2026-12-31`; no car geometry or normal material colours changed. Cap blue, rear steps purple, neck green, base yellow, lights red; local hood voxels light grey. Model remains Version 1.8 with originY=-6.
- Screenshots: [side](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/hood-scoop-colour-debug-2026-12-31/web-viewer/captures/debug-side.png), [front](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/hood-scoop-colour-debug-2026-12-31/web-viewer/captures/debug-front.png), [angled 3D](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/hood-scoop-colour-debug-2026-12-31/web-viewer/captures/debug-angled.png). Actions run 53010746807 passed; all three images opened, no browser errors.
- Findings: three plus lights are crisp and evenly spaced; front alignment is centred and cap overhangs neck slightly across width. Side view shows base much longer than cap; neck remains broad/long; purple rear step is only a small tab. Base ribs are not distinct enough in the all-yellow view. No obvious floating join seen. Grey hood override is incomplete because dark nearby hood/body details remain visible.
- Debug preview: https://obsidian-circuit-hood-scoop-rebuild-m7acllflg-new-project-d9d8.vercel.app/?view=front&focus=scoop&clean=1&debug=layers&_vercel_share=TRmHaHaJ15ztjWswaiG9trwnrYytzcCb (temporary share expiry 1 Jan 2027 16:49:33 UTC). Not approved/published.


## 1 January 2027 — Issue 16 cabin side-camera diagnostic

- **Current Issue 16 cabin draft:** `preview/issue-16-blue-purple-blender-car-cabin-2027-01-01`, head `4e4a509daaec6fe7476cc839aeceaba0f33a39bd`. The saved shape candidate has the two side-window polygon edits described in that branch's progress log; it remains an unapproved draft.
- **New diagnostic branch:** `preview/issue-16-blue-purple-blender-car-cabin-level-side-check-2027-01-01`, source commit `18802e0a4ebfe553b34d58d516e768f83cb8232e`. It changes no car geometry/materials. It sets Blender Eevee render samples to 32 and levels both side cameras so their camera height matches their look-at height.
- **Reason for diagnostic:** The earlier side renders used cameras at Z=4.5 looking at Z=1.2, so they were tilted downward. The level side views should provide a fairer profile comparison with the Issue 16 turnaround.
- **Build:** Actions run [53127393021](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53127393021) started. Blender install and exact reference downloads succeeded; at last check the seven-view Blender render step was still in progress and no artifact was available.
- **Tool limitation:** Live job-log download returned `BlobNotFound` twice. Stopped retrying that route and used run/job/artifact status instead. This is not evidence that the Blender render failed.
- **Checks not yet completed:** No new render images opened; 2000×1440 output verification, GLB export, browser viewer and physical Android checks are pending. No result or shape approval is claimed.
- **Preservation:** Main/live, checkpoints, existing car, protected GLB and the cabin draft source branch were not changed. No publication.
- **Next:** Open the diagnostic artifact if it becomes available, compare level side and opposite-side views with Issue 16, then decide whether any further cabin correction is justified.


## 1 January 2027 — Issue 16 side-window face direction

- Opened the seven-view output from level-camera diagnostic run 53127393021. The two side-window panels had different shading, despite sharing the same outline/material.
- Source diagnosis: the common `glass_panel()` helper used the same vertex winding for both sides, so both face normals pointed +X. The negative-X side panel therefore faced inward.
- New preview branch: `preview/issue-16-blue-purple-blender-car-cabin-glass-normal-fix-2027-01-01`, source commit `fbf82cc25a3e96126dcc650c3eaa7051cbf298f4`. Reverses only the negative-X glass panel vertex order. Cabin dimensions, four window corners, roof, roof accessories, body, wheels and material values stay unchanged. It retains level side cameras and 32 Eevee samples.
- Actions run [53128002185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128002185) started. At the time of this entry it had completed checkout, Blender installation and reference download; the seven-view render step was in progress. No post-fix artifact was available and no result is claimed.
- Main/live, checkpoints, protected GLB and the existing Issue 16 cabin baseline remain unchanged. No publication.
- Next: inspect both side renders first, then check the other five views before deciding whether to keep the normal fix.


## 1 January 2027 — Issue 16 cabin diagnostic and side-glass result

- **Latest saved Issue 16 preview branch:** `preview/issue-16-blue-purple-blender-car-cabin-glass-normal-fix-2027-01-01`, current preview branch head `f7891245d9cf38a4159a2f4a97d20433035b1be9`.
- **Car GLB commit:** `8fe9a96695102179356e46a7af9d4606cff7632c` saves only `src/issue16-car.glb`. The preview builder also reverses the negative-X side-window face order so the panel normal points outward. Shape corners and material values are unchanged in this correction.
- **Render run:** [53128002185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128002185) rendered all seven views at 2000×1440 using 32 Eevee samples and level side cameras. The build's image checks and GLB export passed; its automatic GLB push was rejected because a progress-log commit occurred while the build was running. The uploaded render artifact is [18396752428](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128002185/artifacts/18396752428).
- **GLB save recovery:** Separate artifact-save workflow run [53128574978](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128574978) passed after correcting the extracted artifact folder path. It committed only the preview GLB; no Blender rerender was needed.
- **Visual finding:** Opened the 7-view contact sheet, full side, opposite-side, front and top renders, plus the Issue 16 turnaround and a side crop. The window face normals are outward on both sides, but the side glass still looks violet on one side and dark blue on the other. Source inspection shows the studio rig has a white strip and magenta accent on negative-X and a cool key/neutral fill on positive-X. The metallic low-roughness glass reflects that asymmetry.
- **Remaining mismatch:** The Issue 16 reference has a longer, dark grey glazed band with swept edges. The current canopy/window transition remains too simplified. Two cabin fix passes have been used; no further cabin shape change in this round.
- **Preview/deploy:** Artifact is the fresh visual preview link. The separate Vercel staging project is SSO-protected and currently has no Git-linked projects in the team. No Vercel deploy was made; SSO was not changed. No current-branch browser test or physical Android test was run.
- **Status:** Unapproved draft, not published. Main/live, checkpoint and protected GLB untouched.
- **Next:** Separate lighting-only review is needed to balance both sides before another geometry decision. Any later cabin shape edit requires a new measured plan and user approval.


## 1 January 2027 — Issue 16 side-glass lighting balanced

- **Latest Issue 16 work branch:** `preview/issue-16-blue-purple-blender-car-symmetric-lighting-2027-01-01`, builder commit `439e2bfbece643f9bc043fe718bfe75010d0c7d5`; progress recorded on that branch at `f4669f512f3af70fb833fbb09afafc76306efd32`.
- **Latest render:** [Actions run 53129755546](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53129755546), artifact [18397557691](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53129755546/artifacts/18397557691). Seven 2000×1440 PNGs; Eevee 32 samples; level side cameras. Build, size checks, Blender save and GLB export passed.
- **Lighting change:** Mirrored the two neutral side key lights at X=±6 with matching position, size, strength and colour; matched neutral fills at X=±8; moved blue rim, lower fill and magenta accent to the centre line. No geometry or material definitions changed.
- **Visual result:** Opened contact sheet, both side renders, front-three-quarter, front, rear and top. Both side windows now look consistently dark navy/blue; the previous purple-versus-blue difference is removed. Blue/purple body and pink accents remain visible. The front windscreen is still bluer/brighter than the reference dark graphite glass; this may need separate material/reflection tuning.
- **Reference gaps still visible:** Front fascia is too flat and the small separated light pixels do not match the reference's large V-shaped stepped lights; side door/armour panels and magenta circuit path are too plain; rear fascia/spoiler is simplified; roof hologram arrangement lacks some reference structure. The cabin/window transition remains simplified. No shape change in this lighting round.
- **Preview access blocker:** Vercel Git project creation failed because a GitHub Login Connection is missing. No new deployment was made and the existing Vercel SSO/protection settings remain unchanged. The Actions artifact is a render-file preview, not an interactive viewer. No physical Android test.
- **Status:** Draft only, not approved or published. Main/live, checkpoint and protected GLB are untouched.
- **Next plan:** Work through one shape group at a time, starting with the front fascia/nose and stepped headlight surround. Use Issue 16 front and three-quarter references, align against the side-view wheelbase, mark measurements exact/estimated, show a table, and wait for user approval before changing geometry.


## 1 January 2027 — Issue 16 shape reference located; front-fender plan prepared

- Found exact file `1798806197771.jpg` at the repository root of `preview/issue16-top-reference-orientation-fix-2027-01-01` (branch upload commit `be863f7f961a16bba35509b19ed308b86c2de487`; blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`). Opened the image and confirmed the front and both side views.
- Read the Issue 16 reference roles: new sheet = overall shape (side length/height, front width; grid squares are not model blocks); turnaround = colours/lights/close-up details; exploded sheet = assembly order/part fit, ignoring its extra floating hood vent. If references disagree, stop and ask.
- The named hood branch is `preview/issue-16-blue-purple-blender-car-hood-low-slope-2027-01-01`, latest checked saved state at commit `ec8f469569407032f2956380ff217255cb3a2de7`. Hood-only geometry remains an unapproved draft. Viewer run 53136421344 and comparison run 53136950367 passed; comparison image was opened in the prior recorded review. The TOP SHAPE reference rotation fix is saved separately on the orientation branch; run 53138052710 passed.
- Inspected the Blender builder: each fender currently uses a flat crown box plus front/rear stair boxes. The wheel centres are at Y=2.35 and -2.55, Z=0.83; tyre radius is 0.76. These are current source coordinates, not reference measurements.
- **Plan only; no fender edits made:** compare (A) a custom angular arch-shell mesh extruded across the wheel width, (B) layered stepped blocks, and (C) a curve-based rounded arch. Recommend A to follow the side silhouette and front three-quarter depth while retaining the voxel style. Apply only a small one-segment bevel. Main risk is tyre/body collision or visible gaps at the arch shoulders; check both sides and wheel clearance.
- Future preview branches must copy `1798806197771.jpg` to the same repository-root path. TOP SHAPE reference crop must be rotated 180° in comparisons.
- No car geometry, materials, lighting, protected GLB, main/live site or checkpoint changed. Nothing approved or published. Waiting for user OK before any fender edit.


## 1 January 2027 — Issue 16 front-fender preview saved

- **Current front-fender work branch:** `preview/issue-16-blue-purple-blender-car-front-fenders-angular-2027-01-01`.
- Created from the hood-only draft; copied `1798806197771.jpg` into the repository root. New sheet is overall-shape authority (side = length/height, front = width; grid square is not a block). Old turnaround remains colours/lights/details; exploded sheet remains assembly guide, ignoring the floating hood vent.
- Changed only the two front fenders to angular arch meshes around unchanged tyres. Preserved the hood draft, rear fenders, lighting/materials, cabin, fascia, main/live, checkpoint and protected GLB. One second/final correction split the same pink marker into short steps following the new arch.
- Blender run [53140182982](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53140182982) passed all seven 2000×1440 renders, preview GLB export and save. The final saved comparison [PNG](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue-16-blue-purple-blender-car-front-fenders-angular-2027-01-01/comparisons/issue16-front-fenders-reference-before-after.png) was generated by comparison run [53141466887](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141466887), opened and checked. TOP SHAPE reference was rotated 180°; render tops face the same direction.
- Phone-size Chromium/SwiftShader check [53141635309](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141635309) passed at 390×844, DSF 2. Model loaded; front, side, rear, top, orbit and zoom checks passed; no browser errors. Before and After captures were opened. Physical Android GPU/touch remains untested.
- **Status:** Isolated draft; not approved or published. Main remains at `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected GLB remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. Await user review before any further car changes.


## 1 January 2027 — Issue 16 front fender-to-nose blend draft

- **User-approved scope:** Option B, on a fresh preview branch. Base was `preview/issue-16-blue-purple-blender-car-front-fenders-angular-2027-01-01` at `b0dbc9713b040fbca8fe8cd838fb0498c549ee72`. New branch: `preview/issue-16-blue-purple-blender-car-front-nose-blend-2027-01-01`. Builder source commit `6b1d80bab4d8a82b3267559d64c2fa6001513b66`; latest branch head after render and comparison saves: `524d8bc402b4895f37e4b46eff47781ba59b9fd3`.
- **Geometry change:** Only `tools/build_issue16_blender_car.py` was edited for the car. The forward half of each front angular fender's outer contour was extended from the existing arch shoulder to a long stepped slope ending at the nose/body front contour (relative profile end dy=1.72, Z=0.88). The arch crown (Z=1.75), inner contour/wheel opening, tyre, width/extrusion, materials and marker pieces were retained. This makes each front fender one continuous shell profile that visually overlaps the existing nose/body. It is **not vertex-welded into the main hood/body mesh**; do not describe it as one fused body mesh.
- **Preserved:** Hood draft, rear fenders, lights, colours/material settings, lighting, cabin, fascia, other body parts, checkpoint, main/live and protected GLB. The exact shape sheet `1798806197771.jpg` remains at repository root, blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`.
- **Blender build:** Run [53144491542](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53144491542) passed the seven 2000×1440 renders, image-size checks, Blender file save, preview GLB export and preview-branch GLB save. Artifact [18403642263](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53144491542/artifacts/18403642263). Preview GLB blob: `a01d306008752619b75b2455c778b2a5f3bb4fed`.
- **Comparison:** Run [53144945484](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53144945484) passed. Saved PNG: [front fender-to-nose reference / before / after](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue-16-blue-purple-blender-car-front-nose-blend-2027-01-01/comparisons/issue16-front-nose-blend-reference-before-after.png), blob `a5bbd9a3aed8b542d91a085a5b0d4c1aa507d356`. The TOP SHAPE reference crop is rotated 180°; both model top renders are turned to match. Column labels have a separate title strip. Opened the saved comparison PNG and all seven full-resolution renders.
- **Visual review:** Side and front-three-quarter views show the front arch shoulder now extending down toward the nose rather than ending as a short separate hump. Opposite side is mirrored; front, top, rear and rear-three-quarter show no obvious missing parts or collateral shape loss. No visual gap around the visible front tyre openings was seen. This is a visual check, not a complete mesh/manifold or hidden-underside audit.
- **Not checked:** Interactive 390×844 browser viewer test on this exact GLB, physical Android GPU/touch, hidden underside contact and vertex-weld/fused-mesh status. No interactive preview URL was tested in this pass.
- **Protection:** Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No checkpoint, live site or published files changed.
- **Status:** Draft only. Not approved or published. Await user review before any further shape work.


## 1 January 2027 — Issue 16 rear angular fender arch draft

- **User-approved task:** Option A, create matching angular arch shells for the two rear fenders only. Work is on a fresh isolated preview branch: `preview/issue-16-blue-purple-blender-car-rear-fenders-angular-2027-01-01`, created from the saved front-nose draft at `524d8bc402b4895f37e4b46eff47781ba59b9fd3`.
- **Newest saved preview at this note:** branch head `3c24366023034eb0e934226123108667c64eb3c2`. The root shape reference `1798806197771.jpg` remains present and unchanged (blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`).
- **Geometry change:** Only the rear fender code in `tools/build_issue16_blender_car.py` was changed for the car. Replaced the two original rear fender groups (three boxes per side; six boxes total) with two closed angular arch shells. The shells keep the original 0.48-unit width and lateral positions; rear wheel centres remain at Y=-2.55, Z=0.83, with the original 0.76-radius tyres unchanged. Kept the existing rear pink marker blocks/material, blue body materials, lights and lighting. Existing front arches and front-nose blend remain untouched.
- **Preserved:** Hood draft, cabin, spoiler, rear lights, tyres/wheels, colours/material values, lighting, all other body parts, main/live, checkpoints and protected GLB. No front geometry was changed.
- **Blender build:** Run [53148317370](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53148317370) passed Blender install, reference download, all seven 2000×1440 renders and size checks, Blender save, preview GLB export/save and artifact upload. Render artifact [18404179180](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53148317370/artifacts/18404179180). Saved preview GLB blob: `0944f87aae187e09f8066004bc64143c8d6ec42d`.
- **Comparison PNG:** Run [53149226185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149226185) passed. Saved file: [rear fender reference / before / after PNG](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue-16-blue-purple-blender-car-rear-fenders-angular-2027-01-01/comparisons/issue16-rear-fenders-angular-reference-before-after.png), blob `be7ab349c46c28e065b65b6548e0fd52efb67445`. The first comparison crop cut off most of the rear wheel in the side row; corrected the side and rear-three-quarter crop boxes and rebuilt the PNG. Opened the final PNG and confirmed the full side rear wheel/arch is visible, labels sit in their own strips, and the TOP SHAPE reference is rotated 180° with renders turned to match.
- **Visual result:** Opened after front, front-three-quarter, both sides, rear, rear-three-quarter and top renders. Left and right rear arches match. Side and rear-three-quarter views show a stepped angular shell over each unchanged tyre; no visible tyre clipping, missing rear parts or side mismatch was seen. Front views show no obvious collateral change. The new shell reads brighter blue than the reference's dark grey arch callout because the existing rear fender blue materials were deliberately retained; colour work was outside the approved scope.
- **Phone viewer check:** At note time, phone viewer check run 53149433265 was still in progress at the screenshot step. Its GitHub job-log download returned HTTP 404 BlobNotFound once; no phone screenshots from that run were reviewed. Do not claim this viewer test passed.
- **Not checked:** Physical Android screen/GPU/touch; hidden underside contact and full mesh/manifold validation; final phone-view screenshots from the 390×844 Chromium/SwiftShader run; live interactive preview URL. The Vercel Git-linked preview setup remains unavailable due to the missing GitHub Login Connection; SSO was not changed.
- **Protection/status:** Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No merge, publication or live-site change. Rear arches are a draft only; not approved.
- **Next:** Ask the user to review the comparison PNG. Do not change this car further until the user gives the next instruction.


### Rear fender phone viewer check — result update (1 January 2027)

- Phone-size browser check [53149433265](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149433265) completed successfully. Before and after GLBs both loaded in Chromium/SwiftShader at 390×844 viewport, device scale factor 2; the canvas was 780×1688. Front, side, rear and top captures were saved for both versions. After-version orbit and zoom captures were also saved.
- Report contains no page errors, console errors, failed requests or HTTP errors. Opened the after side, rear and top captures and the before side capture. The rear arch appears on both sides in the phone side view; the rear and top views show no obvious missing parts.
- Screenshot artifact: [18404449797](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149433265/artifacts/18404449797).
- This is software-rendered Chromium, not a physical Android GPU/touch test. The earlier live log-download 404 was a log-access issue only; the workflow itself passed.


## 1 January 2027 — Issue 16 Blender draft-render workflow speed change

- **User-approved scope:** Workflow-only change on a fresh branch. Keep EEVEE at 32 samples; draft renders at 1280×922 and only selected views; final mode renders all seven views at 2000×1440. Blender caching is explicitly deferred to a separate task.
- **Branch:** `preview/issue16-blender-draft-render-speed-2027-01-01`, created from the latest rear-fender draft head `3c24366023034eb0e934226123108667c64eb3c2`.
- **Files changed:** `.github/workflows/issue16-blender-car.yml` and `tools/build_issue16_blender_car.py` only. Builder now accepts `ISSUE16_RENDER_MODE=draft|final`; draft uses 1280×922 and `ISSUE16_RENDER_VIEWS`; final ignores the view filter and renders all seven at 2000×1440. Workflow dispatch exposes draft/final and a comma-separated draft view list. Default draft views are side, opposite-side, rear, rear-three-quarter and top (appropriate to the current rear-arch draft); this list can be changed per dispatch.
- **Preserved:** EEVEE 32 samples; model geometry code and materials; main; checkpoint; protected GLB. Main was checked and remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`. No cache changes were made.
- **Test status:** Push-triggered GitHub Actions run `53150406544` started on the new branch. At the last check it was still in the Blender installation step; render output, selected-view count, final-mode behaviour and run completion are not yet verified. Do not claim the workflow change passed until this run completes and its artifacts are checked.
- **Status:** Workflow change saved; not published or merged. No car geometry edit was made. Blender caching remains deferred.


## 1 January 2027 — Draft render workflow test result (run 53150406544)

- **Result:** GitHub Actions completed successfully. Started 14:15:46 UTC and finished 14:17:25 UTC: **1 minute 39 seconds** end-to-end.
- **Comparison:** Previous full build run took about 3 minutes 7 seconds. This draft workflow run was about **1 minute 28 seconds faster** (roughly 47% shorter overall). This is an end-to-end comparison, not an isolated Blender render-time measurement.
- **Verified artifact:** `issue-16-blue-purple-blender-draft`, artifact ID `18406675227`. It contains exactly five draft images: side, opposite-side, rear, rear-three-quarter and top. Each PNG is verified as **1280×922**. Front and front-three-quarter are intentionally omitted from this rear-fender draft.
- **Visual inspection:** Opened a contact sheet of all five renders. At draft size the car, wheel arches, tyre edges and rear details are clear enough for draft review. The rear image is present as a render. This does not replace a rear reference view: when reviewing shape against references, do not guess any missing rear reference information.
- **All workflow steps passed:** Blender install, reference download, selected-view render and image-size checks, GLB export/validation, branch preview-GLB save step, artifact upload.
- **Scope:** No Blender cache added. EEVEE remains 32 samples. No car source geometry edits were made for this workflow task. No merge or publication.

## 1 January 2027 — Issue 16 bundled-pass workflow auto-trigger check

- **User request:** Confirm why the draft-render workflow auto-started on the workflow-speed branch, compare the YAML on the bundled body-shape branch, and use the same automatic push method rather than asking the user to run it manually.
- **Comparison:** The working workflow-speed commit `6f552e86d4db9336afb9fbb678a7b2d80791e734` changed both `.github/workflows/issue16-blender-car.yml` and `tools/build_issue16_blender_car.py`. Its Actions run `53150406544` records event `push`, branch `preview/issue16-blender-draft-render-speed-2027-01-01`, and no associated pull requests. Therefore the successful run does not show that a draft PR was involved or isolate which of the two changed files matched the paths filter.
- **Trigger test:** The bundled branch already matched the explicit `push.branches` entry and the workflow file was already included in `push.paths`. A harmless YAML comment was added to the workflow file and pushed in commit `fc361c6289dd50e56ab2b0843efa2c785773c133`. GitHub Actions then created run `53151882381` automatically on `preview/issue16-bundled-body-shape-pass-2027-01-01`, event `push`, starting at 14:28:35 UTC and completing successfully at 14:30:27 UTC. Run URL: https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53151882381.
- **YAML check:** GitHub accepted the workflow and ran it successfully, confirming the current YAML parses and the workflow is active. No manual dispatch or pull request was needed.
- **Scope/protection:** Only a comment was added to the workflow YAML for the trigger test. No car geometry, builder source, main branch, checkpoint, protected GLB, colours or lighting were changed by this trigger test. The existing bundled body-shape source edits remain as previously logged. No merge or publication.
- **Result:** Automatic push trigger confirmed on the intended bundled branch. The user does not need to start a manual run for this test. Review the run output/artifacts before judging the car draft.


## 1 January 2027 — Issue 16 front-fender inner-top blend preview

- **User-approved task:** Continue from `preview/issue16-bundled-body-shape-pass-2027-01-01` on a fresh preview branch. Lower the cabin-facing top edges of the front fenders into the hood line; keep rear arches, rear bumper, diffuser, taillights, wheels/tyres, lighting and colours unchanged. Correct the TOP SHAPE comparison direction and use the five-view 1280×922 push-triggered draft workflow.
- **Branch:** `preview/issue16-front-fender-hood-blend-2027-01-01`, created from bundled-pass head `e39318affc2b27d7b504a42582a98981929fe418`.
- **Builder change:** Only `front_angular_fender()` vertex generation was changed. The cabin-facing X edge of the forward fender top is lowered toward the hood's falling top line; the outer wheel-arch crown, tyre-opening contour, fender width and lateral positions remain unchanged. Rear fender function was not edited. This is a draft geometry method and awaits render inspection.
- **Render workflow:** Added the new branch to the existing push trigger. The default draft list already contains side, front, front-three-quarter, rear-three-quarter and top at 1280×922. EEVEE remains 32 samples. Blender build run [53155016090](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53155016090) was still in the Install Blender step at the time of this entry; no render result is claimed.
- **TOP comparison:** Updated the comparison workflow to rotate the horizontal TOP reference 90° counter-clockwise while keeping the model top renders rotated 180°, so the front points in the same direction. The comparison job now waits for the branch's Blender build before downloading its artifact.
- **Comparison workflow timing issue:** First comparison run [53155031858](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53155031858) failed at artifact download because the Blender run was still in progress. The workflow was changed to wait for the latest branch build run; corrected comparison run [53155079504](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53155079504) was still running at the time of this entry. The job-log download endpoint returned 404 twice for separate jobs; stop using that endpoint and rely on run/job status and artifacts.
- **Not checked:** New render images, tyre clearance in the new front shape, mirrored front-fender appearance, gaps/joins, TOP alignment in the generated PNG, phone-sized visual comparison and hidden mesh/manifold integrity.
- **Protection:** No main, checkpoint, live site or protected GLB edits. No merge or publication. Rear arch source remains unchanged. Draft is not approved.



## 1 January 2027 — Issue 16 bundled fender, cabin and lower-body pass

- **User approval:** The user approved Method A for a single bundled shape-only preview pass. This is a draft, not user-approved/published geometry.
- **Baseline:** `preview/issue16-front-fender-hood-blend-2027-01-01` at `a52bf00629ccf6d251cb6621d37a8262af8fdc31`.
- **New branch:** `preview/issue16-bundled-cabin-sills-workflow-fix-2027-01-01`.
- **Source commit:** `6da71d5e3995ba3ab139b19a07c93daa762b2e15`. Latest branch commits: preview GLB save `5aa44e7bdb215ea3f6aff3ac5e978dfcbb4811c1`; comparison PNG `0f00cbc6363c06729d165d209e34eabaf3cf26f1`.
- **Builder changes — shape only:**
  1. The inboard front-fender outer edge now follows interpolated hood-section heights across the full hood overlap, fading at both ends. The wheel-side outer crown, inner tyre-opening contour, wheel/tyre locations and rear fender function were not changed.
  2. Replaced the rectangular front-windscreen block with a tapered, two-sided glass panel (wide lower cowl, narrower roof edge). Lowered the roof canopy/raised centre and adjusted the side-window upper corners, rear glass position and roof-mounted attachment heights to keep the cabin silhouette joined.
  3. Added mirrored lower side-skirt panels between the front and rear arch feet. Ends overlap the arch bases slightly and stop short of the tyre swept areas. No rear bumper, diffuser or taillight source was edited.
- **Preserved:** Existing material and light definitions, colours, EEVEE 32 samples, 1280×922 five-view render setting, wheel/tyre dimensions, rear arches and the root reference `1798806197771.jpg` (blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`). `AI_NOTES.md` was copied unchanged to the branch root (blob `13c3304ae8d94aefc02c22f7ac1be716a96f241f`).
- **Workflow fixes:** Build workflow now fetches/rebases before the preview-GLB push and retries safely. Comparison workflow waits for the build run matching the exact push SHA, still downloads its uploaded render artifact if a separate save step reports failure, checks all five 1280×922 images, preserves the full reference sheet, and rebases before committing the PNG. TOP reference crop rotates 90° CCW; Before and After top renders remain native orientation, so all three face front-down.
- **Build:** Run [53156990664](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53156990664) passed all steps. Five renders verified as 1280×922. Preview GLB saved successfully (blob `e61f30b5056f6c5c7cc5018350d00995831be1f3`).
- **Comparison:** Run [53156990522](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53156990522) passed all steps. Artifact 18409071108 contains `issue16-cabin-sills-bundled-reference-before-after.png`, 2160×5695. The PNG was downloaded and opened; full uncropped reference sheet, printed titles, four Before/After view pairs, and the three direction-matched TOP panels are visible.
- **Visual checks performed:** Opened Side, Front, Front 3/4, Rear 3/4 and Top renders, plus the complete comparison PNG. No visible tyre clipping, missing parts, holes or mismatched sides found. The side skirt line visibly bridges the arch bases. Rear 3/4 shows no apparent rear-end change. The fender inner edge now slopes down toward the hood; the cabin has a tapered front glass silhouette and lower roof.
- **Not checked:** Physical Android GPU/touch behaviour; hidden mesh manifold/intersection integrity; a full interactive-viewer/browser test. Visual review does not prove hidden joins.
- **Protection:** Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No checkpoint, live site, colours, lighting or protected asset writes. No merge or publication.
- **Status:** Unapproved draft; waiting for the user's visual review. Do not mark approved or publish without the user's exact command `PUBLISH`.


## 1 January 2027 — Issue 16 fastback, side-window and front-wedge pass

- **User approval:** User approved Method A for one bundled, shape-only preview pass from the exact current baseline. This remains an unapproved draft; no publication or merge.
- **Baseline:** `preview/issue16-bundled-cabin-sills-workflow-fix-2027-01-01` at `0f00cbc6363c06729d165d209e34eabaf3cf26f1`.
- **New preview branch:** `preview/issue16-fastback-front-wedge-shape-pass-2027-01-01`. Initial builder commit `e6630a6e28987110d9daf362df203b99d258da34`; build workflow commit `0375703a266b5ed4cb97b8f563a5f570b080fd10`; comparison orientation/build-selector correction `a5d58643d1f2f71a0cde3d54d6a4682fb662de7d`; latest branch head after comparison PNG commit `5a9a8ca42f489adccae9a7735331990a820d9d58`.
- **Builder changes — shape only:** lowered/tapered the roof into a fastback slope, reshaped both side-window trapezoids to follow the descending roof/rear haunch line, softened the inboard front-fender/hood offset from 0.045 to 0.020 model units, and lowered/narrowed the upper nose step. The roof neon rails and hologram fittings were lowered to follow the roof. Existing wheels/tyres, arches, rear deck/bumper/diffuser/taillights, materials, colours and lighting were not edited.
- **Draft build:** Run [53158292955](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158292955) passed. All five requested views were rendered at 1280×922 and checked for file size/format. Artifact 18409671179 contains the five renders, Blender file, and exported preview GLB. Preview GLB saved successfully; blob `814bd5f2591dd94c89f9cf0be5a3c137a7382919`.
- **Comparison workflow:** Run [53158588272](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158588272) passed and uploaded artifact 18408219720. The comparison PNG was downloaded and opened at phone-size scale (2160×5695). It includes the complete uncropped reference sheet, four Before/After view pairs and TOP panels. Reference TOP rotates 90° CCW; both model TOP renders rotate 180° so all three point down.
- **Workflow correction:** The first comparison run [53158314383](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158314383) used an exact-push-SHA selector that could not find the Blender build because the comparison workflow's own file-change commit had a different SHA. The comparison workflow was corrected to select the latest Blender build on the same preview branch. The corrected run passed. The older waiting run had not yet completed at the time of this note; do not treat it as a failed run until its final status is checked.
- **Visual inspection:** Opened all five 1280×922 renders and the complete comparison PNG. Side view shows a lower rearward roof slope and changed side-window outline; front and three-quarter views show the slightly softened fender/hood transition and lowered nose step; rear three-quarter view shows no intended rear-end edit. No obvious tyre clipping or missing parts were seen. TOP direction is visibly aligned across all three panels.
- **Not checked:** Physical phone display/touch, hidden mesh intersections/manifold integrity, calibrated dimensions against the reference, and an interactive viewer. Visual review does not prove hidden joins or exact measurements.
- **Reference integrity:** Root `1798806197771.jpg` remains blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`.
- **Protection checks:** Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected GLB remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No checkpoint, live site, main, protected GLB, lighting or colours were changed. No merge or publication.
- **Status:** Draft only. Await user's visual review; do not mark approved or publish without the user's explicit command.


## 1 January 2027 — Issue 16 wide-roof / recessed-glass / front-fender cleanup

- **User request:** Continue from exact commit `bb31ca18f4155a8c60129fc8ebc49c4b9a715299` on a fresh preview branch. Keep the central roof crest at its current width or wider, flatten the visible centre ridge, recess windshield and side glass by about 0.04–0.06 units, align front fender inner-top to the hood within 0.05 units, add a BEFORE/AFTER geometry report and commit the comparison PNG to the branch.
- **Branch:** `preview/issue16-roof-glass-fender-cleanup-2027-01-01`; latest checked head `3d89dd0ddf69c81fca1dbe0f3cf8b3d3047fb05c`. Started from exact base `bb31ca18...`, not the newer GLB-only commit.
- **Geometry source checked:** The main cabin loft is object `Continuous low fastback canopy`, built by the `canopy_sections` cross-section mesh, not stacked flat boxes. The raised rear glass overlay was object `Sloped rear glass`, originally placed at roof Z +0.012. The last baseline loft station also rose from roof Z 1.55 at Y -1.88 to Z 1.59 at Y -2.38.
- **Edit 1 — roof crest/shoulders:** Widened central crest half-widths from 0.96/0.94/0.95 to 1.02/1.01/1.02 at Y 0.55/-0.20/-0.68; lifted shoulders from Z 1.55/1.55/1.54 to 1.66/1.70/1.65; smoothed the rear station transition so roof Z is 1.60 at both Y -1.88 and -2.38. Central crest/base ratio increased from 81.67% to 87.40%. Roof peak stayed Y -0.20, Z 1.90. **Note:** Kept the existing eight loft stations rather than reducing to the requested 4–5 stations; they are all printed in the geometry report. No loose overlapping cabin boxes were added.
- **Edit 2 — glass recess:** Windshield face moved 0.05 units inward along its face normal, with a thin rear surface behind it. Side glass face moved 0.05 units inward from the side frame and received a 0.015-unit BMesh face-region extrusion for pane thickness. Rear-glass surface moved 0.05 units below the canopy roof and was given a 0.015-unit BMesh extrusion. No lighting or material values were changed.
- **Edit 3 — front fender/hood:** Added the four exact hood Y stations (1.48, 2.12, 2.82, 3.42) to the front fender inner-top contour and aligned the cabin-facing layer 0.025 units above the hood edge. The outer tyre-side arch layer, wheel positions, tyre radius and splitter corners were not edited.
- **Geometry report:** Added `tools/issue16_geometry_report.py`; Actions prints overall Y length, X width, Z height, wheelbase, every cabin Y-station base/crest half-width, roof ratio/peak, hood front/rear Z, front fender vs hood deltas, tyre/arch radial clearance and X-span overlap, and X=0 mirror symmetry. Report helper selects each side by its actual mesh-vertex X centre.
- **BEFORE vs AFTER values:** Length Y 8.6500 both; width X 4.5300 both; height Z 2.0200 both; wheelbase 4.9000 both. Central crest/base ratio 81.67% -> 87.40%. Roof peak Y -0.2000, Z 1.9000 unchanged. Hood front edge Y 3.42/Z 0.94 and rear edge Y 1.48/Z 1.34 unchanged. Front-fender deltas at Y 1.48/2.12/2.82/3.42 changed 0.07592/0.01852/0.01896/0.11866 to 0.02500 at all four stations on both sides. All four tyre/arch checks reported CLEAR with radial clearance +0.03736 and X-span overlap 0.30700. Mirror check: zero mismatches above 0.035 units; maximum mirror error 0.00000.
- **Five-view build:** Final corrected build run [53192800779](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53192800779) passed all steps. Side, Front, Front 3/4, Rear 3/4 and Top renders are 1280×922. Preview GLB export and preview-branch save passed. Build artifact ID `18423226247`.
- **Comparison:** Final comparison run [53192800784](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53192800784) passed. PNG committed at `comparisons/issue16-roof-glass-fender-cleanup-reference-before-after.png`; blob `3df087d116e1038984441ab627d9fd234fa6ebef`; 2160×5695. Artifact ID `18422609354`. The full uncropped reference sheet and separate title strips are included.
- **TOP orientation:** Reference TOP crop rotates 90° CCW. Model TOP comparison pixels rotate 180° based on the projected nose/rear-wing pixel anchors: native nose y=414.5, wing y=477.6; after 180° transform, nose y=506.5 and wing y=443.4. The final comparison shows all three TOP images nose-down.
- **Visual inspection:** Opened the final Side, Front, Front 3/4, Rear 3/4 and Top 1280×922 renders, plus the complete comparison PNG. No obvious missing parts, tyre clipping or side mismatch seen. Rear bumper, diffuser, taillights and spoiler are still present. A small raised tip is still visible at the far end of the cabin in the Rear 3/4 render; its exact source is not conclusively isolated and it remains for the user's visual review. Do not mark this pass approved.
- **Protection:** Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. Build writes only the preview `src/issue16-car.glb` on this new branch. Checkpoint, live site, lighting and colours were not changed. No merge or publication.
- **Not checked:** Physical Android screen/GPU/touch; hidden mesh intersections, watertightness and manifold integrity. The user's visual approval is still pending.
- **Status:** Unapproved draft. Ask the user to review the PNG and flag whether the small far-cabin tip is the remaining ridge they meant. Do not publish or merge.


## 1 January 2027 — Issue 16 rear-cabin edge flattening preview (two targeted rounds; tip remains)

- **User request:** Start from `preview/issue16-roof-glass-fender-cleanup-2027-01-01` at `3d89dd0ddf69c81fca1dbe0f3cf8b3d3047fb05c`. Flatten/lower the upturned rear cabin edge at the final Y stations, print cabin X half-widths alongside base/shoulder/crest Z heights in the geometry report, and commit the new comparison PNG on a new preview branch.
- **New branch:** `preview/issue16-rear-cabin-edge-flatten-2027-01-01`; latest checked head `eb4d01bdf83a2ab5af41e419be4b1c34d403bfd1`.
- **Baseline:** Exact parent cleanup render/Blender scene from successful build run [53192800779](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53192800779); the comparison uses this parent, not an older Issue 16 build.
- **Round 1 — cabin loft and glass endpoints:** Lowered rear canopy stations from Y=-1.88/Zcrest=1.60 and Y=-2.38/Zcrest=1.60 to Zcrest 1.58 and 1.48, adding a smooth intermediate Y=-2.10 station at Zcrest 1.53. Lowered the rear side-window endpoint at Y=-2.28 from Z=1.56 to 1.48 and the lower return point at Y=-2.00 from Z=1.49 to 1.43. Lowered the descending C-pillar endpoint at Y=-2.34 from Z=1.59 to 1.50.
- **Round 2 — rear shoulder profile:** The first render still showed the visible tip. Lowered the two high points in the `Rear-haunch shoulder flare` profile from Z=1.80 at Y=-2.12 and Y=-2.38 to Z=1.56 and Z=1.50. Preserved the rear wheel-arch crown at Y=-2.58/Z=1.68.
- **Geometry report:** Updated `tools/issue16_geometry_report.py` and the builder metadata so every cabin station reports base/shoulder/crest X half-widths and base/shoulder/crest Z heights. BEFORE legacy saved-scene rows are enriched from their actual six mesh vertices. The Actions comparison step prints all BEFORE/AFTER station widths and heights.
- **Final cabin measurements:** At Y=-1.88, X half-widths remain base/crest 1.22/1.10; Z base/shoulder/crest changed 1.46/1.57/1.60 to 1.46/1.55/1.58. New Y=-2.10 station: X 1.26/1.16; Z 1.45/1.51/1.53. At Y=-2.38, X half-widths remain 1.30/1.18; Z changed 1.47/1.56/1.60 to 1.44/1.46/1.48.
- **Overall geometry:** Length Y 8.6500, width X 4.5300, height Z 2.0200 and wheelbase 4.9000 all unchanged.
- **Build:** Automatic five-view build [53194717416](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53194717416) passed. Side, Front, Front 3/4, Rear 3/4 and Top renders are all 1280×922. Preview GLB export and save passed. Build artifact `18422589641`; preview GLB blob `7e897ee7c3243491b0f76f504fbdc0b066e6bc35`.
- **Comparison:** Automatic comparison [53194717518](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53194717518) passed. PNG committed at `comparisons/issue16-rear-cabin-edge-flatten-reference-before-after.png`; blob `c95cb44452a5724300d1216d417ec6dc7bc84cf9`; 2160×5695. Artifact `18423187636`. Full uncropped reference sheet and five view pairs are present. TOP reference 90° CCW; model TOP pixels 180°; pixel-anchor check confirms nose down.
- **Visual review and remaining issue:** Opened all five final renders and the complete comparison PNG. The cabin roof edge and window/C-pillar endpoints are lower, and the side shoulder's two high points are reduced. **The small raised tip is still visible in Rear 3/4**, so this task is not fully resolved. The exact remaining mesh/object has not been conclusively isolated. Per the two-fix-round stop rule, no third geometry adjustment was made. Do not claim the tip is gone or mark this preview approved.
- **Protection:** Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. Checkpoint, live site, rear bumper, diffuser, taillights, lighting and colours were not changed. No merge or publication.
- **Not checked:** Physical Android display/GPU/touch; hidden mesh intersection/manifold integrity. Draft remains unapproved pending user review.
- **Next:** Before any further geometry edit, isolate the remaining visible tip's exact source mesh with a read-only per-object/rear-view inspection. Do not edit again until the user gives the next instruction.


## 1 January 2027 — Planned cube-built side-outline rebuild (approved Method C; not started)

- **User instruction:** Rebuild the Obsidian Circuit Voxel GT main body and cabin from small cubes, side outline only, on a new preview branch. Starting point requested: `preview/issue16-rear-cabin-edge-flatten-2027-01-01` at `eb4d01bdf83a2ab5af41e419be4b1c34d403bfd1`. The user approved Method C. Leave all test tools and test branches alone.
- **Scope:** Side silhouette only: overall length, total body/roof height, roofline, wheel diameter and wheel-arch fit. Use the wheelbase of 4.9 model units to set scale. User's roof-height estimate (about 2.6 units, excluding holograms) and wheel-diameter estimate (about 1.3 units) are provisional and must be checked against the newly supplied blue/purple shape sheet before editing.
- **Cube plan:** Consider a nominal 0.10-unit cube edge (about 13 cubes across a 1.3-unit wheel and 49 cubes along a 4.9-unit wheelbase). This is a provisional working grid only, not a confirmed size; confirm it against measured reference pixels and the wheelbase before building. Do not silently stretch cubes or lock dimensions from estimates.
- **Reference alignment:** Match the side reference using wheel centres and the 4.9-unit wheelbase; level the ground lines and use the same image scale for the final plain side-view comparison. Fit wheel arches to the measured wheel envelope and preserve sensible clearance.
- **Preservation:** No colour, material, lighting, small-detail, front-width, rear-detail, test-tool, main, checkpoint, live-site or protected-GLB changes. Do not run scores or validation workflows. Create a fresh preview branch from the exact requested base only after the reference is available and the scale/cube size are confirmed.
- **Review gate:** Before showing the result, render a plain side view and place it beside the reference side view at equal scale with level ground lines; inspect the comparison and report remaining differences. Then stop and wait. No approval or publication is implied.
- **Current blocker:** The blue/purple shape-sheet attachment was not available among the files mounted in this chat at the time this plan was recorded. Its exact side outline and the user's 2.6/1.3 estimates therefore remain unverified. No car files or branches have been changed.


## 1 January 2027 — Uploaded blue/purple shape sheet verified

- **Reference file:** The user uploaded the new shape sheet to `ai-notes/reference/car_shape_sheet_fixed (1).png`. Verified the exact file in the `reference/` directory on `ai-notes`; size 903,839 bytes; blob SHA `55b887d16dab87c883560f6910ce31bc7a8ffd31`.
- **Reference use:** Use LEFT SIDE and RIGHT SIDE views for length and height, and FRONT view for width. Do not convert grid squares directly into model blocks. Scale from the wheel centres and the 4.9-unit wheelbase. The antenna/hologram pieces are not part of the roof-height measurement.
- **Review scope:** The user has approved the cube-block rebuild method for the side outline only. Work stays on a new preview branch from exact base `eb4d01bdf83a2ab5af41e419be4b1c34d403bfd1`. Stop after opening and inspecting the plain side-by-side reference/model picture. No approval or publication is implied.
- **Protection:** Do not change main, checkpoint, protected GLB, lighting, colours or test tools.


## 1 January 2027 — Issue 16 cube-block side outline preview result

- **Preview branch:** `preview/issue-16-blue-purple-blender-car-side-outline-cubes-2027-01-01`, based on `eb4d01bdf83a2ab5af41e419be4b1c34d403bfd1`.
- **Build:** Blender side-only scene completed in Actions run `53205206874`; artifact `18427372381`. Added a 0.10-unit cube body and cabin, retained existing materials and studio lights, and kept the wheelbase at 4.90 units.
- **Reference dimensions:** verified uploaded sheet is 2576×1449. The final side-by-side used the LEFT SIDE view, equal wheelbase scale and a level ground datum. File created locally: `/mnt/data/issue16-test-comparison.png`.
- **Visual finding:** body length and roof height are close to the side reference, and the profile is now stepped/block-built. The 1.35-unit preview tyres look smaller than the sheet; the reference appears closer to about 1.5 units. Front-view width is estimated at about 4.20 units but was not verified with a front render.
- **Stopped:** no additional Blender/Actions run after two workflow failures. First failure: escaped token expression (HTTP 401). Second failure: composer assumed 2576×1401 rather than the actual 2576×1449. Both are recorded in `MISTAKES.md` on the preview branch.
- **Not checked:** front render/width, opposite side, full validation tools, hidden clearances and physical phone display. Comparison PNG was not committed to the branch because the automated comparison step failed; the local picture is provided in the task response.
- **Approval:** unapproved preview only. No main, checkpoint, protected GLB, rear bumper/diffuser/taillights, lighting or colour changes; no merge or publication.


## 2 January 2027 — Forest military base stage-one layout and blockout

- **User approval:** Medium-to-large forest military base; hybrid build method. Show top-down layout and plain blockout with the unchanged knight_walk.glb for scale, then stop. Later show one finished building and one forest patch before expanding the rest. Phone performance matters; report triangle count and file size at each stage. Use a new preview branch and leave main, live site, checkpoint, protected GLB and car branch untouched.
- **New branch:** preview/forest-military-base-layout-blockout-2027-01-02, created from ai-notes at base commit 54db411b4949f1d590c137ce1c183e4191565acb. The car preview branch was not changed.
- **Draft footprint:** 160 × 140 units. Inner security area about 92 × 84 units. Command building central; barracks south; garage west; support building east; landing area north-east; main gate south; woodland around the outer edge.
- **Character scale:** Loaded the user's supplied knight_walk.glb as a scene reference without editing its source file. Measured height is 1.7998 units (about 1.8). The scene copy is placed at the south entrance for scale.
- **Stage-one blockout measurements:** 7,320 map triangles including repeated tree instances; 127,085 character triangles; 134,405 total. Exported GLB size 2,371,312 bytes (about 2.37 MB). Three reusable low-poly tree shapes are instanced around the forest edge.
- **Preview outputs created locally:** forest_military_base_topdown_stage1.png (142,587 bytes) and forest_military_base_blockout_stage1.png (233,236 bytes). The GLB is forest_military_base_stage1_blockout.glb (2,371,312 bytes). These local outputs were inspected, but the binary GLB and PNGs have not been uploaded to the Git branch because the available GitHub file-write action accepts UTF-8 text only. Do not claim they are stored in the branch.
- **Checked:** Reopened the exported GLB with Trimesh; confirmed 389 scene instances, 134,405 triangles, 127,085 triangles in the character, and the exported file size. Opened both preview images. Corrected the gate-side fence gap, road approach, tree crown orientation/height, and character placement before final local export.
- **Not checked:** Blender headless build/validation, game-engine import, collisions, player navigation, full terrain intersections, phone FPS, and real device memory use. No state_summary.json exists for this map stage.
- **Approval:** Layout and blockout are unapproved. No finished building or finished forest patch has been started. Stop for user review.
- **Protection:** No changes to main, live site, checkpoint, protected GLB, or car preview branch. The original character file was not edited.


## 2 January 2027 — Forest base grid chunk 01 phone performance test

- **User approval:** Grid-based chunks that load around the player, built from a reusable kit. Build only one playable test chunk, including the hangar shell, with an on-screen FPS counter, triangle count and touch controls. User set a target of a steady 30 FPS or better on their phone and required a side-by-side style comparison before any more chunks are made.
- **New branch:** `preview/forest-grid-chunk-01-playable-2027-01-02`, created from `preview/forest-base-toon-camera-blockout-2027-01-02`. Main, live site, checkpoint, protected car GLB and the car preview branches were not changed.
- **Chunk layout:** One 48 × 48 unit tile, ID `0,0`, bounds X/Z -24 to +24. The loader searches a one-chunk radius around the player. No neighbouring chunks exist in this test, so only this one chunk can load. Player movement is clamped to its boundary.
- **Included kit parts:** Repeated wall modules, pillars, gate leaves and braces, cyan gate lights, watch tower, road and markings, arched hangar shell with 112 repeated ribs, braces, floor, shelves and lights, crates, barrels, sandbags, barriers, short utility fence, 15 reusable pine trunks/canopies/bases, and 8 rocks. The chunk uses 16 palette materials. No vehicles, extra buildings or additional chunks were added.
- **Chunk measurements:** 5,178 vertices; 8,678 map triangles; GLB 198,952 bytes; gzip asset 48,776 bytes. Reusable-kit placements: 387 geometry instances (the generator report lists each part type). Counts were checked by reopening the exported GLB with Trimesh.
- **Game knight:** Created a separate simplified copy from `knight_walk.glb`. It has 2,798 vertices and 5,083 triangles; file size 198,696 bytes (95,289 bytes gzip). It retains one skin, the 15-node skeleton and the `walk` animation. Original `knight_walk.glb` was not edited; its recorded SHA256 remains `a58c920cee7742d4d80aae98f66e684d00e63c89d71728cedec9a338ecc71851`.
- **Combined geometry budget:** 13,761 triangles for map plus game knight (13,763 when including the phone viewer's two-triangle shared floor plane). The two compressed model assets total 144,065 bytes (about 0.14 MB), not including the page or Three.js library.
- **Phone test page:** Added a mobile full-screen Three.js test with a left movement stick, right-side drag-to-look, FPS, rolling 30-second low FPS, triangle count, draw calls and loaded-chunk count. It uses toon materials, dark geometry-edge lines, soft daylight, a capped pixel ratio of 1.25 and disabled real-time shadows. Three.js 0.160.0 loads from jsDelivr, so the phone test needs an internet connection.
- **Source checks:** `node --check map/phone_test/game.js` passed. Gzip files decompressed and their GLB headers were confirmed. Reopened and measured the chunk GLB; character simplification report confirms the `walk` animation and skin are present. Original character SHA remains unchanged.
- **Visual comparison:** Created and inspected `map/previews/forest_grid_chunk_01_reference_comparison.webp`, putting the supplied reference beside the current chunk preview. The current chunk is a functional style blockout with toon palette/ink outlines, but it is visibly much simpler than the painted target image. Do not describe it as matching the target's finished visual quality.
- **Not checked:** Actual phone FPS, physical Android GPU/touch behaviour, in-browser WebGL load, animation playback on the phone, collision accuracy and memory use. The comparison screenshot is a software-rendered preview, not a screenshot from the phone app. The 30 FPS goal is not yet proven.
- **Review gate:** Stop at this one chunk. The user must open the phone test and check the rolling 30-second low FPS. Do not create more chunks until the one-chunk result meets at least 30 FPS on the user's phone and the user approves the visual result.


## 2 January 2027 — Chunk 01 phone link blocked before deployment

- **User approval:** Grid chunks confirmed. First test must include the hangar shell, on-screen live FPS and triangle counters, touch walking/look controls, and a steady 30 FPS target on the user's phone. The original knight file must remain unchanged; show the first chunk next to the supplied style reference and stop before adding any more chunks.
- **Branch:** `preview/forest-grid-chunk-01-playable-2027-01-02`. All edits remain on this isolated preview branch. Main, live site and car branches were not edited.
- **Current source files:** `map/phone_test/index.html`, `map/phone_test/game.js`, `map/phone_test/manifest.json`, `map/phone_test/README.md`, and `map/FOREST_GRID_CHUNK_01.json`. Player spawn was moved onto the road facing the gate; the default camera now looks towards the gate, watch tower and hangar.
- **Local assets measured:** Chunk GLB: 8,678 triangles, 5,178 vertices, 198,952 bytes raw / 48,776 bytes gzip. Compact knight GLB: 5,083 triangles, 2,798 vertices, 198,696 bytes raw / 95,289 bytes gzip. Combined models: 13,761 triangles; compressed assets total 144,065 bytes. Both gzip assets decompressed correctly and each GLB magic/header was checked. `node --check map/phone_test/game.js` passed locally.
- **Original character protection:** Original `knight_walk.glb` was not edited (SHA256 `a58c920cee7742d4d80aae98f66e684d00e63c89d71728cedec9a338ecc71851`). The separate 5,083-triangle copy retains a skin, 15-node skeleton and `walk` animation.
- **Visual review:** Side-by-side comparison is saved locally as `/mnt/data/forest_grid_chunk_01_reference_comparison_mobile.webp`. It has been opened and inspected. The first chunk is still a simple toon-style blockout and is not yet as richly painted or detailed as the supplied target.
- **Deployment blocker:** The chunk GLB and compact knight GLB exist locally but have not been uploaded to the GitHub preview branch. The GitHub text-file action cannot upload binary files; the alternative blob route needs the full base64 content and was not completed. A working online page therefore has **not** been deployed and no phone URL exists yet. Do not give the user a made-up URL or describe the page as working.
- **Phone test status:** No physical phone test has taken place. Actual FPS, touch behaviour, browser WebGL load, animation playback, collisions and memory use remain unverified. The 30 FPS goal is not proven.
- **Review gate:** Do not create more chunks. The next technical step is to solve binary asset hosting/upload, then deploy the phone test and verify the live page can load both models. The user must test the rolling 30-second low FPS and approve the visual result before any expansion.


## 2 January 2027 — Hero knight Blender build preview

- **New branch:** preview/hero-knight-blender-2027-01-02, created directly from preview/forest-grid-chunk-01-playable-2027-01-02 at f4a374ec713302ff6e325c4cb507dea75d4ee056.
- **Added:** tools/build_hero_knight.py and .github/workflows/hero-knight-blender.yml, using the exact contents supplied by the user. No existing script, workflow, car asset, guard tower branch or main-branch file was changed.
- **Build target:** Export build-output/hero_knight.glb; report object and triangle counts; render front, back, side and three-quarter PNG previews; save artifact hero-knight-build and copy previews into previews/hero-knight/.
- **Checks:** Source/workflow have been committed and pushed. GitHub Actions build, export, render, artifact upload and visual comparison are pending; no pass or visual match is claimed yet.
- **Approval:** This is an unapproved preview. Do not merge, publish or change the knight further without user review.


### Hero knight build result — 2 January 2027

- **Actions:** Run #1 (53231440021) failed in the build/export/render step after the GLB export, during the first Cycles preview render.
- **Successful output:** 112 mesh objects; 5,542 triangles (below the 8,000 limit); exported GLB 466,584 bytes.
- **Failure:** Blender reported "Build without OpenImageDenoiser". RENDER_RESULT=FAILED; no preview PNGs were produced.
- **Artifact:** hero-knight-build was not uploaded because the artifact step was skipped. No preview images were saved to the branch.
- **Visual review:** Not possible; there are no renders to inspect, and the original knight reference sheet is still only attached to its earlier conversation, not present on this branch. No visual match is claimed.
- **Next:** Stop here. No script or workflow edits were made after the failed run; wait for a separately authorised fix.


## 2 January 2027 — Hero knight preview render fix and build result

- **Code change:** In tools/build_hero_knight.py, changed only scene.cycles.use_denoising from True to False. No other script line or workflow file was changed for this fix.
- **Commit:** 9fa272b13b21d1ff1181828a75ab20bdf83d9c60.
- **Actions:** Hero knight Blender build run #2 (53231723090) passed. Blender install, build/export/render, artifact upload and preview-save steps all completed successfully.
- **Build output:** OBJECT_COUNT=112; FINAL_TRIANGLE_COUNT=5542; GLB_BYTES=466584; RENDER_RESULT=OK.
- **Artifact:** hero-knight-build exists (3,942,476 bytes uploaded artifact archive).
- **Preview files:** Confirmed all four files are saved on this branch under previews/hero-knight/: preview_front.png, preview_back.png, preview_side.png and preview_threeq.png.
- **Protection:** No changes to main, the guard tower branch, the car project or approved assets. The one-line render fix is the only source change in this task.
- **Status:** Unapproved preview; no merge or publication.


## 2 January 2027 — Hero knight v2 build setup

- **New branch:** `preview/hero-knight-v2-2027-01-02`, created from `preview/hero-knight-blender-2027-01-02`. The v1 knight branch remains unchanged.
- **Added exactly as supplied:** `tools/build_hero_knight_v2.py` and `.github/workflows/hero-knight-v2-blender.yml`. No edits were made to either file after adding them.
- **Workflow:** Push-triggered Blender build, GLB export, four preview renders, artifact upload and preview-save step. Artifact name: `hero-knight-v2-build`.
- **Checks:** The workflow has been pushed and its Actions run is pending/being monitored. Build counts, render result, artifact and preview files are not yet verified.
- **Protection:** No changes to main, the v1 knight branch, forest guard tower branch, old car project or approved assets.
- **Status:** Unapproved v2 preview. No second fix or script/workflow edit is authorised.


## 2 January 2027 — Hero knight v2 Blender build result

- **Branch:** `preview/hero-knight-v2-2027-01-02`.
- **Actions:** Hero knight v2 Blender build run #2 (`53234362150`) completed successfully. Blender build/export/render, artifact upload and preview-save steps all passed.
- **Build output:** `OBJECT_COUNT=118`; `FINAL_TRIANGLE_COUNT=5548`; `GLB_BYTES=481944`; `RENDER_RESULT=OK`.
- **Artifact:** `hero-knight-v2-build` uploaded successfully (artifact ID `18440346104`).
- **Preview files:** Confirmed all four PNGs exist on this branch under `previews/hero-knight-v2/`: `preview_front.png`, `preview_back.png`, `preview_side.png` and `preview_threeq.png`.
- **Protection:** The v2 workflow preview-save race fix was the only authorised change for this run; the v2 build script was not changed. No changes to main, v1 knight, guard tower, car project or approved assets.
- **Status:** Successful, unapproved v2 preview. No merge or publication; visual review against the supplied reference remains outstanding.


## 2 January 2027 — Hero knight v3 build setup

- **New branch:** `preview/hero-knight-v3-2027-01-02`, created from the completed v2 branch at `bb64cf8584b3feaac69f298a26987068b67fc170`. The v2, v1, guard tower and car branches remain separate and unchanged.
- **Script:** Copied `tools/build_hero_knight_v2.py` to `tools/build_hero_knight_v3.py`. Applied only the four requested edits: output GLB name, collection name, exact shield block replacement and exact cape block replacement. All four old blocks were found exactly once before replacement.
- **Workflow:** Added `.github/workflows/hero-knight-v3-blender.yml` with the supplied workflow content, including NumPy installation and fetch/rebase before the preview push.
- **Commit plan:** Script, workflow and this progress entry are being committed together so the branch push starts one build run.
- **Checks:** Exact text replacements were verified before writing. Blender build, triangle count, render result, artifact and four preview PNGs remain pending the Actions run.
- **Status:** Unapproved v3 preview. No merge or publication.

### Hero knight v3 Blender build result — 2 January 2027

- **Branch:** `preview/hero-knight-v3-2027-01-02`.
- **Actions:** Hero knight v3 Blender build run #1 (`53235224214`) completed successfully. Blender install, build/export/render, artifact upload and preview-save steps all passed.
- **Build output:** OBJECT_COUNT=117; FINAL_TRIANGLE_COUNT=5504; GLB_BYTES=477980; RENDER_RESULT=OK.
- **Preview files:** Confirmed all four PNGs exist on this branch under `previews/hero-knight-v3/`: `preview_front.png`, `preview_back.png`, `preview_side.png` and `preview_threeq.png`.
- **Artifact:** `hero-knight-v3-build` (ID `18440435895`).
- **Status:** Successful, unapproved v3 preview. Visual review against the supplied reference remains outstanding; no merge or publication.


## 2 January 2027 — Hero knight v5

- v5 knight: 8k cap removed; split into small modules (v5_lib, v5_helpers, v5_body1-3, v5_gear); smooth 3-seg bevels, dome helmet/pauldrons, wavy cape, curved kite shield, fingers, detailed sword.


## 2 January 2027 — Hero knight v6 edits

- Created `preview/hero-knight-v6-2027-01-02` from the latest `preview/hero-knight-v5-2027-01-02` head.
- Applied the exact E1–E5 edits to the V5 modules and build script; every old block matched exactly once.
- Committed all source edits and this progress entry together in one commit. No workflow created; build and render checks remain pending.
- Status: Unapproved v6 preview. All other branches remain unchanged.


## 2 January 2027 — Hero knight v6 build

- v6 knight fast review build: darker leather/wood/steel, cyan glow, shaped tabard border, fixed lower shield rivets, cape lining hem, flatter pauldron domes; render 24 samples 600x750 for speed.

## 2 January 2027 — Hero knight v8 rebuild start

- Created `preview/hero-knight-v8-2027-01-02` from `preview/hero-knight-v6-2027-01-02`.
- Added the exact supplied `tools/v8_lib.py` and `tools/v8_mesh.py` starter modules.
- No build workflow or render has been run yet; V8 remains an unapproved work-in-progress preview.
- No changes to main, car, guard tower, or hero knight v1–v6 branches.

- Added exact `tools/v8_shape.py` as Box 2 of the V8 rebuild. No build or render run yet.
- Added exact `tools/v8_legs.py` as Box 3 of the V8 rebuild. No build or render run yet.
- Added exact `tools/v8_waist.py` as Box 4 of the V8 rebuild. No build or render run yet.
- Added exact `tools/v8_torso.py` as Box 5 of the V8 rebuild. No build or render run yet.
- Added exact `tools/v8_helmet.py` as Box 6 of the V8 rebuild. No build or render run yet.

- Added exact `tools/v8_arms.py` and `tools/v8_gear.py` as the two missing Box 6 files. No build or render run yet.

- v8 knight big rebuild: lofted shaped torso/legs/waist, sculpted rounded helmet with crest/brow/T-visor, layered dome pauldrons, curved kite shield with thick rim, wavy cape + hem, detailed sword; fast review render 24 samples 600x750, 5 views incl. closeup.


## 2 January 2027 — Hero knight v10 rebuild start

- Created `preview/hero-knight-v10-2027-01-02` from the latest V8 branch head. Added the exact supplied `tools/v10_lib.py` and `tools/v10_mesh.py` modules. V10 is an unapproved rebuild preview; no build or render has been run yet.


- Added exact `tools/v10_helmet.py` and `tools/v10_waist.py` as Box 2 of the V10 rebuild. No build or render has been run yet.

- Added exact `tools/v10_torso.py` and `tools/v10_legs.py` as Box 3 of the V10 rebuild. No build or render has been run yet.

- Added exact `tools/v10_arms.py` as Box 4 of the V10 rebuild. No build or render has been run yet.

- Added exact `tools/v10_gear.py` as Box 5 of the V10 rebuild. No build or render has been run yet.


- Added exact tools/build_hero_knight_v10.py and .github/workflows/hero-knight-v10-blender.yml as Box 6 of the V10 rebuild. v10 knight full rebuild: rounded lofted helmet with crest/brow/T-visor, rounded lofted torso/legs/forearms, sculpted layered dome pauldrons, curved kite shield with thick rim and boss gem, wavy cape with separate hem, detailed sword; workflow adds concurrency + fetch-depth 0 + push retry to prevent preview-save race; render 32 samples 600x750, 5 views. Build and render checks are pending the Actions run; V10 remains an unapproved preview.

## 2 January 2027 — Hero knight v10 build result

- GitHub Actions run #1 (53313332010) completed successfully. Blender build/export, five renders, artifact upload, and preview save to the V10 branch all passed.
- Verified build output: OBJECT_COUNT=239; FINAL_TRIANGLE_COUNT=44692; GLB_BYTES=2374124; RENDER_RESULT=OK.
- Confirmed all five PNG previews exist on this branch under `previews/hero-knight-v10/`: `preview_front.png`, `preview_back.png`, `preview_side.png`, `preview_threeq.png`, and `preview_closeup.png`.
- Build artifact: `hero-knight-v10-build` (artifact ID 18471697017).
- V10 remains an unapproved preview; visual review against the supplied reference is still outstanding.


## 2 January 2027 — Hero knight v11 rebuild start

- Created `preview/hero-knight-v11-2027-01-02` from V10 commit `eb5b4a08cac1664b6ae6ae91e19beda207e408c4`.
- Added exact `tools/v11_lib.py` in Box 1 and exact `tools/v11_mesh.py`, `tools/v11_helmet.py`, and `tools/v11_waist.py` in Box 2. All four V11 source files are committed together with this progress update. Build and render checks remain pending.
- V11 is an unapproved preview. Main, car, guard tower and V1–V10 branches remain unchanged.

## 2 January 2027 — Hero knight V11 rebuild progress

- Added exact `tools/v11_torso.py`, `tools/v11_legs.py`, and `tools/v11_arms.py` as Box 3 of the V11 rebuild.
- Updated this progress record in the same commit as the three source files.
- Build and render checks remain pending; V11 is still an unapproved preview.
- No changes to main, car, guard tower, or V1–V10 branches.

- v11 knight rebuild: satin steel, lower sloped pauldrons so head/neck show, sculpted multi-ridge helmet with brow/nasal/cheeks and narrow T-visor, V-shaped chest plates, longer shaped tabard, curved kite shield, cape outer + slim hem, pack and rune sword; fast 32-sample 600x750 render.


## 2 January 2027 — Hero knight V11 build result

- GitHub Actions run #1 (53316337888) completed with failure during the Blender build step.
- Cause: `tools/v11_gear.py` calls `prism(...)` for the blade, but `prism` is not imported in that file. Blender stopped with `NameError: name 'prism' is not defined`.
- No `OBJECT_COUNT=`, `FINAL_TRIANGLE_COUNT=`, `GLB_BYTES=`, or `RENDER_RESULT=` output was produced. GLB export and renders did not complete.
- Confirmed `previews/hero-knight-v11/` does not exist on the branch; none of the five PNG previews were saved.
- V11 remains an unapproved preview. The build failure is recorded; no source files were changed as part of this check.
v11 gear import fix: added prism; previous run failed NameError prism

v11 workflow switched to cached official Blender 4.2.0 tarball; apt Blender install was too slow/hung; avoids python3-numpy issue.


## 2 January 2027 — Hero knight V11 Blender build result

- **Branch:** `preview/hero-knight-v11-2027-01-02`; GitHub Actions run #3 (`53318884647`) completed successfully on source commit `577d9054fb2ed8912e3e08552509537ea917ee14`.
- **Build result:** `OBJECT_COUNT=238`; `FINAL_TRIANGLE_COUNT=44808`; `GLB_BYTES=1904332`; `RENDER_RESULT=OK`.
- **Workflow checks:** Cached official Blender setup, build/export/render, artifact upload, and preview-save steps all completed successfully.
- **Artifact:** `hero-knight-v11-build`, artifact ID `18474061902`; uploaded archive size 4,185,923 bytes.
- **Preview files:** Confirmed all five PNGs exist on this branch under `previews/hero-knight-v11/`: `preview_front.png`, `preview_back.png`, `preview_side.png`, `preview_threeq.png`, and `preview_closeup.png`.
- **Visual review:** Renders were generated and saved, but have not yet been opened and visually inspected against the supplied reference. V11 remains an unapproved preview.
- **Protection:** Only this progress record was updated after the successful run. No changes to main, car, guard tower, or V1–V10 branches.


## 2 January 2027 — Hero knight V12 rebuild start

- Created `preview/hero-knight-v12-2027-01-02` from `preview/hero-knight-v11-2027-01-02` at commit `cc84352d67e14d7ad508639bd934530f2e189c8c`.
- Applied the exact requested material/output/collection replacements in `tools/v11_lib.py` and overwrote `tools/v11_helmet.py` and `tools/v11_waist.py` with the exact supplied contents.
- v12 knight: darker weathered steel/wood/leather, deeper cyan glow, higher neck/head, narrow slanted visor slits + nasal ridge, angular layered pauldrons, stronger V chest + diamond trim, longer pointed tabard + bigger tassets, calf-length cape, larger pack, bigger rune sword, thicker shield rim + dark inner border.
- This is an unapproved V12 preview. Build/render checks have not yet been run. No changes to main, car, guard tower, or V1–V11 branches.


v12 knight box 2: stronger V chest + diamond corner trim, raised gorget, 4-layer sloped angular pauldrons with top plate and 3 rivets, elbow points, forearm ridge, shield thicker rim + dark inner border + 6 rivets, cape to mid-calf, bigger pack, bigger rune sword with pommel cap.


v12 knight workflow: cached Blender 4.2.0, reuses build_hero_knight_v11.py; 32 samples 600x750; previews saved to previews/hero-knight-v12/


## 2 January 2027 — Hero knight V12 Blender build result

- **Branch:** `preview/hero-knight-v12-2027-01-02`; GitHub Actions run #1 (`53324582701`) completed successfully on source commit `76afa8e197d442228f67fcfb5ee2008e239bfc66`.
- **Build result:** `OBJECT_COUNT=268`; `FINAL_TRIANGLE_COUNT=47560`; `GLB_BYTES=2062836`; `RENDER_RESULT=OK`.
- **Workflow checks:** Blender setup, build/export/render, artifact upload, and preview-save steps all completed successfully.
- **Artifact:** `hero-knight-v12-build`, artifact ID `18477025453` (archive size 4,250,250 bytes).
- **Preview files:** Confirmed all five PNGs exist on this branch under `previews/hero-knight-v12/`: `preview_front.png`, `preview_back.png`, `preview_side.png`, `preview_threeq.png`, and `preview_closeup.png`.
- **Visual review:** Previews were generated and saved but have not yet been opened and visually inspected against the supplied reference. V12 remains an unapproved preview.
- **Protection:** No changes to main, car, guard tower, or V1–V11 branches.


v13 knight smooth rebuild: SubSurf curved shells (no Weighted Normal on curves), soft_box rounded plates, curved grid shield_mesh; helmet/chest/legs/arms rebuilt smooth.

v13 knight box 2: smooth SubSurf dome helmet, rounded soft_box brow/cheeks/chin/back, single clean crest; smooth SubSurf torso and chest, rounded pec/rib/collar plates, removed bolt-on core studs, rounder core frame.

v14 knight: SubD quad cages + bmesh panel details (inset/recess) + procedural Noise roughness/bump PBR materials; curved shells; free Blender/GitHub workflow.

v14 knight box 2: SubD 2-level smooth dome helmet with curved crest and soft brow/cheeks/ear discs; SubD 2-level torso + ab bands + bmesh recessed pec/rib panels + diamond core; procedural grunge PBR.

v14 knight box 3: SubD curved pauldron shells + bmesh panelled layers, SubD forearm/upper arm, convex grid kite shield with rim/border/wood, SubD legs/knees/boots, SubD waist + shaped tabard and tassets.


v14 knight box 4: SubD wavy cape + slim hem, SubD pack/flap/straps, SubD rune sword with curved blade, wide guard/gems/pommel; v14 build script imports v14_* modules; cached Blender 4.2.0 workflow, 32 samples 600x750, 5 views.


## 2 January 2027 — Hero knight V14 Box 4 and first build result

- **Branch:** `preview/hero-knight-v14-2027-01-02`.
- **Commit:** `6c2a904ece34370f77b9b0ad632693b4ba479afe` added the exact supplied `tools/v14_gear.py`, `tools/build_hero_knight_v14.py`, and `.github/workflows/hero-knight-v14-blender.yml`, plus the requested Box 4 progress line, in one commit.
- **Actions:** Hero knight v14 Blender build run #1 (`53327521598`) completed with failure. The workflow reached the Blender download step, but the download URL returned HTTP 403. Blender setup stopped; the build/export/render, artifact upload and preview creation steps were skipped.
- **Build result:** No object count, triangle count, GLB size, render result, artifact or preview images were produced. No V14 render has been visually inspected.
- **Status:** V14 source setup is committed, but the build is blocked by the Blender download response. No download-method or source-code change has been made after this failed run. V14 remains unapproved.
- **Protection:** No changes to main, car, guard tower, or V1–V13.


download.blender.org returned 403 on hosted runner; fixed by fallback loop across official Blender mirrors (OCF, dotsrc, NLUUG, download.blender.org).


## 2 January 2027 — Hero knight V14 Blender build result

- **Branch:** `preview/hero-knight-v14-2027-01-02`.
- **Actions:** Hero knight V14 Blender build run #2 (`53327788067`) completed successfully. Blender download/setup, build/export/render, artifact upload and preview-save steps all passed.
- **Build result:** `OBJECT_COUNT=244`; `FINAL_TRIANGLE_COUNT=160680`; `GLB_BYTES=2438660`; `RENDER_RESULT=OK`.
- **Artifact:** `hero-knight-v14-build`, artifact ID `18478495185` (archive size 4,782,234 bytes).
- **Preview files:** Confirmed all five PNGs exist on this branch under `previews/hero-knight-v14/`: `preview_front.png`, `preview_back.png`, `preview_side.png`, `preview_threeq.png`, and `preview_closeup.png`.
- **Visual review:** Previews were generated and saved but have not yet been opened and visually inspected against the supplied reference. V14 remains an unapproved preview.
- **Protection:** Only this progress record was updated after the successful run. No changes to main, car, guard tower, or V1–V13.


v15 knight: dark satin steel grunge roughness only; crisp plates shade-smooth + bevel harden normals + weighted normal; SubD only on curved shells; curved fan shield helper; 70/20/10 cleanup.

v15 box 2: smooth dome helmet + proud curved crest + V-brow + narrow cyan eye slits; smooth torso + crisp V-pec plates with rims + V ridge + diamond core frame, cleaned studs.

Tripo knight experiment: branch + inspect script + cached workflow ready; GLB to be uploaded by user via GitHub web (12,128,448 bytes, SHA256 716fe6f980ec49a359a648d4a55fa3b5065c6cd396105f3f8da101053aa53cd9) at experiment/tripo-knight/knight_warrior.glb; upload commit triggers workflow.
Tripo knight inspect: GLB is at branch root knight warrior 3d model.glb; script path fixed; rerun triggered.
Tripo knight inspect: GLB at branch root; script path fixed; rerun triggered.
v16 Tripo colour pass upgraded: procedural PBR (noise roughness + bump + edge wear via Layer Weight), compositor Fog Glow bloom, tinted studio lights, glow zones (chest core, eyes, shield boss, sword, buckle) per-face + inserts, decimate ~45k with cleared custom normals + smooth shading, Standard view + exposure -0.4, denoise ON.
v17 Tripo colour cleanup: tighter per-face colour bounds for helmet, arms, shield and cape; smooth emissive chest-core, shield-boss and visor inserts; V16 procedural PBR, lighting and Fog Glow retained.

v18 Tripo colour pass: normal-aware assign_name (fixed cape corners, helmet back, shield back, left arm, tabard & buckle), raycast-snapped glow inserts (chest core, twin angled eyes, shield boss), logged mesh bounds & ray hits.
