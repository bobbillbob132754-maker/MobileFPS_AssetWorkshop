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


## 31 December 2026 — Hood scoop refit (approved dimensions; preview only)

- **User approval:** Lid 9 wide × 9 long; ribbed base 11 wide × 12 long; both centred about 2 blocks ahead of the front-wheel centre. Keep the existing height, three lights, colour and lighting. Move the neck/supports to match. No holes, floating blocks or overlaps.
- **Starting point:** `preview/hood-scoop-refit-2026-12-31`, created from `preview/daylight-graphite-wheel-bumper-bloom-2026-12-31`. Source model Version 1.5, original model SHA `fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8`; viewer inherited unchanged from the user-selected branch.
- **Changed:** Hood scoop assembly only, by replacing 7 existing voxel tokens in material groups `a` and `g`. Lid top plate is now x=18–26, y=25, z=73–81 (9×9×1). Base envelope is x=17–27, z=72–83 (11×12); base levels remain y=21–24. Side rails/neck supports were narrowed/repositioned; rear/front support rails were narrowed to sit between the outer rails. The front edge stays at z=83, preserving the three-light face position.
- **Grid-centre note:** The 9-long lid centres at viewer z=77.5 exactly (front wheel centre z=75.5, +2). A 12-long base uses whole-block coordinates and centres at z=78, half a block forward of the exact 77.5 target; this is the nearest placement that keeps its front edge aligned. The visual target was approximate, not a fractional voxel.
- **Preserved:** y/heights, all three front lights and their material tokens, all material definitions, viewer source/lighting/bloom, grid and mirror settings. No wheel, body, hood circuits or other car parts were intentionally changed.
- **Source audit:** 1,125 stored voxels before → 1,125 after; per-part counts unchanged: a464,b17,c86,d82,e5,f97,g70,h243,i38,j23. 1,111 stored tokens are mirrored, giving 2,236 placements. Malformed tokens 0; out-of-bounds tokens 0. No new occupied-cell overlaps; the existing 14 armour/glass overlap cells are unchanged. A 6-neighbour hood-region check found no isolated newly added cells after extending the side rails to connect the rear lower support.
- **Comparison method:** Exact source-coordinate and occupancy comparison against the selected Version 1.5 baseline. Geometry is a draft until the matched reference views and interactive preview are inspected.
- **Not yet checked:** Rendered before/after screenshots, front-corner perspective match, whole-car visual regression, browser console/network, orbit/zoom on the exact deployment, and physical Android display/touch. Do not describe this candidate as visually verified yet.
- **Publication:** New preview branch only. Main/live, saved checkpoint, selected starting branch, and protected GLB remain unchanged. Not published.
- **Next:** Build a phone-friendly reference/before/after comparison and verify the isolated preview.

### Hood scoop preview deployment and comparison link — 31 December 2026

- **Deployment:** READY isolated Vercel deployment `dpl_Bjub58AJkvXoR7ae6fzmYuvFYKnF` at `https://obsidian-circuit-voxel-gt-preview-73wu0pa29-new-project-d9d8.vercel.app`. Deployment target is null; no production alias was assigned.
- **Review page:** `/hood-scoop-comparison.html` includes the registered five-view image (use its LEFT SIDE panel), registered front three-quarter image, and interactive before/after 3D viewers. Share URL: `https://obsidian-circuit-voxel-gt-preview-73wu0pa29-new-project-d9d8.vercel.app/hood-scoop-comparison.html?_vercel_share=inWE2QYPHuMRwfjYmmHsBEG0dsFj39Ov`; link expires 1 January 2027 at 12:08 UTC.
- **Exact source served:** After model endpoint and before model endpoint both returned HTTP 200 and byte-for-byte match their corresponding GitHub files. Viewer root, comparison page and both reference image endpoints returned HTTP 200.
- **Still pending:** Actual WebGL screenshot review and orbit/zoom check of this exact deployment; whole-car rendered visual comparison; physical Android display/touch. Do not treat HTTP 200 or the source geometry audit as visual approval.
- **Status:** Available for user review, preview only, not published.


## 31 December 2026 — Fine-grid hood scoop experiment

- Started from exact commit `d277e95493e9c4db5ef268fb377aad2b557914f8`, on new branch `preview/hood-scoop-fine-grid-2026-12-31`. This is the refit source, not the short-base branch.
- Saved refit model dimensions: base 11 wide ×12 long ×4 high; lid 9×9. The earlier 13-wide figure was from an older/broader measurement and is not correct for this base.
- Moved only 3 group-a and 7 group-g scoop cuboids into a separate 2/3-size grid. Model SHA `bb8212d970b32d970cf0d865e77b715879c5c2e6`. Materials, existing lights and other coarse voxel groups were preserved.
- Added separate fine-grid rendering and side/front/top focus options to `web-viewer/index.html` (SHA `3654efa11398dd33951eb7b8bb46a1cf4cc237bf`). Added current/experiment/reference comparison page and free screenshot workflow.
- GitHub Actions screenshot run `52983999997` succeeded. Side, front, top and whole-car images were saved at 720×480; opened and compared with the registered reference crops. The whole-car before/after screenshots show no obvious unrelated change; browser check recorded no console/network errors.
- Direct-source Vercel preview `dpl_8iBb4bVahstQTy7xddv8iEpBmXLF` reached READY. The page, model and image endpoints returned HTTP 200. Share link (temporary): `https://obsidian-circuit-voxel-gt-preview-tj1fhy91t-new-project-d9d8.vercel.app/hood-scoop-comparison.html?_vercel_share=EZnSCSUUhJSrHHrOXqaxoKY3fzqhIAjH`.
- Remaining visual issues: side face still looks flatter/boxier than the reference; faint fine-grid seams appear in top view. This pass is a fine-grid conversion, not a complete contour redesign. User review/approval is pending.
- Physical Android display, GPU, pinch and touch were not tested. Preview only; not published. Main/live, checkpoint and protected GLB remain unchanged.


## 31 December 2026 — Hood scoop layered rebuild draft

- **Branch:** `preview/hood-scoop-layer-rebuild-2026-12-31` (preview only).
- **User approval:** User approved the separate-layer rebuild approach and then explicitly asked to build the scoop on this branch. This is a draft, not approved for publication.
- **Changed:** Replaced the previous fine-grid subdivision with a new layered assembly: a four-block-high lower base, outer ribs, narrow neck, wider overhanging cap, stepped rear edge, and separate plus-shaped front lights. Removed only the old coarse light bars in the scoop area. Added a clean orthographic viewer mode for straight-on scoop captures, with fog and floor hidden.
- **Model checks:** JSON parses. Fine-grid boxes are positive-sized. The rebuild uses 28 fine-grid boxes across armour, metal and emissive groups. The rest of the coarse model token data and material definitions were retained except for the three old scoop light-bar token locations removed from groups a/c/d.
- **Not checked:** New screenshots have not yet been generated or opened. The GitHub Actions workflow did not return a run for the latest commit when checked. No whole-car screenshot regression, no live browser inspection, and no physical phone test have been completed. The exact silhouette, joins, floating/gaps and front-light appearance are therefore not visually verified.
- **Preview deployment:** Not yet created; no tappable preview URL is available yet.
- **Protected items:** No main/live/checkpoint/GLB files were changed.
- **Next:** Generate and inspect fresh straight-on before/after side, front and top images, then verify a separate interactive preview deployment before sharing it.


## 31 December 2026 — Hood scoop straight-on comparison capture

- **Starting model:** commit `12243eda4cb04162eb11e6342f9623ee390c9918`. The current preview branch model JSON blob remains exactly `98fa78522e7e901638416d07ef4005c6c8b746ff`, identical to the starting commit; this task did not change car geometry.
- **Capture fix:** The first comparison images had an overly wide crop and a bright sky behind the model. Clean capture mode now hides the sky and bloom, uses a 720×405 viewport, and applies closer orthographic framing for side/front views.
- **Verification:** GitHub Actions run [53002132874](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53002132874) passed. Side/front/top and whole-car images were saved; browser-check.json records no page/console/request errors for the captures. The side/front and whole-car pictures were opened and visually inspected.
- **Visual findings:** Cap length is 13.5 fine-grid units; ribbed base length is 12. Their front edges align, so the base does not protrude in front; the cap extends farther at the rear. The cap overhangs a narrower neck. The rear step is present but shallow. Three plus-shaped lights are visible in the front view. No obvious gap or floating block is visible at the hood join in these two projections; hidden contact surfaces are not proven gap-free. Whole-car comparison shows no visible change outside the scoop.
- **Limits:** Orthographic pictures are software-rendered Chromium/SwiftShader captures, not a physical Android screen test. The two projections cannot prove hidden underside contact. User has not approved the scoop.
- **Preview:** Existing interactive preview from commit 12243 remains the geometry review link; screenshot-only viewer adjustments are saved on this branch. Not published.


## 31 December 2026 — Hood scoop rebuild correction after user phone review

- **User report:** The prior saved scoop was broken: cap/neck only covered half the ribbed base, leaving the other half open; three lights appeared as small dots inside the base with another glow under the cap; the cap had no clear stepped rear edge. The user explicitly requested rebuilding around the real old base/front coordinates.
- **Branch:** `preview/hood-scoop-centred-front-rebuild-2026-12-31`, isolated preview only. The fix starts from the prior documented capture branch state; it does not overwrite main, live, checkpoint or the protected GLB.
- **Initial coordinate assumption later corrected:** The first pass mistakenly used the older 12-block refit base. The user-approved short-base branch is the correct source; see the final correction below.
- **Coordinate correction:** Fine-grid scale is 2/3 of the original voxel unit. Correct origins are X 33.75, Y 15.75, Z 75, with mirror plane X 67.5 and half-plane X 33.75. The previous originY=0 and mirror clip at34.5 were wrong.
- **Rebuild:** FineGrid v1.6 uses a full-width closed base (floor, roof, both side walls and end walls), centred neck, cap, two raised rear steps, and three separate plus lights on the actual high-Z front face. The base maps exactly to X 17–28, Y 21–25, Z 72–84; the cap is centred over the neck and the base extends one block farther forward than the cap. Rear steps were raised to one block each for clearer side visibility. Centre plus vertical stroke was strengthened slightly.
- **Preservation:** Coarse `vox` geometry, materials and part names were compared with the source and are identical. Only the fineGrid assembly and viewer fine-grid mirror/capture handling changed. Whole-car before/after images showed no visible changes outside the scoop.
- **Browser verification:** [GitHub Actions run 53005673191](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53005673191) completed successfully. Side/front/top/whole-car captures saved; `browser-check.json` recorded no page/console/request errors and orbit/zoom captures were produced. The latest side, front, top and whole-car images were opened and inspected. All three front lights now read as separate plus shapes; the cap steps are visible; no open half or floating block is visible in the captured views.
- **Preview:** READY isolated deployment `dpl_hmrTKG5S3TuVRCa2yWu6nBTwVfE5` at https://obsidian-circuit-hood-scoop-rebuild-43mms7lnm-new-project-d9d8.vercel.app/ . No production alias. Not approved or published.
- **Not checked:** Physical Android GPU/touch behaviour and fully hidden underside contacts cannot be proved by these orthographic screenshots. Treat this as an unapproved draft pending user phone review.


## 31 December 2026 — Final correction to the approved 9-block hood scoop base

- **Correction:** An earlier measurement used `preview/hood-scoop-refit-2026-12-31` (12-block base). That was not the active user-approved base after the user approved shortening it. The correct source is `preview/hood-scoop-short-base-2026-12-31` at commit `c1e1bdc5aa59225a36d1208cd93ae84ad1736352`.
- **Exact old base:** X 17–28 (11 wide), Y 21–25 (4 high), Z 75–84 (9 long). The front is high Z; the front face is Z 83–84. The preserved original cap footprint is 9 blocks long at Z 73–82 (source token `ip73519`).
- **Final model:** version `1.7-approved-nine-block-base-scoop`. Fine-grid base bounds are X25.5–42, Y25.5–31.5, Z112.5–126, exactly mapping to the approved old base. Nine ribs span the base. Cap footprint is kept at 9 blocks (Z73–82), the narrow neck is centred under it, rear steps are 1 block high at each level, and three separate plus lights sit on the front face at Z83–84.
- **Preservation:** Original coarse car voxels, materials and part names were not changed in this correction; only the fine-grid scoop geometry and previously added scoop-view renderer logic are used. The whole-car before/after captures show no visible changes outside the scoop.
- **Final browser verification:** [GitHub Actions run 53006985266](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53006985266) passed using the approved 9-block short-base commit `c1e1bdc5aa59225a36d1208cd93ae84ad1736352` as the before image. Latest matched side/front/top and whole-car pictures were opened. The front shows three separate plus lights; the side shows a closed nine-block ribbed base, centred neck/cap and two raised rear steps. No open half, floating block or obvious visible join gap appears in the captured views. Whole-car before/after shows no visible changes outside the scoop. Browser-check JSON records no page/console/request errors plus orbit/zoom captures.
- **Preview:** READY isolated Vercel deployment `dpl_5aoC5xVehwoifwToLN8pm9MZDWm4`. Share link: https://obsidian-circuit-hood-scoop-rebuild-qalxdv591-new-project-d9d8.vercel.app/?_vercel_share=rVIawu2ywnW208bZgbU9dgBM9uDR0Q4L . Vercel fetch returned HTTP 200 for both the viewer page and `voxel-model.json` (version 1.7). Share link expires 1 January 2027 at 16:19 UTC. No production alias; not published. User appearance approval is still pending.
- **Remaining limits:** Physical Android GPU/touch behaviour and fully hidden underside contact are not proven by the captures. The cap body remains a block shape; its two rear steps are visible, but exact hidden-side fit still needs user phone review. Treat this as a draft until the user approves.


## 31 December 2026 — Restore hidden hood scoop by correcting fine-grid height origin

- **User report:** The preview showed only a hollow ring; the cap, neck and three plus lights were not visible. This report was correct.
- **Root cause — not a loading/culling failure:** The viewer loaded all 23 fine-grid source cuboids and mirrored them into 46 instances. However, `fineGrid.originY` was set to `15.75`. The renderer maps fine-grid height with `(y - originY) * fineUnit`; this placed the base floor at world Y=0.403 while the hood surface is Y=1.302. The scoop was 0.899 world units (14.5 original grid blocks) too low, inside the car body. The 16 original coarse scoop tokens had already been removed to avoid drawing both old and new scoop geometry, so the hidden replacement left the visible hollow opening/ring.
- **Why the earlier check missed it:** Side/front screenshot URLs used `focus=scoop`. The viewer's focus mode culled most nearby coarse car geometry, including the hood context that should have hidden the misplaced scoop. That crop could show the replacement pieces without proving they stood above the real hood. The previous "closed/visible" conclusion was not supported by a full-context render and is withdrawn.
- **Fix:** Changed only the fine-grid vertical origin from 15.75 to -6.0. This places the fine base floor at exactly Y=1.302, matching the approved coarse hood surface at Y=21. The base top is Y=1.550, neck top Y=1.736, cap top Y=1.829, and stepped rear edge top Y=1.953. The existing 23 fine-grid cuboids, mirror plane, materials, cap, neck, base and lights were preserved. The close-up mode no longer culls the coarse car around the scoop. The status now says "46 mirrored scoop instances from 23 source boxes" to make the count clear.
- **Source preservation audit:** Against approved short-base commit `c1e1bdc5aa59225a36d1208cd93ae84ad1736352`, 16 coarse tokens from groups a/c/d/g were removed within the scoop footprint and replaced by fine-grid geometry; no other coarse voxels changed. All material definitions are identical. Fine-grid contains 23 valid positive-sized source boxes across a/g/d (9/10/4) and mirrors to 46 placements.
- **Part counts — approved baseline → current coarse data:** a 464→459, b 17→17, c 86→85, d 82→79, e 5→5, f 97→97, g 70→63, h 243→243, i 38→38, j 23→23. The 16-token reduction is only the previous scoop geometry; replacement is 23 fine-grid source boxes / 46 mirrored instances.
- **Browser verification:** First workflow run [53008771882](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53008771882) failed because the capture script still waited for the old status word "blocks" after the viewer text was clarified to "scoop instances". Updated the wait condition. The corrected full-context run [53009262468](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53009262468) passed. Opened side, front, top, whole-car, orbit and zoom images; `browser-check.json` records no page/console/request errors. The side view shows the scoop above the hood with base, neck and raised cap steps; the front view shows three separate plus lights; the whole-car comparison shows no visible changes outside the scoop.
- **Preview:** READY isolated deployment `dpl_HaWwdtm4XeiTKvrZDFfK8qPcR2Ck`: https://obsidian-circuit-hood-scoop-rebuild-khextvbvs-new-project-d9d8.vercel.app/?_vercel_share=WhrbHAo39VtVr09VQ7kXwhbY69WH6zA0 . Viewer and model endpoints returned HTTP 200; served model version is `1.8-visible-scoop-height-origin-fix`, `originY=-6`. Share link expires 1 January 2027 at 16:32:57 UTC.
- **Not checked:** Physical Android GPU/display/touch, and fully hidden underside contact. The screenshots use Chromium/SwiftShader and cannot prove the phone's exact rendering.
- **Published/approval:** Preview only. Not published to main/live and not approved. Main, checkpoint and protected GLB were not written to.


## 31 December 2026 — Temporary hood scoop colour-layer debug screenshots

- **Goal:** Make each scoop layer easy to inspect without changing the saved car colours or geometry.
- **Branch:** `preview/hood-scoop-colour-debug-2026-12-31`. Added a viewer-only `debug=layers` mode and three phone-size screenshots. The voxel model file is unchanged from Version 1.8 (`originY=-6`). Normal viewer mode keeps all original materials. Debug mode colours cap blue, rear steps purple, neck green, base yellow and lights red; nearby coarse hood candidates are light grey.
- **Captures:** [Side](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/hood-scoop-colour-debug-2026-12-31/web-viewer/captures/debug-side.png), [front](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/hood-scoop-colour-debug-2026-12-31/web-viewer/captures/debug-front.png), [slightly angled front 3D](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/hood-scoop-colour-debug-2026-12-31/web-viewer/captures/debug-angled.png). GitHub Actions run [53010746807](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53010746807) passed. Opened all three images; browser check JSON records no errors.
- **Visible findings:** The front view shows three crisp, evenly spaced plus lights, centred on the front face. Cap and neck are centred across the width in front view and the cap overhangs the neck slightly at both sides. The side view shows the base much longer than the cap; the cap covers only a short rear portion of the base. The green neck is also long in side view and nearly as wide as the base in front view, so it does not read as a narrow neck. The purple rear step appears as a small raised tab at one end, not a clear stepped rear edge across the cap. The yellow base reads mostly as a solid block; the ribs are not visually distinct enough in these same-colour views. No obvious floating gap is visible where the layers meet, but exact hidden underside contact is not proven by these images.
- **Debug background limitation:** The grey override only recolours coarse voxels in the local hood bounding area; dark nearby hood/body details remain in the crop. It is not yet a completely uniform grey hood. Do not treat this as a real material change.
- **Preview:** READY isolated Vercel deployment `dpl_9ZnQHYd6btw24Knuxjr1WZKiE1uK`: https://obsidian-circuit-hood-scoop-rebuild-m7acllflg-new-project-d9d8.vercel.app/?view=front&focus=scoop&clean=1&debug=layers&_vercel_share=TRmHaHaJ15ztjWswaiG9trwnrYytzcCb . Page and model endpoints HTTP 200. Share expires 1 January 2027 at 16:49:33 UTC.
- **Not changed:** No voxel geometry, real car colours, main/live, checkpoint or protected GLB were changed. This is a debug-only viewer branch and remains unapproved.
- **Next:** Use the visible findings to decide the next one-kind-of-change scoop repair; do not edit geometry without the user's go-ahead.


## 31 December 2026 — Hood scoop contact, lights and rear-step repair draft

- User reported that the prior shape-fix preview still had a floating/shifted base and hollow gap, invisible front plus lights, a stray black bar, and only a flat rear tab. The earlier screenshot workflow was still running and had not been visually checked; that preview should not have been described as ready.
- New isolated branch: `preview/hood-scoop-contact-light-step-repair-2026-12-31`, based on the colour-debug branch but with scoop geometry restored from the last visually verified height-origin repair.
- Exact contact calculation: fine-grid base floor Y=25.5; originY=-6; unitScale=2/3. Mapped coarse Y is `(25.5 - (-6)) × 2/3 = 21.0`, exactly the hood top Y=21. Base footprint maps to coarse X17..28 and Z75..84. No vertical offset is applied.
- Kept the original four light source boxes unchanged. Removed the two extra front boxes that caused the stray bar. Widened the two rear steps. Kept the nine existing side ribs and added three separated front-fascia ribs on the left half for mirroring, below the lights.
- Debug viewer classification now labels the two rear boxes purple and all front/side ribs yellow. Normal materials remain unchanged.
- **Verification pending:** New full-context side/front/angled debug captures and whole-car regression images have not yet been opened. Do not claim zero-gap visual contact or visible lights until those pictures are inspected.
- Not approved or published. Main/live, checkpoint and protected GLB untouched.

- Isolated Vercel preview deployment `dpl_EcVYqVofRvNGn5LpSs1GLHE9yZaC` is READY. Viewer and model endpoints returned HTTP 200; exact model version 1.8 and fine-grid data were served. Share URL: https://obsidian-circuit-hood-scoop-rebuild-74eh8c75i-new-project-d9d8.vercel.app/?view=front&focus=scoop&clean=1&debug=layers&_vercel_share=15mQknR12XFdJwH6lbukxtZDLPG1t3W1 (expires 1 January 2027 17:07:04 UTC). No production alias.
- GitHub Actions visual run [53014063169](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53014063169) was started. At last check it was still in checkout; no screenshots had been saved or opened. Treat all rendered geometry claims as unverified until the workflow completes and images are inspected.


## 31 December 2026 — Hood scoop cap/front-wall bridge and debug outlines

- **User request:** Keep the hood join and purple rear steps; make the blue cap visible; close the gap behind the tall yellow front wall; add thin black block outlines in debug mode only.
- **Starting point:** `preview/hood-scoop-cap-front-join-2026-12-31`. Its first full phone-size screenshot run 53015786276 completed successfully. Side/front/angled captures were opened. Blue cap was visible in all three; front showed the three plus lights. The side view showed the lower portion of the front-wall gap remained open because the bridge only covered Y=36–38.25.
- **Geometry correction:** On `preview/hood-scoop-cap-outline-debug-2026-12-31`, extended only the new green bridge from `[27,36,123,6.75,2.25,1.5]` to `[27,26.25,123,6.75,12,1.5]`, covering the full 12-unit height behind the yellow wall. The blue cap, hood-contact base and purple rear-step boxes were left unchanged. Model source edit is one existing box replacement; all original vehicle voxels/material definitions remain unchanged.
- **Viewer-only outline change:** Added an EdgesGeometry/LineSegments overlay with thin near-black lines for all voxel placements. Creation is guarded by `debugScoopLayers`; normal mode creates no edge geometry or line materials. No normal-view appearance or material data was changed.
- **Branch:** `preview/hood-scoop-cap-outline-debug-2026-12-31`. No production/main/checkpoint/protected GLB writes. Not approved or published.
- **Verification pending:** No new screenshot run was started for this last branch update. The successful 53015786276 screenshots predate the full-height bridge and black outlines, so they are diagnostic only and must not be treated as proof of the final branch. New side/front/angled captures and normal-view regression still need to be made and opened. Physical Android display/touch remains untested.


### Follow-up visual result — first cap/front-join screenshots — 31 December 2026
- Run 53015786276 completed successfully. Side/front/angled images were saved on the preceding cap-front-join branch and opened.
- Result: blue cap is visible in all three views; front view still shows three crisp plus lights. Purple rear steps remain present. Side image shows the new green bridge at the top, but a lower opening remains behind the yellow front wall. This confirms the first bridge was too short.
- Current outline branch therefore extends that bridge to full height. The black EdgesGeometry/LineSegments overlay is guarded by debug mode only.
- **Not checked:** No new screenshot run has been triggered for the full-height bridge plus outlines. The first images are linked for diagnosis only; they do not show the latest branch. No final visual approval or phone test.


## 31 December 2026 — Hood scoop debug artifact and bridge inspection

- **Workflow update:** Replaced screenshot-file commits/rebase pushes with GitHub Actions artifact upload. The active workflow on this preview branch now captures only side/front/angled debug views and uploads those PNGs plus `debug-check.json`; it no longer writes generated screenshots back to the branch. `actions/upload-artifact` is pinned to verified v4.6.2 commit `ea165f8d65b6e75b540449e92b4886f43607fa02`.
- **Latest run:** GitHub Actions run [53018017153](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53018017153) completed successfully against branch head `85d9df210257d66ed573cef585098a108bc44bcd`. All steps completed, including three debug captures and artifact upload. Artifact: `hood-scoop-debug-views-26`, ID `18351703112`, expires 7 January 2027.
- **Visual inspection:** Downloaded and opened the exact artifact side, front and angled PNGs at 720×480. `debug-check.json` reports no page, console or request errors in any of the three views.
- **Finding — front-wall bridge still not fully joined:** Side view clearly shows a black open slot between the narrow green vertical bridge beside the yellow wall and the larger green neck/support block behind it. The angled view shows the same separation. The bridge reaches down beside the yellow wall, but the visible gap to the rear green section remains. Therefore the requested gap is **not fully closed**. Do not call this fix complete.
- **Other checks:** Blue cap is visible; purple rear steps remain; three red plus lights are visible in the front view; thin black voxel outlines are visible in all three debug pictures. The debug-only guard remains in viewer source. No screenshot browser errors recorded.
- **Preview:** Existing isolated Vercel deployment `dpl_BRsqBcwuiaSUFhtQmnWYC1GDWoB3` is READY, no aliases/production target. Side/front/angled preview routes and model endpoint returned HTTP 200. The deployed model version is `1.8-visible-scoop-height-origin-fix`; the model file is byte-for-byte equal to the active preview branch model. Share URL: https://obsidian-circuit-hood-scoop-rebuild-iewndytch-new-project-d9d8.vercel.app/?_vercel_share=iRmEvirjJqemwj5A9w5QFikNEKWng5uX (expires 1 January 2027 17:30 UTC).
- **Protection/status:** This task changed only the screenshot workflow and a harmless HTML trigger comment. No voxel model, car geometry, materials, main/live site, checkpoint or protected GLB changed. No approval or publication. Physical Android display/touch was not tested; user phone review remains required.
