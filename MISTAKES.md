# MISTAKES.md — Obsidian Circuit Voxel GT

This file records documented failures, rejected attempts, tool limits and fixes. It does not treat unverified ideas as facts.

## Documented failed or rejected work

### Tyre-only size reduction — 30 December 2026
- **What happened:** 10% and 20% tyre compression tests exposed bright inner/body material arcs. The 10% combined test also reduced the rough side-mask overlap estimate from about 80.1% to 77.5%.
- **Why:** The tyre, surrounding arch/body and inner wheel materials interact; changing the tyre alone exposed an existing material conflict.
- **Outcome/fix:** Rejected. No source changes were kept. Do not repeat a tyre-only size change without an authorised coordinated arch/body plan and full regression checks.

### Orange side-circuit detail — 30 December 2026
- **What happened:** User rejected the preview after seeing stray projecting pieces, an incomplete/missing front bumper and grille, and a missing or inadequate rear spoiler.
- **Why:** The earlier multi-view pixel comparison only compared two versions of the same incomplete voxel model; it did not prove reference accuracy.
- **Outcome/fix:** Preview rejected and not published. Later source review found the JSON difference was 33 added orange part-c tokens; the exact source of each protrusion was not identified at that time. Future checks must compare against the registered references as well as before/after model views.

### Lower front grille candidate — 30 December 2026
- **What happened:** User rejected the candidate because the grille change was too subtle; the grille remained dark and the reference's bumper band/grille structure was not reproduced.
- **Why:** The material reassignment did not create enough visible structure.
- **Outcome/fix:** Candidate voxel source was restored to the exact main model blob. No spoiler work followed from this rejected candidate. Build a stronger reference-led fascia only when requested.

### Reset view control
- **What happened:** Reset view did not return the camera to its starting position after orbit, on both baseline and grille candidate.
- **Why:** Same viewer HTML was used for both, indicating a pre-existing viewer-control issue, not a grille regression.
- **Outcome:** Logged as an existing issue. Do not claim reset works unless retested after a fix.

## Daylight environment errors and fixes — 31 December 2026

### Sky dome clipping range
- **What happened:** First sky dome scale was 450,000 while the camera far plane was 500, so the sky could be outside the visible range.
- **Fix:** Sky scale reduced to 400; camera far remained 500. Static source/model checks passed. This fix alone did not establish a rendered result.

### Renderer initialization error
- **What happened:** GitHub-hosted Chromium run 52950308509 reported `Cannot access 'renderer' before initialization` because PMREM generation referenced the renderer before its declaration.
- **Fix:** Moved the single WebGL renderer creation/configuration block before PMREMGenerator creation in `web-viewer/index.html`. Viewer SHA became `dd46f799b4d5d91dc22bd9bc096329daa93b4528`; model SHA stayed `31a75393c22e039c35994d78b3ade991512c3399`.
- **Verification:** Later GitHub Actions Chromium run 52952346139 passed the recorded render, console/network, orbit/zoom and seven-view checks.

## Tool and test limitations

- Vercel browser sandbox reached the account Hobby usage limit; the recorded reset was 1 January 2027 at 00:00 UTC. Reopening/creating the sandbox failed; a mapped session returned `sandbox_stopped`.
- Local Chromium in the execution container could not resolve the Vercel host, and the web browser tool could not access the protected preview.
- **Workaround that succeeded:** GitHub Actions runner with Playwright 1.55 / Chromium 140 / SwiftShader served exact branch files locally after checking their blob SHAs. Run 52952346139 completed successfully.
- This is software-rendered Chromium, not a physical Android GPU/browser or touch test. Never describe it as a phone test.
- The daylight pass has no calibrated matched before/after pixel score. Seven-view captures and geometry/material integrity checks are documented; do not invent a reference-fit score.
- A previous tool-call ceiling interrupted a GitHub inspection. If a similar limit recurs, stop and report which checks remain; do not claim they were completed.

## Prevention rules

- Keep all experiments on new preview branches. Never edit main/live, the protected GLB or the saved checkpoint without explicit user instruction and approval.
- Treat the first result as a draft. Check the whole car, all relevant angles, registered references, geometry, materials and controls—not just the edited area.
- Separate technical render success from the user's visual approval. A READY deployment or HTTP 200 is not proof of correct 3D rendering.
- Record exactly what was tested, what was not tested, the tool/browser used, and the relevant commit/blob SHAs.
- Do not repeat a rejected approach unless the approach is materially different and that difference is explained first.
- No car changes unless the user explicitly requests them. No publication without the exact user command `PUBLISH`.


## Daylight paint washout and weak orange emission — 31 December 2026

- **What happened:** User reviewed daylight Version 1.4 and reported that the dark graphite paint appears flat and pale grey, while the orange circuit appears brown and has little visible glow. The appearance is not approved.
- **Likely cause (not yet proven):** The daylight scene uses strong direct light and broad sky fill with bright sky reflections. The body has high environment reflection strength, which may be lifting the graphite into pale grey. The orange emissive material is partly transparent (opacity 0.48); this may dilute its saturated orange appearance against the bright background. These remain hypotheses until controlled screenshots isolate the causes.
- **Planned fix:** On a new preview branch only, make colour and lighting adjustments while keeping the voxel model JSON byte-for-byte unchanged. Compare matched seven-view screenshots and verify the paint remains dark metallic graphite while orange circuits read as saturated orange with visible restrained glow. No shape changes in this pass.
- **Prevention:** Evaluate colour under the actual daylight environment, not only from material values. Check body panels in sun and shadow, top/side/front/rear views, and orange details against the registered reference images. Do not treat successful WebGL loading as proof of visual quality. Record any remaining limitations.


## Pale graphite paint and weak orange glow — 31 December 2026

- **What happened:** The user reported that daylight Version 1.4 looked pale grey rather than dark metallic graphite on their phone, and that orange circuits looked brown with little glow.
- **Cause found in source and baseline render:** The armour base colour was already dark graphite (#1d232b), but the material was very strongly metallic (0.94), very smooth (roughness 0.16) and had environment reflection strength 1.55. The daylight PMREM environment was almost entirely a bright blue-grey sky, with no dark lower reflection. This made the environment reflection dominate the dark base colour. The existing saved software-rendered browser screenshot also showed a pale blue-grey body, so this was not solely a phone-screen issue. Physical Android display/GPU behaviour was not tested.
- **Orange cause:** Orange group c was partly transparent (opacity 0.48), with emissive intensity 2.7, and the viewer had no bloom post-processing pass. The colour was diluted by what showed through and had no visible bloom halo.
- **Fix made on isolated preview branch:** preview/daylight-graphite-colour-bloom-2026-12-31, based on the daylight branch. Body colour stayed #1d232b; metalness 0.82, roughness 0.24, clearcoat 0.30, clearcoat roughness 0.18, envMapIntensity 0.58. PMREM reflection environment gained a dark neutral lower ground, while daylight key/hemisphere/sky fill were reduced to 2.4/0.72/0.32. Orange group c changed to stronger orange #ff7a12, emissive #ff4800, intensity 3.4, opacity 0.84. Added restrained UnrealBloomPass (strength 0.38, radius 0.22, threshold 1.08).
- **Shape protection:** The complete voxel geometry object is byte-for-byte identical to the source model; all part counts, grid, voxel size and mirror settings remain unchanged. Only material groups a/c and viewer light/reflection/post-processing settings were changed. No wheel, hood, glass or body shape was edited.
- **Prevention:** For dark metallic paint, balance environment reflections and preserve dark lower-hemisphere reflections; do not judge from base colour alone. For emissive accents, verify opacity and tone mapping, and use restrained bloom only when an actual halo is required. Check matched angles and phone-sized emulation; never claim physical phone verification from desktop Chromium.
- **Verification status at time of logging:** Exact source checks and isolated Vercel deployment HTTP checks passed. Matched seven-view/phone-sized browser job 52958048477 is still running; visual success is not yet claimed. No publication.


## Colour preview browser-check route stalled twice — 31 December 2026

- **What happened:** GitHub Actions colour before/after runs 52958048477 (fresh browser page for each view) and 52958560020 (one reused page per model) both completed runner setup and exact source preparation, then remained stuck at the render step. Neither produced its screenshot artifact or final result. Fetching the live job logs returned a GitHub BlobNotFound response while the jobs were in progress.
- **Cause:** Not established. The stall occurs after source preparation, when Chromium starts rendering the 3D scene with the new post-processing pass under software WebGL. Do not claim the bloom pass is broken; the available evidence only shows that this test route did not complete.
- **Action:** Stopped retrying this GitHub Actions browser route after the second stall. Do not present the candidate as browser-render verified. The source checks and isolated Vercel endpoint checks are separate and did pass.
- **Prevention:** Do not keep launching identical long browser jobs when the render step stalls. Choose a materially different verification route before any retry. Keep the limitation visible in the progress record.


## Hood-box overlay alignment mistake — 31 December 2026

- **What happened:** The user noticed that the green outline in `reference/HOOD_BOX_V1_5_OVERLAY.svg` appeared to cut through the hood box visible in the five-view reference. The user stopped Option B and explicitly said not to change the car.
- **Why it happened:** The earlier green outline was a guessed rectangle, not a pixel-traced contour of the visible box. It used an approximate panel mapping and then described its size/location as if the mapping were reliable. The master panel-layout example on `main` explicitly says it is only an approximate starting point and must be re-measured before use as a calibrated overlay. The crop and edge were not independently checked at enlarged scale before stating the 13×13 estimate and the 3 / 4–5 grid-step offsets.
- **Correction:** Retracted the earlier reference size and position estimates. The old file `reference/HOOD_BOX_V1_5_OVERLAY.svg` was replaced with a clear SUPERSEDED warning. A new reference-only crop pair was saved as `reference/HOOD_BOX_REFERENCE_CROP_RECHECK.svg`, showing the same top-view crop clean and with a visual edge guide. The guide is explicitly not a calibrated contour or measurement. Current result: exact reference size and position are **not established**; no reliable grid-step difference can be reported from the old overlay.
- **Option B status:** Cancelled. Option B was only a written recommendation; no Option B car preview or new hood-fix branch was created. No model, viewer, live site, checkpoint, or protected GLB was changed.
- **Prevention:** Before any future hood-box measurement, first confirm the correct crop and trace every visible outer edge against the original reference pixels. Use a validated per-panel calibration (not the example values alone) and at least two independent landmarks in the same panel. If any boundary merges into the hood or the crop does not line up cleanly, stop and report it as unmeasurable; do not convert a visual estimate into grid steps. Never reuse the withdrawn overlay for a shape edit.
- **Checks not done:** No car edit, no model preview, no wheel-arch or other-part inspection, and no physical-device test. The new SVG's saved content was fetched back and checked for the embedded reference image, two matching crop panels and its uncertainty note; its rendering in an external browser was not independently tested.


## Hood scoop refit draft checks and deployment input correction — 31 December 2026

- **Draft geometry issue found before saving:** The first proposed shorter side-rail position began one block too far forward to touch the rear base cross-member. A six-neighbour cell check identified newly added support cells not joined to the main scoop assembly.
- **Cause:** The rail was shortened and moved inward without keeping its rear end connected to the rear lower support.
- **Fix:** Start the narrowed side rail at z=72 and keep its 12-block span; this reconnects the rear support. Re-running the voxel audit found no isolated newly added cells, no new overlap cells and no out-of-bounds/malformed tokens. The draft with the loose support was not saved to the preview branch.
- **Prevention:** After changing the scoop footprint, run a local 3D connected-cell check over the complete lid/base/neck/support assembly before saving; do not rely only on token bounds or part counts.
- **Deployment input error:** The first Vercel create request used `target: "preview"`, which that API rejects because the accepted explicit target values are production, staging or a custom environment. No deployment was created by that request. Retried with target omitted; Vercel then created the intended default preview deployment, READY and with target null/no alias.
- **Prevention:** For Vercel API deployments, leave target omitted for a normal isolated preview; verify returned target and aliases before sharing.

## Left-side outline preview — Git-linked deployment failure and fallback — 31 December 2026

- **What happened:** The Git-linked Vercel deployment for `preview/left-side-outline-overlay-2026-12-31` failed with `git_info_fail` before serving the page.
- **Cause:** Vercel's Git-source deployment request failed while resolving Git information. The available error did not identify a more specific cause.
- **Fix:** Did not repeat the same Git-linked request. Deployed the exact HTML, model JSON and registered reference image directly as source files instead. That deployment reached READY; the page, model JSON and reference image endpoints each returned HTTP 200.
- **Prevention:** If Git-linked deployment reports `git_info_fail`, use a materially different source-file deployment path and verify every required endpoint before sharing.
- **Limit:** The page's client-side canvas comparison and slider were not tested in a real browser session; HTTP 200 confirms files are served, not that the visual overlay renders correctly. No car/model/viewer source was changed.


### Wrong panel selected in left-side comparison — 31 December 2026
- **What happened:** The user reported that the comparison showed the FRONT view instead of the bottom-left LEFT SIDE panel.
- **Cause:** The page used hard-coded source crop pixels that were not scaled to the reference image's native dimensions.
- **Fix:** Replaced the crop with native-dimension percentages matching the user's requested 3%–49% across and 63%–89% down. Rebuilt the model projection with full voxel rectangles and left-facing orientation. Created a new preview branch from the newer Candidate 06 branch; no car data was changed.
- **Prevention:** Always read the reference image's native width/height and express panel crops as proportions of those dimensions. Visually inspect the selected panel before mapping model coordinates.
- **Verification limit:** Deployment and all three asset endpoints returned HTTP 200. The browser canvas output and fade slider were not visually tested in a live browser; do not call the overlay fully verified.


### Left-side wheel-centre marks and baseline cleanup — 31 December 2026
- **What happened:** User reported both green wheel-centre dots were above the visual centres of the reference hubs and asked to check a thin blue line along the bottom.
- **Measurement:** Re-opened the original five-view sheet and measured the two LEFT SIDE hub centres in source-image pixels at approximately front (226,725) and rear (648,725). Converted those coordinates through the exact crop (x 3%–49%, y 63%–89%) into canvas coordinates. These are pixel readings from the raster image, not grid estimates.
- **Baseline:** The thin horizontal line below the car is the printed ground/reference baseline, not vehicle geometry. Added a bottom-row long-horizontal-run filter to exclude it from the difference mask while retaining the wheel/tyre pixels.
- **Prevention:** Calibrate marks against the visible hub centres in the source image, not a fixed percentage of the cropped canvas. Exclude long printed baselines from silhouette masks.
- **Verification limit:** New Vercel deployment is READY and page/model/reference endpoints returned HTTP 200. The browser-rendered overlay and slider were not run in a live browser, so actual dot placement and baseline removal are source-measured but not visually confirmed in the rendered page. No car model was changed.


### Left-side comparison broke after wheel-mark coordinate update — 31 December 2026
- **What happened:** The user reported the new comparison rendered the car area blue and the green wheel guides missed the hubs.
- **Cause found:** The updated page reused the newly converted reference hub Y coordinate as the vertical anchor for the model projection. The original working page used a separate projection anchor (H * 0.673); changing it shifted the projected model away from the reference and made the difference mask show widespread blue.
- **Fix made:** Started again from preview/left-side-outline-crop-fix-2026-12-31 (the li3kk63ux version). Kept its original model projection anchors unchanged. Converted the full-sheet hub pixels into crop coordinates for the green marks only. Retained the ground-baseline exclusion. Saved on preview/left-side-wheel-marks-only-2026-12-31; only left-side-outline-comparison.html changed. Model JSON was not edited.
- **Prevention:** Keep reference marker coordinates and model projection anchors as separate variables. Do not use a corrected marker position to re-anchor an otherwise working model projection.
- **Verification limit:** Source was fetched back and the separate anchors/ground-line filter were confirmed. A browser-rendered screenshot could not be produced in this session, so the final overlay is not visually verified and no preview link should be presented as checked.


### Wheel comparison preview redeployed with model hub dots — 31 December 2026
- **User request:** Deploy the corrected comparison branch and add white dots for the model's own wheel centres, without changing anything else.
- **Change:** Added two white dots at the existing model projection wheel-centre anchors (frontX/rearX and modelWheelY). Green reference markers remain separate. Added legend labels only. The reference crop, red/blue overlay, model projection, and ground-baseline filter were otherwise kept unchanged.
- **Branch/commit:** preview/left-side-wheel-marks-only-2026-12-31, commit 65f2fead2dac25342b062c7d1689c24bdd0e0460.
- **Deployment:** Vercel preview dpl_FTVGERnQjqkC3YPdzGN11VJzh6n6, READY. Page, model JSON, and reference image returned HTTP 200.
- **Visual check:** No browser screenshot was available. User will inspect on phone and send a screenshot. Do not claim visual verification.
- **Car protection:** No car/model data changed.


### Left-side comparison hub alignment — 31 December 2026
- **What happened:** User reported the white model wheel-centre dots were about one block above the reference wheel middles and asked to remove the green guide lines.
- **Cause:** The model projection's vertical anchor was one model block too high relative to the requested hub alignment.
- **Fix:** On a new isolated branch, shifted the complete model projection down by one block, so the white dots remain attached to the model. Removed the vertical green guides while keeping the green reference hub dots.
- **Prevention:** Move the model projection and its model markers together; keep reference markers independent. Remove guide strokes without deleting the reference centre dots.
- **Verification:** Saved page fetched back; only the comparison HTML changed. Model JSON SHA stayed identical to the source branch. New Vercel deployment is READY; page, model and reference endpoints returned HTTP 200. Browser-rendered overlay and physical phone view were not independently checked.
- **Car protection:** No car/model/viewer, main/live, checkpoint or protected GLB changes.


### Left-side comparison: one-block model shift and green-line removal — 31 December 2026
- **What happened:** User said the white model hub dots sat about one block above the reference wheel middles and asked to remove the green vertical guide lines.
- **Cause:** The comparison page's model projection anchor was one block too high for the hub alignment requested. The green vertical strokes were drawn separately from the green reference hub dots.
- **Fix:** Started from `preview/left-side-wheel-marks-only-2026-12-31` on new branch `preview/left-side-hub-alignment-r2-2026-12-31`. Shifted the full model projection down by one block by adding one model scale step to its vertical anchor; white model hub dots use that same anchor. Removed only the green vertical strokes and retained the two green reference hub dots.
- **Prevention:** Keep model drawing and model hub dots on the same projection anchor. Draw reference hub dots independently; do not add guide lines unless requested.
- **Verification limit:** Fetched the saved page back and checked the one-block offset, attached white dots, and absence of green guide strokes. Deployed preview is READY; comparison page, model JSON and reference JPG returned HTTP 200. No browser-rendered screenshot or physical phone check was available, so visual hub centring is not independently confirmed.
- **Car protection:** Only `left-side-outline-comparison.html` changed. Model JSON stayed at SHA `3c6712be29f2e8d3bf32b34f323adc9c0e2e2052`; no car, viewer, main/live, checkpoint or protected GLB changes.


### Hood scoop screenshot job — orthographic renderer failure — 31 December 2026
- **What happened:** The free GitHub Actions screenshot job was added on isolated branch `preview/hood-scoop-check-2026-12-31`. Two runs (52979180337 and 52979225205) failed before producing screenshots or an artifact.
- **Cause:** The existing `tools/render_orthographic.py` top projection contains a NumPy indexing error at line 105: `volume[x, ys[-1]]` returns a row/slice rather than the single cell at `volume[x, ys[-1], z]`. Assigning that slice to `top[x, z]` fails. The workflow's first two commits both called this existing renderer, so the second run repeated the same underlying failure.
- **Fix attempt / status:** A different, self-contained projection script was committed to the screenshot branch so it no longer calls the faulty renderer. That replacement has **not been run or verified**. Per the two-failure stop rule, do not launch another attempt in this session.
- **Prevention:** Add a small top-view indexing test before running the full orthographic job. Keep any renderer repair or screenshot experiment on a separate tools-only preview branch; never change the car model as part of screenshot setup.
- **Impact:** No screenshot was produced. No model JSON, viewer, materials, main/live branch, checkpoint or protected GLB was changed.


### Hood scoop flat-projection check — 31 December 2026
- **What happened:** The first two screenshot runs using the shared orthographic renderer failed. A separate Pillow script was then used to draw directly from the Version 1.5 voxel blocks. It completed successfully and produced side, front and top PNGs plus both registered reference images. The artifacts were downloaded and opened for visual inspection.
- **Finding:** The separate script avoids the renderer's NumPy top-view indexing fault. Its output is a flat voxel projection, not a lit 3D/browser render. The tight top projection shows the cap and base rim, but cannot show the hidden ribbed surfaces under the cap; the side projection is a silhouette and does not reproduce the reference's perspective depth. Do not treat flat projections as a full visual match.
- **Prevention:** Use these views to confirm block envelopes and face placement only. Use the reference perspective for depth/visual judgement; do not claim rendered appearance from flat colour projections.
- **Car impact:** None. Only the screenshot workflow on the isolated check branch changed; Version 1.5 voxel JSON stayed unchanged.


### Hood scoop short-base preview — deployment and visual-check limits — 31 December 2026
- **What happened:** The Git-linked Vercel deployment for `preview/hood-scoop-short-base-2026-12-31` ended in ERROR. A separate direct-source deployment then reached READY, but the browser inspection route could not open the deployment; the local network request also failed before connecting.
- **Cause:** The first deployment route failed without a usable preview. The second route was created successfully, but this session could not reach it through the available browser/network checks. Do not assume READY means the page or 3D controls were visually checked.
- **Workaround/status:** A 24-hour share link was created for the direct-source deployment. It has not been visually opened or verified in a browser. The GitHub Actions after-view workflow did not return a run in the available run lookup, so no after orthographic images were produced.
- **Prevention:** Verify the exact deployment page and model in a browser before presenting it as a tested preview. If the browser cannot reach it, state that limitation and do not claim model visibility, orbit/zoom, or image comparison.
- **Impact:** The model edit is saved only on the new preview branch. No main/live, checkpoint, selected source branch or protected GLB change. No approval or publication.



## Fine-grid hood scoop experiment — 31 December 2026

- **Width correction:** An earlier layer note reported a 13-block base width, based on an older/broader bound. The saved refit commit `d277e95493e9c4db5ef268fb377aad2b557914f8` has the actual base at x=17–27 inclusive: **11 blocks wide**, z=72–83 inclusive: **12 long**, y=21–24 inclusive: **4 high**. Lid is 9×9. Use the refit source dimensions, not the older 13-wide note.
- **Screenshot runner failure:** First workflow run 52983422286 used `ubuntu-latest`, which resolved to Ubuntu 26.04; Playwright 1.55 does not support that runner. Changed to `ubuntu-24.04`; later screenshot run succeeded.
- **Screenshot push race:** Run 52983994602 rendered all views but failed to push because a newer reference-crop commit reached the branch while the job was running. The save step now rebases its screenshot commit onto the latest branch before pushing. Run 52983999997 completed successfully and saved screenshots.
- **Reference crop scale:** The registered sheet file is 2688×1512 while the displayed panel coordinates were measured on a 1648×928 rendition. Initial crops used the displayed values as native pixels and selected the wrong region. The crop script now scales both axes to the file's actual dimensions; the corrected side/front/top crops were opened and visually inspected.
- **Vercel deployment route:** Git-linked preview deployment dpl_BGDDMR18vR1kxqnzSpAfqVPiTqZX failed with `git_info_fail`. Switched to a direct-source deployment. Deployment dpl_8iBb4bVahstQTy7xddv8iEpBmXLF reached READY; viewer, comparison page, model and sample PNG endpoints returned HTTP 200.
- **Visual result/remaining issue:** Fine-grid conversion preserves the old scoop's physical envelope and gives a separate 2/3-size grid, but the before/after side silhouette remains essentially the same. The opened experiment side view still looks flatter/boxier than the reference; faint fine-grid seams are visible in the top view. These are not approved or resolved. Do not describe the scoop as a completed reference match.
- **Prevention:** Check saved coordinates from the exact selected commit before quoting dimensions. Scale crops using native image size. Pin the tested runner version. Rebase screenshot output before pushing. Inspect the actual images, not just successful render status. Distinguish grid conversion from a real contour redesign.
- **Verification limit:** Screenshots were captured at 720×480 in GitHub Actions Chromium with no recorded console/network errors. They are software-rendered desktop captures, not a physical Android display/touch test. Whole-car before/after screenshots show no obvious collateral changes, but the scoop shape still needs user review.
- **Car protection:** The experiment branch is `preview/hood-scoop-fine-grid-2026-12-31`, created from exact commit d277e954. No main/live, checkpoint or protected GLB changes. Not approved or published.


### Hood scoop comparison framing — 31 December 2026
- **What happened:** The first automated side/front captures were orthographic but framed too wide, and the visible sky made the background look washed out. They were not a fair scale-matched reference comparison.
- **Why:** Clean mode hid the floor and fog but still rendered the Sky object; the orthographic frustum was too tall for the small scoop target.
- **Fix:** Hide the Sky object in clean mode, disable bloom for clean captures, use a 16:9 720×405 viewport, and tighten the side/front orthographic zoom. Re-captured on the isolated hood-scoop preview branch.
- **Verification:** GitHub Actions run 53002132874 passed; saved side/front/top and whole-car images were opened and inspected. No capture browser errors were recorded.
- **Prevention:** Inspect the first capture before judging the model. Match aspect ratio and subject scale to the reference crop, and keep sky/fog/bloom out of shape-comparison images.


### Hood scoop rebuild was misaligned and visually broken — 31 December 2026
- **What happened:** User checked the preview and reported the cap/neck covered only one half of the ribbed base, leaving the other half open; the lights appeared as dots inside the hollow base plus a separate glow under the cap; and the cap had no visible stepped rear edge.
- **Why:** Fine-grid originY was incorrectly zero instead of 15.75; the fine mirror clipping plane used 34.5 rather than the true centre 33.75; the first replacement lights were positioned below the cap instead of on the old base's front face. The original side/front screenshots were also not sufficient to reveal the bad alignment.
- **Fix:** Re-read the exact old base tokens and established full mirrored bounds X17–28, Y21–25, Z72–84, with high Z as front. Rebuilt a closed, centred base, centred neck, cap with two raised rear steps and three front-face plus lights; corrected fine-grid origin and mirror logic. Strengthened the centre light stroke after opening the first corrected front capture.
- **Verification:** GitHub Actions run 53005673191 passed. The latest side/front/top and whole-car captures were opened; front shows three plus lights, whole-car comparison shows no visible collateral changes, and no open half is visible. Coarse geometry/material definitions remained unchanged.
- **Prevention:** Before any fine-grid edit, calculate fine-grid origins and mirrored centre from the viewer transform and exact source tokens. Confirm front direction from the model prompt and face coordinates. Check centre seam, front face and full width in screenshots before claiming a shape is correct. Never treat JSON validity or a successful browser run as proof of geometry correctness.


### Hood scoop source-branch measurement correction — 31 December 2026
- **What happened:** A later repair pass initially rebuilt the scoop using the older 12-block base from the refit branch. This was inconsistent with the user's earlier explicit approval to shorten the base to 9 blocks.
- **Why:** The measurement read the older refit branch instead of the approved `preview/hood-scoop-short-base-2026-12-31` source.
- **Exact correct source:** Short-base commit `c1e1bdc5aa59225a36d1208cd93ae84ad1736352`; base bounds X17–28, Y21–25, Z75–84 (11×4×9). High Z is the front; front face Z83–84. Original cap footprint remains 9 blocks at Z73–82.
- **Fix:** Changed the rebuilt base and ribs to the exact 9-block footprint, kept the original 9-block cap position, centred the neck under it, kept the three plus lights on the front face, and reran the full screenshot workflow.
- **Verification:** Run 53006518252 passed. Latest side/front/top and whole-car screenshots were opened. Three plus lights are clear; the ribbed base is complete; the rear steps are visible; no other visible car changes or obvious gaps/floating blocks were seen.
- **Prevention:** Before measuring any part, check all later approved preview branches and follow the most recent user-approved geometry, not merely the earliest refit. Record the chosen source branch and its exact coordinates before rebuilding.


### Hood scoop comparison baseline corrected — 31 December 2026
- **What happened:** The first successful after-captures compared against the older 12-block refit base, even after the model itself had been corrected to the approved 9-block base.
- **Why:** The visual workflow still had `BASE_SHA` set to the refit commit rather than the short-base commit.
- **Fix:** Changed the workflow baseline to `c1e1bdc5aa59225a36d1208cd93ae84ad1736352`, then reran the full capture job.
- **Verification:** GitHub Actions run 53006985266 passed. Matched before/after side, front, top and whole-car images were saved and opened. No browser errors were recorded. The comparison now uses the correct approved base.
- **Prevention:** Keep the screenshot workflow's base SHA tied to the exact user-approved source branch. A correct after model with the wrong before model is not a valid comparison.


### Hood scoop disappeared in live preview — fine-grid Y origin buried the rebuild — 31 December 2026
- **What happened:** User reported the preview had no visible cap, neck or three plus lights and showed only a hollow ring.
- **Why:** All 23 fine-grid source boxes were loading and mirroring to 46 instances, but `originY=15.75` translated them below the hood. The fine renderer uses `(y-originY)*fineUnit`; the base floor landed at Y=0.403 while the hood top is Y=1.302. The 16 original coarse scoop tokens had been removed, leaving no visible old scoop when the replacement was hidden inside the body.
- **Why the previous check missed it:** `focus=scoop` screenshot mode culled nearby coarse car geometry, including the hood context. That close crop could show replacement pieces without revealing that the real hood would occlude them. The earlier claim that the scoop was closed/visible was wrong and must not be repeated as verified.
- **Fix:** Set `fineGrid.originY=-6`, which maps the base floor at fine Y25.5 exactly to the hood top Y=1.302. Kept all shape dimensions/materials unchanged. Removed coarse-geometry culling from close-up focus mode and moved the close-up camera to the actual scoop height. Clarified the status text to report 23 source boxes / 46 mirrored instances.
- **Verification:** First screenshot run 53008771882 failed only because the capture script still waited for the old status text "blocks"; it now waits for "scoop instances". Corrected full-context run 53009262468 passed. Side/front/top/whole-car/orbit/zoom screenshots were opened; no browser errors were recorded. Three plus lights are visible in front view, raised cap/neck/base in side view, and no visible collateral changes in the rest of the car.
- **Prevention:** Never use a scoop-only crop that removes the surrounding hood for a fit/occlusion check. Confirm the fine-grid world transform mathematically against the old coarse hood coordinates, then render the full car with a close camera. Keep the screenshot script's wait text aligned with viewer status wording. A loaded instance count is not proof that geometry is in the correct place.


### Hood scoop still broken after shape-fix preview — 31 December 2026
- **What happened:** User checked the preview and reported the base floating/shifted above the hood with an open hollow area and orange glows, no visible three plus lights, a thin black bar at the cap's front corner, and only one flat rear tab.
- **Why the prior fix was unsafe:** The previous shape pass added two small front-face boxes to group `a` which could read as a stray bar, changed the rear step to tiny tab-like geometry, and altered the neck/base grouping without a fresh full-context visual check. The prior screenshot job never completed, but a preview was shared anyway. The original four light source boxes were retained in JSON, yet that does not prove they render visibly.
- **Fix/prevention:** Start from the last visually verified height-origin branch, not the unverified shape-fix branch. Preserve the original four light source boxes and verified transform. Confirm base bottom-to-hood contact with the exact transform, close the base, keep ribs inside the fascia, and capture/open full-context side/front/angled debug screenshots before sharing. Do not claim the lights or contact are fixed based on JSON alone.


### Hood scoop cap layer missing and front wall gap — 31 December 2026
- **What happened:** User reported the colour-coded side preview had no visible blue cap (the upper T-shaped block appeared entirely green) and a large gap behind the tall yellow front wall.
- **Cause found:** The debug classifier assigned fine-grid group-a boxes 0–5 to the yellow base and box 6 to the green neck; there was no separate cap source box in the saved scoop geometry. The green neck ended at Z=123 while the yellow front wall began at Z=124.5, leaving a 1.5 fine-grid-unit gap.
- **Fix attempted:** On isolated branch `preview/hood-scoop-cap-front-join-2026-12-31`, added a blue cap slab above the neck and a green bridge from the neck to the front wall. The existing hood-contact base and purple rear-step boxes were left unchanged. Updated the debug classifier so the new cap and bridge show as blue and green respectively.
- **Verification:** Screenshot run 53015786276 was queued; at the time of this note it had not yet completed its browser capture step. Do not claim the rendered result is fixed until side/front/angled screenshots are opened and inspected.
- **Prevention:** Keep a separate source box and explicit debug-layer rule for each visible layer. Check adjoining Z bounds for front-wall/neck continuity and verify the blue cap is actually visible in the side and angled images.


### Latest outlined scoop preview did not produce fresh local screenshots — 31 December 2026
- **What happened:** The new outline branch has a READY isolated Vercel deployment, but the attempt to capture its side image directly with local headless Chromium timed out. No updated side/front/angled PNGs were produced from that branch in this session.
- **Why:** The local headless browser did not complete the external Vercel page load/render before the command timeout. The reason is not confirmed; do not label this a model or viewer error.
- **Workaround/status:** A previous GitHub Actions run (53015786276) successfully produced and saved side/front/angled images for the earlier cap-only draft. Those were opened and showed the blue cap, three plus lights, and a remaining lower front-wall gap. They predate the full-height bridge and outlines, so they are diagnostic only.
- **Prevention:** Do not reuse old captures as proof of a newer branch. Verify each requested screenshot's branch/commit matches the deployed source. If capture cannot complete, share only the verified READY preview link and state that new screenshots are not checked.


### Hood scoop screenshot artifact action pin — 31 December 2026
- **What happened:** The first artifact-workflow update used an incorrect full commit SHA for `actions/upload-artifact`. GitHub Actions run 53017365326 stopped at job setup before the screenshot capture began.
- **Cause:** The action commit identifier was copied incorrectly; the version was not checked against the official release before saving the workflow.
- **Fix:** Replaced it with the verified v4.6.2 commit `ea165f8d65b6e75b540449e92b4886f43607fa02`. The workflow now uploads the three debug PNGs and `debug-check.json` as a run artifact and no longer pushes screenshot files back into the preview branch.
- **Prevention:** Verify the exact action version and full commit SHA from the official action release before editing the workflow. Keep screenshot outputs in immutable run artifacts rather than committing generated PNGs over shared branch files.
- **Impact:** No voxel model, normal-view materials, main/live site, checkpoint or protected GLB was changed.


### Issue 16 Blender build falsely passed while producing no model — 1 January 2027
- **What happened:** The first Issue 16 workflow run was marked successful and uploaded an artifact, but the artifact contained only the two reference sheets; no Blender file or render images were produced.
- **Cause found from the actual GitHub Actions log:** Ubuntu installed Blender 4.0.2. The script selected BLENDER_EEVEE_NEXT, which is not a valid engine in Blender 4.0.2. Blender printed a Python traceback but returned exit code 0, so the shell and artifact upload continued.
- **Fix:** Switched the script to Blender 4.0's supported BLENDER_EEVEE engine, removed unsupported/obsolete weighted-normal modifier use, added explicit checks for the saved Blender file and all five PNG renders, and enabled Blender's --python-exit-code 1 option so script errors fail the workflow.
- **Prevention:** Never trust a green Actions status alone for Blender background scripts. Check the log for tracebacks and require each expected output file to exist and be non-empty before uploading an artifact.
- **Impact:** No car model, existing viewer, main branch, checkpoint or protected GLB was changed by the failed run. The issue was limited to the new Issue 16 preview build.


### Issue 16 Blender could not start because EGL runtime was missing — 1 January 2027
- **What happened:** Both corrected Issue 16 build runs reached the render step but Blender aborted before running the model script with `Couldn't open libEGL.so.1`.
- **Cause:** The Ubuntu Blender package was installed without the EGL runtime library in this workflow's dependency list.
- **Evidence for the fix:** The earlier successful car Blender workflow on preview/car-render-output-folder-fix-2026-12-31 explicitly installs `libegl1`; its GitHub Actions run 53058235976 completed all render and artifact steps successfully.
- **Fix:** Added `libegl1` to the Issue 16 workflow's apt install list. This is a dependency change, not a model or script workaround.
- **Prevention:** Carry forward the proven Blender runner dependencies from the successful project workflow, and confirm Blender starts before attempting renders.
- **Impact:** The Issue 16 asset has not yet been generated. No existing car, live viewer, checkpoint or protected GLB was changed.


### Issue 16 detail patch did not replace side-glass block on first pass — 1 January 2027
- **What happened:** A script edit added a trapezoid-glass helper, but the replacement of the old side-window loop did not match the exact source text. A first verification check showed the new helper was unused and the old window loop remained.
- **Cause:** The replacement pattern was based on an assumed block rather than the exact current file contents.
- **Fix:** Re-read the saved script around the cabin loop, replaced the exact block, and verified that the old block was gone and the new side-glass and stepped side-light code was present before proceeding.
- **Prevention:** After every scripted text edit, verify the exact old text is absent and the intended new code is present in the saved GitHub file before calling the edit complete.


### Issue 16 detail build stopped on an orphaned indentation line — 1 January 2027
- **What happened:** The detail-pass Blender build failed immediately with an IndentationError at the spoiler-support line.
- **Cause:** The rear light loop was replaced, but the spoiler-support line retained indentation from the old loop and was left without a parent block.
- **Fix:** Moved spoiler supports into their own explicit two-side loop and saved the correction in the Issue 16 preview builder.
- **Prevention:** When replacing loop blocks, inspect the complete surrounding section and verify that every indented line belongs to an active block before triggering a render.
- **Impact:** The failed run created no new model or renders. Previously successful draft artifacts remain available; no existing car or protected asset was changed.


### Issue 16 GLB export failed because Blender's glTF exporter could not import NumPy — 1 January 2027
- **What happened:** The one-time export workflow downloaded the existing Blender draft and installed Blender 4.0.2 successfully, but the GLB export stopped before creating the browser model.
- **Cause:** Blender's bundled Python could not find the NumPy module required by its built-in glTF exporter. This is a missing export-time dependency, not a problem with the saved Blender model.
- **Fix planned:** Add Ubuntu's `python3-numpy` package and expose `/usr/lib/python3/dist-packages` through `PYTHONPATH` for the export command. Then rerun the export once.
- **Prevention:** Check the Blender exporter imports, not just whether Blender itself starts. Require the GLB output file to exist and be non-empty before committing it.
- **Impact:** No Blender source, car geometry, existing viewer, main/live site, checkpoint or protected GLB was changed. The export attempt did not produce or commit a GLB.


### Issue 16 Vercel preview deployment failed at Git source lookup — 1 January 2027
- **What happened:** A preview-only deployment was created in the existing `new-car-model-preview` project using the Issue 16 viewer branch and exact commit `4901dce20d63febbb67f55186cee213e63d86508`. Vercel returned `ERROR` with `git_info_fail` before build logs appeared.
- **Cause:** Vercel could not resolve the Git source information for this manually requested deployment. The deployment event endpoint returned no build events, so the exact underlying Git lookup cause is not confirmed.
- **Fix planned:** Check the existing project's Git integration and deployment source metadata, then use a supported preview deployment path. Do not change SSO protection or production settings.
- **Prevention:** Confirm Vercel can resolve the exact repo, branch and commit before creating a deployment. Verify a preview deployment reaches build state before treating the viewer as published.
- **Impact:** The deployment failed before a usable preview was created. The existing production/live site and SSO settings were not changed. The separate GitHub preview branch and GLB export remain saved.


### Issue 16 Vercel Git project creation blocked by missing GitHub Login Connection — 1 January 2027
- **What happened:** After the existing Vercel project deployment failed with `git_info_fail`, attempted to create a separate Git-linked preview project for `bobbillbob132754-maker/MobileFPS_AssetWorkshop`. Vercel rejected the request before creating a project.
- **Cause confirmed by Vercel:** The account needs a GitHub **Login Connection** before Vercel can link this repository. Team Git deployment context also returned no linked Git projects.
- **Fix needed:** User must add/connect GitHub as a Login Connection in Vercel account settings, then retry the Git-linked preview project once. Do not retry before that account connection is in place.
- **Prevention:** Check Vercel Git deployment context for a linked repository and Login Connection before attempting Git-based deployment. If missing, request the user's account action instead of repeating deployment calls.
- **Impact:** No new Vercel project was created. Existing project, SSO protection, domains, live site and production deployment remain unchanged. The saved Issue 16 viewer branch and 801,016-byte GLB remain intact.


### Issue 16 direct Vercel upload: staging target and access check — 1 January 2027
- **What happened:** The GitHub Login Connection was still absent, so a separate Vercel project was created without Git linking and the exact saved viewer HTML plus 801,016-byte GLB were uploaded directly. The first direct upload defaulted to the new project's `production` target even though a preview target was requested; this was isolated to the newly created project and did not touch the existing live project or domains.
- **Fix:** Repeated the direct upload with Vercel's supported `staging` target. Deployment `dpl_3Ezj8aMRbxz7fxDZd8XC7ECZcRZA` reached READY in project `issue-16-blue-purple-preview`. It uses the saved branch source at commit `4901dce20d63febbb67f55186cee213e63d86508`.
- **Remaining blocker:** The new project's default SSO protection is enabled. The web inspection tool could not open the protected URL, so the page, GLB display, controls and phone experience are not visually verified. Do not create a protection-bypass share link or change SSO settings without the user's explicit permission.
- **Prevention:** For file-based Vercel uploads, use `target: staging` (not `preview`) to avoid the first-deployment production default. Inspect the returned target and project SSO state, then verify the actual page before calling it a working preview.
- **Impact:** The existing `new-car-model-preview` project, its domains, SSO settings, main/live site, checkpoint, protected GLB and car geometry remain unchanged. The new isolated project has one initial production-target deployment and the current READY staging deployment; neither is the existing live site.


### Issue 16 viewer diagnostics runner — 1 January 2027
- **What happened:** First browser-test run 53121026719 failed before Chromium installation because GitHub's current `ubuntu-latest` runner resolved to Ubuntu 26.04, which Playwright 1.55 does not support.
- **Cause:** The runner image moved beyond the OS versions supported by the pinned Playwright browser package.
- **Fix:** Pinned the isolated diagnostics workflow to `ubuntu-24.04` and Node 24. The second run, 53121075726, passed all automated checks and uploaded the screenshot artifact.
- **Prevention:** Pin browser-test runners to a Playwright-supported Ubuntu image; do not use a floating `ubuntu-latest` for a pinned browser version without checking compatibility.
- **Impact:** Only the diagnostics workflow changed. No car geometry, Blender asset, GLB, live site, main branch, checkpoint or protected asset changed.


### Issue 16 viewer floor hid the wheels after recentering — 1 January 2027
- **What happened:** The first phone-size camera adjustment made the side view fit the screen, but the visible model looked like a flat band and the wheel faces were hidden by the studio floor.
- **Cause:** The viewer translated the model so its bounding-box centre became (0,0,0), but left the floor/grid at fixed Y values near zero. That placed the floor through the recentered car instead of below its tyres.
- **Fix:** Set floor height from the measured model height after recentering: `groundY = -size.y / 2 - 0.08`; place the grid just above that floor. Also set the side camera to the negative-X viewing side used by the Blender side reference. The final run 53122686055 passed and its side screenshot visibly shows both wheels.
- **Prevention:** Whenever a model is recentered, derive the floor position from its new bounding box rather than keeping a fixed world-space floor height. Inspect the actual side screenshot for visible tyres before considering the camera fixed.
- **Impact:** Viewer HTML only. No Blender geometry, material, Issue 16 GLB, existing car, main/live site, checkpoint or protected GLB was changed.


### Issue 16 high-resolution preview pass started duplicate Blender builds — 1 January 2027
- **What happened:** The builder-script update triggered run 53123455918. A separate later commit updating the matching build workflow triggered run 53123483327 as well. Both were still in the five-view render step when checked; neither had produced an artifact yet.
- **Cause:** Two commits were pushed separately, and each touched a path matched by the build workflow's push filter.
- **Handling:** Treat the newer run 53123483327 as the authoritative build because it also includes the explicit 2000×1440 PNG verification step. The older run is a duplicate attempt, not a separate model candidate. No new render result or visual pass is claimed while both jobs remain in progress.
- **Prevention:** Batch related builder and workflow changes into one commit before pushing, or set a branch-scoped Actions concurrency group so a newer build replaces an older in-progress build.
- **Impact:** No model geometry, materials, Issue 16 GLB, existing Obsidian car, main/live site, checkpoint or protected GLB changed. The duplicate work is limited to the two Blender render jobs.


### Issue 16 cabin preview GLB export missed NumPy — 1 January 2027

- **What happened:** The cabin-only draft's seven 2000×1440 Blender renders completed and passed image checks, but the GLB export step failed. The workflow stopped before committing a new preview GLB or uploading the render artifact.
- **Cause:** Debian's Blender 4.0.2 Python could not import the system NumPy package. The workflow installed Blender and Pillow but omitted python3-numpy, and Blender did not automatically include /usr/lib/python3/dist-packages on its module path.
- **Fix:** Add python3-numpy to the same runner's apt install, run Blender export with PYTHONPATH=/usr/lib/python3/dist-packages, and upload the render artifact even if a later step fails. This matches the working pattern already recorded in the earlier Issue 16 one-time export workflow.
- **Prevention:** Keep Blender export dependencies in the build workflow and validate the exported GLB header/declared length before saving it to the preview branch.
- **Impact:** No updated GLB was committed; no Vercel deployment was made. The car edit remains on the isolated cabin preview branch. Main/live, checkpoints and protected GLBs were untouched.


### Issue 16 cabin draft render duration preference — 1 January 2027

- **What happened:** The seven-view 2000×1440 render used 64 samples and took longer than the user wanted.
- **Cause:** The render sample count remained at 64 from the earlier high-detail pass.
- **Fix/prevention:** Use 32 samples for the next render pass as a faster draft setting, unless the user asks otherwise. Keep the completed 64-sample outputs unchanged.
- **Impact:** No change to the car or current render output; this is a setting for the next render only.


### Issue 16 level-side diagnostic workflow trigger and live log limitation — 1 January 2027

- **What happened:** The first camera-diagnostic branch was named `preview/issue-16-blue-purple-cabin-level-side-check-2027-01-01`, which did not match the build workflow's branch filter `preview/issue-16-blue-purple-blender-car-*`; no render run started from that branch. The corrected branch did start run 53127393021. During that run, the GitHub job-log download returned `BlobNotFound` twice while the seven-view Blender render step was still running.
- **Cause:** The first branch name omitted the required `blender-car` segment. The reason GitHub's in-progress job log was unavailable is not established; do not infer a Blender failure from a missing log blob.
- **Fix:** Created `preview/issue-16-blue-purple-blender-car-cabin-level-side-check-2027-01-01` from the current cabin draft and verified the run appeared for the matching branch. Stopped retrying the job-log download after the second failure; checked run/job/artifact status instead.
- **Prevention:** Read the exact workflow branch filters before naming a new preview branch. When a job-log endpoint fails twice with BlobNotFound, stop that route and use run/job/artifact status; do not keep repeating the same request.
- **Impact:** No car geometry or materials changed. Main/live, checkpoint, protected GLB and existing cabin draft were not altered by the failed branch attempt. The valid diagnostic branch changes only render samples and side-camera positions.


### Issue 16 GLB preview push rejected by a concurrent progress update — 1 January 2027

- **What happened:** The Blender build successfully rendered all seven images and exported/validated the GLB, but its push to the preview branch was rejected as non-fast-forward.
- **Cause:** A progress-log commit was added to the same preview branch while the build was running. The runner had checked out the earlier commit, so its GLB commit no longer followed the remote branch head.
- **Fix:** Kept the render artifact and used a separate workflow to download the exact verified artifact and commit only `src/issue16-car.glb` from the latest branch head. Save run 53128574978 passed; resulting GLB commit: `8fe9a96695102179356e46a7af9d4606cff7632c`.
- **Prevention:** Do not update a branch's progress file while a workflow on that branch is still building and pushing. Record progress after the build, or use an artifact-save step that checks out the latest branch before committing.
- **Impact:** Main/live, checkpoints and protected GLB were not changed. The first build workflow ended in failure only at its GLB push step; its renders and exported GLB were valid and uploaded as artifact 18396752428.

### Issue 16 artifact-save workflow used the wrong extracted folder path — 1 January 2027

- **What happened:** The first separate GLB-save workflow downloaded the artifact successfully, but its validation step could not find `downloaded/issue16-car.glb`.
- **Cause:** `actions/download-artifact` extracted the artifact into a nested folder named `issue-16-blue-purple-blender-draft`.
- **Fix:** Changed the validation and copy path to `downloaded/issue-16-blue-purple-blender-draft/issue16-car.glb`. The second artifact-save run 53128574978 passed and saved only the preview GLB.
- **Prevention:** Inspect the artifact-download step's reported destination before writing a validation or copy path. Validate the downloaded file before committing it.

### Issue 16 side-glass colour still differs after face-normal correction — 1 January 2027

- **What happened:** After reversing the negative-X side-window face winding so both outer faces point outward, the side and opposite-side renders still showed violet glass on one side and dark blue glass on the other.
- **Cause:** The render rig is intentionally asymmetric: the negative-X side receives a white strip and magenta accent, while the positive-X side receives the cool key and neutral side fill. The smoked glass is metallic (.55) and low-roughness (.12), so it reflects those different light colours. The normal correction fixed face orientation but did not equalise the lighting.
- **Fix:** No lighting or material values were changed in this round. The remaining issue is recorded for a separate lighting-only pass; do not alter cabin shape as part of that pass.
- **Prevention:** Inspect the light positions and colours before diagnosing a mirrored-material colour mismatch. Compare both sides under matched neutral illumination before changing mesh geometry or materials.
- **Impact:** The updated GLB is saved on the isolated preview branch. The cabin remains an unapproved draft; the side-glass colour and cabin silhouette still do not match the Issue 16 reference closely enough.


### Issue 16 Vercel Git preview connection unavailable — 1 January 2027

- **What happened:** Attempted to create a separate Vercel Git-linked preview project for the Issue 16 branch so the exact model could be opened interactively. Vercel rejected the request with: `You need to add a Login Connection to your GitHub account first.`
- **Cause:** The Vercel team has no Git-linked projects and the active Vercel account has no GitHub Login Connection.
- **Action:** Did not retry the same request. Did not create a new project, change deployment protection, switch SSO off, or alter any live/project settings. Continue using isolated GitHub Actions render artifacts for this lighting-only check. A later interactive deployment needs the user to add the required GitHub Login Connection or explicitly approve a different access method.
- **Prevention:** Check Vercel Git deployment context before attempting a Git-linked project. If Login Connection is missing, stop and request the supported account setup rather than retrying.
- **Impact:** No Vercel project or deployment was created by the failed request. Existing Issue 16 staging project, SSO protection, live site and model assets remain unchanged.


### Issue 16 first neutral-fill lighting pass did not fully balance side glass — 1 January 2027

- **What happened:** The first lighting-only pass added equal neutral side fills and lowered the white/magenta and blue key strengths. Both sides became less strongly tinted, but the negative-X panel still looked purple while the positive-X panel remained dark blue.
- **Cause:** The main lights were still asymmetric: the positive side used a cool-blue key at (6,5,9), while the negative side used a white strip at (-6,-1,7). Equal fill lights did not overcome the different reflected key colours/positions.
- **Fix:** On a separate preview branch, mirror the main neutral side keys at (+6,-1,7) and (-6,-1,7) with identical power, size and colour; match the side fills at ±8; move the blue rim, lower fill and magenta accent to the centre line. The final seven-view render run 53129755546 passed and both full side images were opened; the glass now reads consistently dark navy/blue on both sides.
- **Prevention:** When comparing mirrored reflective surfaces, balance the main side keys as well as adding fill. Check both side views directly; do not judge from only the front three-quarter view.
- **Impact:** Lighting only. Geometry and material definitions were unchanged. The preview is not approved or published.



### Issue 16 comparison reference crops used display pixels as native pixels — 1 January 2027
- **What happened:** The comparison PNG's two Issue 16 reference panels showed mostly blank background, clipped heading text and only small fragments of the cars. The label spacing was correct.
- **Cause:** The crop boxes were defined against a 1648x928 display-sized view but applied directly to the 2688x1512 source image. The x/y scale factors were not applied.
- **Fix:** Scale x and y crop coordinates independently from 1648x928 to the actual source dimensions before cropping. Adjusted the front and front three-quarter boxes so each complete reference car is inside its panel. The car build, model, before/after render crops and labels are unchanged.
- **Prevention:** Read the source image's native dimensions before applying pixel coordinates; state the coordinate basis and scale crop boxes from that basis to native pixels. Open the final generated comparison image, not only its workflow result, before calling the crop fix visually checked.


### Issue 16 hood viewer screenshot timeout — 1 January 2027

- **What happened:** Viewer check run 53134869757 loaded the model and captured phone-view images, but a later Playwright screenshot call failed after its default 30-second timeout.
- **Cause found:** The failing step was the screenshot stage, not Blender setup, the local file server or model loading. The run log reports `page.screenshot: Timeout 30000ms exceeded` while waiting for the screenshot operation to finish.
- **Fix attempted:** Kept the existing hood viewer workflow. Increased phone screenshot timeouts to 90 seconds, disabled animations during capture, and removed extra desktop screenshots because the required review output is the phone-sized capture. The repaired workflow was pushed in commit e0fa5b1860df737a9b9e30e24405d8c480dcc454; its fresh run is 53135606590.
- **Prevention:** Keep the phone-sized screenshots as the required capture set, allow a longer capture window, and avoid adding unnecessary desktop WebGL screenshots to the same job.
- **Verification status:** The repaired run was still in progress at the time this note was written. Do not call the workflow fixed until that run finishes successfully and the screenshots are opened.


### Issue 16 hood build GLB save race and artifact path — 1 January 2027

- **What happened:** Blender built the hood draft, rendered all seven views and exported a valid 801,560-byte GLB, but build run 53135624663 failed when its automatic GLB push was rejected because the preview branch had advanced during a concurrent workflow commit. A separate save workflow first failed because the downloaded artifact was nested under `issue-16-blue-purple-blender-draft/`, not directly under the download folder.
- **Cause:** Two workflow commits raced on the same preview branch. The recovery workflow also assumed the wrong artifact folder layout.
- **Fix:** Kept the original render artifact (ID 18400277573). Added an isolated save workflow that downloads that exact artifact, validates its GLB header and byte length, and rebases before pushing. Corrected the nested artifact path. Save run 53136382882 passed and committed the GLB as `54b154e`.
- **Prevention:** Use a dedicated save workflow with the exact artifact/run IDs, inspect the downloaded directory structure, and rebase before pushing when other branch workflows may update notes or workflow files.
- **Verification status:** The fresh viewer run 53136421344 and comparison workflow run 53136442292/53136450572 were still in progress/pending when this note was appended. Do not claim the fresh phone check or comparison PNG is complete until those runs finish and their images are opened.


### Issue 16 hood verification status update — 1 January 2027

- The earlier hood screenshot/GLB entry above was written while the recovery checks were still running. Later results supersede that pending status: fresh viewer run [53136421344](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136421344) passed against the saved hood GLB; comparison run [53136950367](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53136950367) passed and the generated comparison image was opened. The top-reference orientation run [53138052710](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53138052710) also passed.
- This resolves the pending workflow status only. The hood remains an unapproved draft; physical Android GPU/touch testing remains untested. No fender edit or publication is implied.


### Issue 16 front-fender comparison duplicate-run commit — 1 January 2027

- **What happened:** A queued duplicate comparison workflow run [53141376525](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141376525) failed in the save step after the identical comparison PNG had already been committed by the first run. The comparison build itself completed successfully.
- **Cause:** The save script always ran `git commit`; when no new PNG bytes were staged, Git returned a non-zero exit because there was nothing to commit.
- **Fix:** Added a `git diff --cached --quiet` check to skip commit/push when the generated PNG is already current. Rebuilt the comparison after correcting the title spacing and side crop. Final comparison run [53141466887](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141466887) passed; final PNG was saved and opened.
- **Prevention:** Make artifact-save steps idempotent: check for staged changes before committing. Keep a concurrency group for any workflow that can write the same branch path.
- **Impact:** No car geometry or GLB was changed by the failed comparison save. No main/live/checkpoint/protected asset was changed.

### Issue 16 front-fender phone-check duplicate trigger — 1 January 2027

- **What happened:** Creating and then updating the new read-only viewer-check workflow triggered two equivalent runs, [53141635309](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141635309) and [53141646421](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141646421).
- **Cause:** Both file changes matched the workflow's push path filter; the workflow has no write steps, so this caused duplicate test work but no branch-write race.
- **Outcome:** Both runs passed. The first run's 390×844 / DSF 2 captures and report were downloaded and inspected; no browser/page/console/request/HTTP errors were recorded. This test used GitHub-hosted Chromium/SwiftShader, not a physical Android device.
- **Prevention:** Avoid making an unnecessary second workflow-file commit when the initial workflow push has already started a run; check Actions before retriggering a new read-only test.


### Issue 16 front-nose Blender job log fetch unavailable — 1 January 2027

- **What happened:** The live job-log download for Blender build run [53144491542](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53144491542) returned HTTP 404 `BlobNotFound` once. The same log route was not retried.
- **Cause:** Not established. The log blob was unavailable; this does not mean the render step failed.
- **Fix:** Checked the official run and job-step status, then downloaded and inspected the completed render artifact. The Blender build, seven image checks, GLB export and preview-branch save all passed.
- **Prevention:** When a live log blob is missing, use run/job status and final uploaded artifacts. Do not infer a build failure from a missing log, and do not repeat the same failed log request without a changed method.


### Issue 16 rear fender comparison side crop initially missed the wheel — 1 January 2027

- **What happened:** The first comparison PNG's side-profile row showed only the edge of the after rear arch, so it was not useful for checking the full wheel opening.
- **Cause:** The crop's horizontal range did not include the rear wheel centre in the 2000×1440 render.
- **Fix:** Updated only the comparison workflow crop to `(1150,300,1770,1100)` for the side view and `(850,520,1450,1320)` for the rear three-quarter detail. Rebuilt the PNG in run [53149226185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149226185), opened it, and confirmed the full rear wheel/arch is visible.
- **Prevention:** Open each comparison crop at native size before sharing it; do not rely only on the complete image layout.
- **Impact:** Comparison image only. No car geometry or GLB change was made by the crop correction.

### Issue 16 rear-fender phone-check live log unavailable — 1 January 2027

- **What happened:** Fetching live logs for phone viewer check run [53149433265](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149433265) returned HTTP 404 `BlobNotFound` once while its screenshot step was still running.
- **Cause:** Not established. The log blob was unavailable; this does not prove the browser test failed.
- **Action:** Did not retry the same log route. Checked GitHub run and job step status instead. The phone screenshot step remained in progress at note time; no success is claimed.
- **Prevention:** When a job-log blob is missing, use run/job status and uploaded artifacts if they become available; do not repeat the same failed log route without a changed method.


### Issue 16 comparison workflow started before the new render finished — 1 January 2027

- **What happened:** The first comparison workflow run on `preview/issue16-front-fender-hood-blend-2027-01-01` failed at the artifact-download step because the new Blender build was still running and there was no successful render artifact on that branch yet.
- **Cause:** The comparison workflow queried only completed successful build runs instead of waiting for the push-triggered Blender run to finish.
- **Fix:** Changed the comparison workflow to find the latest Blender build run on the same branch, wait for it with `gh run watch`, then download its artifact. This is a different, wait-for-completion method; the failed run was not retried.
- **Prevention:** A comparison job that depends on a push-triggered render must wait for that exact branch's build run before downloading its artifact.
- **Impact:** No car geometry or protected asset was changed by the failed comparison job. The corrected comparison workflow is still awaiting verification.



### Issue 16 preview GLB push race and comparison artifact wait — 1 January 2027

- **What happened:** Blender build run [53155016090](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53155016090) completed the five renders and GLB export, but its preview-GLB save step failed. Comparison run [53155079504](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53155079504) then failed before building the PNG, even though the render artifact had uploaded.
- **Cause:** The build checked out commit `385ce794415b10d092d5c93c99a446c1ec9a3e40`; the branch advanced to comparison-workflow commit `a52bf00629ccf6d251cb6621d37a8262af8fdc31` during the build. The original GLB-save step pushed without fetching/rebasing first, so the checkout was stale. The exact job-log error was unavailable; the stale-branch push is the cause indicated by the commit order and workflow code, not a quoted error message. The comparison script used `gh run watch --exit-status`, so it stopped when the build's unrelated GLB-save step failed and did not proceed to download the already-uploaded render artifact.
- **Fix:** On fresh branch `preview/issue16-bundled-cabin-sills-workflow-fix-2027-01-01`, the build checkout now has full history and the GLB save fetches/rebases before pushing, with bounded retries. The comparison workflow waits for the build run tied to the exact push SHA, accepts the non-zero build result only long enough to test/download its artifact, validates all five renders, and rebases its comparison commit before pushing.
- **Verification:** Build run [53156990664](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53156990664) passed every step, including the GLB-save step. Comparison run [53156990522](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53156990522) passed every step and uploaded artifact 18409071108. The generated 2160×5695 comparison PNG was downloaded and opened; it contains the full uncropped reference sheet and aligned TOP views.
- **Prevention:** Any workflow that writes to a preview branch must fetch/rebase before pushing. A comparison must use the exact build SHA and must not discard a valid render artifact solely because a separate preview-GLB save step failed.
- **Impact:** Fixes are confined to the new preview branch and workflow files. Main, checkpoint, protected GLB, lighting and colours were not edited.


### Issue 16 fastback comparison selected a non-existent exact build SHA — 1 January 2027

- **What happened:** First comparison run [53158314383](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158314383) remained waiting in its artifact-download step. The comparison workflow commit had a different SHA from the push that triggered the Blender build, so an exact `github.sha` match could not find that build.
- **Cause:** The comparison workflow was triggered by a later comparison-workflow-file commit, while the Blender build had been triggered by the earlier builder/workflow commit. The comparison script incorrectly required those two commit SHAs to be identical.
- **Fix:** Changed the selector to use the latest Blender build run on the same preview branch. Corrected comparison run [53158588272](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53158588272) passed and uploaded the full comparison PNG.
- **Additional correction:** Opened the actual five renders and found the native TOP model renders pointed up, while the reference TOP turned 90° CCW pointed down. Updated the comparison to rotate both Before and After TOP renders 180°, so all three panels point down. The corrected PNG was opened and visually checked.
- **Prevention:** Compare workflow dependencies by branch and exact build-run identity rather than assuming a comparison-file commit SHA is also the Blender build SHA. Verify the visible front direction in each TOP image, not just the rotation labels.
- **Impact:** No geometry, GLB, main, checkpoint, protected asset, lighting or colour changes resulted from the comparison correction. The first comparison run was still in progress when this entry was written; the corrected comparison run is successful.


### Issue 16 bundled pass did not follow the one-part shape-check sequence — 1 January 2027

- **What happened:** The approved pass changed the fastback roof, both side-window outlines and the front fender/nose together. `SHAPE_CHECK_SKILL.md` says to check one part at a time, show exact/estimated measurements, and stop if an edge cannot be aligned clearly.
- **Cause:** I treated the user's bundled silhouette request as one shape-only round and did not flag the stricter one-part check instruction before editing.
- **Fix:** No further geometry edits were made after this pass. The current branch is kept as an unapproved preview for review; its comparison and limitations are recorded in `PROGRESS.md`.
- **Prevention:** Before the next shape task, explicitly resolve any conflict between a bundled user request and the one-part shape-check sequence before editing. Measure and label the target dimensions first, and ask one clear question if the scope needs splitting.
- **Impact:** This is a process miss, not a build failure. Main, checkpoint, protected GLB, lighting and colours remain untouched.


## Current bundled shape-pass rule supersedes the old one-part instruction — 1 January 2027

- Current rule: the user prefers 3–4 related, high-impact body-shape edits bundled into one preview pass.
- Required check: after each pass, render and inspect the full five-view comparison PNG with the full uncropped Issue 16 reference sheet. Check wheel clearance, both sides, roof/cabin silhouette, joins/gaps, missing parts and TOP direction.
- The earlier entry titled 'Issue 16 bundled pass did not follow the one-part shape-check sequence' is retained only as a historical record. Its prevention instruction to split future work into one-part passes is obsolete and must not be followed. The user's explicit bundled-pass preference now governs.
- TOP orientation: reference crop 90 degrees counter-clockwise; Before/After model TOP renders native/unrotated; all three face down.
- Protection: new preview branch for car changes; main, live site, checkpoint, protected GLB, lighting and colours remain protected. Rear bumper/diffuser/taillights remain untouched unless separately authorised.

 
## Issue 16 TOP comparison direction was mislabeled — 1 January 2027

- The previous PNG showed the reference nose down and model noses up despite saying all three faced down.
- Cause: only the reference was rotated 90° CCW; model renders stayed native and point the opposite way.
- Fix: keep reference 90° CCW, rotate Before and After model TOP renders 180°, label actual rotations, and visually check nose and rear wing positions.
- Prevention: verify front/rear landmarks in the saved PNG, not labels alone.
- This correction does not change the car, lighting, colours, main, checkpoint or protected GLB.


## 1 January 2027 — Binary comparison image inspection route failed twice

- **What happened:** Fetching the exact saved four-view PNG through the GitHub file-content function returned a transport error twice.
- **Cause:** Not established; the image itself and the Actions comparison job were not reported as failed.
- **Fix:** Stopped repeating that binary fetch route. Downloaded the successful comparison workflow artifact instead, unzipped it, and opened the exact PNG from the artifact. Separately verified the comparison file's branch path, blob SHA and byte size via the branch directory listing.
- **Prevention:** For large/binary GitHub preview images, use the successful Actions artifact download for visual inspection if direct file-content retrieval errors; verify the committed branch path and SHA using the directory listing.
- **Impact:** No car, workflow or protected asset changes resulted from the inspection-route issue.


## Issue 16 rear/arches/windows cube pass — rear-part name filter mismatch (1 January 2027)

- **What happened:** Blender run 53209451438 built the new side/front/rear/top renders, then failed its retained rear badge/exhaust checksum check. The check incorrectly classified the newly created cube objects `10_primary_rear_bumper_voxel_grid`, `11_detail_rear_diffuser_voxel_grid` and `12_detail_rear_taillights_voxel_grid` as retained old rear meshes.
- **Cause:** `replaceable_rear_detail()` searched for names with spaces (for example `rear bumper`), while the new semantic object names use underscores (`rear_bumper`). The generated replacement meshes were therefore included in the old-part protection set at the final check.
- **Fix:** Normalize underscores and hyphens to spaces before matching the rear-part names. Keep the badge and exhaust names in the retained checksum set. Rerun only after this code change; do not alter the geometry to work around a name-filter bug.
- **Prevention:** Normalize object names consistently before matching, and test the filter against both inherited object names and all newly generated semantic object names. Verify the retained set contains only the badge/exhaust objects before rendering.
- **Impact:** The four renders were produced and uploaded as artifact 18428519496, but the build failed before the geometry summary, preview GLB export/save and comparison PNG. No new model file was committed. Main, live site, checkpoint and protected GLB were not changed.


## Issue 16 four-view output QA — front/rear angle and clipped comparison panel (1 January 2027)

- **What happened:** The first successful geometry build (run 53209796023) rendered all four views and saved a comparison image, but visual inspection found that the front/rear orthographic cameras were tilted down (camera Z 4.3, target Z 1.25), so they were not straight-on. The comparison canvas also clipped the bottom of the TOP reference/model row.
- **Cause:** Front/rear camera positions were inherited from an angled preview camera rather than level with the car. The comparison canvas height used four `row_h` values but omitted the extra 70-pixel section title added before each row.
- **Fix:** Set front and rear camera Z to the target Z (1.25) for level orthographic views. Set the comparison canvas height to include each section title: `y_after_ref + 4 * (row_h + 70) + 80`. Correct the comparison labels to say the rear bumper/diffuser/taillight forms were rebuilt while the rear badge/exhaust remain unchanged.
- **Prevention:** Verify camera and target heights match for straight-on views, and calculate the comparison canvas from the exact per-row cursor increments. Open the entire saved PNG and inspect the bottom TOP panel before sharing.
- **Impact:** The first comparison image was committed but is superseded by the corrected view-only output. The cube geometry, 1.35-unit wheels, rear voxel parts, and retained badge/exhaust are not changed by this correction. Main, live site, checkpoint and protected GLB remain untouched.


## Issue 16 top-view framing and duplicate comparison run (1 January 2027)

- **What happened:** After levelling the front/rear cameras and fixing the comparison canvas height, visual inspection found the TOP render still clipped the car ends. The TOP camera had orthographic scale 10.8, giving a vertical field of about 7.78 units at 1280×922, shorter than the model's 8.92-unit length. Also, two comparison workflows were triggered by separate consecutive commits; one committed the comparison PNG, while the other failed on a binary PNG rebase conflict.
- **Cause:** The top camera scale was inherited from the side view even though the top view's long axis is vertical in the 1280×922 frame. The duplicate comparison jobs raced to commit the same binary file.
- **Fix:** Increase only the TOP camera orthographic scale to 13.2, giving about 9.51 units of vertical view so the complete car and crop padding fit. Keep the already corrected front/rear cameras level. Future related builder/workflow updates should be committed atomically to trigger only one comparison job.
- **Prevention:** Calculate the top-view vertical field from orthographic scale × render height/width and compare it against full model length plus crop padding. Avoid separate sequential commits that each trigger a comparison workflow.
- **Impact:** No geometry, materials, wheels, rear parts, main, live site, checkpoint or protected GLB changed during this view QA. The first comparison workflow run succeeded and saved a 2160×5044 image; the duplicate run failed while rebasing the same PNG.


## Issue 16 validator scripts unavailable on preview branch (1 January 2027)

- **What happened:** The requested final checks `tools/validate_asset.py` and `tools/compare_silhouettes.py` could not be run.
- **Cause:** GitHub returned 404 for both exact paths on `preview/issue16-whole-car-cube-rear-arches-window-pass-2027-01-01`; neither file is present at those paths on this branch.
- **Fix:** No substitute validator was invented. The Blender build's geometry report and visual inspection were used; add the missing scripts or supply their correct paths before a later validation pass.
- **Prevention:** Check that the named validation scripts exist on the selected branch before claiming a full validation.
- **Impact:** Topology, BVH intersection/clearance and full silhouette IoU checks remain unverified beyond the wheel/arch clearances and symmetry metrics in `state_summary.json`.


## Reference pixel/depth preview workflow token expression — 1 January 2027

- **What happened:** The first workflow attempt, run 53212489535, stopped at the baseline-scene download with HTTP 401. No Blender build or image was produced.
- **Why:** The GitHub token expression was written with an extra backslash, so Actions passed a literal invalid value to the GitHub CLI.
- **Fix:** Removed the extra backslash and confirmed the saved YAML now contains the correct GitHub token expression. The corrected run is 53212538338; its result must be checked before claiming success.
- **Prevention:** Fetch and inspect workflow YAML after writing it. GitHub expressions must not have a preceding backslash.
- **Impact:** Only the new preview branch workflow was affected. No asset, main, live site, checkpoint or protected GLB was changed by the failed attempt.


## Reference sheet checkout path missing in preview workflow — 1 January 2027

- **What happened:** Corrected run 53212538338 downloaded the baseline scene successfully, then stopped before Blender because the expected PNG was missing from the second checkout folder.
- **Why:** The reference checkout action completed, but the file was not present at the expected working-tree path. The exact reason was not established from the available step log.
- **Fix:** Replaced the second checkout with a direct download from the ai-notes branch using the exact file path. The workflow now verifies the Git blob hash and 2576x1449 dimensions before starting Blender.
- **Prevention:** For a single reference file, fetch the raw branch file to an explicit path and verify both the blob hash and image dimensions; do not assume a second checkout produced the expected working-tree file.
- **Impact:** No car geometry was built or changed in this failed run. Main, live site, checkpoint and protected GLB remain untouched.

## Issue 16 reference pixel/depth mapping — cancelled run and speed-fix result (1 January 2027)

- **Cancelled run:** GitHub Actions run [53212630225](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53212630225) was cancelled after approximately 26 minutes while running the reference pixel/depth mapping step. The exact live timing cause was not established from a trace; the workflow did not reach composition or branch image save.
- **Cause assessment from the saved script (not a measured profiler trace):** The old script repeatedly read Image.pixels through Blender's Python/RNA property for individual pixel samples, fetched each polygon's centre and normal separately, and assigned material and smooth flags one polygon at a time. It also performed repeated material lookups while creating palettes. These operations created avoidable per-item Blender API overhead.
- **Speed fix:** On new branch preview/issue16-reference-pixel-colour-depth-speed-fix-2027-01-01, copied the full reference pixel buffer once with Image.pixels.foreach_get into an array('f'); bulk-read polygon centres/normals with foreach_get; reused a scene-wide reference-material cache; bulk-wrote material_index and use_smooth with foreach_set; and added phase timing messages. The workflow job timeout is 10 minutes for the complete job.
- **Speed verification:** The single run [53216407068](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53216407068) completed every step successfully within the 10-minute limit. No retry was made.
- **Visual result:** Opened all five renders and the full comparison. The mapped result is **worse** than the blue/purple cube baseline: the body is washed-out and patchy, and key front/rear details blend into the surfaces. The image is a failed visual candidate, not an approved replacement.
- **Calibration warning:** state_summary.json reports wheel_centres_detected=false; the script used its estimated fallback wheel-centre positions. Therefore the colour projection scale/alignment was not measured from the reference wheels and must not be treated as calibrated.
- **Report warning:** The same summary reports length Y=200 and width X=200. Those are not valid car dimensions because the summary bounds loop includes all mesh objects in the scene rather than filtering to the vehicle meshes. Do not use those two values as car measurements.
- **Prevention:** Before trusting any later reference-projection attempt, require successful wheel-centre detection (no fallback), calculate bounds from named vehicle meshes only, and verify the pixel alignment visually against each reference panel. Do not rerun this mapping method or alter the model until the user asks.
- **Impact:** Changes are confined to this new preview branch and its comparison PNG. Main, live site, checkpoint and protected GLB were not changed. No approval or publication.

### Duplicate push-triggered speed-fix run — 1 January 2027

- **What happened:** The user authorised one 10-minute run. Two push-triggered runs were created: [53216407068](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53216407068) on commit 6ddd4bc, and [53216486919](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53216486919) on commit 2b345e5. Both completed every step successfully, including the mapping, render, image save and upload steps. This exceeded the requested run count.
- **Cause:** The speed-fix script/workflow commit moved the branch to the new branch filter and generated a push event. The workflow-file comment commit was then made to trigger the workflow normally; it also matched the same branch/path filter and generated another run. The first run had not appeared in the immediate run-list check, so the second commit was made before its delayed run appeared.
- **Correction:** No more runs were started. The comparison PNG already saved on the branch was opened and visually checked. The run-count mistake is recorded here and in PROGRESS.md.
- **Prevention:** When using a branch/path-triggered workflow, make all trigger and script edits in one commit. After updating the branch, check the exact commit's workflow runs and allow the event list to settle before any further workflow-file commit. Never add a second trigger commit just because the first run is not immediately visible.
- **Impact:** Both jobs used the same speed-fix script and 10-minute job cap. No further geometry or asset edits were made. The duplicate execution was unintended and is not to be repeated.


## 2 January 2027 — Five-reference shape workflow did not start

- **What happened:** The new isolated workflow `.github/workflows/issue16-five-reference-shape-build.yml` was added to `preview/issue16-five-view-shape-rebuild-2027-01-01`. The workflow endpoint reported it as active, but two checks for runs returned no workflow runs. No Blender job started.
- **Why:** The exact cause is not established. The available GitHub connector exposes workflow reads and run inspection, but no workflow-dispatch action. The repository default branch is `main`; changing it to register/enable another workflow would violate the user's explicit instruction not to touch main.
- **Fix/status:** Stopped without retrying or changing main. No render, GLB export or comparison was produced. Ask for an approved way to start the workflow before continuing.
- **Prevention:** Before preparing another build workflow, confirm that its trigger can run from the permitted preview branch without requiring edits to main. Do not treat an active workflow file as proof that a run started.
