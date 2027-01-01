## 31 December 2026 — Outdoor sky and soft clouds

- **Starting point:** `preview/new-car-roblox-voxel-80-2026-12-31`; the 80-cell voxel car is unchanged.
- **New isolated branch:** `preview/new-car-outdoor-sky-2026-12-31`.
- **Change:** Replaced the dark studio background with a blue atmospheric sky and added soft procedural white cloud sprites around the distant sky. The car's voxel grid, emerald chrome material, mint details, original GLB and controls are unchanged. The studio reflection map remains in place so the chrome keeps its existing reflections.
- **Not checked:** Actual browser render, cloud placement from all orbit angles, horizon/floor blend, phone-size appearance and Android GPU performance.
- **Preservation:** Prior voxel branches, smooth car source, main/live site, checkpoints and protected GLB remain unchanged.
- **Publication:** Not published.
- **Next:** Deploy an isolated preview and visually inspect the sky before asking the user to review it.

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


## 30 December 2026 — Active preview: clearer environment lighting

- **Branch:** [preview/environment-lighting-2026-12-30](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/preview/environment-lighting-2026-12-30)
- **Latest commit:** [e9bb74bb90bae6b85f394bb202ca7e1e71ec990a](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/commit/e9bb74bb90bae6b85f394bb202ca7e1e71ec990a)
- **Scope:** Viewer lighting only; model JSON remains byte-for-byte identical to main (blob SHA `79ae4e08a1b2820fd322b0e4727eb878b26145e5`). No voxel geometry/material data or protected GLB changed.
- **Preview:** [Open the interactive lighting preview](https://obsidian-circuit-voxel-gt-preview-lxr3vdu47-new-project-d9d8.vercel.app/?_vercel_share=x0E84adKMx9ccTbkEXwEOt743k3SbYbH). The exact deployment is READY and was opened in Chromium; model rendering, orbit drag and wheel zoom were observed. The preview changes the strong blue cast to a more neutral studio balance with stronger side/front fill. The black body remains dark in some front/top angles.
- **Not checked:** Full seven-view quantitative comparison, physical Android touch/pinch and reset-view behaviour. See the branch `PROGRESS.md` for the exact lighting values and verification details.
- **Published:** No. Live site and protected GLB remain unchanged.
- **Next:** User reviews lighting before the front bumper/grille geometry is reconstructed.


## Active preview branch pointer — 30 December 2026

- **Branch:** [preview/front-bumper-grille-depth-2026-12-30](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/preview/front-bumper-grille-depth-2026-12-30)
- **Latest branch commit:** [b8aab45d0c6bc26e7d288c8e615c77efd997feb1](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/commit/b8aab45d0c6bc26e7d288c8e615c77efd997feb1).
- **Task:** Front bumper/grille depth only. The preview adds a recessed backing, a framed three-slat grille and a thicker chrome bumper band. The lighting remains as approved. No spoiler or unrelated model parts were changed.
- **Model:** 1,112→1,115 stored tokens; 2,210→2,216 mirrored placements; +24 occupied backing/frame cells, no removed cells. Per-part counts and orthographic regression details are recorded in the branch PROGRESS.md.
- **Interactive preview:** [Open the front bumper/grille preview](https://obsidian-circuit-voxel-gt-preview-8brhoksjv-new-project-d9d8.vercel.app/?_vercel_share=xqKPjxPhVtlRNUSUTUCKa7FZLr1N7spd). The exact deployment loaded in Chrome; front/side inspection, orbit, zoom and reset were checked. Physical Android touch and a complete seven-view screenshot set were not checked.
- **Published:** No. Main live viewer/model and protected detailed GLB are unchanged.
- **Next:** User reviews the front bumper/grille. Wait for approval before any spoiler work; do not publish without the exact command PUBLISH.


## Saved working checkpoint pointer — 30 December 2026

- **Branch:** [checkpoint/current-look-2026-12-30](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/checkpoint/current-look-2026-12-30)
- **Checkpoint commit:** [ebef26ef1b3b4c47d88c4bd5478829656545a627](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/commit/ebef26ef1b3b4c47d88c4bd5478829656545a627)
- **Based on:** `preview/front-bumper-grille-depth-2026-12-30` at `b8aab45d0c6bc26e7d288c8e615c77efd997feb1`.
- **Preserves:** Current neutral/warm lighting and the current front bumper/grille candidate, as an accepted working baseline for continuing improvements to other parts.
- **Purpose:** Safe starting point for later part-specific work. Keep this checkpoint unchanged; make future work on a fresh preview branch from it.
- **Status:** Saved, not published. Live main viewer and protected GLB remain unchanged.


## 30 December 2026 — Preserve reusable voxel quality-control methods

- **User decision:** Keep the reusable regression methods from the isolated full-body experiment; discard the two failed prototype model files and their one-off builder. The prototype JSONs and builder were deleted from experiment/full-body-overhaul-2026-12-30. Experiment audit notes and reference overlay evidence remain on that branch.
- **Reusable audit tool:** Added tools/voxel_regression_audit.py. It expands model tokens with the viewer's exact mirror formula, validates tokens and grid bounds, detects duplicate cells and material overlaps, compares full 3D added/removed occupancy, compares five orthographic projection masks, and reports exposed-face counts per material and direction.
- **Reference overlay support:** Added tools/five_view_panel_layout.example.json and optional reference overlay/difference image output to the audit tool. The included panel origins/scales are explicitly approximate; recalibrate each panel before treating an overlay as a measured fit.
- **Difference-map convention:** Red = candidate-only / extra geometry. Blue = baseline-only / geometry missing from the candidate.
- **Renderer correction:** Fixed the missing z index in the top-view occupancy lookup in tools/render_orthographic.py.
- **Master instructions:** Updated AI_PROMPT.md with the reusable occupancy, mirroring, overlap, exposed-face, projection-difference and overlay procedures.
- **Verification:** The audit tool ran on the saved checkpoint against rejected Prototype 02 before its deletion. It reported 11,963 added cells, 10,566 removed cells and an intersection-over-union of 0.2862; exposed-face checks again showed reduced visible side glass, tyre surfaces and rear red tail-light faces. An identical-model self-test returned zero added/removed cells, zero projection differences and an intersection-over-union of 1.0. The optional overlay path generated baseline, candidate and red/blue difference PNGs. The corrected orthographic renderer generated both checkpoint and candidate sheets with zero malformed/out-of-bounds tokens.
- **Scope:** Only project instructions, read-only support tools, an example calibration layout and progress notes were changed on main. No web-viewer files, car geometry, saved checkpoint or protected GLB were changed. No website deployment was triggered.
- **Next:** Use these checks for future candidate work. Keep the rejected cross-section shell method stopped unless a different approach is authorised.


## Active isolated preview pointer — cabin side-window gap fill (31 December 2026)

- **Branch:** [preview/cabin-window-gap-fill-2026-12-31](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/preview/cabin-window-gap-fill-2026-12-31)
- **Model version:** `1.0-cabin-window-gap-fill-candidate-06`; model blob SHA `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`.
- **Scope:** Filled the 27 missing side-profile cells per side at the roof/upper-window and forward cabin-glass transition using existing glass material. Full checks and limitations are recorded in the branch `PROGRESS.md` and `experiments/body-shape-mask-carve/EXPERIMENT_LOG.md`.
- **Preview:** READY isolated Vercel deployment `dpl_FfWUR8CT5VoNURZPuzrnSC9NpFCx`; no production alias. The temporary user share link is recorded on the preview branch.
- **Status:** Not published. Main voxel model, saved checkpoint, live viewer and protected GLB remain unchanged.
- **Next:** User reviews Candidate 06 before any further shape correction. Wait for exact `PUBLISH` before copying any viewer files to main.


## Active isolated preview pointer — studio lighting and material pass 01 (31 December 2026)

- **Branch:** `preview/studio-lighting-material-pass-2026-12-31` (based on accepted Candidate 06).
- **Scope:** Viewer lighting and material definitions only. Candidate 06 geometry remains identical; 1,125 stored tokens and 2,236 mirrored placements. No main/live or GLB changes.
- **Current state:** Isolated Vercel deployment READY at `https://obsidian-circuit-voxel-gt-preview-79ysatta0-new-project-d9d8.vercel.app/`; HTTP 200 for viewer/model endpoints. Actual WebGL rendering and whole-car regression remain unverified, so do not treat it as ready for visual approval yet.
- **Next:** Complete live 3D rendering and matched whole-car checks before presenting the candidate for review. Not published.


### Studio lighting/material pass 01 — verification update (31 December 2026)

- Hosted 3D page now confirmed rendering with WebGL; no page/console errors or failed requests. Orbit drag and wheel zoom changed the rendered view in automated browser testing.
- Candidate 01's complete voxel geometry is exactly identical to accepted Candidate 06 (1,125 stored boxes / 2,236 mirrored placements). Front, rear, top, left and right orthographic occupancy masks match exactly; zero silhouette pixels changed.
- Preview deployment is READY and has no aliases. Actual physical Android rendering and touch remain untested. This remains an isolated experimental preview and is not published.


## Active isolated preview pointer — material realism / satin finish pass 01 (31 December 2026)

- **Branch:** `preview/material-realism-satin-pass-2026-12-31`, based on the verified studio lighting/material pass 01.
- **Scope:** Material properties only. Candidate 06 geometry and viewer lighting are unchanged; viewer source is byte-for-byte identical to pass 01. Stored counts remain 1,125 and 2,236 mirrored placements.
- **Preview:** READY isolated deployment `dpl_GE11igbxTcA3vxYH6r6RZRQGXBLs` at `https://obsidian-circuit-voxel-gt-preview-6oeebzkz2-new-project-d9d8.vercel.app/`; page/model endpoints HTTP 200; no deployment aliases. Exact 1.2 material appearance has not had a fresh WebGL screenshot or seven-camera comparison, so record that limitation when reviewing. Not published.
- **Next:** User reviews satin body paint and reduced metallic sheen; preserve this branch as the material experiment and keep main/live untouched.


## Active isolated preview pointer — metallic graphite paint and shadow pass 01 (31 December 2026)

- **Branch:** `preview/metallic-paint-shadow-pass-2026-12-31`, based on the satin material realism pass.
- **Scope:** Armour material `a`, directional shadow quality and lighting balance only. Exact Candidate 06 voxel geometry preserved (1,125 stored boxes / 2,236 mirrored placements); no main/live or protected GLB changes.
- **Preview:** READY isolated Vercel deployment `dpl_CtGwEXd9g3QDkQeE7qsqGZUh8U4N` at `https://obsidian-circuit-voxel-gt-preview-7j8vdtczd-new-project-d9d8.vercel.app/`; seven matched browser camera captures, orbit/zoom, no page/console/request errors; no aliases. Physical Android shadow appearance remains untested. Not published.
- **Next:** User reviews the metallic paint and shadow visibility before any further tuning.


## Active isolated preview pointer — shinier metallic graphite and translucent orange glow pass 01 (31 December 2026)

- **Branch:** `preview/metallic-paint-orange-translucent-glow-2026-12-31`, based on the metallic paint and shadow pass.
- **Scope:** Material entries `a` (body) and `c` (orange circuit) only. Candidate 06 voxel geometry is exactly preserved (1,125 stored boxes / 2,236 mirrored placements); viewer/shadow source is unchanged.
- **Preview:** READY isolated deployment `dpl_AmU7in5qv1YK4hEyPQc3cJmHcXF2` at `https://obsidian-circuit-voxel-gt-preview-3yxsp3j39-new-project-d9d8.vercel.app/`; served model v1.4, seven camera positions captured, zoom works, no browser errors or failed requests, no deployment aliases. Physical Android display/touch and external bloom halo not checked. Not published.
- **Next:** User checks the shinier body paint and translucent orange emissive circuit blocks before any further tuning.


## Active isolated environment experiment pointer — outdoor daylight sky test 01 (31 December 2026)

- **Branch:** `preview/daylight-sky-environment-2026-12-31`, based on accepted material version 1.4.
- **Scope:** Viewer sky/environment, daylight lighting and ground presentation only. Model/material JSON unchanged; 1,125 stored blocks and 2,236 mirrored placements remain.
- **Deployment:** READY isolated Vercel deployment `dpl_3rrTUmw2kQykbBbPiJtfUFEXekDr` at `https://obsidian-circuit-voxel-gt-preview-fuw0milep-new-project-d9d8.vercel.app/`; page/model endpoints HTTP 200; no deployment aliases.
- **Verification status:** Not ready for visual review. WebGL render, orbit/zoom, console/network and seven-view checks could not be completed because the Vercel Hobby sandbox usage limit was reached. Do not interpret HTTP 200 as visual verification. No publication.
- **Next:** Complete actual 3D browser checks after the usage limit resets; keep the accepted version 1.4 material preview and live site untouched.


### Daylight sky experiment — corrected but still awaiting WebGL verification (31 December 2026)

- **Branch:** `preview/daylight-sky-environment-2026-12-31`.
- Source review found sky dome scale 450,000 exceeded camera far plane 500; corrected scale to 400. Model/material JSON remains identical to accepted Version 1.4 (1,125 blocks / 2,236 mirrored placements).
- **Latest isolated deployment:** READY `dpl_Ei2eVDyN2gEL1AetG9BN6UMSXG7c` at `https://obsidian-circuit-voxel-gt-preview-5iijmfndk-new-project-d9d8.vercel.app/`; page/model HTTP 200; no aliases.
- **Not ready for review:** WebGL rendering and full-view regression not performed because Vercel Hobby browser-sandbox quota is exhausted and the existing sandbox stopped. HTTP 200 and static source inspection are not treated as visual verification. Do not provide as a review-ready preview until a working browser route verifies it. Not published.
- **Next:** Re-run exact deployment WebGL, orbit/zoom, console/network and seven-view checks after browser testing is available; then update status.


## Active isolated daylight preview pointer — renderer fix and browser verification (31 December 2026)

- **Branch:** `preview/daylight-sky-environment-2026-12-31`.
- **Viewer fix:** Corrected renderer initialisation order before PMREM generation after GitHub-hosted Chromium captured a startup ReferenceError. Viewer source SHA `dd46f799b4d5d91dc22bd9bc096329daa93b4528`.
- **Model:** Accepted Version 1.4 remains unchanged (SHA `31a75393c22e039c35994d78b3ade991512c3399`; 1,125 stored blocks / 2,236 mirrored placements).
- **Preview:** READY isolated deployment `dpl_ABJNudfzkyryw3nGzMBPWZ8MFC1n`; root and model endpoints HTTP 200. Browser regression run 52951611472 is in progress; do not consider it review-ready until the 3D render, orbit/zoom and seven-view checks pass.
- **Status:** Not published; live viewer, accepted model branch, Candidate 06, checkpoint and protected GLB remain unchanged.
- **Next:** Review the browser run and its captured views, then record the actual result.

## Active isolated daylight preview — verified 31 December 2026

- **Review branch:** [preview/daylight-sky-environment-2026-12-31](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/preview/daylight-sky-environment-2026-12-31). Renderer initialisation corrected; original model and all Version 1.4 materials remain unchanged.
- **Browser verification:** [GitHub Actions run 52952346139](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52952346139) passed with Chromium/WebGL. One canvas rendered 2,236 mirrored blocks; orbit, zoom and seven camera-view captures passed. No browser errors or failed requests. The screenshots were inspected; see the daylight branch log for details.
- **Interactive preview:** [Open the isolated daylight car preview](https://obsidian-circuit-voxel-gt-preview-fbptdg28l-new-project-d9d8.vercel.app/?_vercel_share=nr5mDUCiGvkt3Ksb3eleI3XlPdNJhH8c). Temporary protected share; no production alias. Not published.
- **Integrity:** Main viewer/model and protected GLB remain unchanged. Physical Android GPU and touch controls were not tested.
- **Next:** User review. Do not publish until the exact command `PUBLISH`.


## User-approved daylight environment saved as checkpoint — 31 December 2026

- **User approval:** The user reviewed the daylight preview and said, “Looks good now”. This approves the daylight presentation as the current accepted visual environment. It does not authorise publication.
- **Saved checkpoint:** [checkpoint/approved-daylight-environment-2026-12-31](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/checkpoint/approved-daylight-environment-2026-12-31)
- **Working preview branch:** [preview/daylight-sky-environment-2026-12-31](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/tree/preview/daylight-sky-environment-2026-12-31)
- **Saved checkpoint commit:** `e636c2768c53f4cb3a86911f8b410956aec1b66e`. The checkpoint and preview branch point to the same saved state.
- **Accepted viewer:** `web-viewer/index.html`, blob SHA `dd46f799b4d5d91dc22bd9bc096329daa93b4528`; renderer initialisation fixed; daylight sky, sky-derived metallic reflections, sunlight, sky fill and matte ground retained.
- **Accepted model:** `web-viewer/voxel-model.json`, blob SHA `31a75393c22e039c35994d78b3ade991512c3399`; Version 1.4; 1,125 stored blocks / 2,236 mirrored placements. Geometry and materials were not changed for the daylight environment.
- **Verification:** GitHub Actions [run 52952346139](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52952346139) passed with Chromium/WebGL. Orbit, zoom and seven camera angles passed; no browser errors or failed requests. Screenshot/diagnostic artifact: [daylight-preview-browser-check](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52952346139/artifacts/18325355716), retained until 3 January 2027.
- **Interactive review link:** [Open the daylight preview](https://obsidian-circuit-voxel-gt-preview-fbptdg28l-new-project-d9d8.vercel.app/?_vercel_share=nr5mDUCiGvkt3Ksb3eleI3XlPdNJhH8c). Deployment `dpl_ABJNudfzkyryw3nGzMBPWZ8MFC1n` is READY, with no aliases and no production target; the temporary share link expires 1 January 2027 at 09:54 UTC.
- **Preservation:** Main/live viewer and model remain unchanged; protected detailed GLB remains unchanged. Physical Android GPU and touch testing were not performed.
- **Publication:** Not published. Main branch is only updated with this progress pointer. A production change still requires the exact user command `PUBLISH`.
- **Next:** Use the saved checkpoint as the starting point for future experiments. Keep every new change on a separate preview branch unless and until the user explicitly says `PUBLISH`.


## New uploaded GLB car — stronger emerald chrome experiment (31 December 2026)

- **Starting branch:** `preview/new-car-chrome-green-2026-12-31`; starting viewer blob SHA `d4b03732e91e1aba1baf8ecbbee6070de03959bd`. The user said the first emerald finish was not reflective enough and approved a stronger chrome pass.
- **Preview branch:** `preview/new-car-chrome-green-high-shine-2026-12-31`.
- **Cause found:** The car used a high-metalness material but the viewer had no `scene.environment`; without reflected surroundings, metallic paint appeared dark and flat. The existing viewer used Three.js 0.160.0.
- **Change:** Added Three.js `RoomEnvironment` and a PMREM reflection map. Changed the body to `MeshPhysicalMaterial` with metalness 0.96, roughness 0.11, clearcoat 0.32, clearcoat roughness 0.14 and environment intensity 1.9. Deepened the emerald green vertex colour while retaining the existing mint circuit paths. Viewer blob SHA `5e2159cac13ca695337fe812293090e3960d8bbf`; commit `1995b1f034117f82a164966e2de11b6dfc657948`.
- **Model integrity:** Original GLB unchanged. The source remains one mesh with 250,751 vertices and 1,505,238 triangle indices; voxel part counts do not apply to this uploaded GLB. No geometry, UVs or vertex positions were changed.
- **Preview deployment:** READY `dpl_7bGnLC5cPKorqSMxNrcfRMTNWJAC` at `https://new-car-model-preview-7y4dnod3x-new-project-d9d8.vercel.app`. Preview only; no production target or alias.
- **Visual verification:** Deployment state checked as READY. The new browser render, reflection quality, orbit/zoom and Android rendering have not yet been visually checked by the assistant or user. User review is pending; do not describe the chrome effect as verified.
- **Status:** Not published. Main, live site, original GLB and previous chrome branch are unchanged.
- **Next:** User opens the high-shine preview and sends a phone screenshot. Adjust green/reflection balance only after review.


## New uploaded GLB car — near-mirror emerald chrome pass (31 December 2026)

- **Starting point:** `preview/new-car-chrome-green-high-shine-2026-12-31`, viewer blob SHA `5e2159cac13ca695337fe812293090e3960d8bbf`. User asked for a finish that is almost mirror-like after reviewing the first high-shine preview.
- **New preview branch:** `preview/new-car-mirror-chrome-green-2026-12-31`.
- **Diagnosis:** The first reflection setup used a general room environment, which supplied broad ambient reflections but few clear, high-contrast shapes. It did not create the strong strip reflections expected from mirror chrome.
- **Change:** Added bright white studio softboxes, a ceiling panel and green edge panels to the PMREM environment. Changed body material to `MeshPhysicalMaterial`: metalness 1.0, roughness 0.035, clearcoat 0.72, clearcoat roughness 0.045 and environment intensity 3.1. Kept the emerald vertex colours, mint circuit paths, dark trim and original GLB. No geometry or vertex positions changed; zero model vertices edited.
- **Viewer blob SHA:** `439959fdc3f78dd2056890bc35509b5101e5e569`; commit `6f1f4b5dea16aae419905d1749c048d06cb06955`.
- **Preview deployment:** READY `dpl_AdX9YTWBoxXou7axmwkVTuK6Lesm` at `https://new-car-model-preview-f6htla5qi-new-project-d9d8.vercel.app`. Preview only.
- **Checks:** Vercel deployment state confirmed READY; source checked for exact studio panels and mirror material settings. Visual browser render, reflection quality, orbit/zoom and Android rendering are not checked by the assistant. The user's phone screenshot is still required to judge whether the effect meets the mirror target.
- **Status:** Not published. Main/live site, source GLB and previous chrome branches unchanged.
- **Next:** User reviews the latest preview; adjust only if the mirror highlights obscure the emerald colour or circuit accents.


## 31 December 2026 — New uploaded car: Roblox-style voxel draft

- **Starting point:** `preview/new-car-mirror-chrome-green-2026-12-31`, commit `47d2f1366b3802ceec377e9abe00c6362d3f929f`. The user asked to convert the newly uploaded car into medium-sized blocks with plenty of detail, in the current Claude/Roblox-inspired chunky 3D game style.
- **New isolated branch:** `preview/new-car-roblox-voxel-2026-12-31`. The smooth mirror-emerald branch remains unchanged.
- **Method chosen:** Surface voxelization of the original uploaded GLB. The preview samples the source triangles onto a 64-cell grid along the longest model axis, then renders real cube instances with small gaps, emerald reflective material and mint circuit accents. This is a separate block mesh; it does not replace or edit the smooth GLB.
- **Main risk:** Fine curves, narrow trim and tiny details may be simplified or lost at this block size. The first result is a draft for review.
- **Source model:** `f2fe6126-ab0f-4373-a9e3-ed0a7c429f6e.glb` remains unchanged.
- **New viewer:** `new-car-voxel-viewer/index.html` builds the block mesh in the browser from the original GLB. The existing smooth viewer folder and mirror-chrome viewer are unchanged.
- **Visual checks:** Not yet performed at this log entry. Browser rendering, block count, orbit/zoom, phone-size screenshot and side-by-side comparison against the smooth version remain to be checked.
- **Publication:** Not published. Main, live site, the other vehicle branches, the approved checkpoints and protected GLB remain untouched.
- **Next:** Deploy this viewer as an isolated preview, check the build and interaction, then ask the user to review it on their phone. Do not publish without the exact command `PUBLISH`.


## 31 December 2026 — Roblox-style voxel preview deployment

- **Deployment:** READY preview `dpl_EKnY2uhdgdDWCKjnATHD1HbzB7Bi` at https://new-car-model-preview-mqjs6zegm-new-project-d9d8.vercel.app. No production target or alias.
- **Source:** Branch `preview/new-car-roblox-voxel-2026-12-31`, commit `36208be2038bed6a3d7828818cededca9399e5ef`. Viewer file: `new-car-voxel-viewer/index.html`.
- **Viewer implementation:** Loads the original GLB from the accepted mirror-green branch and samples its triangles onto a 64-cell-longest-axis grid. It renders cube instances with small seams, reflective emerald material and mint circuit accents.
- **Deployment check:** Vercel reports the deployment state as READY. This confirms the static preview deployment completed; it does not prove the browser-side voxel generation worked.
- **Not checked:** The viewer was not opened in a real browser session. Runtime GLB loading, generated block count, visual quality, orbit/zoom, phone-size screenshot, and physical Android rendering remain unverified. A web page fetch could not inspect the running 3D scene.
- **Local test limitation:** The container could not retrieve the raw GLB for an offline render, so no local screenshot or export was made. Do not repeat the same failed container download route; use a browser-based test or a user-provided screenshot for the next check.
- **Preservation:** Smooth mirror branch, original uploaded GLB, main/live viewer, old Obsidian voxel car, other vehicle branches, checkpoints and protected GLB remain unchanged.
- **Publication:** Not published.
- **Next:** User opens the isolated preview and sends a screenshot or reports what appears. Check any runtime issue before refining the block shape.


## 31 December 2026 — Smaller Roblox-style voxel blocks (80-cell draft)

- **Starting point:** `preview/new-car-roblox-voxel-2026-12-31`; the prior 64-cell voxel draft is preserved unchanged.
- **New isolated branch:** `preview/new-car-roblox-voxel-80-2026-12-31`.
- **Change:** Changed only the voxel grid resolution from 64 to 80 cells along the longest model axis. The cube geometry, emerald mirror material, mint accents, original GLB source and viewer controls are otherwise unchanged.
- **Expected effect:** Smaller cubes and more surface detail. The grid has up to about 1.95 times as many cells in its full 3D bounding volume, so generation and phone GPU load may increase; actual occupied block count depends on the car surface.
- **Not checked:** Browser-side build, actual block count, visual quality, holes/gaps, orbit/zoom and phone-size rendering have not yet been tested. Do not call this visually checked until a real screenshot is inspected.
- **Preservation:** Smooth mirror branch, 64-cell voxel draft, original GLB, main/live site, other vehicle branches, checkpoints and protected GLB remain unchanged.
- **Publication:** Not published.
- **Next:** Deploy and verify the isolated 80-cell preview before asking the user to compare it.

## 31 December 2026 — Browser check script correction

- Added an isolated GitHub Actions Playwright test for the outdoor-sky preview, using a 390 × 844 phone-sized Chromium window. It checks voxel build completion, canvas size, orbit/zoom input, console errors, failed requests and HTTP errors, and saves a screenshot artifact.
- First test attempt failed because the Playwright `waitForFunction` options object was passed as the second argument (the optional callback argument), leaving the default 30-second timeout instead of the intended 120 seconds. This is a test-script mistake; it does not establish whether the viewer itself is broken.
- Correction: pass `null` as the optional argument and the timeout settings as the third argument. Also save a screenshot and status logs even if the car build does not finish.
- No model geometry, material, sky scene or live deployment source was changed during this test-script correction. The test will be rerun once after this fix.
- The sky and actual 3D render remain unverified until the corrected browser test completes and its screenshot is visually inspected.

## 31 December 2026 — Outdoor-sky preview verification result

- The first GitHub-hosted browser check stopped after 30 seconds because its Playwright timeout settings were passed in the wrong argument position. The workflow test script was corrected to use the third argument for options and to save a screenshot on a build timeout.
- The corrected second run waited 120 seconds for the page status to reach `Block car built`, but it never did. It then waited 30 seconds for a canvas, found none, and failed before saving a screenshot. Browser console/network arrays were not printed because the canvas lookup threw first.
- This does **not** prove the viewer has an app bug: possible causes include WebGL renderer startup failing in headless Chromium or the viewer failing before it creates its canvas. There is not enough captured evidence to choose between them.
- A separate local Chromium check could not reach the preview URL because the local browser environment blocked the request. That route was stopped; no repeated attempt was made.
- **Result:** Vercel deployment was READY, but the car build, sky appearance, mobile rendering, orbit/zoom and clean browser console remain unverified. Do not say the preview has passed or that it has no errors.
- **Preservation:** No car geometry or material files, original GLB, earlier branches, main/live site, checkpoints or protected GLB were changed by these checks. The changes remain isolated to this preview branch.
- **Next:** Replace the weak procedural cloud sprites with a proper 360-degree outdoor sky environment, and derive chrome reflections from that same environment. Do not start this larger visual change until the user approves the recommended approach and its phone-load risk.

- Cleanup: removed the temporary one-run browser-test workflow after the inconclusive result; the diagnostic outcome remains recorded here. No automatic test workflow was left behind.

## 31 December 2026 — AAA-style hybrid graphics pass (draft)

- **User approval:** User approved the hybrid approach: outdoor sky, matching reflections, daylight, shadows, ground and restrained glow.
- **Starting point:** `preview/new-car-outdoor-sky-2026-12-31` (80-cell voxel draft). New isolated branch: `preview/new-car-aaa-hybrid-graphics-2026-12-31`.
- **Change:** Replaced the separate indoor RoomEnvironment reflection with a PMREM generated from a matching outdoor sky/cloud scene, plus broad reflection cards to give the emerald chrome readable highlights. Added warm directional sunlight aligned to the sky sun, cool hemisphere/fill light, a larger tuned soft-shadow camera, a subtle procedural ground-grain texture, and low-strength bloom with a separate emissive overlay for mint circuit blocks. Removed the debug grid. Updated the viewer label to identify this as a hybrid graphics draft.
- **Kept unchanged:** Original uploaded GLB URL and file, 80-cell voxel sampling, block size, emerald body colours, mint circuit layout and orbit/reset controls. No model geometry or vertex data was edited.
- **Static review:** Confirmed the Three.js addon imports, sky-derived PMREM, bloom pass, shadow receiver, glow overlay, original GLB URL and `span/80` resolution are present. During review, caught and fixed a ground-plane placement error so the plane aligns with the bottom of the voxel blocks.
- **Browser test diagnosis:** The prior GitHub Actions test waited 120 seconds without reaching `Block car built`, then found no canvas; its attempt to read the canvas timed out before it printed status/error arrays or saved a screenshot. This is inconclusive. Headless Chromium may not have supplied WebGL, but that cause is not proven. The test did not verify the car, reflections, shadows, orbit/zoom or phone rendering. Per the two-failure stop rule, do not retry the same Actions browser-test route.
- **Not checked:** Actual WebGL runtime, module loading, PMREM output, cloud appearance, reflections, shadow quality, bloom, block build completion, orbit/zoom and Android phone performance. Vercel READY must not be described as a visual pass.
- **Preservation:** Changes are isolated to this branch's viewer and progress notes. The outdoor-sky branch, earlier voxel/chrome branches, original GLB, main/live site, checkpoints and protected GLB remain unchanged. Soldier files and branches were not changed.
- **Publication:** Not published.
- **Next:** Deploy an isolated preview. User phone screenshot is needed for visual review because the available headless browser route did not produce a usable render.

- **Preview deployment:** READY `dpl_F7w52xj2DjQYYQrmMc3dfNaW76q2` at `https://new-car-model-preview-4mpmlp11w-new-project-d9d8.vercel.app`. Preview only; no production target or alias.
- **Final verification status:** GitHub source commits and Vercel READY state were confirmed. No actual browser render or screenshot was obtained; all graphics and phone performance remain unverified until opened on a WebGL-capable browser and visually reviewed.


## 31 December 2026 — Fix: preview stopped during sky setup

- **User report:** The AAA hybrid preview was not loading.
- **Cause found:** The viewer imports Three.js 0.160.0, but its Sky addon in that exact version does not define the showSunDisc uniform. The two attempts to set environmentSky.material.uniforms.showSunDisc.value therefore throw a JavaScript error during setup, before the GLTF loader starts. This explains why the page can remain at “Loading original car…”. The original GLB itself was confirmed present on its source branch.
- **Fix:** Removed only those two unsupported uniform assignments. The sky and outdoor PMREM remain; the environment reflection may include the sky's sun disc because this older addon version has no matching switch.
- **Isolation:** New branch preview/new-car-sky-uniform-fix-2026-12-31, based on preview/new-car-aaa-hybrid-graphics-2026-12-31. Only new-car-voxel-viewer/index.html and this progress log are changed. No geometry, GLB, colour layout, main/live site, checkpoint or protected asset changed.
- **Static check:** Confirmed both unsupported references are gone. The source GLB path and 80-cell voxel setting remain unchanged.
- **Not checked:** Actual browser/WebGL load, completed voxel build, visual sky/reflections/shadows, orbit/zoom and Android performance. The previous automated browser route failed twice and remains stopped under the project rule.
- **Publication:** Not published. A new isolated preview is required for the user to check.
- **Next:** Deploy this fix as a preview only, then ask the user to open it on the phone and report whether the car appears.


- **Fix preview deployment:** READY `dpl_FK2c8M4dLQVr65yE1JuUFX1LdC9W` at `https://new-car-model-preview-pgyek8nzy-new-project-d9d8.vercel.app`. This is an isolated preview deployment, not production.
- **Deployment check:** Vercel reports READY. This confirms deployment availability only; no visual/browser test was performed and the car load still needs the user's phone check.


- **404 follow-up from user screenshot:** The first fixed deployment was uploaded as src/index.html, so Vercel's root URL returned 404 NOT_FOUND. Corrected the deployment file path to root-level index.html and confirmed Vercel READY for `dpl_9fXHAiwq4iFoch2eJqBXUDuWeSRX` at `https://new-car-model-preview-985agf4ya-new-project-d9d8.vercel.app`. No viewer source or model changed in this path correction. Root URL has not yet been opened in a browser; the user must confirm it loads on phone.


## 31 December 2026 — Source colours and wheel visibility pass (draft)

- **User approval:** User approved restoring the source car colours, making the wheels visible as separate dark parts where the source model identifies them, and reducing the over-bright reflections.
- **Starting point:** `preview/new-car-colour-wheels-fix-2026-12-31` is based on `preview/new-car-sky-uniform-fix-2026-12-31`, the newest saved car preview branch.
- **Changes:** Voxel sampling now carries source material base colours and samples available base-colour textures at triangle UV centres. Material groups are respected rather than ignored. Meshes named wheel/tire/tyre/rim are given a dark charcoal colour. The block material now uses per-instance source colours, with lower reflection strength and rougher highlights. Bloom strength is reduced so highlights should no longer wash out the body colours.
- **Kept:** Original GLB URL, 80-cell voxel resolution, block dimensions, circuit overlay design, sky, lighting, shadows, ground, camera controls and isolated preview-only workflow.
- **Risk/limit:** If the source GLB has wheels merged into an unnamed mesh and uses the same material as the body, the name-based wheel rule cannot identify them. The source material colour and texture sampling should still restore visible colour variation where the source actually contains it. This has not yet been verified against a rendered model.
- **Not checked:** Actual 3D render, wheel geometry, front/side/back/top views, texture sampling appearance, Android phone performance and browser console. The prior automated browser route failed twice and remains stopped under the project rule.
- **Publication:** Not published. This is a draft preview only.

- **Preview deployment:** Vercel reports READY for `dpl_2ZTbBEoc9TTR8HdEkS2gabtj7sAL` at `https://new-car-model-preview-psc7qgf5t-new-project-d9d8.vercel.app`. A first deployment request was rejected because the API does not accept the literal preview target; the corrected request omitted the target and succeeded. No paid browser testing was used.
- **Verification boundary:** Source edits and Vercel READY were confirmed. The new render has not been seen yet. The phone screenshot is still required to confirm wheels and colour recovery.


## 31 December 2026 — Geometry-based wheels and emerald chrome pass (draft)

- **User request/approval:** Identify wheel parts from actual geometry; restore emerald chrome body; keep dark wheels and mint details visible.
- **Source inspection:** Read the original GLB JSON and binary geometry. It contains one fused mesh, one material, 250,751 position vertices and 1,505,238 triangle indices. The wheel parts have no separate mesh names or material groups, so name-based identification cannot work.
- **Geometry evidence:** The side-surface vertex cloud has strong circular ring concentrations around local positions `(-0.26, 0.085)` and `(0.30, 0.085)`, with an approximate radius of `0.07`. Each ring appears on both outer sides, at `z` values roughly between `0.18` and `0.25`. This gives four wheel locations. The voxel pass now uses those measured centres and radial bounds rather than mesh names.
- **Changes:** Reapplied the emerald body gradient; darkened geometry inside the four measured wheel regions; prevented mint circuit overlays from recolouring those wheel regions; restored stronger chrome-like metalness/reflections while keeping the lower bloom from the prior pass.
- **Kept:** Original GLB URL and file, 80-cell voxel grid, block sizing, sky, lighting, shadow setup, ground and viewer controls.
- **Risk:** The source has a single fused material and connected geometry, so the wheel classification is spatial/geometric rather than a separate source part. The edge of a wheel arch could be darkened slightly with the tyre.
- **Not checked:** Actual rendered output, front/side/back/top phone views, wheel separation quality, reflection balance and Android performance. Previous automated browser test route failed twice and remains stopped.
- **Publication:** Not published; isolated preview branch only.

- **Preview deployment:** Vercel reports READY for `dpl_8YzvMhz1Dv9Um3Q8FDfbqj2nNFeg` at `https://new-car-model-preview-8l9h5vzuu-new-project-d9d8.vercel.app`.
- **Verification boundary:** Original GLB geometry was inspected and the wheel centres/radii were measured from its side-surface vertices. Code changes were saved and the preview deployment reached READY. Actual visual appearance has not yet been checked on a phone; do not claim the wheels or finish are visually confirmed.


## 1 January 2027 — Car Blender geometry inspection and package-cache pause point

- **Current working branch:** `preview/car-neutral-shape-inspection-2027-01-01`. All work in this entry is isolated to the car preview branch. No changes were made to main, the live site, the protected GLB, or soldier files.
- **Geometry inspection:** The earlier non-destructive Blender inspection found one mesh object, 250,751 vertices, 501,746 faces, one material slot, and one connected mesh island. The source GLB was imported for inspection; the script did not remesh or change source geometry/materials.
- **Four-view inspection:** The neutral-grey render override is temporary and render-only: `TEMP_RENDER_ONLY_NEUTRAL_GREY`, base colour (0.42, 0.44, 0.47), roughness 0.72, applied as a view-layer material override. Source mesh and source material are left unchanged. Front, side, rear and top renders are produced by the script.
- **Workflow cache change:** Added `actions/cache@v4` for downloaded apt package files in `~/.cache/apt/archives`. This does not cache the installed Blender program; apt still installs/unpacks packages on each fresh runner.
- **Cache issue found:** The first cache-enabled run (run 13) completed successfully, including all four renders and contact-sheet artifact upload, but the cache was initially a miss. During cache save, tar reported permission denied for the apt archive lock and partial folders. The cache therefore has not yet been proven to save or restore successfully.
- **Permission adjustment saved:** Added a post-install `sudo chown -R "$USER":"$USER" "$HOME/.cache/apt/archives"` step so the runner user can save the apt cache. Commit: `4545a2fff66aca94de6112d6f7bf1df786fcdca0`. The workflow run lookup for this commit had not yet returned a run at pause time.
- **Relevant successful run:** GitHub Actions run 13, ID `53114810152`, on commit `f371e637deae37a68f0d3c4052c012aa95aa6aa1`, completed successfully. Job ID `164476563976`. Cache step completed but reported `Cache not found`; install, NumPy check, four-view render, contact sheet and artifact upload all completed. Artifact ID `18391696625`. Run URL: https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53114810152
- **Earlier run still pending at last check:** Run 11, ID `53114491567`, was still in progress at the Blender install step when checked. It used the pre-cache workflow, so it does not test the cache.
- **Visual verification boundary:** The render job and artifact creation succeeded, but the contact-sheet image has not been opened and visually inspected in this session. Do not claim the car's appearance or shape was visually checked from this artifact.
- **Next step on resume:** Check whether the workflow run triggered by commit `4545a2fff66aca94de6112d6f7bf1df786fcdca0` appears. If it runs, inspect the cache logs for a successful save. A later run must show a cache hit before claiming the cache works. Then download and visually inspect the neutral-grey contact sheet before reporting visual findings.
- **User's car visual direction remains:** Preserve the existing car shape; deep emerald metallic body, realistic clear-coat reflections, mirror-like chrome, dark metallic wheels, mint details in their current positions, and restrained glow. Avoid reflections/glow washing out the colours. This is approval of direction only, not approval of a finished model.
- **Pause state:** User asked to save all progress and pause on 1 January 2027. Do not start further runs or make more model changes until the user resumes.
