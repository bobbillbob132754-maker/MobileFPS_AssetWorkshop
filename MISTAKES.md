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
