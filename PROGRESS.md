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


## 30 December 2026 — FIX attempt: orange side circuit detailing (preview, not published)

- **Target:** Add a clearer stepped orange circuit trace to the visible side body, using only part `c` (orange glow). The selected panel route follows the reference side view between approximately z=38–60 and y=11–15.
- **Exact change:** Added 33 individual 1×1×1 emissive surface blocks. Each block sits one grid cell outside an existing armour/metal body surface and touches that body cell; all 33 positions were checked to be unoccupied before placement, so the new glow blocks do not overlap existing geometry. The existing c-part tokens were preserved.
- **Voxel counts:** Stored total 1,112 → 1,145. Part c 86 → 119 (+33). All other part counts remain unchanged: a 462, b 16, d 82, e 5, f 97, g 69, h 243, i 29, j 23. Mirrored copies 1,098 → 1,131; viewer total 2,210 → 2,276.
- **Comparison:** Before/after side projections were generated at the same orthographic grid scale. The stepped side trace is more detailed and closer to the reference's circuit decoration. The side silhouette in the y/z projection is unchanged because the new blocks occupy y/z locations already covered by the body. A numerical outline-overlap or inner-line score was not measured, so no percentage is claimed. The added side-edge blocks are also visible in the top projection; this is noted, not scored.
- **Validation:** All 33 new blocks touch the existing body, with no cell overlap, malformed token, or out-of-bounds coordinate. Only part c was changed. The front/rear view endpoints are unaffected. A full 3/4 interactive render and mobile-device check were not performed.
- **Kept / published:** Candidate retained on `preview/orange-side-circuit-detail-2026-12-30` for review only. Not merged to main and not published.
- **Next item:** User reviews the preview before any PUBLISH. No further parts are changed in this pass.


## 30 December 2026 — FIX: orange side circuit converted to flush inlays (preview, not published)

- **Target:** Make the 33 added orange side-circuit details sit flush with the existing body surface, matching the approved side and three-quarter references.
- **Geometry correction:** A precise face-contact check found that all 33 orange cells have continuous backing immediately inward: 29 are backed by part a (armour) and 4 by part g (metal). Therefore an extra armour slab is not required and would unnecessarily thicken the body. This corrects the earlier preliminary conclusion that a body panel was missing.
- **Exact change:** Kept all 33 orange tokens in part c and marked those exact tokens under `surfaceInlays.c`. Updated the viewer to render those tokens as thin, side-facing emissive planes aligned to the outward face of the existing body, instead of full-depth cubes. The plane offset is only 1% of a voxel to prevent surface flicker; the inlays do not create a raised cube layer. Both mirrored sides are rendered.
- **Voxel counts:** Stored boxes remain 1,145 total. Per-part counts are unchanged: a 462, b 16, c 119, d 82, e 5, f 97, g 69, h 243, i 29, j 23. The 33 original added orange cells are retained as data, but the viewer now renders 66 mirrored orange surface inlays rather than 66 protruding cubes. Solid mirrored boxes are 2,210; surface inlays are 66.
- **Validation before browser preview:** Confirmed all 33 marked inlay tokens exist in part c and every one has a body face directly behind it. No other voxel part or the protected GLB was changed. Interactive rendering, rotate/zoom and visual reference comparison remain to be checked on the fresh preview deployment.
- **Kept / published:** Candidate kept on `preview/orange-side-circuit-detail-2026-12-30`; not merged to main and not published.
- **Not checked:** Mobile-device performance, mobile browser rendering, numerical reference overlay/shape scores and physical export.
- **Next item:** Verify the fresh interactive preview. Assess a separate higher-resolution model pass after the flush-detail preview is reviewed.


## 30 December 2026 — FIX follow-up: correct inlay face offset (preview, not published)

- **User feedback:** The first flush-inlay preview looked visibly wrong.
- **Cause found by code inspection:** The surface planes were offset in the inward direction on both mirrored sides, placing them just behind the body face. This could cause the body surface to cover the orange planes or create inconsistent overlap. The first preview was therefore not visually acceptable; passing load/rotate/zoom checks was not sufficient.
- **Correction:** Reversed the normal offset so both sides sit just outside their respective body faces, and increased the offset from 1% to 2.5% of a voxel to reduce z-fighting while remaining visually flush.
- **Fresh preview:** Redeployed exact branch content to a separate Vercel preview. Confirmed HTTP 200, model status reports 2,210 mirrored blocks and 66 flush inlays, one WebGL canvas, rotate and zoom interactions change the rendered canvas, and no browser console/page errors were reported.
- **Not checked:** Direct visual review on the user's phone; final appearance against the approved reference images still requires visual confirmation. No mobile-device testing performed.
- **Published:** No. Main GitHub Pages viewer and main model remain unchanged.
- **Next:** User reviews the corrected preview before any further change. Higher-resolution modelling remains a separate task.


## 30 December 2026 — FIX follow-up: correct both inlay face mapping and run whole-model regression

- **Target:** Correct the 33 orange circuit inlays only; no voxel coordinates, other parts, materials or GLB changes.
- **Cause:** The previous follow-up reversed the face direction incorrectly. Geometry contact analysis shows the stored-half inlays are backed on +X, so their exposed face is x with outward normal −X. Mirrored inlays are backed on −X, so their exposed face is x+dx with outward normal +X.
- **Exact change:** Updated only the viewer's inlay placement: stored half uses faceX=x and a −X offset; mirrored half uses faceX=x+dx and a +X offset. Plane rotations remain −90° and +90° respectively. Offset remains 2.5% of one voxel. No model tokens or other viewer behaviour changed.
- **Counts:** All stored part counts remain a462, b16, c119, d82, e5, f97, g69, h243, i29, j23 (1,145 total); 2,210 solid mirrored blocks and 66 inlay planes remain. No malformed or out-of-bounds tokens. Existing 20 overlapping cells in the source voxel data are unchanged from main and this fix.
- **Regression checks:** Geometry calculation confirms all 33 original inlays face away from their +X body backing and all 33 mirrored inlays face away from their −X body backing. The edit is confined to the inlay placement block; no other part's geometry transforms, materials or camera logic were changed. A fresh browser render and matched multi-view comparison are still required before deciding whether to keep the candidate.
- **Kept / published:** Pending visual regression gate; not published.
- **Not checked:** Phone display/touch behaviour, numerical reference overlay scores, and visual match to all three approved references.
- **Next:** Deploy a separate preview of this exact branch commit, capture matching front/rear/side/top/three-quarter views, inspect for collateral damage, and keep only if the whole car remains sound.


## 30 December 2026 — FIX validation update: preview created, regression gate incomplete

- **Preview source:** Created separate Vercel deployment from the exact branch viewer and voxel JSON after Git-based deployment failed with `git_info_fail`. Deployment is READY and returns HTTP 200. It is isolated from GitHub Pages/main.
- **Visual inspection actually performed:** Opened the deployed page in Chromium and inspected a screenshot of the default front three-quarter view. The car is visible and the orange side trace is visible on the side surface. This is a single view only; it does not establish that all other areas are undamaged.
- **Interaction checks:** The viewer reports 2,210 mirrored solid blocks and 66 inlays. Automated orbit/zoom attempts did not complete reliably in the sandbox (timed out / browser closed), so rotation, zoom and reset are not recorded as passed for this deployment.
- **Whole-model regression gate:** Not passed yet. Matched before/after screenshots for front, rear, left, right, top and both three-quarter views have not been completed. No overlay/difference maps or reference scores were produced. No phone test was performed.
- **Decision:** Do not ask the user to approve this candidate yet. Keep it on the preview branch for further validation only; do not publish.
- **Next:** Complete reliable multi-view visual and interaction checks on the exact deployment, or stop and report the tooling blocker. Reject the candidate if any collateral damage is found.


## 30 December 2026 — FIX completion: outward-facing side inlays and whole-model regression passed

- **Target / part:** Correct the 33 orange side-circuit inlays in part c so they sit on the actual outside face of the body. This is a viewer-placement correction only; no voxel coordinates or material settings were changed.
- **Exact viewer change:** Stored half uses its x face with an outward −X offset; mirrored half uses its x+dx face with an outward +X offset. The offset remains 2.5% of one voxel. Plane rotations face the corresponding outward normals. The 33 original marked tokens remain in the model, giving 66 mirrored surface planes.
- **Model unchanged:** The voxel JSON blob SHA is identical to the pre-fix version at commit 620a9ca6332705c2feb234b4237abcb058e93aa7 (cf9eae378541e5039df733640a929d7f4076dcd7). Stored total remains 1,145; per-part counts remain a462, b16, c119, d82, e5, f97, g69, h243, i29, j23. The 2,276 mirrored placements split into 2,210 solid blocks plus 66 inlays. No malformed tokens or out-of-bounds coordinates; 20 occupied-cell overlaps are pre-existing and unchanged.
- **Backing / mirror validation:** All 33 stored-side inlays have body backing on their inward +X face; all 33 mirrored-side inlays have mirrored body backing on their inward −X face. Every original token exists under surfaceInlays.c. No other model part or the protected GLB changed; GLB blob SHA remains d0cf894e9848c5cf7ce09d8bdf706f3942708880.
- **Whole-model before/after comparison:** Captured the previous viewer (commit 620a9ca...) and corrected viewer with the same model JSON, viewport, lighting and seven fixed camera positions: front, rear, left side, right side, top, front three-quarter and rear three-quarter. Pixel differences above 8 intensity levels were: front 0; rear 0; left side 1,012; right side 1,035; top 269; front three-quarter 338; rear three-quarter 327. The changed pixels are confined to the orange inlay trace/its edge projection. Front and rear are pixel-identical; body outline, canopy, windows, nose, lights, wheels, arches, spoiler, seats, materials and shadows remain in place. The small top-view difference is the expected outward relocation of the vertical side inlays, not a body/model change. No numeric reference-fit percentage was calculated.
- **Orthographic tool repair:** Fixed a pre-existing indexing typo in tools/render_orthographic.py: the top projection now reads volume[x, y, z] at the selected top y coordinate. The corrected project tool was run on the candidate model and successfully produced all five orthographic views; counts and data validation were reported above. This changes only the inspection tool, not the viewer or model.
- **Interactive preview:** Separate Vercel deployment dpl_Cy8rdrDpkgNzVGh8reCoEzva4RK5 is READY. Share link: https://obsidian-circuit-voxel-gt-preview-gg5mzhtgn-new-project-d9d8.vercel.app/?_vercel_share=OBkAIGmNSEH3WXeqcYXdSdXv6bQRcgTD (share link expires 6 January 2027 at 15:44:56 UTC). Confirmed HTTP 200, exact viewer title, one canvas, 2,210 solid blocks and 66 inlays. Orbit drag, wheel zoom and Reset view were manually tested on this exact deployed link. A 390×844 mobile-size browser emulation at 2× DPR showed the canvas filling the viewport and the Reset button visible. No failed resource responses or page errors in that mobile-emulation run.
- **Decision:** Candidate kept on this preview branch and ready for user review. Not merged to main and not published. Main viewer/model and GitHub Pages remain untouched.
- **Not checked:** Physical Android phone and touch/pinch on a real device; numeric side-reference overlay/outline score; Blender/physical export. The three approved reference files were opened and reviewed, but no quantitative camera fit was claimed.
- **Next:** User reviews the direct interactive preview. Wait for the exact command PUBLISH before copying any viewer files to main; do not start another visual/model change before this candidate is approved or rejected.


## 30 December 2026 — User review: orange-inlay preview rejected

- **User review:** The user reports that the preview is visibly wrong: stray pieces project from the car, and the front bumper/grille and rear spoiler are missing or not represented correctly. The candidate is rejected for review; it must not be published.
- **Reference check:** Re-opened the approved five-view, front three-quarter and rear three-quarter images. They clearly show a complete front fascia with horizontal grille and bumper, plus a distinct rear wing/spoiler. The current interactive preview does not reproduce those features adequately.
- **Correction to previous validation claim:** The earlier pixel-difference comparison only established that the narrow inlay-rendering change altered a limited set of pixels relative to the already-existing voxel viewer. It did **not** establish that the underlying car matched the approved references. The previous statement that the spoiler, nose and lights remained in place was therefore not a valid reference-fit conclusion. Do not repeat that claim.
- **Source comparison:** Compared main and preview voxel JSON. The preview adds exactly 33 one-cell tokens to part c; all other stored voxel parts are identical to main. From the inlay baseline commit 620a9ca to the latest viewer commit 73ef616, the voxel JSON is unchanged; the final viewer change only adjusts the placement of the marked inlay planes. The current voxel model's front/rear feature gaps are not newly deleted by that final viewer-only change. The cause of each protruding piece has not yet been mapped to specific tokens.
- **Preservation:** No model or viewer files were changed during this review. Protected GLB remains untouched. Main/live viewer remains untouched. Preview is rejected, not approved or published.
- **Next:** Do not reuse the rejected preview as an approval candidate. A new reference-led FIX must map the stray geometry and restore the missing front fascia / rear spoiler one defined part at a time, with orthographic overlays and full-model checks before a new interactive preview is offered.
