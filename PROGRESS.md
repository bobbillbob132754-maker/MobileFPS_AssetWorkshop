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


## Issue 16 separate Blender car asset — 1 January 2027

- **User approval:** User approved Approach A: a separate Blender-native model with a voxel-style stepped finish, based on the two exact reference sheets attached to GitHub Issue #16. This is a new asset, not a replacement for the Obsidian Circuit car.
- **Reference review:** Both actual 2688×1512 sheets were opened. The turnaround includes front, side, rear, front three-quarter and top views; the second sheet shows exploded construction and six build stages. No underside reference is supplied.
- **Isolated branch:** `preview/issue-16-blue-purple-blender-car-2027-01-01`, created from main. No existing car, viewer, live site, checkpoint or protected GLB files were edited.
- **Draft source:** Added `tools/build_issue16_blender_car.py`, a procedural Blender build for a low, wide blue cyber sports car with stepped bodywork, four wheels, smoked canopy, magenta circuit lighting, rear spoiler and cyan roof holograms.
- **Build workflow:** Added `.github/workflows/issue16-blender-car.yml`. It downloads the two exact Issue 16 attachments, builds and saves a native `.blend` file, renders front-three-quarter/front/side/rear/top views, and uploads the outputs as a 14-day Actions artifact.
- **Current test:** GitHub Actions run [53116683976](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53116683976) was queued and then started. At this log update it was still installing Blender; no build or render result is claimed yet.
- **Not checked:** Actual Blender execution, generated file, render images, geometry fit against the sheets, underside, phone viewing and any interactive preview.
- **Status:** Draft only, not approved, not published. Next step is to inspect the run result and open the actual rendered pictures before sharing a review preview.


### Issue 16 first Blender draft visually inspected; shape rebuild round 1 — 1 January 2027
- **Successful first build:** GitHub Actions run 53116942213 passed. The downloaded artifact contains the editable 2.1 MB Blender file and five PNG views (front-three-quarter, side, front, rear, top), plus both original Issue 16 reference sheets. All six required output files passed non-empty checks.
- **Actual visual inspection:** Opened the five first-draft renders and both original 2688×1512 sheets. The render colours and studio lighting are present, but the model does not yet match the reference silhouette closely enough. It is too boxy and tall through the cabin; the hood/nose is too blunt; the rear wing is oversized; the front/side details read as broad bars rather than the reference's sharp stepped body and pixel-like panels. The top camera also clipped part of the car. The side camera faced the wrong direction relative to the reference side view.
- **Shape-only correction started:** Replaced the long rectangular body belt with a tapered stepped hull, lowered/shortened the cabin, sloped the front/rear glass, lowered and reduced the spoiler and roof hologram assembly, corrected side-view direction and widened the top camera framing. Materials and lighting were intentionally left unchanged in this round.
- **New source commit:** `3cca481aac1c6db24c78c0ca5031a260fc4c135a` on this same isolated preview branch. This automatically starts a second Blender build; its render images must be opened before this shape round is considered checked.
- **Reference limits:** Turnaround has front/side/rear/three-quarter/top views. No underside view is supplied, so underside shape remains unverified.
- **Status:** Draft, not approved and not published. Existing car, live site, main, checkpoints and protected GLB remain untouched.


### Issue 16 reference detail pass — saved correction after patch verification — 1 January 2027
- The first corrected silhouette build [run 53117350087](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53117350087) completed successfully. The editable Blender file and all five renders were extracted and opened.
- The side view now faces the same direction as the reference and the top view fits within the frame. The tapered hull and lower cabin improved the overall outline. However, the side glass still reads as dark separated wedges; side lighting and front/rear pixel lamp details also need closer matching.
- The next detail round adds a single fitted trapezoid side-glass panel on each side, a short stepped magenta side strip, segmented front headlights and separate rear pixel lamps. It does not change materials or studio lighting.
- A first text replacement did not match the side-window block. This was caught by checking the saved file before claiming success; the exact cabin loop was then replaced and verified. Prevention was added to ai-notes/MISTAKES.md.
- Current saved source commit: `f136a240b971928a23c617ef9356f011ab4c8d71`. A fresh Actions build is required; no image from this detail pass has been checked yet.
- Status remains draft, not approved and not published. No existing car, main branch, live site, checkpoint or protected GLB was changed.


### Issue 16 second detail build error and correction — 1 January 2027
- The updated detail-pass run `53117754296` stopped at Python parsing with an IndentationError: the spoiler support remained indented after the rear-light loop had been removed.
- Corrected the spoiler supports into their own explicit left/right loop. Saved in source commit `ca6325de1920674f3f3029f5288a02556043053b`.
- The saved source has not yet been rendered after this indentation correction. A fresh Actions run is required. The run from commit `6f0c932...` is an earlier partial detail build and is not the final candidate.
- Logged cause, fix and prevention in ai-notes/MISTAKES.md. Status remains draft, not approved and not published.


### Issue 16 second detail render inspected — two fix rounds complete — 1 January 2027
- **Final candidate build:** GitHub Actions run [53117880133](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53117880133) completed successfully from builder commit `ca6325de1920674f3f3029f5288a02556043053b`. Artifact [18392783337](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53117880133/artifacts/18392783337) contains the native Blender file, five PNG renders and both exact Issue 16 references.
- **Visual self-check:** Extracted and opened all five current images at phone-readable size: front-three-quarter, side, front, rear and top. Compared against both original reference sheets. Top framing now fits; side-view direction matches the reference; the stepped front lamps, rear pixel lamps and side pink accents are visible. The tapered hull and lower cabin are an improvement over the first draft.
- **Remaining issues after two fix rounds:** The car still reads too boxy and tall through the cabin compared with the low, sharper reference silhouette. The side-glass area remains too dark/triangular; front light steps are smaller and less prominent than the reference; the wheel faces and side body panels are still simplified. The spoiler and roof structure still need closer proportion matching. Do not claim a close match or mark approved.
- **Reference limits:** No underside reference was supplied, so underside geometry remains unverified. No interactive 3D preview or physical phone touch/GPU test has been created/performed. The image contact sheet was made separately for phone review.
- **Deliverables:** Native file is `build-output/issue-16-blue-purple-voxel-car.blend` inside the run artifact; renders are in the same artifact. Artifact retention is until 15 January 2027.
- **Status:** Draft only, not approved, not published. Two visual fix rounds are complete; stop further shape edits until the user reviews and gives direction. Existing Obsidian Circuit car, main, live site, checkpoint and protected GLB remain unchanged.


### Issue 16 cabin measurement-only check — 1 January 2027
- **Goal:** Identify the next single shape target without changing the model. Checked the reference side profile against the current round-two side render using wheelbase as the visual ruler.
- **Layers checked:** (1) main roof/canopy outline, (2) front and rear sloping glass boundaries, (3) roof hologram supports treated as separate accessory geometry, not cabin height.
- **Reference estimates:** The wheelbase is the ruler (estimated from wheel centres). Cabin roof span is about 0.68 of wheelbase; cabin roof-to-window-sill height is about 0.18 of wheelbase. These are pixel estimates, not exact dimensions. The side sheet is clear enough to trace the upper roof and front/rear glass edges; no underside view exists.
- **Current render estimate:** The cabin glazing/roof block reads taller and more rectangular than the reference; the roof edge and glass transitions do not follow the same long, low stepped slope. Exact 3D dimensions cannot be recovered from the 2D sheet alone, so no guessed dimensions were applied.
- **Result:** Measurement-only check. No Blender script, model geometry, materials or render settings changed. No shape approval inferred.
- **Preview gate:** `AI_PROMPT.md` requires a separate, working interactive browser preview before any further visual/model change. The current deliverable is a Blender artifact plus screenshots, not an interactive 3D viewer. This must be solved and verified before a cabin edit.
- **Next:** Ask user to approve a separate isolated interactive preview setup; then present the cabin-only dimensions for approval before changing that one part.


### Issue 16 interactive viewer export completed; Vercel preview source lookup failed — 1 January 2027
- **Separate preview branch:** `preview/issue-16-interactive-viewer-2027-01-01`.
- **Viewer source:** Saved `src/index.html` with touch orbit controls, pinch zoom, reset and front/side/rear/top view buttons. Saved `tools/export_issue16_glb.py` and `.github/workflows/issue16-export-glb-once.yml`.
- **GLB export:** Corrected workflow run [53120333994](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53120333994) completed successfully. It downloaded the existing Blender draft, installed Blender and NumPy, exported `src/issue16-car.glb`, and committed it as `4901dce20d63febbb67f55186cee213e63d86508` (commit message: Add Issue 16 GLB for interactive preview).
- **Deployment attempt:** Created preview-only Vercel deployment `dpl_AUPfeZVHF16CX7viNu3WuySNbrdQ` in existing project `new-car-model-preview`, pinned to the exact preview branch and commit above. Vercel failed with `git_info_fail` before a build; no usable URL is available. The deployment events endpoint returned no build events, so cause remains unconfirmed.
- **Protection:** Existing Vercel SSO protection was left unchanged. No production deployment, domain alias or live site was changed. No car geometry or Blender source was edited.
- **Not checked:** Browser load, GLB display, touch controls, mobile rendering and phone access have not been tested.
- **Next:** Resolve Vercel's Git source lookup using the project's existing Git integration, then create and test a separate preview deployment. Keep the car model unchanged.
- **Status:** Viewer source and GLB are saved; preview is not deployed, not checked on phone, and not approved.


### Issue 16 Vercel GitHub connection requirement found — 1 January 2027
- **New evidence:** Vercel Git deployment context reported no linked Git projects for the team. Creating a separate Git-linked project failed with the exact message: "You need to add a Login Connection to your GitHub account first."
- **Cause:** The Vercel account has not granted the required GitHub Login Connection for this project-linking route. This explains why the prior manual Git-source deployment returned `git_info_fail`; the exact first failure's internal cause was not directly exposed.
- **Next step:** User must connect GitHub in Vercel account Login Connections. After that, create a separate project named `issue-16-blue-purple-preview` linked to this repository and deploy only branch `preview/issue-16-interactive-viewer-2027-01-01`. Do not change existing project domains or SSO protection.
- **Saved source verified:** `src/index.html` (5,594 bytes), `src/issue16-car.glb` (801,016 bytes), export script (1,209 bytes), corrected workflow (1,544 bytes). An earlier unused export workflow file also remains in the branch; it has not been removed.
- **Status:** Viewer and GLB are saved, but there is still no working browser preview. No browser, 3D display, touch or phone test has occurred. No car geometry was changed, and no approval or publication is implied.


### Issue 16 direct-file Vercel staging deployment — 1 January 2027
- **Workaround:** GitHub is still not linked to Vercel. Instead of linking Git, created a separate Vercel project `issue-16-blue-purple-preview` and uploaded the exact `src/index.html` and `src/issue16-car.glb` files from branch `preview/issue-16-interactive-viewer-2027-01-01`, commit `4901dce20d63febbb67f55186cee213e63d86508`.
- **Deployment:** READY staging deployment `dpl_3Ezj8aMRbxz7fxDZd8XC7ECZcRZA`; deployment URL `issue-16-blue-purple-preview-1gumhxhmj-new-project-d9d8.vercel.app`. Build log confirms both files were downloaded and deployment completed.
- **Target correction:** The first direct upload defaulted to project production despite an unsupported `preview` target value. A second upload used the documented `staging` target and is the current candidate. This is a separate new project; the existing Vercel project and live domains were not changed.
- **Access/check status:** The new project inherited SSO protection. Web inspection could not open the protected URL. Therefore the browser page, model display, orbit/zoom controls and phone interaction are **not checked**. Do not change protection settings or create a bypass link without permission.
- **Car/model:** No Blender file, geometry, materials or car source changed. The GLB was uploaded from the already-saved branch; no new model was generated.
- **Status:** Preview infrastructure is saved and the staging deployment is READY, but the interactive preview is not yet verified or user-approved. No publication to the existing live site.
- **Next:** Ask the user to open the staging URL while signed into their Vercel account; if it opens, ask them to confirm the viewer appears and responds. Do not make any shape edits until the interactive preview gate is passed and the user approves a single target.


## 1 January 2027 — Issue 16 interactive viewer diagnostics

- **Goal:** Inspect the exact saved Issue 16 viewer and exported GLB without relying on the SSO-protected Vercel page or changing the car.
- **Method:** Added `.github/workflows/issue16-viewer-diagnostics.yml` on this preview branch. GitHub Actions served the exact `src/` files locally and tested them with headless Chromium 140 / Playwright 1.55 using SwiftShader. This is a browser test of the branch files, not a test of the protected Vercel URL or a physical Android device.
- **First attempt:** Run 53121026719 failed before Chromium installation because `ubuntu-latest` resolved to Ubuntu 26.04, unsupported by Playwright 1.55. Fixed by pinning the runner to Ubuntu 24.04 and Node 24; no method retry without a change.
- **Successful run:** [GitHub Actions run 53121075726](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53121075726), commit `2309dc56b28f33cf4f3e0584f21d5dce6b6bcc51`. The model reached the viewer's “Model loaded” status. No page errors, console errors, failed network requests or HTTP errors were recorded. Front, side, rear and top view buttons all produced distinct 390×844 screenshots; orbit, zoom, reset and a 1280×900 desktop capture were also recorded.
- **Screenshots and report:** Artifact [issue-16-viewer-diagnostics](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53121075726/artifacts/18393769496), includes mobile front/side/rear/top, orbit, zoom, reset, desktop front and `report.json`.
- **Visual inspection actually performed:** Opened mobile front, side, rear, top and orbit images plus desktop front. Also opened the saved Blender front, side, rear and top renders and compared them with the Issue 16 turnaround reference.
- **Viewer issues found:** The mobile side view is clipped at the left and right edges in portrait layout, so it cannot yet show the whole side profile. The top-view camera orientation appears reversed relative to the saved Blender top render/reference; this needs a viewer camera-up/orientation correction. These are viewer presentation issues, not evidence that the model parts are missing.
- **Model draft findings:** The saved Blender side/front renders still show a simpler, boxier body and less detailed front lighting/fascia than the Issue 16 reference. The side profile and front fascia remain draft mismatches. The screenshots do not prove any detached or floating geometry; the clipped mobile side view is insufficient for that judgement.
- **Not checked:** Protected Vercel deployment in a browser, real Android phone display/touch/GPU, a complete desktop side screenshot, underside, and geometric contact/gap audit from all sides. No phone test is claimed.
- **Changed:** Diagnostics workflow only. No car geometry, Blender source, GLB, materials or viewer source HTML changed. Nothing approved or published.
- **Next:** Fix only the viewer camera framing/orientation on a new preview branch or in a separate viewer-only pass, then capture a full side view. Do not change car shape until the user reviews the full-size views and approves a specific part.


## Issue 16 reference lock and phone-view camera repair — 1 January 2027

- **User direction:** Keep the two sheets attached to Issue #16 as the end goal for how this separate blue-and-purple car should look. The turnaround controls the final appearance; the exploded-build sheet explains the construction. Do not use the Issue 15 / Obsidian Circuit sheets as substitutes.
- **Reference archive:** Saved the two original Issue 16 attachments unchanged at `reference/issue16/turnaround.jpg` and `reference/issue16/exploded-build-steps.jpg`, with `reference/issue16/README.md`. Both passed checks as JPEG, 2688×1512. SHA-256: turnaround `6895d9ea7f4e088ffad15e745e3b263563218af1ae1608dae4047891513e48e7`; exploded `c76c212472e83154620cb20f06039d41eed7fd7f44ea377f6c1b1695b99447cf`. Archive run [53122066178](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53122066178) passed.
- **Preview branch:** `preview/issue-16-reference-camera-fix-2027-01-01`, isolated from the prior Issue 16 viewer branch. Only this branch's viewer HTML, diagnostics workflow and separate Issue 16 reference folder were changed. Main, live site, checkpoints, protected Obsidian GLB, Issue 16 Blender source and Issue 16 GLB were not edited.
- **Viewer-only fixes:** The side/front/rear/top cameras now calculate framing from the model bounds and phone-screen aspect ratio. Top view now uses a non-parallel camera-up direction so the car nose is at the same end as the Issue 16 top sheet. A first screenshot revealed the fixed floor at y=-0.08 intersected the recentered car and hid the tyres. The floor and grid were moved to just below the recentered model's actual bottom, and side camera direction was changed to match the Blender side reference. No model geometry/materials were changed.
- **Latest viewer source:** `src/index.html` is 6,569 bytes at viewer blob SHA `4602b016f05ca4afac467058909f9773f84ff974`. The Issue 16 GLB remains 801,016 bytes at unchanged blob SHA `075ad29d032e356af3c100a965dfdf9e611892e5`.
- **Final browser test:** GitHub Actions [run 53122686055](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53122686055) passed on Ubuntu 24.04 with Chromium 140 / Playwright 1.55 / SwiftShader. Report recorded model loaded and zero page, console, failed-request or HTTP errors. Captures include front, side, rear, top at 390×844, orbit, zoom, reset and desktop front. Artifact [issue-16-viewer-diagnostics](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53122686055/artifacts/18394857724), retained until 8 January 2027.
- **Visual check actually performed:** Opened the final front, side, rear and top PNGs. Side view now fits fully in portrait and both wheel faces are visible; the nose is on the left, matching the Issue 16 side sheet. Top view faces the same way as the Issue 16 top view. Front and rear controls also show their respective ends. These are viewer-framing checks, not proof that the model itself is a close reference match.
- **Remaining asset mismatch:** The actual car draft remains too blocky/high through the cabin, with simplified side panels and front lighting versus Issue 16. No shape correction was made because previous shape rounds are complete and no new single shape target has been approved. No underside reference exists.
- **Not checked:** Physical Android phone screen/GPU/touch, SSO-protected Vercel page, underside geometry and full contact/gap audit. The existing Vercel staging page is still an older build; no fresh tappable website preview is claimed yet.
- **Approval/publication:** Reference target confirmed by user. Camera repair is a technical preview change only; user has not approved the car asset. Not published.
- **Next:** Provide a fresh isolated interactive staging preview without changing SSO; then ask the user to review the asset against Issue 16 before proposing one shape-only correction.

- **Fresh interactive staging deployment:** READY deployment `dpl_9mbAgVW2gTovuEY7b2ia65sNyiuF` at [open the Issue 16 viewer preview](https://issue-16-blue-purple-preview-dg2kywttz-new-project-d9d8.vercel.app/). It uses the corrected root `index.html` and the unchanged 801,016-byte GLB from this branch. Target is `staging` in the separate `issue-16-blue-purple-preview` project; not production/live.
- **Access limitation:** The project still has SSO protection enabled (unchanged). The browser inspection tool could not open the URL, so this exact deployed page was not visually verified in-browser. The local exact-file browser/phone-size emulation test above did pass. User should open the preview while signed in to the Vercel account; no SSO bypass or setting change was made.


## Issue 16 high-resolution render and clearer lighting pass — 1 January 2027 (verification pending)

- **User request:** Increase the detail visible in the renders and improve the lighting in both the saved renders and interactive preview, so smaller issues can be found. Keep Issue #16's two reference sheets as the final target. This pass must not change car shape, parts or materials.
- **New preview branch:** `preview/issue-16-blue-purple-blender-car-hires-lighting-2027-01-01`, created from the latest camera-corrected Issue 16 branch.
- **Blender render settings:** Increased output from 1000×720 to 2000×1440 (2× width and height; 4× as many pixels, same 25:18 image shape). Raised the existing soft front fill slightly and added broad neutral side/lower fill lights to reveal shaded side panels and low details. Existing key, blue rim, magenta accent, material values and all geometry-creation code remain unchanged.
- **Interactive viewer:** Raised the maximum renderer pixel ratio from 1.5× to 2×, made a small exposure lift from 1.12 to 1.16, increased the soft sky/key/fill illumination modestly, and added separate soft front and side fill lights. No new model effects, geometry or material edits.
- **Automated checks added:** Blender workflow now requires every PNG to be a 2000×1440 PNG before uploading. Browser workflow uses a 390×844 viewport at device scale 2 and requires a 780×1688 WebGL canvas before passing.
- **Model protection:** Only `tools/build_issue16_blender_car.py`, `src/index.html`, and their two workflow files differ from the previous preview branch. The exported Issue 16 GLB blob remains `075ad29d032e356af3c100a965dfdf9e611892e5` (801,016 bytes); no geometry or model material source was changed. The Issue 16 references remain the same saved images in `reference/issue16/`.
- **Build verification status at log time:** Blender runs [53123455918](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123455918) and [53123483327](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123483327) were still in the five-view render step. The newer run includes the explicit 2000×1440 image-size check. No new render artifact or visual inspection is claimed yet.
- **Viewer verification status at log time:** Browser run [53123486643](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123486643) was still in the model/view capture step; no 2× screenshots/report have been inspected yet.
- **Not checked yet:** Final render image dimensions through the completed workflow, visual lighting balance against the old captures and Issue 16 turnaround, browser 2× canvas, physical Android display/GPU/touch, and new staging deployment. No fresh preview link is claimed.
- **Status:** Saved draft settings only, not visually approved, not published. No car geometry, colours/material values, main/live site, checkpoint or protected GLB changed.
- **Next:** Finish the existing tests, open all five high-resolution renders and new phone-size viewer captures, compare the same angles against the Issue 16 sheet, then deploy the corrected viewer to the isolated staging project only if the tests and pictures pass.


## Issue 16 high-resolution renders and clearer preview lighting — verified 1 January 2027

- **Goal/result:** Finished the requested quality pass so small shape edges and joins can be judged more clearly. Kept Issue #16 turnaround as the appearance target and the Issue #16 exploded sheet as the construction guide.
- **Render output:** The five Blender PNGs are each exactly 2000×1440 (previous output 1000×720), PNG/RGBA. The 2× width and height gives 4× the image pixels. Final artifacts and native editable Blender file are in [Actions run 53123483327](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123483327), artifact [issue-16-blue-purple-blender-draft](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123483327/artifacts/18395412824), retained until 15 January 2027.
- **Studio lighting:** Existing cool key, white strip, blue rim and magenta accent remain. Soft neutral side/lower/front fill light was added to show the side armour, wheel area and stepped upper surfaces. Colour values and material definitions were not edited. Actual five 2000×1440 images (front-three-quarter, side, front, rear and top) were extracted and opened. More faces/steps and wheel details are visible. Highlights are brighter, but the blue body and pink/violet accents remain distinct; no broad white clipping was apparent in the opened views.
- **Interactive preview:** The viewer uses 2× maximum pixel ratio, modestly brighter neutral/blue lighting and separate front/side fill. Browser Actions [run 53123486643](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123486643) passed. Report says model loaded, no page/console/request/HTTP errors; mobile viewport 390×844 at deviceScaleFactor 2 produced a 780×1688 canvas, and desktop produced 2560×1800. Front/side/rear/top, orbit, zoom and reset captures exist in artifact [issue-16-viewer-diagnostics](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53123486643/artifacts/18394064329), retained until 8 January 2027. Opened mobile front, side, rear, top and zoom images.
- **Visual findings against Issue 16:** Higher resolution now makes the remaining model mismatch easier to identify: (1) cabin/roof still too tall and blocky versus the low, narrow reference canopy; (2) front nose/fascia is too blunt and layered differently from the sharper reference front; (3) side glass remains very dark and triangular; (4) rear deck/spoiler arrangement is simpler and more block-like; (5) side body steps and wheel faces are still less detailed than the callout images. These are observations only. No shape changes were made in this lighting/resolution pass.
- **Model integrity:** Issue 16 GLB remains exactly the same blob SHA `075ad29d032e356af3c100a965dfdf9e611892e5` (801,016 bytes). Only builder lighting/resolution, viewer lighting/pixel ratio and their workflow test files changed from the preceding camera-fix branch. No car parts, geometry or material colour values changed.
- **Fresh staging deployment:** READY Vercel deployment `dpl_sNbAvFWBkd5d9r79taV35FySFegA` at [Issue 16 high-resolution preview](https://issue-16-blue-purple-preview-eu0gq3lkr-new-project-d9d8.vercel.app/). Separate project `issue-16-blue-purple-preview`, target `staging`, no production target. Project SSO remains enabled and unchanged. The exact deployed page could not be opened by the automated browser because of SSO; local exact-file 2× browser test passed. User must be signed into the Vercel account to view it. This remains a preview, not published.
- **Not checked:** Physical Android screen/GPU/touch, external browser access to the SSO-protected Vercel page, underside geometry (no reference), and full geometric contact/gap audit.
- **Status:** Technical rendering/lighting pass saved and browser-tested. New screenshots have actually been opened. Car remains a draft and is not approved or published. Main, live site, checkpoints and protected Obsidian GLB remain untouched.
- **Next:** Review the new phone preview against Issue 16. After the user chooses one of the visible remaining shape mismatches, handle it as a separate shape-only round using the matching Issue 16 front/side/top references and the SHAPE_CHECK_SKILL.md process.

- **Current staging URL:** After both verification jobs passed, deployed the exact tested viewer and unchanged GLB as READY staging deployment `dpl_sNbAvFWBkd5d9r79taV35FySFegA` at [open the high-resolution Issue 16 preview](https://issue-16-blue-purple-preview-eu0gq3lkr-new-project-d9d8.vercel.app/). The Vercel project reports `live:false`, target `staging`; project SSO remains enabled and unchanged. The URL itself was not opened by the automated browser because the page is SSO-protected. The exact source files were covered by the passing local browser run.


## Issue 16 cabin window draft — 1 January 2027

- User approved an isolated cabin-only correction. The current draft changes only the two side-window panel polygons; roof canopy, roof accessories, body, wheels and material definitions were left unchanged.
- New preview branch: `preview/issue-16-blue-purple-blender-car-cabin-2027-01-01`.
- Build run `53125770237` passed. Seven PNGs (front three-quarter, side, opposite side, front, rear, rear three-quarter and top) were verified at 2000×1440. The Blender file and exported preview GLB were also produced. Artifact `18395867701` contains the seven renders, editable .blend, GLB and exact Issue 16 reference sheets.
- Latest branch commit after successful export: `72fc5917fa719432b2108f1b81834ab9ba19577e`.
- I opened the seven-view contact sheet, both side renders and Issue 16 turnaround reference. The side panels are still visually uneven/too bright in the render and the overall cabin silhouette remains taller and more angular than the reference. This draft is not approved and has not been deployed.
- User requested fewer than 64 render samples next time because the render took too long. Apply 32 samples on the next render pass unless the user asks otherwise; do not alter this completed run.
- Next: diagnose the panel appearance and cabin silhouette against the front/side/top reference, make at most one further targeted correction, then rerender and visually inspect. Do not deploy until the visual check passes.


## Issue 16 cabin side-camera diagnostic — 1 January 2027

- **Goal:** Make the two side renders level with the car so the cabin outline can be compared fairly with the Issue 16 side view. No car geometry or materials are changed in this diagnostic.
- **Branch:** `preview/issue-16-blue-purple-blender-car-cabin-level-side-check-2027-01-01`, based on cabin draft commit `4e4a509daaec6fe7476cc839aeceaba0f33a39bd`.
- **Source change:** Commit `18802e0a4ebfe553b34d58d516e768f83cb8232e` changes only `tools/build_issue16_blender_car.py`: sets EEVEE render samples to 32 and levels the side and opposite-side camera positions at Z=1.2, matching their look-at height. All seven views remain 2000×1440.
- **Why:** The previous side cameras were at Z=4.5 looking at Z=1.2 (a downward angle). The new side views are level; this is a camera correction, not a shape correction.
- **Build:** GitHub Actions run [53127393021](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53127393021) started successfully. Blender and reference downloads completed. At the time of this log the seven-view render step remained in progress; no artifact had appeared yet.
- **Checks:** Source change and workflow trigger branch filter were inspected. No output image from this diagnostic has been opened, so no visual result is claimed.
- **Not checked:** New side/front/top renders, reference overlays, GLB export, interactive browser preview, actual Android phone display/touch, underside (no underside reference).
- **Status:** Diagnostic only. No car geometry, materials, GLB, main/live site, checkpoint or protected GLB changed. Not approved and not published.
- **Next:** Open and compare the new seven renders once the workflow artifact is available. Do not make another shape edit until that view check is complete.


### Level-side render visual check — 1 January 2027

- **Build result:** Run [53127393021](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53127393021) completed the seven-view render, all 2000×1440 image checks, Blender save and GLB export. Artifact [18397152322](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53127393021/artifacts/18397152322) contains the images, .blend, GLB and exact Issue 16 references.
- **Images opened:** The contact sheet, full side, opposite-side, front, top and full Issue 16 turnaround were opened. The side cameras are now level, and the full car is visible in all seven images.
- **Finding:** The negative-X and positive-X side-glass panels shade differently (one appears bright violet, the other dark navy), even though the intended panel shape and material are shared. Source inspection found the side-panel face vertices are created in the same winding order on both sides, so both face normals point +X; the negative-X panel therefore faces inward. This is a confirmed normal-direction defect in the helper, not a change in the panel outline.
- **Shape comparison:** The level side view removes the camera tilt from the comparison. The cabin still does not closely match the reference side profile: the glazing/roof transition is too simplified and the visible side window does not read like the reference's broad dark glazing band. No dimensions were changed because the exact reference alignment and accessory clearances need to be preserved.
- **Symmetry/regression:** Front and top renders were opened; no obvious missing major component is visible in those views. The full contact sheet also shows rear and both three-quarter views. A quantitative overlay, mesh-contact audit and a physical phone test were not performed.
- **Next targeted fix:** Correct only the negative-X side-window face winding so both outer faces point outward. Keep the panel corners, roof/canopy, roof accessories, body, wheels, all materials and 32-sample render setting unchanged. Re-render both sides and inspect for matching appearance.
- **Status:** Diagnostic render settings only; no car geometry dimensions or material values changed. Draft, not approved, not published.


## Issue 16 cabin glass face-direction correction — 1 January 2027

- **Starting point:** Level-camera diagnostic branch `preview/issue-16-blue-purple-blender-car-cabin-level-side-check-2027-01-01`, with 32 samples and level side cameras. Its seven-view artifact was opened and compared with the Issue 16 turnaround.
- **Cause:** `glass_panel()` created the same vertex winding for both X sides. The face normal therefore pointed +X on both panels; the negative-X glass face pointed inward. This explains the visibly different lighting on the two side-window surfaces.
- **Single change:** In commit `fbf82cc25a3e96126dcc650c3eaa7051cbf298f4`, reverse the vertex list only when `side < 0`, so the glass outer face points outward on both sides. The four side-window corner coordinates, roof/canopy, accessories, body, wheels and material values remain unchanged.
- **Render settings:** Eevee 32 samples; side and opposite-side cameras remain level; all seven outputs remain 2000×1440.
- **Build:** Actions run [53128002185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128002185) started successfully. At the time of this entry, Blender install and reference downloads had passed, while the seven-view render step was still running. No artifact was available and no post-fix visual result is claimed.
- **Checks not yet complete:** New side/opposite-side comparison, other five views, image-size validation, GLB export and interactive viewer check. Physical Android display/touch and underside remain untested.
- **Status:** Unapproved preview draft, not published. Main/live, checkpoints, existing car and protected GLB remain untouched.
- **Next:** Inspect the post-fix images. Keep the fix only if both side windows shade consistently and no other view regresses.


### Final visual check and GLB save — 1 January 2027

- **Render:** Run [53128002185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128002185) rendered all seven views at 2000×1440 with 32 Eevee samples and level side cameras. All seven output-size checks passed. Artifact [18396752428](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128002185/artifacts/18396752428) contains the render views, Blender file, GLB and exact Issue 16 reference sheets.
- **Images opened:** Contact sheet, full side, full opposite-side, front and top images, plus the exact reference turnaround and a side-view crop.
- **Result:** The negative-X face winding is now outward-facing in the builder, and the updated GLB was exported and validated. However, the side and opposite-side renders still show noticeably different glass colour: one side is violet while the other is dark blue. The light rig is asymmetric: a long white strip at (-6,-1,7) and a magenta accent at (-4,0,3) illuminate the negative-X side, while the cool key at (6,5,9) and neutral side fill at (8,1,6) illuminate the positive-X side. The normal correction alone did not produce matching glass colour.
- **Reference mismatch remaining:** The Issue 16 side reference has a long, dark grey glazing band with swept front and rear edges. The current canopy/window transition remains too simple and reads as a broad violet/dark-blue wedge rather than that glazing band. No more cabin shape changes are made in this round; two cabin fix passes have been used.
- **GLB save:** The Blender build's own GLB push was rejected because the branch's progress log was updated while that build was running, leaving the runner behind the remote branch. A separate artifact-save workflow was used instead. Its run [53128574978](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53128574978) succeeded and committed only `src/issue16-car.glb` in commit `8fe9a96695102179356e46a7af9d4606cff7632c`.
- **Support-workflow issues:** The first artifact-save attempt used the wrong path because download-artifact placed files inside a folder named after the artifact. The path was corrected to `downloaded/issue-16-blue-purple-blender-draft/issue16-car.glb`; the second save run passed.
- **Viewer/deployment:** No current-branch browser/Android test was run. The Vercel preview project was inspected: SSO protection remains enabled, and the team has no Git-linked Vercel projects. No Vercel deployment was made and no protection setting was changed. The render artifact is the fresh visual preview link.
- **Status:** Draft only; not approved, not published. Main/live, checkpoint and protected GLB untouched.
- **Remaining work:** A separate, lighting-only pass is needed to balance both sides so the smoked glass reads consistently. The cabin shape remains a reference mismatch; do not make another shape change without a new measured plan and the user's approval.


## Issue 16 mirrored side-lighting pass — 1 January 2027

- **Goal:** Make the smoked-glass appearance consistent on both sides while preserving the blue/purple body colours. This pass changes studio lighting only; it does not change car geometry or material definitions.
- **Preview branch:** `preview/issue-16-blue-purple-blender-car-symmetric-lighting-2027-01-01`, source commit `439e2bfbece643f9bc043fe718bfe75010d0c7d5`.
- **Build:** GitHub Actions [run 53129755546](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53129755546) passed. All seven renders passed 2000×1440 PNG checks; the Blender file and GLB export passed; the run completed successfully. Artifact [18397557691](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53129755546/artifacts/18397557691) contains the seven renders, editable Blender file, GLB and exact Issue 16 reference sheets.
- **Change:** Matched the two side key lights at X=+6 and X=-6, same Y/Z, power, size and neutral-blue-white colour. Matched the two side fills at X=+8 and X=-8. Moved the blue rim and soft lower fill to the centre line, and moved the magenta accent to the centre line. Kept 32 Eevee samples, level side cameras and 2000×1440 output.
- **Visual checks performed:** Opened the seven-view contact sheet, both full side images, front three-quarter, front, rear and top. Compared the side renders with the Issue 16 turnaround. Both side-window panels now read as the same dark navy/blue shade; the strong purple-versus-blue difference is removed. The blue and purple body colours and pink accents remain visible.
- **Remaining visual gaps:** The front windscreen still reflects as blue rather than the reference's dark graphite glass; this appears to be material/reflection response, not a left/right lighting imbalance. The front fascia/headlight surround remains much flatter than the reference's strong V-shaped front. The side body armour/circuit path, rear details and roof hologram arrangement also remain simplified. No shape/material correction was made in this lighting pass.
- **Interactive preview:** No Vercel deployment was made. The Vercel team has no GitHub Login Connection, so a Git-linked preview project could not be created. Existing staging SSO settings were not changed. The GitHub Actions artifact is a render-file preview, not an interactive browser viewer. Physical Android display/touch was not tested.
- **Status:** Lighting pass saved as an unapproved draft; not published. Main/live, checkpoint, older car and protected GLB remain untouched.
- **Next:** Start the shape-quality work with one front-fascia-only reference check. Trace the front nose, grille and stepped headlight edges from the Issue 16 front and three-quarter references, use the side wheelbase as scale, present exact/estimated dimensions and wait for the user's OK before editing geometry.


## Issue 16 joined front fascia comparison — 1 January 2027

- **Goal:** Build the joined front-fascia preview from the approved Issue 16 reference and provide a clean reference/before/after comparison.
- **Preview branch:** `preview/issue-16-joined-front-fascia-2027-01-01`.
- **Build:** Run 19 [53132541660](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53132541660) passed and produced the joined-fascia build artifact. Run 18 [53132529223](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53132529223) failed and was not used.
- **Comparison:** Workflow run [53132899573](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53132899573) passed. It downloaded the earlier front build and successful run 19, then saved `comparisons/issue16-front-joined-reference-before-after.png` on this preview branch. The layout uses a separate top label strip and row labels below it to prevent overlap.
- **Visual check:** The PNG file exists on the branch and its GitHub file record was verified. The image itself could not be opened in the available viewer, so the label spacing and image crops are not visually confirmed.
- **Status:** Draft only; not approved or published. Main/live, checkpoint and protected GLB were not changed.


## Issue 16 reference crop correction — 1 January 2027

- **Goal:** Repair the two Issue 16 reference panels in the joined-front comparison without changing the car or its renders.
- **Cause confirmed:** The original reference image is 2688×1512 pixels. The crop boxes had been measured on a 1648×928 display-sized copy but were applied directly to the native image, so they landed in the wrong place.
- **Workflow-only change:** On `preview/issue-16-joined-front-fascia-2027-01-01`, commit `82b5472a33eb4bf05dd0cbe850249e3964769dc5` scales the x and y crop coordinates independently from the 1648×928 layout to the source image's actual dimensions. The corrected boxes are front (55,165,280,365) and front three-quarter (900,145,1230,400) in that layout. Push trigger remains enabled.
- **Run:** GitHub Actions run [53133510578](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53133510578) completed successfully. Both source-artifact downloads, PNG rebuild and commit steps passed.
- **Visual check:** Opened the actual regenerated `comparisons/issue16-front-joined-reference-before-after.png`. The full front reference car and full front three-quarter reference car are visible; neither crop shows the earlier clipped title/antenna-only fragment. The existing title strip and row labels remain clear with no overlap. Before and After are still the same successful Run 19 outputs.
- **PNG blob:** `3f73ae157b98ac32f78958001e796c739d81ac30`.
- **Preservation:** Only the comparison workflow and generated comparison PNG changed on this preview branch. No car source, Blender asset, GLB, main, live site, checkpoint or protected GLB was changed. The issue and prevention note was added to `MISTAKES.md` on `ai-notes` in commit `b13142345732db242ae87e0063ab8bf254345a6c`.
- **Not checked:** Physical Android screen rendering. This is a saved comparison PNG, not a new interactive viewer deployment. The full set of all preview branch head SHAs could not be retrieved because the GitHub tool reached its call limit; the target branch and directly relevant Issue 16 branches were checked.
- **Status:** Comparison-only draft; not a car approval and not published.


## User confirmation — Issue 16 comparison PNG — 1 January 2027

- **User feedback:** The updated comparison PNG is fixed; the labels have no overlap and both Issue 16 reference crops are fully visible.
- **Accepted:** The comparison layout and corrected reference crops are accepted by the user.
- **Scope:** This confirms the comparison PNG only. It does not approve the joined front fascia, the car geometry, or any model/render changes.
- **Preservation:** No car files or images were changed in response to this confirmation. No main, live site, checkpoint or protected GLB changes.
- **Published:** No.
- **Next:** Wait for the user's next specific task or approval before changing the car.


## Issue 16 hood-only shape pass — 1 January 2027

- **Goal:** Lower and taper the hood only. Keep fenders, fascia, lighting and colours unchanged.
- **Preview branch:** `preview/issue-16-blue-purple-blender-car-hood-low-slope-2027-01-01`, based on the joined-front-fascia draft. No main, live site, checkpoint or protected GLB changes.
- **Shape change:** Replaced the flat rectangular hood with a solid four-section panel that slopes down towards the nose and narrows towards the front. Lowered and tapered the centre spine; lowered the dark vents, ribs and side pulse details to follow the new hood surface. No fender source lines or fascia source lines were changed.
- **Source commit:** `be828b180a0f65e3b86c2b50271d1872048941ba`; source blob `00606e791e922c253f661fa8a50f4d5ee5b49c92`.
- **Viewer workflow diagnosis:** Run [53134869757](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53134869757) loaded the model but failed at a Playwright screenshot with `Timeout 30000ms exceeded`. The setup, Chromium install and local server steps completed. The saved workflow was amended (not recreated): phone screenshot timeout increased to 90 seconds, animations disabled for captures, and extra desktop screenshots removed. Workflow fix commit: `e0fa5b1860df737a9b9e30e24405d8c480dcc454`.
- **Build/test runs:** Blender build [53135624663](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53135624663) and repaired viewer check [53135606590](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53135606590) were started automatically. Both were still in progress at this log update; no successful render or visual comparison is claimed yet.
- **Not checked yet:** Opened hood after-render images, matching Issue 16 front/side/top reference overlays, full model regression, phone-sized screenshot appearance, orbit/zoom result, real Android device. The fresh GLB and viewer check depend on the running workflows.
- **Status:** Hood edit is an unapproved draft; not published. Fenders untouched. Wait for build and viewer workflow results before presenting it as a completed preview.


## Issue 16 hood render and GLB recovery — 1 January 2027

- **Render result:** Blender build run [53135624663](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53135624663) completed all build, seven-view render, image-dimension validation and GLB export steps successfully. Its final GLB-save step failed because another workflow had advanced the branch. Render artifact: [18400277573](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53135624663/artifacts/18400277573).
- **Recovery:** The separate save workflow first used the wrong artifact folder path; this was corrected. Save run [53136382882](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136382882) passed and committed the validated 801,560-byte GLB as commit `54b154e` on this preview branch only.
- **Visual inspection:** Opened the before and after Blender front-three-quarter, side and top renders, plus the Issue 16 turnaround reference. The hood top view shows a narrower front end and a slimmer centre ridge than the baseline. The front-three-quarter render shows the revised hood panel. The side silhouette change is less obvious at the current render scale; the fenders remain unchanged. This is a draft, not an approval.
- **Phone check:** Earlier repaired viewer run [53135606590](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53135606590) passed, but it ran before the updated GLB was saved. Fresh viewer run [53136421344](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136421344) is checking the saved hood GLB. It was still running at this log update.
- **Comparison:** Comparison workflow runs [53136442292](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136442292) and [53136450572](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136450572) were still running/pending; the final comparison PNG has not yet been inspected.
- **Not checked:** Real Android device GPU/touch; final fresh phone screenshot appearance; interactive preview link. No main/live/checkpoint/protected GLB changes. Fenders and fascia source unchanged. Not published; hood remains unapproved.


## 1 January 2027 — Front fenders changed to angular arch meshes

- **User approval:** User authorised Option A: angular arch mesh for the two front fenders only, based on the saved hood draft. This is a draft and is not approved for publication.
- **New preview branch:** `preview/issue-16-blue-purple-blender-car-front-fenders-angular-2027-01-01`, created from hood draft commit `ec8f469569407032f2956380ff217255cb3a2de7`.
- **Reference carried forward:** Copied `1798806197771.jpg` to the repository root. Blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`. Comparison roles: this sheet controls overall shape (side length/height, front width; grid squares are not model blocks); old `reference/issue16/turnaround.jpg` supplies colours/lights/detail; old exploded sheet supplies assembly guidance and its floating extra hood vent is ignored.
- **Geometry:** Replaced only the two front sets of flat fender crown/front-step/rear-step boxes with closed angular arch-shell meshes. Each shell is extruded across the original fender width, wraps the unchanged front tyre with visible clearance and uses a one-segment edge bevel. The rear fender box shapes remain unchanged. No wheel, hood, cabin, fascia, chassis, spoiler or roof geometry was edited.
- **Second and final geometry pass:** The first render showed the old straight pink fender marker sitting slightly above the curved arch ends. The existing pink marker was divided into four short stepped pieces on the front pair only so it follows the crown. The same existing pink material and appearance values were kept. No further geometry corrections were made.
- **Source change:** `tools/build_issue16_blender_car.py` only for the fender mesh/helper and front-marker placement. Final source blob `639342e7fb9544d868e19ab2b26e235d4000e697`.
- **Final Blender build:** Run [53140182982](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53140182982) passed. All seven render PNGs passed 2000×1440 validation. GLB export, header/length validation and preview-branch save passed. Final artifact [18401428036](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53140182982/artifacts/18401428036). Saved preview GLB: 824,468 bytes; blob `65563c1df9df87e210e84e504e98483938b4894c`.
- **Visual inspection:** Opened final side, opposite-side, front, front-three-quarter, rear-three-quarter and top renders. Both front arches are visible and mirrored consistently; the tyre openings remain clear. Rear three-quarter view retains the original rear fenders. No obvious missing part or new gap was seen in these views. This does not prove hidden/underside contact.
- **Reference comparison:** Saved `comparisons/issue16-front-fenders-reference-before-after.png` on this branch. Comparison workflow run [53141466887](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141466887) passed; artifact [18401509133](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141466887/artifacts/18401509133). It compares the hood draft Before, final front fenders After and all relevant reference panels. The TOP SHAPE reference is rotated 180° and both render tops are turned to face the same way. Opened the saved PNG; labels/crops are clear and the side ground edge is removed.
- **Browser/device check:** Phone-sized Chromium/Playwright check was started on this branch (runs [53141635309](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141635309) and [53141646421](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141646421)). At this log update both were still on the model-load/phone-views/orbit/zoom screenshot step, with no failure reported but no completed artifact. Do not claim this check passed unless a later status verifies it. Physical Android GPU/touch has not been tested.
- **Workflow/layout issue:** The first comparison layout had overlapping title headings and a side crop that included the dark floor edge; both were corrected in the saved comparison workflow before the successful run. A queued duplicate comparison run once failed at commit because the PNG had no new changes; a no-change guard was added and the final comparison run passed.
- **Preservation:** Main/live and checkpoint branches were not changed. Main still points to `d8549a5dbb22e86b132f6946ae5c4989b361f035`. The protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. The hood draft is retained as the starting state; rear fenders, lighting and materials are unchanged.
- **Status:** Front-fender draft only; not approved and not published. No interactive preview deployment was made. No physical Android check. User review is next.


## Front-fender phone-size viewer verification — 1 January 2027

- **Before/after phone capture:** Baseline hood viewer run [53136421344](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136421344), artifact [18400217013](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136421344/artifacts/18400217013). Final fender viewer run [53141635309](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141635309), artifact [18401904866](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141635309/artifacts/18401904866). Duplicate final check run [53141646421](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141646421) also passed.
- **Result:** The viewer loaded the saved GLB at a 390×844 viewport with device scale factor 2; canvas was 780×1688. Front, side, rear and top view captures succeeded. Orbit and zoom captures also succeeded. Reported page errors, console errors, failed requests and HTTP errors were all empty. Opened matching Before and After phone captures for side, front and top. The front arches are visible on both sides; rear view and top view show no obvious unintended change.
- **Important limit:** This is a GitHub-hosted Chromium/SwiftShader phone-size simulation, not a physical Android GPU, display or touch test.
- **Status:** Browser/model check passed. The front-fender geometry remains an unapproved draft, not published.


## 1 January 2027 — Bundled Issue 16 body-shape draft (build pending)

- **User approval:** User approved the combined rear-arch and hood/front-nose preview pass on a fresh branch. This remains an unapproved draft and must not be published.
- **Branch/base:** `preview/issue16-bundled-body-shape-pass-2027-01-01`, created from `preview/issue16-blender-draft-render-speed-2027-01-01`. The root reference `1798806197771.jpg` was carried forward unchanged (blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`).
- **Rear arch source edit:** In `tools/build_issue16_blender_car.py`, the rear fender outer contour was changed from a 13-point rounded contour to an 8-point angular stepped contour. The inner contour and shell width/position were retained. This affects both rear arches through the existing mirrored-side loop. Rear wheels and tyres were not edited. No rear bumper, diffuser or taillight source was edited. Rear reference constraints: use only side/top for arch judgement; do not infer hidden rear-end shapes.
- **Hood/front-nose source edit:** Hood panel half-widths changed 1.60/1.55/1.42/1.27 to 1.50/1.43/1.27/1.10; hood top heights taper 1.42/1.39/1.34/1.23 to 1.42/1.38/1.30/1.17. The raised centre spine was narrowed and lowered toward the nose. Nose upper step changed from width 2.52, Y 3.58, Z 1.17, height 0.24 to width 2.28, Y 3.62, Z 1.12, height 0.20. Existing front arch helper and geometry were not edited. Lighting/material definitions and colours were not edited.
- **Render workflow edit:** Added this exact preview branch to the Blender workflow's push trigger and changed the default draft list to `side,front,front-three-quarter,rear-three-quarter,top`. EEVEE remains at 32 samples; draft dimensions remain 1280×922.
- **Commits:** Builder `cab9b4ff42fbb342a611393e27ee3f39c74d3e6e`; workflow `1253290519d4edb9282c99a290c68955c129c3a9`.
- **Build status:** Not yet run. The available GitHub Actions connector does not expose a workflow-dispatch action. Push-triggered run lookup returned no runs for either source commit, so no render, GLB, or comparison PNG is claimed. Do not start a second run or assume success.
- **Checks not performed:** Blender execution; 5 image dimensions; wheel clearance; front/side/top proportions; both-side symmetry; hood-to-arch joins/gaps; uncropped reference framing; comparison PNG; interactive preview; phone/device rendering. No visual approval.
- **Preservation:** No main, checkpoint, protected GLB, live site, lighting, or colour edits. Not published.
- **Next:** Obtain a supported way to start the branch's Blender workflow, then inspect the five renders and build/open the comparison PNG before presenting the candidate.


## 1 January 2027 — Issue 16 project rules refreshed on fastback preview branch

- Scope: notes/rules only on preview/issue16-fastback-front-wedge-shape-pass-2027-01-01. No Blender builder, geometry, render, GLB, lighting or colour files changed.
- Bundled passes: added SHAPE_CHECK_SKILL.md and MISTAKES.md to this branch with the user's preference for 3–4 related high-impact shape edits per pass, followed by a full five-view comparison PNG check. The earlier one-part-only prevention note is marked superseded historical information.
- TOP orientation: updated AI_NOTES.md to the verified setup: reference TOP rotated 90° counter-clockwise; Before/After model TOP renders native/unrotated; all three face down.
- Issue 15 prompt: prepended a clear Issue 16 authority section to AI_PROMPT.md, marked old Issue 15 content as a historical archive, changed the FIX command to bundled shape passes, and pointed the reference map to current Issue 16 files.
- Current baseline distinction: last confirmed shape baseline remains preview/issue16-bundled-cabin-sills-workflow-fix-2027-01-01 at 0f00cbc6363c06729d165d209e34eabaf3cf26f1. Newer fastback pass 5a9a8ca remains an unapproved preview until the user says otherwise.
- Workflow protections retained: safe fetch/rebase-and-retry GLB push, comparison artifact download fix, auto-start five-view 1280×922 draft workflow, full uncropped reference sheet.
- Protection: main remains d8549a5dbb22e86b132f6946ae5c4989b361f035; protected GLB remains blob d0cf894e9848c5cf7ce09d8bdf706f3942708880. Checkpoint, geometry, lighting, colours, rear bumper/diffuser/taillights untouched. No publish/merge.

- **Comparison image note:** The latest saved PNG is `comparisons/issue16-cabin-sills-bundled-reference-before-after.png` from the fastback pass. This notes-only update did not rebuild it. Future comparison workflows must follow the corrected native/unrotated Before/After TOP rule.


## 1 January 2027 — Issue 16 fastback, side-intake and splitter bundled pass

- **User-approved scope:** One 3–4 item shape-only pass from immediate parent `923e49f48e4d2b7afd74a1722957d2ec299de9b9`: smooth fastback into rear deck; shape both mirrored side-intake/rocker profiles; refine the front splitter and chin corners; correct full comparison labels and TOP orientation.
- **Fresh preview branch:** `preview/issue16-fastback-skirts-splitter-pass-2027-01-01`, created from exact parent `923e49f48e4d2b7afd74a1722957d2ec299de9b9`. A first workflow-only push added this branch to the auto-start draft render trigger.
- **Before baseline:** Renders are from successful Blender run [53158292955](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158292955), artifact [18409671179](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158292955/artifacts/18409671179). The successful build commit is older, but the exact Blender builder blob `964d4c4c645cf2269f382aefcf1fada8f9340f99` and build workflow blob `809fc949fad9bbfff22834e5fe9267509d403b62` are identical to the immediate parent 923e49f tree; the parent’s generated preview GLB blob is also unchanged. This makes the baseline geometry/render inputs byte-for-byte equivalent. The separate direct parent-triggered run 53160007181 was still at Blender install and had no artifact when this pass was prepared.
- **New geometry source:** Added only the rear-haunch transition panel, mirrored angled rocker skirts, mirrored tapered side armour with recessed intake and raised surround, and a clipped-corner wide front chin/splitter. Existing wheels/tyres/arches, body/roof, rear deck, rear bumper, diffuser, taillights, lighting, material values and colours remain unchanged.
- **Comparison rules:** The Before label points to 923e49f; the reference TOP crop alone rotates 90° counter-clockwise; Before/After TOP model renders remain native/unrotated; full uncropped reference sheet is retained. The comparison job waits for the Blender run from the exact same push SHA.
- **Status at source commit:** Build and comparison jobs are triggered by push; render output, GLB save, visual inspection, and final geometry audit are pending. Draft only; no approval, merge or publication.


- **Comparison workflow correction:** Aligned both the comparison commit path and artifact upload path with the new pass-specific PNG filename. The render lookup now follows the latest commit that changed the builder, so a workflow-only correction can reuse the already-rendered geometry commit.


## 1 January 2027 — Issue 16 fastback, skirts, side intake and splitter pass — completed

- **Branch / baseline:** `preview/issue16-fastback-skirts-splitter-pass-2027-01-01`; fresh branch started from `923e49f48e4d2b7afd74a1722957d2ec299de9b9`. Shape source commit `e55643bad5d9de4f35f17e8b62cde01dab8b1d15`.
- **Shape changes:** Added a shallow four-section rear-haunch transition ramp into the unchanged rear deck; replaced the two rectangular lower side-skirt blocks with mirrored angled rocker meshes; replaced the rectangular side armour with mirrored tapered panels, dark inset intake plates and raised blue surround rails; replaced the two simple splitter cubes with a wide clipped-corner chin slab and inset blue centre lip.
- **Protected geometry:** Existing tyres, wheels and arch shells were not edited; their positions, sizes and wheelbase remain as in the parent. Rear deck, rear bumper, diffuser and taillights were not edited. No material values, lighting setup or colours were edited. Shape helper meshes use existing materials only.
- **Build:** Blender build run [53160672710](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53160672710) passed all steps. Artifact [18410007327](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53160672710/artifacts/18410007327). Five required views rendered at 1280×922.
- **Comparison:** Corrected comparison run [53160850357](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53160850357) passed all steps and uploaded artifact [18410680423](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53160850357/artifacts/18410680423). PNG committed at `comparisons/issue16-fastback-skirts-splitter-reference-before-after.png` (2160×5695), with full uncropped reference, separate panel title strips, Before label `923e49f`, reference TOP at 90° CCW, model TOP images native/unrotated.
- **Visual review:** Opened all five individual renders and the complete comparison PNG. Roof/deck transition is visibly smoother; side intake and skirt profile are added; front chin is wider and chamfered. Wheel clearance appears clean in the rendered views. No visible holes, missing parts or accidental removals. Rear 3/4 view remains unchanged in the protected end geometry.
- **Baseline proof:** “Before” images came from successful run `53158292955`; its Blender builder blob `964d4c4c645cf2269f382aefcf1fada8f9340f99` and build workflow blob `809fc949fad9bbfff22834e5fe9267509d403b62` exactly match the immediate parent 923e49f tree. Thus the image baseline uses identical model and render inputs, despite the older run commit. The bootstrap build run `53160007181` remained in progress at its Blender installation step without an artifact and was not used.
- **Preview asset:** The branch GLB blob `845c63bd3f29fb660e55ed5d376c4b8f9456e38d` matches the GLB exported in the successful build artifact.
- **Protection checks:** `main` remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected GLB remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No main, checkpoint, live-site or protected-GLB write occurred. No merge or publication.
- **Not checked:** Physical Android display; a separate camera render from the opposite side. Side geometry is created by the mirrored loop in the Blender source. User approval not yet given; this preview remains unapproved.


## 1 January 2027 — Issue 16 TOP direction correction and bolder fastback/C-pillar/haunch pass

- Previous comparison visually showed the reference nose pointing DOWN and native Before/After noses pointing UP. The old labels were wrong.
- Fix: keep reference at 90° CCW and rotate both model TOP renders 180°; visually verify front nose and rear wing.
- Fresh branch: `preview/issue16-fastback-cpillar-haunch-pass-2027-01-01`, from parent `06fda14680a952c7fb2d54963938b14787774975`.
- Shape scope: stronger fastback/C-pillar descent into the existing rear deck; windshield top moved rearward and side-window rake sharpened; mirrored rear-haunch shoulder raised from the intake line into the arch crown and arch outer crown broadened slightly. Wheels, tyres, wheelbase, splitter, side intake/skirt and protected rear-end parts remain unchanged.
- Baseline: successful immediate-parent build run `53160672710`, artifact `18410007327`; Before label `06fda14`.
- Render, comparison, geometry and visual checks completed successfully; details are in the completed record below. No approval or publication.

 
## Issue 16 TOP comparison direction was mislabeled — 1 January 2027

- The previous PNG showed the reference nose down and model noses up despite saying all three faced down.
- Cause: only the reference was rotated 90° CCW; model renders stayed native and point the opposite way.
- Fix: keep reference 90° CCW, rotate Before and After model TOP renders 180°, label actual rotations, and visually check nose and rear wing positions.
- Prevention: verify front/rear landmarks in the saved PNG, not labels alone.
- This correction does not change the car, lighting, colours, main, checkpoint or protected GLB.


## 1 January 2027 — Issue 16 C-pillar, window rake and rear-haunch pass — completed

- **Branch:** `preview/issue16-fastback-cpillar-haunch-pass-2027-01-01`, created from immediate parent `preview/issue16-fastback-skirts-splitter-pass-2027-01-01` at `06fda14680a952c7fb2d54963938b14787774975`. Geometry/workflow commit `d557b61009aa4dd871440c3446de2b212d265770`; final branch head after notes update `deb8358c6ee8ead365ec824189bcbeb33fed5f0e`.
- **Shape edits:** extended the fastback roof with an extra rearward section and a five-section C-pillar/deck sweep; moved windshield top rearward and reduced its top height; moved side-window upper/rear corners rearward and moved the centre pillar back; added mirrored raised rear-haunch shoulder panels from the side intake area to the rear arch and broadened the rear arch outer crown. Wheel/tyre meshes, wheelbase, front splitter, side intake/skirt and rear deck remain unchanged.
- **Render:** Blender draft build [53184378131](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53184378131) passed, including GLB export/save. Artifact `18419357571`; Side, Front, Front 3/4, Rear 3/4 and Top all rendered at 1280×922. All five were opened and reviewed.
- **Comparison:** [full comparison PNG](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue16-fastback-cpillar-haunch-pass-2027-01-01/comparisons/issue16-fastback-cpillar-haunch-reference-before-after.png) generated by successful run [53184378157](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53184378157), artifact `18418594833`. PNG dimensions 2160×5695. Full reference sheet retained uncropped; Before title uses `06fda14`; separate title strips remain.
- **TOP fix verified by visible landmarks:** reference crop is 90° CCW, front nose down and rear wing up. Before/After model TOP images are each rotated 180°, front nose down and rear wing up. All three now face the same direction. This corrects the prior PNG's mismatch.
- **Visual check:** side silhouette shows a more swept rear cabin/C-pillar line and a stronger rear shoulder. Front and front 3/4 show the lower/rearward windscreen top and sharper side-window rake. Rear 3/4 shows no change to rear bumper, diffuser or taillights. No visible tyre clipping, holes or missing parts.
- **Protection:** main `d8549a5dbb22e86b132f6946ae5c4989b361f035`; checkpoint branch heads unchanged; protected GLB blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No lighting or colour edits, no merge/publish. Draft remains unapproved.
- **Not checked:** separate opposite-side camera render and physical Android display.


## 1 January 2027 — Issue 16 whole-car cube-grid rebuild — completed preview

- **User-approved scope:** Rebuild the full large car shape together in one pass using one small-cube grid, on a fresh preview branch. Keep wheel diameter at 1.35 units; name the nose, hood, cabin, sides, rear deck and spoiler separately. Preserve protected rear bumper/diffuser/taillight parts. Save and inspect one four-view comparison, then stop.
- **Baseline:** preview/issue16-rear-cabin-edge-flatten-2027-01-01 at eb4d01bdf83a2ab5af41e419be4b1c34d403bfd1. The side-only cube experiment was not used as the baseline because it did not contain a full car and had changed wheel size.
- **New branch:** preview/issue-16-blue-purple-blender-car-whole-cube-rebuild-2027-01-01. Initial builder/workflow commit aaaff05807e8506c6e442f14dd10200472d64d30; comparison image saved in commit ff7efcb5d048a5690bd984a75ef92f54d20759a7.
- **Named joined-grid parts:** 01_base_nose_voxel_grid, 02_primary_hood_voxel_grid, 03_primary_sides_voxel_grid, 04_primary_cabin_voxel_grid, 05_primary_rear_deck_voxel_grid, and 06_trim_spoiler_voxel_grid. Main body sections use the same 0.10-unit grid and the full shared occupancy set to hide internal join faces. The new spoiler is also built from that grid.
- **Wheels and grid:** Grid edge 0.10 units; tyre diameter 1.35 units; wheelbase 4.90 units. Four arch checks all returned CLEAR with radial clearance +0.0695 units. The front-fender/hood line delta is 0.025 units at all four measured stations on both sides.
- **State summary:** Overall length Y 8.6500, width X 4.1993, height Z 2.5500, wheelbase 4.9000. Occupied body cells 30,518; cabin cells 6,983; spoiler cells 370. Exposed voxel part counts: nose 4,235; hood 7,979; sides 13,220; rear deck 5,084; cabin 6,983; spoiler 370. X=0 symmetry: zero mismatches above 0.035 units; maximum mirror error 0.00000.
- **Protected parts:** The pre/post SHA-256 signatures matched for all protected objects: rear centre badge, rear diffuser and centre, both exhausts, rear light bar, both rear light blocks, and both rear pink tail strips. No protected rear mesh, material slot, or transform was changed by the builder. No separately named rear-bumper mesh was present in the baseline object list. However, the visual review found that the new rear-body face does not integrate well with the unchanged rear lights/diffuser: the lights are partly obscured and the rear face is too broad/flat compared with the reference. Do not edit or move the protected parts. Ask the user how to proceed before any rear fit adjustment.
- **Build:** Blender Actions run 53208165073 passed. Four images side.png, front.png, rear.png, top.png are 1280×922. Preview GLB export/save passed. Build artifact 18427514546.
- **Comparison:** Comparison Actions run 53208165235 passed. Saved PNG comparisons/issue16-whole-car-cube-rebuild-reference-four-view.png; blob e728a07558c171f108fc207c4c3c49aec3282aa4; size 3,388,041 bytes. Artifact 18428733292. The full shape sheet is included uncropped, followed by side, front, rear and top reference/model pairs. TOP is explicitly labelled GUIDE ONLY and the model top image is rotated 180° after the pixel-anchor direction check.
- **Visual inspection:** Opened the full comparison PNG and all four 1280×922 images. Side: body is block-built, but no clear side-window glass is visible, the cabin reads as a solid blue mass, the front nose is abrupt/boxy, and the rear spoiler support reads as a tall upright piece. Front: the face is much more rectangular and stacked than the reference's tapered front outline. Rear: large flat body face partly covers the unchanged lamps and does not blend with the protected diffuser; this is the main user decision point. Top: broad rectangular plan shape; use only as a guide, not a dimension authority.
- **Visual differences still open:** Side-window opening/glass visibility; nose/front taper; rear body-to-tail-light/diffuser fit; spoiler side profile. No second edit pass was started. Colours and small detail tuning remain out of scope.
- **Not checked:** Physical Android screen/GPU/touch; hidden intersections, watertightness and manifold integrity; the general tools/validate_asset.py and tools/compare_silhouettes.py validators were not present in the current tools directory and were not run. Only the build's geometry report, wheel/arch checks, symmetry metric and protected-part signatures are claimed above.
- **Protection/publication:** Main, checkpoint, live site and protected obsidian-circuit-voxel-gt (1).glb were not changed. No merge or publication. This preview is unapproved and remains a draft.
- **Stop:** One whole-car cube build and one four-view comparison only. Wait for the user's review, especially the protected rear fit question, before any further edits.


## 1 January 2027 — Planned whole-car cube rebuild, rear parts unlocked for preview

- **User instruction:** Continue from `preview/issue-16-blue-purple-blender-car-whole-cube-rebuild-2027-01-01` at the exact starting head `dd4be4e7feed87968e837f4c51f073aa0d719d22`. The user has explicitly unlocked the rear bumper, diffuser and taillights for preview work only. Replace those shapes with cube-built parts matching the blue/purple shape sheet. Do not change main, live site, checkpoint or protected GLB.
- **Whole-car scope in one bundled pass:** Use one shared 0.10-unit cube grid. Shape the body using side profiles for length/height and both front and rear outlines for width/shape; use the top view only as a loose guide. Rebuild the nose, hood, cabin, sides, rear deck, tail and chunky spoiler together. Replace the smooth wheel arches with cube-built arches. Make side windows clearly visible. Keep wheel diameter exactly 1.35 units. Leave detailed colours and small lights for later.
- **Reference:** Exact file `ai-notes/reference/car_shape_sheet_fixed (1).png`, blob `55b887d16dab87c883560f6910ce31bc7a8ffd31`, dimensions 2576×1449. Side views govern length/height; front and rear govern width and face shape; top is guide only. Do not treat grid squares as model blocks.
- **Baseline:** Exact previous whole-car cube preview branch head above; its final comparison/build record is in that branch's `PROGRESS.md`. Previous issues to address: windows read as solid body, front outline too square, rear body face obscures/does not fit rear details, smooth arches remain, spoiler support too upright.
- **Required output:** Straight-on orthographic side, front, rear and top renders with the complete car visible; save one comparison PNG beside the corresponding reference views to this new preview branch. Open and inspect all four renders and the final comparison; list remaining differences and stop. Do not start another pass.
- **Protection:** All edits stay on this new preview branch. The rear bumper/diffuser/taillights are unlocked only for this preview task. Do not change main, live site, checkpoint, or `obsidian-circuit-voxel-gt (1).glb`. Keep lighting and detailed colour/light design unchanged.
- **Status at plan save:** Branch created from the exact starting head. No model, builder, workflow, or reference files have been changed yet. No build or comparison run started; nothing published.


## 1 January 2027 — Whole-car cube pass build attempt 1 stopped at rear checksum filter

- **Run:** Blender build [53209451438](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53209451438) rendered side, front, rear and top at 1280×922. The four PNGs and diagnostic outputs were uploaded in artifact 18428519496.
- **Failure:** Final rear-preservation check stopped the build before the geometry report, preview GLB export/save and comparison PNG. It reported the three newly generated voxel objects `10_primary_rear_bumper_voxel_grid`, `11_detail_rear_diffuser_voxel_grid`, and `12_detail_rear_taillights_voxel_grid` as unexpected retained rear geometry.
- **Cause/fix:** The name filter matched spaces but not underscores. Recorded in `MISTAKES.md`; normalize underscores/hyphens before matching. The retained badge and exhaust remain checksum-locked.
- **Status:** First build attempt failed; no preview GLB or comparison PNG saved. No visual inspection of the four renders yet. No second geometry edit round has occurred; the next build is only the corrected name-filter check, with no geometry changes.
- **Protection:** Main, live site, checkpoint and protected GLB unchanged. Nothing published.


## 1 January 2027 — First successful whole-car geometry build; view QA correction required

- **Successful Blender build:** Run [53209796023](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53209796023), artifact 18428793074. The rear-name filter correction passed. The new preview GLB was exported and saved only on this preview branch.
- **State summary:** grid 0.10; wheel diameter 1.35; wheelbase 4.90; body cells 31,964; cabin cells 6,983; spoiler cells 334; wheel-arch cells 864; rear bumper cells 198; diffuser cells 117; taillight-housing cells 42. Overall report: length 8.92, width 4.1993, height 2.80, wheelbase 4.90. Four tyre/arch checks report CLEAR with 0.0695 radial clearance. Symmetry report: 8 mismatches over 0.035, maximum mirror error 0.10. Retained rear badge/exhaust checksums unchanged.
- **Visual inspection:** Opened side, front, rear and top renders and the first comparison PNG. Remaining visible shape differences: side windows still read as dark/blue body rather than clearly separated glass; front view remains too broad/flat and the model nose/fascia does not match the reference face; rear voxel bumper/diffuser is a blocky stack and the taillight housings do not read as the reference's horizontal light loops; spoiler blade/support still appears detached from the deck; cube arches look stepped and heavier than the reference. The first front/rear views were tilted down, and the comparison canvas clipped the TOP panel.
- **View-only correction before final delivery:** Level the front/rear cameras to Z=1.25 and correct comparison canvas height to include all four section headers. No geometry or material changes are planned in this correction. After the corrected comparison is saved and inspected, stop and list the remaining differences.
- **Protection:** Rear bumper/diffuser/taillight meshes were replaced only in this preview branch. Rear centre badge and exhausts remain unchanged. Main, live site, checkpoint and protected GLB untouched; nothing published.


## 1 January 2027 — Front/rear leveled; TOP framing needs one final camera-only correction

- **View-only build:** Run [53210353701](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53210353701) completed successfully. Front and rear cameras now share Z=1.25 with their target and are straight-on orthographic. The comparison canvas height was corrected to 2160×5044 and includes all four section headings.
- **Comparison workflow:** Run [53210353705](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53210353705) saved the comparison PNG successfully. Duplicate run [53210357585](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53210357585) failed because it raced to rebase the same binary PNG; recorded in `MISTAKES.md`. The successful run's PNG was opened and inspected.
- **Remaining view issue:** The TOP model render still crops the car ends. Scale 10.8 gives only about 7.78 units vertically, versus the 8.92-unit model length. Increase only the TOP camera scale to 13.2 (about 9.51 units vertically). No geometry or colour edits.
- **Visual differences already seen:** Windows are not clearly separated from the blue cabin; the front face is too flat/broad; the rear bumper/diffuser remains a stacked block and taillight housings do not read like the reference light loops; the spoiler still looks detached; the top outline is too rectangular. These are recorded for the final report; do not start another geometry pass.


## 1 January 2027 — Whole-car cube preview pass complete; stopped after final comparison

- **Final build:** Blender build run [53210868154](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53210868154) completed successfully. The only final change after the successful geometry build was the TOP camera scale correction from 10.8 to 13.2; front/rear cameras remain level at Z=1.25. No further geometry edits were made.
- **Final comparison:** Comparison run [53210868296](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53210868296) completed successfully. Final 2160×5044 PNG is saved at `comparisons/issue16-whole-car-cube-rear-arches-windows-reference-four-view.png`, blob `50c8df6054a4015b2dbcf348fb2abcef507f0f09`. It contains the full uncropped reference sheet and side/front/rear/top reference-to-model pairs; the whole car is inside each model view. The final PNG and all four final renders were opened and inspected.
- **Final state_summary metrics:** grid 0.10; wheel diameter 1.35; wheelbase 4.90; overall length 8.92, width 4.1993, height 2.80; body cells 31,964; cabin cells 6,983; spoiler cells 334; cube-arch cells 864; rear bumper cells 198; rear diffuser cells 117; taillight-housing cells 42. Four wheel/arch checks CLEAR at 0.0695 radial clearance. Symmetry: 8 mismatches over 0.035, maximum mirror error 0.10. Rear centre badge and both exhaust checksums unchanged.
- **Remaining visual differences:** Side windows still blend into the blue cabin and are not clearly readable as glass. The front face is too broad/flat compared with the reference. The rear bumper/diffuser is a stacked block and the taillight housings do not read like the reference's horizontal light loops. The spoiler still appears detached from the rear deck. The top outline remains too rectangular. Cube arches are visibly stepped and heavier than the reference.
- **Not checked:** `tools/validate_asset.py` and `tools/compare_silhouettes.py` returned 404 at those exact paths; recorded in `MISTAKES.md`. Full topology/manifold and BVH intersection checks, full silhouette IoU, and physical phone display remain unchecked.
- **Protection:** New preview branch only: `preview/issue16-whole-car-cube-rear-arches-window-pass-2027-01-01`. Rear bumper/diffuser/taillight shapes were replaced for preview work only. Rear badge/exhaust unchanged. Main, live site, checkpoint and protected GLB untouched. Nothing published or approved. **Stopped here as requested.**


## 1 January 2027 — Reference-projected cube colour/depth experiment (plan; not yet built)

- **User request:** Stop repeating the same blue-shelf geometry rounds. From the whole-car cube preview, try one new method: read `ai-notes/reference/car_shape_sheet_fixed (1).png`, map flat/unlit pixel colours from SIDE, FRONT, REAR and TOP onto the matching visible cube faces, and let the side profile set height while the top outline sets depth/width along the car. Show SIDE, FRONT, REAR, TOP and one angled view beside the reference, inspect the saved composite, then stop.
- **Starting point:** `preview/issue16-whole-car-cube-rear-arches-window-pass-2027-01-01`. New isolated branch: `preview/issue16-reference-pixel-colour-depth-map-2027-01-01`.
- **Method:** One reference-projection pass; sample the actual reference PNG rather than assigning one blue material. Use the 4.90-unit wheelbase as the image scale ruler. Keep the existing side-profile height/roof stations; derive a per-Y depth multiplier from the TOP silhouette so nose, cabin and tail widths can vary rather than extruding one outline uniformly.
- **Presentation:** Five flat/unlit renders and one comparison PNG with the full uncropped reference sheet, four matching orthographic view pairs and an angled model view. Use no validation/scoring tools.
- **Protection:** Preview branch only. Do not change main, live site, checkpoint or protected GLB. Do not alter test/validation tools. No merge, publication or approval.
- **Review gate:** Open the complete saved comparison picture, say plainly whether the new method looks better or worse than the prior stacked-blue result, link the branch PNG, and stop. This plan records the requested experiment, not an approval of its result.


## 1 January 2027 — Reference pixel/depth experiment run status

- Added `tools/apply_issue16_reference_pixel_mapping.py` to sample the verified side/front/rear/top sheet pixels onto voxel faces, create flat emission colours, and use the TOP silhouette for changing width/depth by Y position.
- Added `tools/compose_issue16_reference_pixel_comparison.py` to create the full-reference + SIDE/FRONT/REAR/TOP + angled comparison image.
- Added `.github/workflows/issue16-reference-pixel-colour-depth-map.yml`. New preview branch only: `preview/issue16-reference-pixel-colour-depth-map-2027-01-01`.
- Run 53212489535 failed before build because the token expression had an extra backslash. Run 53212538338 downloaded the base but failed because the expected reference file was missing from the second checkout. Both failures and fixes are recorded in MISTAKES.md.
- Corrected run 53212630225: reference download, reference hash/dimensions check, baseline download and baseline Blender rebuild all passed. At last check, the reference colour/depth render step was still in progress; comparison composition and branch save had not started. No output picture is confirmed or linked yet.
- No scoring/validation tools were added or run. No changes to main, live site, checkpoint or protected GLB. No approval or publication.

## 1 January 2027 — Reference pixel/depth mapping speed-fix preview

- **User instruction:** Create a fresh preview branch from the saved reference-pixel experiment, speed up the mapping script, run once with a 10-minute limit on the complete job, and stop on any failure or timeout. If successful, inspect the full comparison, save it to the branch, and record both the earlier cancelled run and this result.
- **Base:** preview/issue16-reference-pixel-colour-depth-map-2027-01-01 at 83b308892066b41c8ecbe1ca91a670165261af16, the newest saved Issue 16 experiment checkpoint checked before changes.
- **New preview branch:** preview/issue16-reference-pixel-colour-depth-speed-fix-2027-01-01.
- **Speed-only code/workflow changes:** Copy all 2576×1449 reference pixels to one array('f') via Image.pixels.foreach_get; bulk-read polygon centres and normals with foreach_get; cache reference materials scene-wide; bulk-write face material indices and flat shading via foreach_set; add phase timing output; set job-level timeout-minutes: 10. Colour quantisation, reference panel coordinates, depth profile rules, render sizes and requested views were otherwise retained.
- **Earlier cancelled run recorded:** Run [53212630225](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53212630225) was cancelled after about 26 minutes on the mapping step. No comparison was produced by that run.
- **Single speed-fix run:** Run [53216407068](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53216407068) passed setup, reference verification, saved-scene rebuild, pixel/depth mapping, five renders, comparison composition, branch image save and artifact upload. It completed before the 10-minute job timeout. Artifact ID: 18431823044.
- **Saved comparison:** comparisons/issue16-reference-pixel-colour-depth-map-five-view.png, 2160×5344, 3,847,530 bytes, branch blob SHA e6195bf27c874a4486934cbeea75259c410fb6b3. The complete uncropped reference sheet and side/front/rear/top pairs plus angled model view are included. The file was verified in the branch tree and opened for visual review.
- **Visual verdict:** **Worse** than the blue/purple cube baseline. The mapped body is very pale, mottled and patchy; the front/rear faces lose clear detail. This is not an approved result and is not a published model.
- **Artifact state_summary:** grid edge 0.10; wheel diameter 1.35; wheelbase 4.90; faces by view: side 8,713, front 1,773, rear 1,809, top 4,453; depth profile stations 90; wheel_centres_detected=false; unlit emission true. The reported 200-unit Y length and 200-unit X width are invalid car dimensions because the bounds calculation includes non-vehicle scene meshes. No trusted overall dimensions are recorded from this run.
- **Cause/limits:** The previous slow step was accelerated successfully with bulk data access. However, the wheel-centre detector did not find the reference hubs and the old estimated fallback was used, so the projection is not calibrated. The bounds report also needs a vehicle-only filter. Both issues are recorded in MISTAKES.md.
- **Not checked:** No geometry validator or silhouette scorer was run (not requested); no physical phone display/GPU check; no hidden intersection/manifold check.
- **Protection:** No car builder geometry source, main, live site, checkpoint, lighting, colours or protected GLB was changed. Only the new preview branch's mapping script, capped workflow, comparison image and requested project notes were changed. Nothing merged, published or approved.
- **Status:** Stop here. Do not run again or attempt a calibration/colour correction until the user gives a new instruction.

### Run-count correction — speed-fix workflow (1 January 2027)

- Final run-list check found two push runs, not one: 53216407068 (head 6ddd4bce2e833002171b088f9eec43677264fdd0) and 53216486919 (head 2b345e5d2dfb5baed90021d753095f61e18390d4). Both completed successfully before their job-level 10-minute limits, and all steps passed.
- The second run was unintentionally triggered by the separate workflow-comment commit, which matched the same push branch/path filter. The first run was delayed in the run-list response; the second trigger commit was made before that first run appeared. This was a process mistake: the user authorised one run only.
- No third run or retry was started. The final branch image path and blob SHA remain verified. No car geometry, main, live site, checkpoint or protected GLB changes were made.


## 2 January 2027 — Five uploaded Issue 16 shape references; build blocked before render

- **User approval and conditions:** Use the five uploaded views as shape references; compare all five before building; front/rear set width, left/right set length and height; roof antennas and blue hexagons are separate add-ons and must be absent from the first build; use a fresh preview branch based on the reference branch; stop after the plain five-view comparison. Main, live site, checkpoint and protected GLB must remain untouched.
- **Reference source:** `preview/issue16-reference-pixel-colour-depth-speed-fix-2027-01-01`, commit `9025840dfe7038e912bf239ad9cd87b0b71d7c1a`. All five files were visually opened: `car_front.png`, `car_left.png`, `car_right.png`, `car_rear.png`, `car_top.png`.
- **Cross-view findings:** Front and rear body shells appear broadly similar in width; the rear spoiler/end supports extend beyond the body and are excluded from body-width judgement. Left/right side profiles agree on the main length, bonnet slope and cabin/roofline, while side-detail layouts differ. Top view supports the plan outline but contains extra fittings. No colours were sampled.
- **Conflicts/limits:** The separate reference images do not provide a shared calibrated pixel scale, so pixel widths from different views must not be compared directly. Body width is to be judged from the front/rear body shell, not the spoiler or fittings. Side views remain the length/height authority.
- **New branch:** `preview/issue16-five-view-shape-rebuild-2027-01-01`, created directly from the reference source commit above.
- **Preview-branch code prepared:** Updated `tools/build_issue16_blender_car.py` to hide named/above-roof antenna and hexagon add-ons, add an opposite-side camera, and record the five reference roles. Added `tools/compose_issue16_five_reference_comparison.py` and `.github/workflows/issue16-five-reference-shape-build.yml`.
- **Build status:** No Blender build or render ran. The new workflow was visible as active, but no GitHub Actions run appeared for either workflow-setup commit or the later builder update. The connector available in this session has no workflow-dispatch action. No GLB or comparison PNG was generated. No geometry station values were changed in this preparation.
- **Metrics/checks:** No `state_summary.json` was produced; no new geometry metrics are available. `tools/validate_asset.py` and `tools/compare_silhouettes.py` remain unavailable on this source branch as previously recorded.
- **Protection:** All assistant writes were directed only to the new preview branch. No main, live-site, checkpoint or protected-GLB files were changed. Nothing was published or approved.
- **Status:** Preparation is saved, but the task is incomplete and stopped before Blender. Do not claim a shape preview exists.
