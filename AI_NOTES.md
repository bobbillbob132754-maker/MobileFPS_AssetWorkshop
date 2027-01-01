# AI Notes — Issue 16 blue/purple voxel car (current authority; older entries are historical)

## Current Issue 16 state — 1 January 2027

- Current shape reference: root `1798806197771.jpg`; side views control length/height, front controls width; grid squares are not model blocks. Turnaround = colours/lights/details; exploded sheet = assembly; ignore extra floating hood vent.
- Last confirmed shape baseline remains `preview/issue16-bundled-cabin-sills-workflow-fix-2027-01-01` at `0f00cbc6363c06729d165d209e34eabaf3cf26f1`. Newer visual passes remain unapproved until the user explicitly approves them.
- Latest saved shape preview (not yet approved): `preview/issue16-fastback-cpillar-haunch-pass-2027-01-01`, geometry commit `d557b61009aa4dd871440c3446de2b212d265770`, final branch head `aed1a5939a77a49cf014ad24cb343afc1b98dff8`.
- This pass strengthens the C-pillar/fastback descent, moves the windshield top rearward and sharpens the side-window rake, and adds mirrored rear-haunch shoulder flares with a slightly broader rear arch crown. Existing wheel/tyre meshes and wheelbase are unchanged; front splitter, side intake/skirt, rear deck, rear bumper, diffuser and taillights are unchanged. No lighting or colour edits.
- Five-view draft build passed: [run 53184378131](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53184378131), artifact `18419357571`; all five 1280×922 views were opened and reviewed.
- Corrected full comparison PNG: [issue16-fastback-cpillar-haunch-reference-before-after.png](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue16-fastback-cpillar-haunch-pass-2027-01-01/comparisons/issue16-fastback-cpillar-haunch-reference-before-after.png). Comparison run [53184378157](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53184378157), artifact `18418594833`, passed. PNG is 2160×5695 with full uncropped reference and title strips.
- TOP direction visually verified: reference TOP remains 90° CCW with nose down; Before and After TOP renders are each rotated 180° and show nose down/rear wing up. All three face the same way.
- Before baseline is the immediate parent `06fda14`, using its successful build run `53160672710` and artifact `18410007327`.
- Main remains `d8549a5dbb22e86b132f6946ae5c4989b361f035`; protected GLB remains `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No checkpoint, live site, main or protected GLB changes. No merge or publication; this pass is not approved.
- Visual review: side silhouette shows a lower, longer rear roof sweep and a more defined rear shoulder; front and front 3/4 show the revised cabin rake; rear 3/4 retains the protected rear details. No visible tyre clipping, holes or missing parts in the five renders.
- Not checked: separate opposite-side camera render and physical Android display. The haunch and window edits are mirrored in the source loop.

- Bundled-pass rule: 3–4 related high-impact body-shape edits per pass, then inspect the full five-view comparison PNG. Keep the full reference sheet uncropped.
- Protection: main, checkpoint, protected GLB, lighting, colours, rear bumper/diffuser/taillights remain protected unless separately authorised.

## Historical Issue 16 Blender notes — 1 January 2027

- **Newest saved visual pass:** `preview/issue-16-blue-purple-blender-car-symmetric-lighting-2027-01-01`, current progress commit `f4669f512f3af70fb833fbb09afafc76306efd32`. It is an unapproved lighting-only draft.
- **Latest render:** [GitHub Actions run 53129755546](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53129755546), artifact [18397557691](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53129755546/artifacts/18397557691). Seven 2000×1440 views; Eevee 32 samples; level side cameras; all build and export steps passed.
- **Lighting result:** Matched side key lights and fills on both X sides and centred the blue rim/lower fill/magenta accent. Opened both side images: side glass now reads the same dark navy/blue on both sides. The main body retains its blue/purple colour. The front windscreen still reflects lighter blue than the reference's dark graphite glass; this may require a separate material/reflection task.
- **Current model quality gaps:** Front fascia/headlight surround remains too flat; Issue 16 has wide V-shaped stepped lights and stronger blue cheek panels, while current render uses small separated light pixels. Side armour and neon circuit path are simplified. Rear fascia/spoiler and roof hologram structures lack some reference layers. Cabin/window silhouette remains simplified.
- **Next shape target:** Front fascia/nose and stepped headlight surround, as one isolated shape group. Compare front and three-quarter reference views and use side wheelbase as scale. Present exact/estimated values and a small table; do not edit geometry until the user approves the measured plan.
- **Preview access:** Vercel Git preview creation failed because the account needs a GitHub Login Connection. No new project/deployment was created, and the separate staging project's SSO settings remain unchanged. The GitHub Actions artifact is a render preview, not an interactive viewer. Physical Android touch/display was not tested.
- **Reference authority:** Issue #16 turnaround is the appearance target; Issue #16 exploded-build sheet is the construction guide. No underside reference was supplied.
- **Prompt status:** The older Issue 15 prompt is marked as a historical archive. The current Issue 16 authority block at the top of `AI_PROMPT.md` governs new chats and work.
- **Protection:** Main/live, checkpoint, older car and protected GLB remain unchanged. Nothing published.

## Current authority and saved state — 31 December 2026

- **Newest saved scoop version:** `1.8-visible-scoop-height-origin-fix` on `preview/hood-scoop-height-origin-fix-2026-12-31`. This corrects the fine-grid Y origin so the replacement scoop sits above the hood.
- **Status:** Preview draft only. The user has not approved its appearance and it is not published. Never merge it to main without the exact command PUBLISH.
- **Interactive preview:** [Open the corrected scoop preview](https://obsidian-circuit-hood-scoop-rebuild-khextvbvs-new-project-d9d8.vercel.app/?_vercel_share=WhrbHAo39VtVr09VQ7kXwhbY69WH6zA0) (temporary share link expires 1 January 2027 at 16:32:57 UTC).
- **Latest successful full-context browser test:** [GitHub Actions run 53009262468](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53009262468). Side/front/top/whole-car and orbit/zoom screenshots were saved and opened; no page/console/request errors recorded.
- **Root cause fixed:** Fine-grid source geometry was not skipped: 23 source cuboids correctly expanded to 46 mirrored instances. The error was `originY=15.75`, which placed the base floor at world Y=0.403 inside the car. Correct `originY=-6` puts the base floor at the actual hood top Y=1.302.
- **Verification limit:** Physical Android GPU/display/touch and hidden underside contact remain untested. Chromium/SwiftShader captures are not a phone test.
- **Main/live and protected baseline:** No writes to main, live deployment, checkpoint or protected GLB were made during this fix.

## What the daylight pass contains

- Outdoor daytime Sky dome and atmospheric scattering; 38-degree sun elevation.
- Sky-derived PMREM reflections for the existing metallic body paint.
- Warm-white directional sunlight, daylight hemisphere fill and softer cool-sky fill.
- Neutral matte ground; existing shadow casting/receiving retained.
- Model/materials preserved from Version 1.4, including graphite metallic paint and translucent orange emissive circuit material.
- The successful GitHub-hosted Chromium check recorded one WebGL canvas at 1280×800, 2,236 mirrored blocks, no console/page errors or failed requests, orbit and wheel zoom changes, and default/orbit/zoom plus seven camera views (front, rear, top, left, right, front three-quarter, rear three-quarter). Screenshot montage and representative images were inspected.
- The recorded look is a soft blue-grey sky and neutral ground with body reflections, shadows and orange accents—not a detailed cloudscape.
- **Not checked:** physical Android GPU/browser or touch controls; no calibrated matched before/after pixel score. Technical verification does not equal user approval.

## User decisions and review history

- User approved Candidate 06 as the working geometry baseline after roof/glass revisions; the user reported the result looked good, then asked for a whole-model gap/holes check. Candidate 06 is the preserved geometry baseline.
- User approved saving the 30 December current look as a working checkpoint, not as a claim that the whole car was finished. Checkpoint: `checkpoint/current-look-2026-12-30`, commit `ebef26ef1b3b4c47d88c4bd5478829656545a627`. Keep it unchanged.
- User rejected `preview/orange-side-circuit-detail-2026-12-30` after identifying protruding pieces, incomplete front bumper/grille and missing/inadequate spoiler.
- User rejected `preview/front-lower-grille-2026-12-30` because the grille change was too subtle and did not reproduce the reference structure.
- Tyre-only compression tests were rejected internally in the progress log due to visible material arcs/gaps; no model source changes were kept.
- Satin material pass, metallic paint/shadow pass, orange translucent glow pass and daylight pass are experiments/candidates. Do not infer user approval of their appearance.
- **Current open decision:** user must review the corrected hood scoop preview on their phone. Do not publish unless the user says `PUBLISH`.

## Preview branches and known links

- `preview/daylight-sky-environment-2026-12-31` — newest saved experiment; current review link above.
- `preview/metallic-paint-orange-translucent-glow-2026-12-31` — Version 1.4 material candidate; branch and deployment URL are recorded in `PROGRESS.md`. No share token is copied here because it was not independently established in the current notes.
- `preview/metallic-paint-shadow-pass-2026-12-31` — metallic paint and shadow experiment; recorded preview: https://obsidian-circuit-voxel-gt-preview-7j8vdtczd-new-project-d9d8.vercel.app/?_vercel_share=zVSZgJesyRa6Chxml8O6SBUXKWZtLWWL
- `preview/material-realism-satin-pass-2026-12-31` — satin material experiment; recorded preview: https://obsidian-circuit-voxel-gt-preview-6oeebzkz2-new-project-d9d8.vercel.app/?_vercel_share=cDMQLOWNWK22IfGY0b0C55exBAzQlMc0
- `preview/studio-lighting-material-pass-2026-12-31` — studio reflection/material experiment; recorded preview: https://obsidian-circuit-voxel-gt-preview-79ysatta0-new-project-d9d8.vercel.app/?_vercel_share=WDvx9zbb7njLp1VePKx2ZCJVzsevz21K
- `preview/cabin-window-gap-fill-2026-12-31` — Candidate 06 roof/glass work baseline branch; exact historical preview link not re-established here.
- `preview/hood-scoop-height-origin-fix-2026-12-31` — current scoop height-origin correction; preview link and final screenshots are recorded in the latest section of `PROGRESS.md` on that branch.
- `preview/windscreen-transition-2026-12-30` — earlier roof/windscreen transition; recorded preview: https://obsidian-circuit-voxel-gt-preview-8brhoksjv-new-project-d9d8.vercel.app/?_vercel_share=xqKPjxPhVtlRNUSUTUCKa7FZLr1N7spd
- Other branches recorded in the previous branch inspection: `preview/comparison-only-2026-12-30`, `preview/environment-lighting-2026-12-30`, `preview/front-bumper-grille-depth-2026-12-30`, `preview/front-lower-grille-2026-12-30`, `preview/orange-side-circuit-detail-2026-12-30`, `experiment/body-shape-mask-carve-2026-12-30`, `experiment/full-body-overhaul-2026-12-30`, and `checkpoint/current-look-2026-12-30`.
- Do not treat temporary/expired share URLs as guaranteed to remain accessible. The full branch-specific progress history is in `PROGRESS.md`.

## Errors, fixes and tool limits

See `MISTAKES.md` for the detailed record. Key items:
- Tyre-only compression exposed material arcs and was rejected.
- Earlier orange circuit preview had protrusions and missing/inadequate body details; rejected.
- Lower grille change was too subtle; rejected.
- Reset view did not restore the initial camera in both baseline and candidate; unresolved.
- Daylight Sky dome scale was reduced from 450,000 to 400 to fit the camera far range.
- PMREM generator referenced renderer before initialization; renderer creation moved earlier. GitHub Actions Chromium later passed.
- Vercel browser sandbox hit Hobby usage limits; GitHub-hosted Playwright/Chromium was the successful alternative. Physical phone GPU/touch remains untested.

## Remaining work

1. User visually reviews the daylight Version 1.4 preview and states what they approve or want changed.
2. Until then, keep all car files unchanged.
3. If the user requests further visual work, create a fresh isolated preview branch; do not overwrite main, checkpoint, Candidate 06 or protected GLB.
4. For any future candidate, check the full car against the three registered references and before/after views; test render, console/network, orbit/zoom and seven angles. State limitations plainly.
5. Physical Android appearance/touch checks remain outstanding.
6. Resolve reset-view only if requested, as a separate viewer task.
7. Keep this log and `PROGRESS.md` updated after each task with actual changes, approvals/rejections, checks and links.

## Source and copying record

- This branch was created from `preview/daylight-sky-environment-2026-12-31`, so the existing `AI_PROMPT.md` and full `PROGRESS.md` are carried over unchanged as the old project notes. They are the source of the detailed historical record.
- This file adds a concise cross-chat handover. It does not replace the original prompt or progress log.
- This `ai-notes` branch is for notes only; the car remains unchanged.


## User review and next authorised work — 31 December 2026

- The user has **not approved** the daylight Version 1.4 appearance. They reported that the graphite paint reads as flat, pale grey and the orange circuit reads as brown with too little glow.
- The user authorised a **new isolated preview changing colour and lighting only**. Do not change voxel geometry, part counts, openings, hood box, windows/glass, wheels or shape in that pass. Do not publish.
- Starting point remains `preview/daylight-sky-environment-2026-12-31` (head commit `4779cd540ae4a9d91c2f2980f8d016edbed8e4ce`), viewer SHA `dd46f799b4d5d91dc22bd9bc096329daa93b4528`, model SHA `31a75393c22e039c35994d78b3ade991512c3399`. The last verified screenshot artifact is run `52952346139`, artifact `18325355716`.
- Initial source diagnosis (not yet experimentally proven): daylight key light 3.2, hemisphere 1.15, sky fill 0.62 and body environment intensity 1.55 may be washing out the dark graphite; orange material `c` has opacity 0.48 and emissive intensity 2.7, which may be contributing to the muted/brown appearance. Verify by matched renders; do not assume these values alone explain the look.
- Reference-led visual review of the exact three registered images and current run screenshots:
  - **Openings beside/above the front wheels:** visible large dark open cavities beside the hood-mounted box are not apparent in the reference hood surfaces, which read as more continuous dark bodywork with circuit details. Flag as a likely shape mismatch for a later separate fix. No blocks or dimensions were measured.
  - **Hood box:** current preview's raised box reads as a broad plain grey block with pale front lights. The references show a more layered dark base, bright orange/amber banding and a compact three-light upper face. Flag as a clear visual mismatch. Exact block dimensions still need orthographic alignment before a shape edit.
  - **Striped rear glass:** a slatted dark panel is present in the expected sloping rear-window area and looks broadly similar in the current perspective screenshots. Exact stripe spacing and side-frame alignment are **not confirmed**; do not change it unless a calibrated orthographic overlay proves it wrong.
- This was a visual review only, not the full calibrated five-view overlay/difference-map procedure. Treat the two shape findings as qualitative, not measured block offsets. The rear-glass geometry remains uncertain.
- No car source file or preview branch was changed in this review. Main/live, checkpoint and protected GLB remain untouched. The user must choose a colour/lighting approach before the next pass.


## Colour-only preview — daylight graphite correction (31 December 2026)

- **User choice:** Option A (balanced daylight). The user asked to find the cause of pale-grey graphite, then fix colour and lighting only on a new preview branch; shape must not change.
- **Cause:** Existing graphite base colour was already #1d232b, but metalness 0.94, roughness 0.16 and environment intensity 1.55 were reflecting a bright blue-grey sky-only PMREM environment with no dark lower reflection. The already captured software-rendered baseline showed pale blue-grey panels too, so the issue is not solely the phone screen. Actual Android GPU/display calibration is not tested. Orange material c opacity 0.48 and emissive intensity 2.7 plus no bloom also muted its orange appearance and lacked a halo.
- **Preview:** Branch preview/daylight-graphite-colour-bloom-2026-12-31, based on daylight Version 1.4. Source commit 4c6e2ffdf1d288a77909cf31bd94cefb425b6c47; viewer SHA f5a4c72e3c69dc313d1ef08be66df3a6d41a2941; model SHA fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8; version 1.5.
- **Changes:** Kept graphite base #1d232b; lowered metalness/reflection to 0.82/0.58 and softened roughness to 0.24; added a dark neutral lower ground to the reflection environment; lowered daylight key/hemisphere/sky fill to 2.4/0.72/0.32. Orange c became #ff7a12 / emissive #ff4800, intensity 3.4, opacity 0.84; added restrained bloom. Only model materials a/c and viewer lighting/reflection/post-processing changed.
- **Shape guarantee:** The voxel geometry object, grid, mirror and counts remain identical; 1,125 stored blocks / 2,236 mirrored placements. No shape, hood, wheel opening or glass was changed.
- **Preview link:** https://obsidian-circuit-voxel-gt-preview-16xc56lwp-new-project-d9d8.vercel.app/?_vercel_share=Dt45zih1KhXJyrSZjYEAK2wQKSKkAB66 . Deployment dpl_8LBZ7hvTryApuj5mKNVVgYYJoJ1f is READY, isolated, target null, no aliases; viewer/model endpoints HTTP 200. Share token is temporary.
- **Test status:** Matched before/after browser workflows 52958048477 (slow run still rendering) and 52958560020 (faster single-page method queued/running). Do not mark visual verification complete until an artifact is produced and inspected. Phone-sized DPR2 emulation is not a physical-phone test.
- **Notes:** Root cause and fix are saved in MISTAKES.md on ai-notes and the new preview branch. The preview branch PROGRESS.md includes the current verification status. Not published; appearance remains unapproved.


## Colour preview verification limitation — 31 December 2026

- Exact old daylight baseline screenshot reviewed; it visibly shows pale blue-grey body panels. Current after source is deployed as an isolated READY Vercel preview and both endpoints return HTTP 200.
- Two different GitHub Actions browser workflows stalled at the 3D render step after exact source checks. No after screenshot or console/network result was generated. We stopped this test route after two stalls.
- The candidate remains a draft, not visually verified or user-approved. Physical Android GPU/display/touch are untested. The interactive preview link remains available in this file above. MISTAKES.md records both the material/reflection cause and the test-route stall.


## Version 1.5 wheel and front-bumper glow refinement — 31 December 2026

- **User feedback:** User loves Version 1.5 and requested one small refinement on a fresh preview branch: reduce glow around the wheels and front bumper so details read more sharply. Keep paint, orange colour, daylight lighting and all shape unchanged.
- **Chosen minimal method:** Increase the UnrealBloomPass luminance threshold from 1.08 to 1.22. This lets fewer mid-bright pixels create a halo while retaining the same bloom strength (0.38) and radius (0.22). It does not alter the orange material colour/emission, graphite paint, scene lights, or geometry.
- **Branch:** preview/daylight-graphite-wheel-bumper-bloom-2026-12-31, created from Version 1.5 commit 4c6e2ffdf1d288a77909cf31bd94cefb425b6c47. Only web-viewer/index.html was changed. Commit 572e32a24ca1d3d262b42904261b3190a2f7a0a7; viewer blob caf6be99b45c2a2a419a7f9cd037f4e1490b40eb.
- **Deployment:** Vercel deployment dpl_2uvfdzcbokWz1oYLy8s4BUsUaUqk, URL https://obsidian-circuit-voxel-gt-preview-nbotp4np9-new-project-d9d8.vercel.app/ . Build was INITIALIZING when this note was written; do not call it ready until verified.
- **Protection:** No model JSON or voxel geometry changes. Paint, orange material, sky, PMREM, directional/hemisphere lighting, shadows and shape remain byte-for-byte inherited from Version 1.5. Not published; this is a review-only preview.
- **Verification pending:** Confirm Vercel READY and check viewer/model endpoints. No browser screenshot or physical phone check is claimed. The earlier GitHub Actions WebGL render route stalled twice; do not repeat it unchanged.


### Deployment and source verification — 31 December 2026

- The first Git-linked Vercel deployment attempt failed with `git_info_fail`; it was not used as the preview.
- A separate deployment created directly from the exact GitHub viewer/model files succeeded: **READY**, deployment `dpl_6F9KNCK1rLbB6S7ZNgABxycsdMwD`.
- Final tappable share link: https://obsidian-circuit-voxel-gt-preview-11j4vb2k0-new-project-d9d8.vercel.app/?_vercel_share=n6nS9x8PwoBRNe87N4SffQfRJFI6GBp2 (temporary share link; expires 1 Jan 2027 10:51 UTC).
- Viewer endpoint and `voxel-model.json` both returned HTTP 200. The deployed viewer source contains bloom threshold 1.22.
- Source comparison confirms the only viewer change from Version 1.5 is bloom threshold 1.08 → 1.22. The model JSON is byte-for-byte identical. Paint, orange material, sky and light settings, and all voxel geometry remain unchanged.
- No fresh browser screenshot or physical phone check was completed. Treat the preview as ready to inspect, not visually verified. No publication.


## Measurement pause and faster hood/arch plan — 31 December 2026

- **User instruction:** The user stopped the measuring because it was taking too long. Do not restart measuring or change the car unless the user later asks. This entry is a documentation-only status update.
- **Registered reference images:** Three approved files are stored in `reference/`: `REFERENCE_01_FIVE_VIEW.jpg` (front/rear/top/left/right; primary flat-view measurement source), `REFERENCE_02_FRONT_THREE_QUARTER.jpg` (front depth and arch volume), and `REFERENCE_03_REAR_THREE_QUARTER.jpg` (rear depth/spoiler/arch volume). Their source and limits are recorded in `reference/ISSUE_15_REFERENCE.md`.
- **Measurements already recorded:** grid step = 0.062 model units; rear wheel centre z=21.5; front wheel centre z=75.5; wheelbase = 54 blocks. These are stored project geometry/reference coordinates, not new measurements from the interrupted overlay task.
- **Old rough comparison:** tyre-only 10% compression gave a rough side-mask overlap estimate of about 80.1% before and 77.5% after; it was rejected because the result got worse and exposed material arcs/gaps. An older 63.7% score used a different overlay method and is not directly comparable. Do not treat these as hood-box or wheel-arch fit scores.
- **Other old projection data:** a previous grille/material test recorded projection-difference counts (front 59, top 35, rear/left/right 0). These compare two model versions, not model-to-reference fit, and do not measure the hood box or wheel arches.
- **Overlay status:** an earlier preview branch recorded that the orthographic tool generated five model projections. The current notes do not identify a saved, calibrated reference-versus-model overlay image for the hood box or wheel arches. No per-part block-offset table, contour-fit score, or measured arch-opening dimensions are recorded. Do not claim those overlays or measurements exist.
- **Qualitative findings only:** the hood box appears too plain/grey and lacks the reference's layered dark base, amber/orange band and compact three-light upper face. The dark openings above/beside the front wheel area appear too exposed compared with the more continuous reference bodywork. These are visual flags only; exact offsets are unknown. Striped rear glass was previously judged broadly in the right region, but exact slat spacing and frame fit remain unverified and are out of scope for the next check.
- **Trust level:** trust the saved reference files, grid step, wheel-centre positions, and recorded source/version hashes as documented project data. Trust the 80.1%/77.5% values only as a rough result within that one tyre test. Do not trust them as reference accuracy. Trust the hood-box/opening observations only as qualitative visual warnings, not measured proof. No current calibrated overlays or phone measurements are available to support stronger claims.
- **Faster proposed method (not started):** use a small, fixed crop around only the hood box and front wheel arches. Align the five-view reference's front, top and side regions to the model's matching orthographic projections using the known grid and wheel centres. Produce one compact overlay sheet with reference edges and model edges in contrasting lines, plus a tiny table of only the visible grid-step offsets. Use the front three-quarter reference only to resolve visible depth; do not spend time rendering all seven whole-car angles or measuring unrelated parts. Check hood box first, then wheel arches as a separate item. If a required matching view is unclear or missing, mark that point uncertain rather than guessing. This is a proposal only; do not run it until the user asks to resume.
- **Preservation:** no car, viewer, model, preview branch, checkpoint, main/live site or protected GLB was changed for this status update. No measuring was restarted. No visual approval or publication is implied.


## Version 1.5 hood-box-only comparison — 31 December 2026

- **User scope:** Inspect only the hood box. Use the five-view reference sheet and Version 1.5 front/top geometry views with glow off. Use the front three-quarter reference only to clarify depth. Do not inspect wheel arches or any other car part. Do not change the car.
- **Exact source:** Version 1.5 branch `preview/daylight-graphite-colour-bloom-2026-12-31`; model blob `fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8`; version `1.5-balanced-daylight-graphite-orange-glow-candidate-01`. Viewer blob `f5a4c72e3c69dc313d1ef08be66df3a6d41a2941`. The comparison projections were drawn directly from the model JSON without the browser post-processing/bloom pass, so the glow is off for this geometry check.
- **References opened:** five-view sheet `reference/REFERENCE_01_FIVE_VIEW.jpg` (blob `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c`) and front three-quarter `reference/REFERENCE_02_FRONT_THREE_QUARTER.jpg` (blob `df89451812c4cd5be7cbe72edba5921a4b6b098d`). The angled view confirms the box is a raised layered module; it was not used for grid measurements because of perspective.
- **Alignment result:** The reference front and top panels can be aligned separately to the model's matching orthographic projections. The reference panels use different image scales: front approximately 8.35 pixels per grid step; top approximately 6.2 pixels per step. Orientation is consistent (front of car is left in the top view). The front face is aligned by vehicle centreline and full-width outline; the top view by centreline and front/rear outline. No other views/parts were assessed.
- **Exact Version 1.5 model box geometry:** base footprint x=16–28 (13 grid steps across) and z=68–83 (16 steps front-to-back); base body y=21–24 with top cap at y=25. The three-light row spans about 7 steps across and is centred. These are exact current-model coordinates from the voxel JSON, not reference measurements.
- **Reference comparison (estimated from the raster sheet):** front three-light row appears centred and about 7 steps wide; its top edge may be roughly 1 step higher than the model face, but the outer base blends into the hood and cannot be measured cleanly in the front projection. In the top view, the box outline is approximately 13 steps across and 13 steps long. This puts the current 16-step-long base about 3 steps too long and its centre about 4–5 steps too far rearward. Current width appears close. Reference outline tracing is visual, not pixel-segmented; allow about ±1 grid step. Do not treat the estimated reference dimensions as exact.
- **Overlay file:** `reference/HOOD_BOX_V1_5_OVERLAY.svg`; self-contained SVG with the five-view reference image embedded, showing only the front and top hood-box crops. Red = Version 1.5 model; green dashed = approximate reference trace. Blob SHA `dc5704d51a8f3ac3d8c0685d7d7379c6368958ba`. Fetched back from `ai-notes`; file content and embedded image/marks were confirmed. SVG was not opened in a separate browser renderer, so its browser appearance is not independently confirmed.
- **Trust:** high confidence in Version 1.5 coordinates, stored grid size and model dimensions (source JSON inspected; 1,125 stored blocks, zero malformed/out-of-bounds tokens). Moderate confidence in the front lamp-row alignment. Medium-low confidence in the estimated top-view reference boundary and 3-step / 4–5-step difference because the source is a rendered JPG with soft edges and no grid marks.
- **Possible fixes — none applied:** (A) Move the full box forward about 5 steps; quickest and lowest edit risk, but leaves it around 3 steps too long. (B) Keep its width and height, shorten the base by about 3 steps and shift it forward so the centre moves about 4–5 steps; best balance of reference fit and preserving the existing lamp layout. One coordinate-consistent starting estimate is shift about 3 steps toward the front and remove about 3 steps from the rear-facing (lower-z) end; verify the exact top-edge alignment on a fresh preview before keeping it. (C) Rebuild the base, amber band and three-light cap as separate layered pieces to match the reference more closely; most faithful potential, but more work and highest risk of unwanted changes.
- **Recommendation:** Option B, because it addresses the two top-view differences while keeping the current width, height and centred three-light face. Wait for the user's choice before any edit.
- **Preservation:** No model JSON, viewer, car shape, preview branch, checkpoint, main/live site or protected GLB was changed. No new car preview/deployment was created. No wheel-arch or other-part inspection was done. Nothing was published or approved.


## Hood-box overlay correction — Option B stopped (31 December 2026)

- User identified that the previous green outline cut through the visible reference hood box and stopped Option B. Do not edit the car or build on Option B.
- Confirmed: Option B existed only as a written recommendation. Branch search returned no hood-fix preview branch; no Option B preview was created.
- The previous top-view green rectangle was guessed, not traced. The main branch calibration example says its panel origins/scales are approximate only and must be validated. The previous reference estimate (13×13, about 3 steps long and 4–5 steps rearward) is withdrawn and must not be used.
- Old file `reference/HOOD_BOX_V1_5_OVERLAY.svg` is now a SUPERSEDED warning page. New side-by-side crop artifact: `reference/HOOD_BOX_REFERENCE_CROP_RECHECK.svg`. It embeds the original five-view image and shows the same hood-area top crop clean and with a visual guide. The green path is explicitly approximate, not a measured edge trace.
- **Recheck result:** Exact reference outer boundary could not be calibrated from the existing mapping; the hood-box size and position difference in grid steps remain unknown. Do not propose or apply a geometry change from the prior numbers. A future measurement must validate the crop and panel calibration against visible landmarks first; stop if the edge remains blended/unclear.
- No car/model/viewer/preview branch/checkpoint/main/live/GLB change; no other parts inspected; nothing published.


## Hood-box layer breakdown — Version 1.5, no edits — 31 December 2026

- **Scope:** Only the hood-box assembly. Use the LEFT SIDE reference for length, height and front-to-back location, scaled by the recorded 54-block wheelbase. Use TOP and FRONT for width. No front three-quarter image, no overlays, no other parts, no car edits.
- **Source:** `preview/daylight-graphite-colour-bloom-2026-12-31`, Version 1.5 model SHA `fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8`; viewer SHA `f5a4c72e3c69dc313d1ef08be66df3a6d41a2941`. Geometry projections/data are unaffected by glow; no bloom rendering used. Wheelbase anchor: rear wheel centre z=21.5, front wheel centre z=75.5, 54 blocks. High z is front.
- **Reference scale and limits:** In the left-side panel, the wheel-centre spacing is about 420 px, giving roughly 7.8 px per grid step. The box's top lid appears about 9 blocks long, centred about 2 blocks ahead of the front wheel centre (reference centre z≈77.5), and its top about 5–6 blocks above the hood. TOP and FRONT suggest a lid width around 8 blocks (roughly ±1). These are visual estimates from the raster reference, not exact facts; allow about ±1–2 blocks. No new overlay sheet was made.
- **Layer table (size order W × L × H; positions use x across, y up, z front-to-back; model cell ranges are inclusive):**

| Layer | Current Version 1.5 model size and position | Reference estimate | Difference (current vs reference) |
|---|---|---| 
| Hood recess / hood lip | Not a separate solid object. Sparse surrounding armour/trim forms an outer envelope around x=15–29, y=17–20, z=67–84 (15×18×4 bounding span; not a filled box). Centre z≈75.5. | A shallow recess/lip around the assembly is visible, but its inner edge blends into the hood. No reliable independent size or depth. | Not safely measurable. Do not treat the 15×18×4 envelope as the recess cavity size. |
| Ribbed base | Metal group `g` bounds x=16–28, y=21–24, z=68–83: 13×16×4. Centre z≈75.5, at the front-wheel centre. | About 9–11 wide × 10–12 long × 3–4 high; centre approximately z≈77.5 (about 2 ahead of front wheel). | Current looks roughly 2–4 blocks wider and 4–6 longer; height close to 0–1 block taller; centre about 2 blocks too far back. Estimates only. |
| Neck / supports | Not a separate named component. The visible long metal side rails are x=16 and mirrored x=28, each 1×14×4 at y=21–24, z=69–82. Their shared envelope is 13×14×4; centre z≈75.5. They overlap the ribbed-base frame. | A short, narrower transition between base and lid is suggested, but the side reference merges it with the ribbed base. Separate width/length cannot be read reliably. | No separate reference difference can be calculated. Current data does not define an independent neck part. |
| Lid with 3 lights | Top plate x=17–27, y=25, z=70–81: 11×12×1. Centre z≈75.5. Front light face lies at z=83, across x=19–25 (7 wide), y=22–23 (2 high). Hood top is about y=20, so lid top is 5 blocks above it. | Lid about 8 wide × 9 long × 1 thick; centre about z≈77.5 (2 ahead of front wheel); top about 5–6 blocks above hood. Three-light face centred. | Top plate is about 3 wider and 3 longer; centre about 2 blocks too far back. Top height is within the 5–6-block estimate. Light band width/centering appears broadly close; exact light-face depth is not separately measured. |

- **Model grouping caution:** The voxel JSON stores material groups, not these four semantic layer names. The recess is a sparse hood/trim envelope, and the neck rails are part of the same `g` frame as the base. Do not add their bounding boxes together as separate solids or assume non-overlap.
- **Trust:** High confidence in current model coordinates/extents and wheelbase anchor (directly read from Version 1.5 JSON and saved project coordinates). Medium-low confidence in visual reference estimates; scale is anchored by the wheelbase but soft rendered edges make layer boundaries approximate. The user's 9-block lid / 2-block-forward / 5–6-block-height estimates are broadly supported by the side-view impression, while width around 8 is a rough top/front estimate.
- **Decision status:** This is analysis only. No fix option selected; no preview branch, overlay or deployment created; no car/model/viewer/checkpoint/main/live/protected GLB changed; no other parts inspected; nothing published.


## Hood scoop refit — approved and saved for review (31 December 2026)

- **User approval:** The user approved the measured hood-scoop target, then authorised a single-part change on a fresh branch from `preview/daylight-graphite-wheel-bumper-bloom-2026-12-31`: lid 9 wide × 9 long; ribbed base 11 wide × 12 long; both centred about 2 blocks ahead of the front wheel centre. Keep height, all 3 lights, colour and lighting. Move the neck/supports with no new holes, floating blocks or overlaps.
- **Starting point:** Selected branch head `572e32a24ca1d3d262b42904261b3190a2f7a0a7`; Version 1.5 model SHA `fdb592f7313634e0f0a853d9b8ab6dc3df9e45e8`; starting viewer SHA `caf6be99b45c2a2a419a7f9cd037f4e1490b40eb`.
- **New branch:** `preview/hood-scoop-refit-2026-12-31`.
- **Saved model:** after model SHA `a8731b316f5b42737876c3fcdfe30b1c3f3a37c5`; model-change commit `8ecbd08752f81816fa9b1e699fefa78d937f6ed6`. A total of 7 existing voxel tokens changed, only in body/armour group `a` and metal group `g`. No new tokens were added or removed.
- **Exact geometry:** lid plate x=18–26, y=25, z=73–81: 9×9×1. Ribbed base outer footprint x=17–27, z=72–83: 11×12; base height levels remain y=21–24. Existing front boundary at z=83 and all three lamp face/material tokens remain in place. Neck upright and side support runner moved inward/forward; rear base cross-members shortened/narrowed to fit within rails.
- **Position nuance:** Front wheel centre is z=75.5. High z is the vehicle front. The lid centre is z=77.5, exactly 2 blocks forward. The even 12-block base has centre z=78.0, 2.5 blocks forward; an exact +2 centre is half-grid and cannot be represented by its integer start coordinate while retaining the front edge/light alignment. Nearest placement that retains front fit was used. Do not call both centres exactly +2.
- **Preserved:** Overall scoop height, existing three front lights, material definitions/colour, viewer lighting, daylight environment, bloom threshold, grid and mirror. Voxel per-part counts before/after are identical: a464,b17,c86,d82,e5,f97,g70,h243,i38,j23 (1,125 stored tokens; 1,111 mirrored placements / 2,236 rendered placements).
- **Geometry audit:** 0 malformed tokens; 0 out-of-bounds tokens. No new overlap cells; the existing 14 armour/glass (a/i) overlaps are unchanged. No newly added cells are isolated in a 6-neighbour hood-region check. This is a data/occupancy audit, not a rendered visual test.
- **Before/after comparison page:** `hood-scoop-comparison.html` on the new branch. It includes the approved five-view sheet (use LEFT SIDE panel), front three-quarter reference, and two interactive model viewers (before/after). Vercel deployment `dpl_Bjub58AJkvXoR7ae6fzmYuvFYKnF`, READY, target null/no production alias. Preview URL: `https://obsidian-circuit-voxel-gt-preview-73wu0pa29-new-project-d9d8.vercel.app/hood-scoop-comparison.html?_vercel_share=inWE2QYPHuMRwfjYmmHsBEG0dsFj39Ov`; share-link expiry: 1 January 2027 12:08 UTC.
- **Deployment verification:** Comparison page, after model, before model, viewer root, and both registered reference-image endpoints returned HTTP 200. Deployed before/after model contents exactly match the corresponding GitHub source files. Served viewer/comparison HTML returned 200; byte-for-byte equality not established for those two responses.
- **Not checked:** Actual WebGL render/screenshot, front/side visual comparison inside a browser, orbit/zoom behaviour on this exact deployment, physical Android display/touch. The comparison page is available for the user to inspect; do not state that visual regression has passed until it is reviewed/tested.
- **Publication:** Preview branch only; not published. Main/live, checkpoint, selected starting branch and protected GLB were not edited.


## Hood scoop repair handover — 31 December 2026

- A user phone check found the earlier layered scoop preview was broken: the cap/neck covered only half the base, the front lights were misplaced, and the cap had no readable stepped rear edge. The final correct source is the previously approved short-base branch, not the older 12-block refit.
- The corrected isolated branch is `preview/hood-scoop-centred-front-rebuild-2026-12-31`. It uses fine-grid origin (33.75, 15.75, 75), mirror plane 67.5, the exact 9-block base bounds X17–28, Y21–25, Z75–84, a fully closed base, centred neck/cap, two raised rear steps and three plus lights on the Z-front face. Original coarse car geometry and materials are preserved.
- Final matched capture run 53006985266 passed using the approved 9-block source as the before image. Side/front/top/whole-car images were opened: all three front pluses are clear, the base is closed, the rear steps are visible, and the whole-car comparison shows no visible collateral changes. Hidden underside contact and physical Android rendering remain untested.
- Preview: https://obsidian-circuit-hood-scoop-rebuild-43mms7lnm-new-project-d9d8.vercel.app/ . This is an isolated draft, not approved or published. See the branch `PROGRESS.md` and this branch's captures for the current evidence. The failure and prevention steps are recorded in `MISTAKES.md`.


### Hood scoop base measurement correction — 31 December 2026
- The earlier repair notes incorrectly cited the 12-block refit base (Z72–84). The user's approved short-base source is `preview/hood-scoop-short-base-2026-12-31`, commit `c1e1bdc5aa59225a36d1208cd93ae84ad1736352`.
- Correct dimensions are X17–28, Y21–25, Z75–84: 11 wide, 4 high and 9 long. High Z is front. The original cap footprint is 9 blocks at Z73–82.
- Current repair branch uses the 9-block base and final capture run 53006518252. Treat the earlier 12-block repair attempt as superseded.
- Preview: https://obsidian-circuit-hood-scoop-rebuild-qalxdv591-new-project-d9d8.vercel.app/ . READY deployment; access through external browser check was not confirmed.


### Final matched hood-scoop comparison — 31 December 2026
- Screenshot workflow baseline was updated to the approved 9-block base commit `c1e1bdc5aa59225a36d1208cd93ae84ad1736352`. Final run 53006985266 passed; matched side/front/top/whole-car captures were opened.
- Shareable preview URL: https://obsidian-circuit-hood-scoop-rebuild-qalxdv591-new-project-d9d8.vercel.app/?_vercel_share=rVIawu2ywnW208bZgbU9dgBM9uDR0Q4L . Vercel returned HTTP 200 for the viewer and model. Temporary link expires 1 January 2027 at 16:19 UTC.
- Still a draft; not approved or published. Physical phone GPU/touch and hidden underside contacts remain untested.


## Hood scoop height-origin repair — 31 December 2026

- User found the previous preview showed only a hollow ring. The actual cause was a vertical transform error: with `originY=15.75`, base floor fine Y25.5 mapped to world Y0.403 instead of hood Y1.302. All 23 fine-grid source boxes had loaded and mirrored to 46 instances; they were hidden inside the car, not dropped.
- The earlier capture mode also culled nearby car geometry in `focus=scoop`, so it did not test hood occlusion. The full-context crop is now retained and the capture wait condition was updated to match the clarified status text.
- Current preview branch: `preview/hood-scoop-height-origin-fix-2026-12-31`. Fine-grid `originY=-6`; base floor meets hood top at Y1.302. New browser run 53009262468 passed and its side/front/top/whole-car/orbit/zoom screenshots were opened.
- Preview: https://obsidian-circuit-hood-scoop-rebuild-khextvbvs-new-project-d9d8.vercel.app/?_vercel_share=WhrbHAo39VtVr09VQ7kXwhbY69WH6zA0 . Viewer/model endpoints HTTP 200; share expires 1 Jan 2027 16:32:57 UTC.
- Draft only, not approved or published; phone GPU/touch and hidden underside contact remain untested.


## Issue 16 shape reference sheet location — 1 January 2027

- **Exact file:** `1798806197771.jpg`.
- **Saved location:** repository root (no folder) on `preview/issue16-top-reference-orientation-fix-2027-01-01`.
- **Blob:** `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`; branch commit at upload: `be863f7f961a16bba35509b19ed308b86c2de487`.
- **Role:** Primary overall-shape reference. Use its side views for length and height, and its front view for width. One grid square does not equal one model block; do not infer block counts from the printed grid.
- **Other references remain active:** `reference/issue16/turnaround.jpg` for colours, lights and close-up details; `reference/issue16/exploded-build-steps.jpg` for how parts fit together. Ignore the extra floating hood vent in the exploded view.
- **Conflict rule:** If any sheets disagree, stop and ask the user which to follow. Do not silently choose or blend conflicting shapes.
- **Future branches:** When creating a new Issue 16 preview branch, copy this exact file to the same repository-root path and keep this entry as its location pointer. Do not substitute a different sheet.
- **Comparison reminder:** TOP orientation: reference TOP crop rotated 90° counter-clockwise; Before/After model TOP renders native/unrotated. All three face down.
- **Discovery:** The file was found and opened on the orientation-fix preview branch. It was not present on the hood-only preview branch at the time checked. No car files were changed by this reference-location task.


## Latest Issue 16 front-fender preview — 1 January 2027

- **Current isolated draft:** `preview/issue-16-blue-purple-blender-car-front-fenders-angular-2027-01-01`, created from the saved hood-only draft. The hood remains an unapproved draft.
- **Geometry:** Only the two front fenders were changed to closed angular arch meshes around the unchanged front tyres. Existing rear fender blocks, lighting, colour/material settings, cabin, fascia and all other geometry were retained. A second and final correction changed the front pink marker from a straight line to short stepped pieces following the arch, using the same pink material.
- **Reference:** `1798806197771.jpg` copied to the root of the new branch. Side views set length/height, front sets width; one printed grid square is not one model block. Old turnaround remains for colours/lights/details; exploded sheet remains for part assembly and its extra floating hood vent is ignored. Ask the user if references disagree. TOP orientation: reference crop rotated 90° CCW; Before/After model renders native/unrotated; all three face down.
- **Latest Blender build:** [Run 53140182982](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53140182982) passed all seven 2000×1440 renders, GLB export and save. Preview GLB blob `65563c1df9df87e210e84e504e98483938b4894c` (824,468 bytes).
- **Comparison:** [Open saved front-fender reference / before / after PNG](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue-16-blue-purple-blender-car-front-fenders-angular-2027-01-01/comparisons/issue16-front-fenders-reference-before-after.png). Final comparison workflow [53141466887](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141466887) passed; saved image was opened and checked.
- **Phone-size browser test:** [Final check run 53141635309](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53141635309) passed. At 390×844 / device scale 2, model loaded, front/side/rear/top captures, orbit and zoom checks all passed; no page, console, request or HTTP errors. Matched Before/After phone captures were opened. This is a Chromium/SwiftShader simulation, not a physical Android GPU/touch test.
- **Status:** Front fenders remain an unapproved draft and are not published. Main/live and checkpoint remain unchanged; protected `obsidian-circuit-voxel-gt (1).glb` remains blob `d0cf894e9848c5cf7ce09d8bdf706f3942708880`. No physical Android device test. Await user review before any next car change.


## Latest Issue 16 front fender-to-nose blend draft — 1 January 2027

- **Branch:** `preview/issue-16-blue-purple-blender-car-front-nose-blend-2027-01-01`, latest head `524d8bc402b4895f37e4b46eff47781ba59b9fd3`, based on the angular front-fender draft.
- **Edit:** Only the front fender outer profile in `tools/build_issue16_blender_car.py` changed. The outer arch is extended forward/down in angular steps to meet the nose/body front contour; the inner wheel opening, arch crown, tyres and all rear fender geometry remain unchanged. Each fender remains a separate shell object with a continuous arch-to-nose profile; it overlaps visually with the body but is not vertex-welded to the hood/body mesh.
- **Protected parts:** Hood draft, rear fenders, colours/materials, lighting and all other car parts unchanged. The exact overall-shape reference `1798806197771.jpg` is in the repository root on this branch (same blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`).
- **Build:** Run [53144491542](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53144491542) passed the seven 2000×1440 renders, checks and preview GLB save. Preview GLB blob `a01d306008752619b75b2455c778b2a5f3bb4fed`.
- **Comparison:** [Open the saved PNG](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue-16-blue-purple-blender-car-front-nose-blend-2027-01-01/comparisons/issue16-front-nose-blend-reference-before-after.png). Comparison run [53144945484](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53144945484) passed. TOP SHAPE reference crop rotated 90° counter-clockwise; Before/After model TOP renders native/unrotated; comparison labels use their own strip. The PNG and seven render files were opened and visually reviewed.
- **Status:** Draft, not approved or published. No interactive browser/physical Android test for this branch. Main, checkpoint, live site and protected GLB untouched. See `PROGRESS.md` for full checks and limits.


## 1 January 2027 — Issue 16 rear angular fender arch draft

- Rear fender Option A approved by the user and built only on `preview/issue-16-blue-purple-blender-car-rear-fenders-angular-2027-01-01`, from front-nose draft head `524d8bc402b4895f37e4b46eff47781ba59b9fd3`.
- Only the two rear fender groups in `tools/build_issue16_blender_car.py` were replaced: three original boxes on each side became one closed, stepped angular arch shell per side. Shell width/position kept at the original values (0.48 width; x span ±1.507 to ±1.987); rear tyre centre/radius unchanged (Y=-2.55, Z=.83, r=.76). Existing rear marker and materials retained.
- Reference roles followed: `1798806197771.jpg` for overall shape; turnaround for detail/colour; exploded image for assembly. Shape sheet remains at repo root (blob `3042bf2b18c07c372ed838627cbb30baf1cbe5f1`).
- Build run [53148317370](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53148317370) passed and uploaded seven 2000×1440 renders; preview GLB saved on the new branch (blob `0944f87aae187e09f8066004bc64143c8d6ec42d`).
- Final comparison run [53149226185](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149226185) passed. PNG: [issue16-rear-fenders-angular-reference-before-after.png](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/blob/preview/issue-16-blue-purple-blender-car-rear-fenders-angular-2027-01-01/comparisons/issue16-rear-fenders-angular-reference-before-after.png). The first comparison crop cut off the rear wheel; crop values were corrected and the final PNG was opened and checked. TOP SHAPE reference rotated 90° counter-clockwise; Before/After model TOP renders native/unrotated.
- Visual check: both rear arches match side-to-side and cover the wheel openings with visible clearance. No missing parts or obvious front-view regression seen. Arch remains blue per original material; no colour changes.
- At note time, phone viewer check run 53149433265 was still in progress at the screenshot step. Its GitHub job-log download returned HTTP 404 BlobNotFound once; no phone screenshots from that run were reviewed. Do not claim this viewer test passed.
- Main/protected GLB unchanged; no publication. Rear arch draft unapproved.


### Rear fender phone viewer check — result update (1 January 2027)

- Phone-size browser check [53149433265](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149433265) completed successfully. Before and after GLBs both loaded in Chromium/SwiftShader at 390×844 viewport, device scale factor 2; the canvas was 780×1688. Front, side, rear and top captures were saved for both versions. After-version orbit and zoom captures were also saved.
- Report contains no page errors, console errors, failed requests or HTTP errors. Opened the after side, rear and top captures and the before side capture. The rear arch appears on both sides in the phone side view; the rear and top views show no obvious missing parts.
- Screenshot artifact: [18404449797](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/53149433265/artifacts/18404449797).
- This is software-rendered Chromium, not a physical Android GPU/touch test. The earlier live log-download 404 was a log-access issue only; the workflow itself passed.


## Current rule correction — bundled passes and TOP direction (1 January 2027)

Older one-part-at-a-time and TOP-180-degree notes in this historical file are superseded. Follow the current rules at the top: 3–4 related high-impact shape edits per pass; inspect the full five-view comparison PNG; reference TOP 90 degrees CCW; Before/After renders native/unrotated. Do not use the old 180-degree rotation setup.
