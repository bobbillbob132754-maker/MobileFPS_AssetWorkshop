# Body-shape mask-carving experiment log

**Branch:** `experiment/body-shape-mask-carve-2026-12-30`
**Baseline:** `checkpoint/current-look-2026-12-30` at `ebef26ef1b3b4c47d88c4bd5478829656545a627`
**Scope:** Isolated experiment folder only. Root `PROGRESS.md`, main model/viewer, saved checkpoint and live site are not part of this experiment's write scope.

## 30 December 2026 — Experiment opened

- Created a fresh branch from the saved checkpoint.
- Re-read the current master instructions, main progress record, previous experiment log, research plan, saved checkpoint model and approved reference index.
- Opened all three approved reference images again.
- Kept the two rejected loft/shell designs deleted; no old candidate model was restored.
- Selected a different method for investigation: five-view silhouette-constrained voxel carving with protected existing material details.
- Research reviewed: Open3D silhouette carving documentation and Laurentini's visual-hull limitations paper.
- **No model or viewer geometry changed.**
- **No preview or deployment created.**
- First deliverable: calibrated reference masks and a no-edit diagnostic. No body candidate may be generated until that diagnostic is checked.

## Current starting data

- Grid: 45 × 29 × 100.
- Voxel size: 0.062.
- High z is the front.
- Rear wheel centre z=21.5; front wheel centre z=75.5; wheelbase 54 blocks.
- Control model blob SHA: `80584bd5d3237df8c094f6893bdc253d10329cfd`.
- The checkpoint's stored part counts will be captured again by the first reproducible diagnostic; prior record: armour 463, chrome 17, orange glow 86, yellow glow 82, red glow 5, bronze 97, metal 70, tyres 243, glass 29, seats 23.

## Method constraints

The visual hull is an outer-envelope constraint only. It cannot recover all concave shapes or hidden surfaces. The five-view sheet is the authority for orthographic silhouettes. The angled images are qualitative until a valid camera calibration is solved. Existing glass, lights, chrome, tyres and other detail material surfaces must remain protected.

No candidate geometry has been created. No preview is ready.


## 30 December 2026 — Five-view mask calibration and Candidate 01 end-trim test

- Opened and inspected all three approved reference images. The five-view reference is 2688×1512 px.
- Ran the no-edit five-view mask analysis using the existing checkpoint model. The checkpoint has 1,115 stored tokens, zero malformed/out-of-bounds tokens, 19,597 unique full-model occupied cells, and two pre-existing cross-part overlaps.
- Detected both orange wheel-ring centres in each side panel. The independently measured side longitudinal scales are 12.6574 px/block (left) and 12.6667 px/block (right).
- Side silhouette endpoints give z=3.45..97.46 (left) and z=3.38..97.41 (right), both around 94.02 blocks total. This is the high-confidence measurement used for Candidate 01.
- Front/rear/top panel origins and scales, and vertical side scales, remain estimates. Their IoU figures are diagnostic only. The three-quarter reference images have not been camera-calibrated.
- A strict “remove every armour cell that lies outside any one silhouette mask” dry run was rejected: it would remove 17.1% of armour and break the main armour region into multiple large pieces. This broad carve was not saved as a model.
- Candidate 01 was then generated as a much narrower test: remove only stored armour cells at z=0..2 and z=98. This removes 335 half-model cells / 651 unique mirrored full-model cells. All other material token lists are unchanged.
- The reusable audit confirms: 1,088 tokens, 2,165 viewer placements, 18,946 full-model cells, 651 removed cells, zero added cells, zero malformed/out-of-bounds tokens, and the same two pre-existing overlap cells. Occupancy IoU versus the checkpoint is 0.9668.
- Candidate 01 silhouette mask IoU: front 0.8923 (unchanged), rear 0.8727 (unchanged), top 0.8500 (from 0.8479), left 0.7969 (from 0.7872), right 0.7964 (from 0.7865). These remain approximate diagnostics.
- Inspected matching-camera orthographic front/rear/top/left/right and fixed oblique front/rear three-quarter renders. The front grille, headlamps, bumper and wheels remain visible; rear tail lights, spoiler and rear deck remain visible. The only intended visual change is slight shortening of the two longitudinal armour ends.
- Exposed-face diagnostics show no decrease for protected non-armour parts. Tyres, glass and seats have unchanged exposed-face counts. Some chrome/glow/bronze/metal/light faces become more exposed.
- **Decision:** Candidate 01 is a promising narrow experiment, not a completed body overhaul. Keep it in the experiment folder for the next isolated test. Do not preview or publish it yet.
- **Not checked:** Browser console, interactive viewer controls, physical Android touch/pinch, calibrated perspective camera fit or pixel-perfect landmark reprojection.
- **Next:** Examine the remaining roof/side silhouette mismatch separately. Do not use the failed broad all-view carve.


## 30 December 2026 — Candidate 02 shoulder-trim dry run (REJECTED; no file created)

After Candidate 01, I mapped remaining armour disagreements in the top and side silhouettes. The disagreement clusters mainly at the outermost width columns near the front/rear taper, with smaller bands around the mid-body. A narrow in-memory test tried trimming armour only at x≤2 or x≥42 in the near-end ranges z=3..10 and z=90..97, where the top mask was more than 5 pixels outside the model projection.

**Result:** The dry run would remove 111 full-model cells (about 1% of the Candidate 01 armour). It did not improve the top silhouette score and made both side scores worse:

| View | Candidate 01 IoU | Shoulder-trim dry-run IoU |
|---|---:|---:|
| Front | 0.8923 | 0.8923 |
| Rear | 0.8727 | 0.8727 |
| Top | 0.8500 | 0.8500 |
| Left side | 0.7969 | 0.7853 |
| Right side | 0.7964 | 0.7844 |

The armour component count also rose from 277 to 282, and its largest component shrank from 7,557 to 7,430 cells. A stricter x≤1 test removed nothing at the 10-pixel threshold. A looser 5-pixel test removed 136 cells and degraded both side scores further (left 0.7780, right 0.7771).

**Decision:** Reject this shoulder-trim rule. It was simulated in memory only. No Candidate 02 JSON was created, no model or material tokens were changed, and no new preview was made. Do not re-use this exact x-edge/z-band trim.

**What remains:** Candidate 01 stays the latest isolated candidate. The remaining body mismatch needs better front/rear/top and vertical calibration and a more targeted shoulder/roof profile method. Do not make another geometry change until the mask registration and outlier locations are independently inspected.


## 30 December 2026 — Refined roof and shoulder measurements (NO GEOMETRY CHANGE)

- **Scope:** Measurement-only pass on `experiment/body-shape-mask-carve-2026-12-30`. The saved checkpoint model, Candidate 01, main model/viewer, main progress record, live site and protected GLB were not edited.
- Re-opened all three approved reference images. Reference SHAs are recorded in `ROOF_SHOULDER_MEASUREMENT_AUDIT.md`.
- **Found and corrected a measurement flaw:** the previous side-view crop ended at image row 1295 and clipped the lower tyre/body silhouette. A new reference-only crop extends to row 1318. Threshold 225 with a 7×7 close avoids the faint floor/shadow line; thresholds 200–225 gave stable side x-endpoints.
- Refined side-wheelbase limits: left z=97.147..3.605, right z=97.013..3.540; mean front z=97.080, rear z=3.572, span=93.508 blocks.
- Refined top calibration: bounds x=1575..2588, y=229..736; longitudinal scale 10.8333 px/block; transverse scale 11.2667 px/block.
- Corrected side envelope calibration: y bounds approximately 978..1317 across 28 occupied vertical blocks, or 12.1071 px/block. The former 10.9655 px/block setting is superseded for roof/shoulder comparisons.
- Compared the two side-reference roof contours with the checkpoint model's top occupied voxel at matching z stations. The strongest apparent vertical mismatch is z=49..65 (reference upper contour sits roughly 3–8 blocks above the model top edge). A model-only high ridge appears at z=69..71. Relevant current source tokens are listed in the measurement audit; no tokens were changed.
- Top silhouette-width comparison flags possible excess width near z=4..12, z=68..80 and especially z=96. The core armour width around z=36..56 is mostly close, with a local z=48 wide slice. These are provisional mask diagnostics, not approval to trim anything; bright protected details and threshold effects can alter the apparent width.
- **Decision:** No Candidate 02. Do not modify roof, shoulder, mirrors, lights, chrome, tyres or other parts until the flagged stations are checked with calibrated cross-view landmarks and material-aware overlays.
- **Artifacts:** `ROOF_SHOULDER_MEASUREMENT_AUDIT.md` contains the revised calibration, profile tables, uncertainties and next inspection targets.
- **Not checked:** Calibrated three-quarter camera reprojection, a fully revised/retested version of `analyze_reference_masks.py`, browser preview, interactive viewer, browser console or Android touch controls.
- **Next:** Update and verify the reference-analysis script against these revised crops/transforms, then generate material-aware roof/shoulder overlays. Geometry must remain unchanged until that diagnostic passes.


## 30 December 2026 — Corrected material-aware overlays (NO GEOMETRY CHANGE)

- Replaced `analyze_reference_masks.py` with the corrected, read-only material-aware analyser. Commit `3a19f3cb0865427c672d77abdfa480063e87eb98`; blob `0faff2ccbe6ff12fc64add560dbb4c0905868767`.
- Ran the exact committed script successfully against the saved checkpoint model SHA `80584bd5d3237df8c094f6893bdc253d10329cfd` and approved five-view reference SHA `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c`.
- Validation: 1,115 stored tokens (a463,b17,c86,d82,e5,f97,g70,h243,i29,j23), 19,597 unique full-model occupied cells, zero malformed/out-of-bounds tokens.
- Corrected calibration reproduced: left/right wheelbase scales 12.6574 / 12.6667 px per block; top longitudinal/transverse scales 10.8333 / 11.2667 px per block; side vertical envelope scale 12.1071 px per block; averaged body endpoints z=97.080 / z=3.572 (93.508 blocks).
- Generated material-aware reference overlays and 2-pixel-tolerance difference maps for top, left and right; saved machine-readable calibration and roof/width profiles locally for review.
- Both side views independently show the same result: roof plateau z=35–47 is already close (model y=28, reference y≈27.92); forward transition z=49–65 is too low by about 2–7 blocks; high ridge at z=69–71 is too tall. At z=69, metal raises the outer silhouette; z=71 is armour-led.
- Top outline: the strongest width excess is at front taper z=93–97 (up to about 13 blocks at z=97); a smaller excess is at z=69–81 (about 2 blocks) and rear z=5–11 (about 3–6 blocks). Middle armour width z=35–57 is mostly close and should not be broadly trimmed.
- **Decision:** no Candidate 02. Further geometry is held until the overlay locations are accepted and a single local change can be isolated. Do not lower the whole roof: the plateau already matches. Do not use shoulder-wide x-edge trimming previously tested and rejected.
- **Not checked:** calibrated perspective camera fit, actual interactive preview, browser console, Android touch/pinch, or seven-view 3D viewer review.
- **Next:** choose one local correction region only (front taper z=93–97 is the strongest top-view mismatch); keep the roof plateau and all protected non-armour materials untouched.


## 30 December 2026 — Candidate 02 armour-only front taper (SAVED AS LIMITED EXPERIMENT)

- Created `candidate-02-front-taper.json` from Candidate 01. Candidate 02 blob SHA: `aee66b4ea284f7a17061e4132c2e03b4340a0826`. Source Candidate 01 blob SHA: `673e0752a25f5a552999aa435897890f06eb3bfd`.
- Only armour part `a` was narrowed at z=93..97. Stored-half minimum x kept: z93=5, z94=7, z95=9, z96=12, z97=12. All non-armour material token lists are byte-for-byte identical to Candidate 01.
- Stored armour tokens: 436→426; total stored tokens: 1,088→1,078. Full-model armour cells: 11,071→10,931. Unique full-model occupied cells: 18,946→18,806. Exactly 140 full-model cells were removed; zero added. Existing overlap cells remain 2. Armour six-neighbour components: 277→275; largest component stays 7,557.
- Armour-only width now tracks the top-view mask at the sampled taper stations: z93 35 vs 34.88 blocks, z94 31 vs 31.24, z95 27 vs 26.72, z96 21 vs 20.24, z97 21 vs 20.15.
- Same-calibration mask IoU improved slightly in all three calibrated views: top 0.86181→0.86261; left 0.82514→0.82571; right 0.82588→0.82661. Model-only pixels beyond 2px tolerance decreased in all three; reference-only pixels rose slightly. These are automated diagnostics, not visual-quality grades.
- **Important limitation:** complete-model width remains 43 blocks at z93..97 because protected bronze part `f` extends x=1..43 across all five slices. Orange light also extends beyond armour at z93..94; yellow light and metal extend beyond it at z96..97. The armour underlayer now matches the target width, but the visible full nose outline is not yet corrected. No protected material was changed.
- Exposed-face checks show no decrease for protected parts; chrome, red light, tyres, glass and seats remain unchanged; other protected parts gain some exposed faces. Seven-view same-projection software contact sheet was reviewed. The two three-quarter views are approximate voxel-face projections, not interactive Three.js renders or camera-calibrated reference matches.
- **Decision:** Keep Candidate 02 only as an isolated armour-layer experiment. It is not a completed front-taper fix and is not ready for an interactive preview. Do not edit bronze/lights/metal without a separate material-specific test and approval.
- **Not checked:** interactive viewer, browser console, real Android touch/orbit/zoom, calibrated three-quarter camera fit. No preview deployment or publish.
- **Next:** inspect the protected material overhangs at z93..97 as a measurement-only issue before choosing another edit.


## Builder helper verification note — 30 December 2026

- The helper `build_candidate_02_front_taper.mjs` is saved on this experiment branch. Its whitespace token split and output newline were corrected after final source inspection.
- The geometry used for Candidate 02 was generated and validated by the same token-slice rule, and the committed candidate file was re-fetched and its part counts verified.
- **Not claimed:** the standalone Node helper has not yet been independently executed from a local Node command after this correction. Treat it as a reproducibility aid pending that separate run.


## Material-specific front overhang measurement — 30 December 2026 (NO GEOMETRY CHANGE)

- Re-opened all three approved reference images and re-fetched Candidate 02 from the experiment branch. Reference image SHAs match the approved index; Candidate 02 remains `aee66b4ea284f7a17061e4132c2e03b4340a0826`.
- Expanded Candidate 02 using the exact viewer mirror rule and measured parts `f` (bronze), `c` (orange light), `d` (yellow light) and `g` (metal) separately at z=93–97. Compared their top-facing cells (highest occupied y for each x/z) with the calibrated top-mask widths, so buried lower cells were not counted as visible top surface.
- Bronze `f` reaches the full raw x bound 1–43 at all five slices, but only occupies 10 x columns per slice and forms sparse low corner pieces (y=1–8, falling to y=1–3 at z=97). Its top-facing cells outside the reference envelope are 6, 8, 8, 6 and 4 across z=93–97 respectively. This is not a continuous 43-block-wide bronze panel.
- Orange `c` is a paired one-column marker at x=3/41 for z=93–95 (two top-facing outside cells per slice), then paired seven-column groups x=4–10 and 34–40 at z=96 (14 top-facing outside cells). It is absent at z=97.
- Yellow `d` has 24 occupied cells at z=96 and 11 at z=97, but its outer cells are hidden from above by higher orange/metal surfaces; only three central top-facing cells remain, all inside the estimated envelope.
- Metal `g` has only two top-facing outside cells at z=96. At z=97 it forms a broad x=3–41 strip across y=5–7, with 36 top-facing cells, 18 outside the estimated top envelope. This is the clearest top-facing conflict, but the front three-quarter reference visibly has a broad front bumper/fascia band, so the top mask alone does not justify trimming it.
- **Decision:** NO-GEOMETRY-CHANGE. Do not change any protected material yet. Candidate 02 remains an armour-only experiment. Measure the flat front orthographic x/y envelope next, then decide whether the z=97 metal band is genuinely too wide.
- **Not checked:** calibrated front panel, calibrated perspective views, Three.js viewer, browser console, orbit/zoom or physical-phone testing. The Python mask analyser and full seven-view regression suite were not re-run for this measurement pass; the per-material coordinates and top-facing surfaces were computed directly from the fetched candidate JSON.
- Detailed tables and limitations: `experiments/body-shape-mask-carve/MATERIAL_OVERHANG_MEASUREMENT_AUDIT.md`.
- Main and branch active `web-viewer/voxel-model.json` remain unchanged at main SHA `79ae4e08a1b2820fd322b0e4727eb878b26145e5` and checkpoint SHA `80584bd5d3237df8c094f6893bdc253d10329cfd` respectively. No root `PROGRESS.md`, live site or protected GLB change; nothing published.


## Flat front-view metal z=97 measurement — 30 December 2026 (NO GEOMETRY CHANGE)

- Re-opened all three approved references and re-fetched Candidate 02 (blob `aee66b4ea284f7a17061e4132c2e03b4340a0826`). Read the exact main viewer and orthographic renderer projection logic to confirm that the front view shows the highest-z voxel at each x/y cell.
- Segmented the flat front panel from the five-view reference (crop x=60–789, y=275–714; grayscale threshold 225; 7×7 close). Reference mask bounds: x=112–766, y=320–709. Candidate frontmost occupancy spans x=0–44, y=0–27. An envelope-fit affine registration gives x=14.5556 px/block and y=13.9286 px/block; the 4.50% scale difference means internal alignment remains approximate.
- Whole-front binary mask IoU is 0.86026 (23,476 model-only and 5,507 reference-only pixels beyond 2px tolerance). This is an approximate full-front diagnostic only, not a metal-strip score.
- **Decisive occlusion result:** the 70 distinct mirrored cells of part g at z=97 have zero frontmost cells. All 70 are hidden from the front by z=98 geometry: 35 by part g and 35 by part b. The front orthographic image cannot directly validate the z=97 metal backing.
- The candidate's visible y=5–7 front band is 39 columns wide (x=3–41), but is supplied by z=98 material: y=5 is g@98; y=6–7 are b@98 across x=5–39 with g@98 on x=3–4 and x=40–41. Another central g band occurs at z=96 around y=9–11. These layers, not g@97, define the visible front face.
- The reference has a broad neutral-grey fascia band; its approximate central span is x=156–718 px (about 38.7 blocks at the fitted x scale), with the main light-grey section around y=565–594 px. This is a visual landmark, not a hand-traced material mask. It supports the broad appearance but cannot identify the hidden z=97 layer.
- **Decision:** NO-GEOMETRY-CHANGE. Do not trim or reshape part g at z=97 from front-view evidence. Keep all protected materials untouched. Any further judgment of that hidden depth layer requires a depth-aware side/top/section diagnostic.
- Generated local supporting images: `/mnt/data/front_candidate02_material_overlay_clean.png` and `/mnt/data/front_candidate02_difference_clean.png`. They are software projections, not interactive viewer renders.
- **Not checked:** interactive Three.js, browser console, calibrated three-quarter camera, physical Android controls. No preview or publish.
- Detailed method, measurements and limitations: `experiments/body-shape-mask-carve/FRONT_VIEW_METAL_Z97_AUDIT.md`.
- Main and experiment active viewer model remain untouched; root `PROGRESS.md`, checkpoint, live site and protected GLB remain unchanged.


## Depth-aware front cross-sections z=96–99 — 30 December 2026 (NO GEOMETRY CHANGE)

- Re-fetched Candidate 02 `aee66b4ea284f7a17061e4132c2e03b4340a0826`, reopened all three approved reference images, and re-read the main instructions and branch experiment records.
- Expanded the candidate to the full 45×29×100 grid with the exact viewer x-mirror rule. Generated 45×29 x/y cross-sections for z=96, 97, 98 and 99. No multi-material overlaps occur in these four slices.
- Slice occupancy counts: z96 a105,c14,d24,f38,g68 (249 total); z97 a42,d11,f22,g70 (145); z98 b70,g86 (156); z99 g39 (39).
- The z97 metal part contains 70 cells: 39 at y7, 2 at y6 and 29 at y5. In the z97 slice it forms two four-neighbour groups (47-cell outer rail group and 23-cell central strip). The z98 cap joins them.
- All 70 g@97 cells continue at the same x/y into z98: 35 as g and 35 under/with b. So this strip is useful as internal depth continuity/backing for the z98 fascia cap.
- Only 6 g@97 cells have direct same-x/y rear contact at z96: 2 bronze f and 4 metal g. The 64 others do not have direct rear-face support at that same x/y location.
- Six-face connected topology shows a 193-cell fascia subassembly spanning z96–98: 121 g, 70 b, 2 f. It contains all 70 g@97 cells but no armour a. Its nearest armour is Manhattan distance 2 (edge/diagonal-near, not face-sharing). Thus the fascia is internally connected but not face-connected to the main armour shell. This is a voxel topology diagnostic, not a physics/load simulation.
- **Decision:** NO-GEOMETRY-CHANGE. Keep g@97 for now: it is useful backing for the front cap, but the assembly-to-armour gap remains uncertain and may be intentional. Do not alter protected material or body cells until the hidden connection can be judged with a calibrated depth reference.
- Full cross-section ASCII maps and method: `experiments/body-shape-mask-carve/DEPTH_CROSS_SECTION_Z96_Z99_AUDIT.md`.
- No interactive viewer, browser console, calibrated perspective match or phone test; no preview/publish. Main, checkpoint, live site, branch active viewer and protected GLB unchanged.


## Bumper-to-armour interface check — 30 December 2026 (NO GEOMETRY CHANGE)

- Reused Candidate 02 and the existing z=96–99 section analysis; no new model or duplicate report was created.
- Expanded the exact mirrored grid and measured the nearest cells between the 193-cell fascia subassembly and armour. The minimum centre-to-centre distance is √2 voxel units. All 46 nearest pairs differ by one step on two axes: 23 pairs are offset in height+depth at the lower fascia edge, 21 are offset in height+depth at the upper edge, and 2 are width+height offsets at the outer transition.
- Therefore this is **not an open one-voxel cavity**. The closest cubes touch along edges, but none share a full face. The fascia remains a separate six-face connected component from the armour; the diagonal seam is continuous along much of the central bumper edge.
- Re-inspected the approved front three-quarter reference (same SHA `df89451812c4cd5be7cbe72edba5921a4b6b098d`). It shows a layered bumper/fascia with silver band, dark lower grille and lower lip; no obvious open air gap is visible at the corresponding exterior transition. Perspective and occlusion prevent proving hidden voxel-face attachment from this image.
- **Decision:** the current stepped, edge-touching interface is plausible as an intentional bumper-to-body transition; no evidence supports filling it or moving the fascia. Keep all geometry unchanged. The only remaining uncertainty is whether the diagonal contact is an acceptable intentional seam or should be strengthened into a face-connected join; the reference cannot settle that hidden topology.
- **Checks:** exact mirror expansion; full 6-neighbour component and nearest-pair distance classification; reference image visually re-inspected; no model tokens edited.
- **Not checked:** interactive Three.js render from this candidate, calibrated 3/4 camera fit, browser console, physical Android touch/orbit or collision/physics. Nothing previewed or published.

## Forward roof-to-windscreen transition check — 30 December 2026 (MEASUREMENT ONLY)

- Reopened the five-view, front three-quarter and rear three-quarter references. Re-read main `AI_PROMPT.md` / `PROGRESS.md`, the branch `PROGRESS.md`, the existing roof/shoulder audit and Candidate 02 report. The branch's working viewer model remains the checkpoint (SHA `80584bd5d3237df8c094f6893bdc253d10329cfd`); Candidate 02 remains a separate experiment file (SHA `aee66b4ea284f7a17061e4132c2e03b4340a0826`).
- Compared the complete mirrored per-material voxel occupancy of the active branch model and Candidate 02 across z=49–71. They are identical in this region, so the existing profile measurements apply to both; Candidate 02's differences are elsewhere.
- **Main roof plateau is already correct:** the five-view side reference stays near y=27.92 from z=35 through z=55. The model reaches y=28 over z=35–48. Do not lower or broadly reshape this section.
- **Next body-shape issue:** the model's frontward upper profile starts dropping too early. Reference vs model upper edge: z49 27.92 vs 26; z51 27.92 vs 24; z53 27.92 vs 22; z55 about 27.9 vs 21; z57 about 26.3 vs 19; z59 about 24.9 vs 18; z61 about 23.4 vs 18; z63 about 22.0 vs 18; z65 about 20.5 vs 18. The largest shortfall is about 7.3 blocks around z=57.
- The mirrored glass part `i` occupies the sloping full-width panel through z=57, reduces to 9 cells at z=58, and is absent from z=59–65. Armour part `a` also descends through the same region. This points to a combined upper-body / windscreen-transition question, not a safe armour-only trim. It is consistent with the transition beginning too far rearward or ending too early, but the side silhouette alone does not prove the exact glass/armour boundary.
- Keep the raised hood hardware around z=69–71 separate; the three-quarter reference shows a raised front-deck component, and the current measurements do not justify changing it as part of the windscreen transition.
- **Decision:** NO-GEOMETRY-CHANGE. Preserve the centre roof plateau and all existing glass/armour for now. Next diagnostic should compare the internal side-window/windscreen edges against the five-view side panel and use the front three-quarter image only as qualitative depth context. No perspective camera fit was attempted.
- No candidate, model, viewer, branch `PROGRESS.md`, checkpoint, main, live site or protected GLB was changed. No interactive viewer, browser console, physical Android controls or calibrated three-quarter camera were tested. Nothing previewed or published.

## Candidate 03 — coordinated windscreen transition model (30 December 2026)

- **Built an actual isolated model candidate** on `preview/windscreen-transition-2026-12-30`, starting from checkpoint model SHA `80584bd5d3237df8c094f6893bdc253d10329cfd`. Candidate model SHA: `8d35d1f77018cc35babb91aa5565c8de8c870f33`; commit: `bd628a9fd39ecd9529d104d6d14be3b4017efb97`.
- Scope is limited to armour `a` and glass `i` across z=48–65. The frontward roof line is carried forward through z=55, then descends gradually to z=65; the side glass and cross-width windscreen rows are extended/repositioned to follow that transition. The centre roof plateau, raised hood unit, bumper/fascia, wheels, rear, spoiler, lighting and all other materials were left unchanged.
- **Geometry comparison against checkpoint:** stored tokens 1,115→1,110; unique mirrored occupied cells 19,597→19,689 (+92). Armour cells 11,722→11,818 (+164 added / 68 removed); glass cells 624→618 (+282 / 288). Parts b,c,d,e,f,g,h,j are unchanged. No malformed or out-of-bounds tokens, no new cross-material overlap cells; the two pre-existing overlap cells were removed. Changes are confined to z=48–65.
- **Projection regression:** front +6 occupied projection cells; rear +6; top unchanged; each side +42 / −9. Approximate oblique occupancy checks show front-three-quarter +29 / −2 and rear-three-quarter +27 / 0. These are software projection diagnostics, not actual three.js camera renders or reference-fit scores.
- **Profile result:** candidate top edge is y=28 from z=49–55, then y=27 at 56–57, y=25 at 58–59, y=24 at 60, y=23 at 61, y=22 at 62–63 and y=21 at 64–65. This follows the measured outer reference contour more closely while leaving the central roof and raised hood hardware alone. It remains a first visual candidate pending actual 3D inspection.
- **Preview deployment:** Vercel preview deployment `dpl_3aJV3kgTNrsnNxFwm8Ud5MHEp8UT`, URL `https://obsidian-circuit-voxel-gt-preview-qp26ex3h3-new-project-d9d8.vercel.app/`, state READY. The page and model-data endpoint returned HTTP 200; returned model version matches Candidate 03. No production target or production alias was assigned.
- **Not verified:** No browser/WebGL render, browser console, orbit/zoom/reset, physical Android test or calibrated perspective comparison. The available Vercel desktop had no browser executable, so this candidate is deployed as an isolated preview but is not yet described as an interactively verified preview.
- **Preservation:** Main model, main `PROGRESS.md`, checkpoint model, experiment branch active viewer model, live site and protected GLB were not changed. No publish.

## Candidate 04 — roof restored, revised glass retained (30 December 2026)

- User inspected Candidate 03 and reported: "Roof is gone and glass is okay." Treated this as a failed armour/roof change and preserved the glass work.
- Rebuilt the preview model by restoring the armour token groups exactly from the protected checkpoint model (SHA `80584bd5d3237df8c094f6893bdc253d10329cfd`) while retaining Candidate 03's revised glass token groups unchanged.
- Candidate 04 model SHA: `2c3147e13bfe593dc0442bc9313d311ea22d2bd8`; commit `410b91be05b0a94f280ab75e169760f90b43be10`.
- Exact checks: armour token groups byte-identical to checkpoint; glass token groups still differ from checkpoint as intended; all other material groups carried forward unchanged. This restores the original roof armour rather than trying to patch the failed roof edit.
- New preview deployment READY: `dpl_BQxhU7JNNsuDBmqwux57d9tBs3V4`, URL `https://obsidian-circuit-voxel-gt-preview-gfwydr4n9-new-project-d9d8.vercel.app/`.
- Browser/WebGL visual inspection and physical Android orbit/zoom remain unverified. This is a corrected preview build, not a published model.
- Main model, checkpoint, main progress, original experiment branch active model, live site and protected GLB remain unchanged.
## Candidate 05 — forward roof extension and upper glass join (30 December 2026)

- Continued from Candidate 04 after the user noted that the upper glass still had a gap and requested more roof forward with the glass meeting it.
- Added one full-width roof strip at y=27 across z=49–55, and a stepped glass extension at z=55–58 that reaches the roof underside. Only material parts a (armour) and i (glass) changed.
- Source: preview branch `preview/windscreen-transition-2026-12-30`, commit `7f68cefdbe6bdea63cce6754e4109521a64c1364`, model SHA `badb7c11f5a122fed8422e4fb621b8019e0f7c43`.
- Full-grid audit against Candidate 04: +217 armour cells and +217 glass cells; +434 total, zero removed. No malformed or out-of-bounds tokens. All eight other part occupancies are identical. The 14 existing cross-material overlap cells are unchanged; no new overlaps.
- Five orthographic occupancy masks: front +12, rear +12, left +14, right +14, top unchanged; no missing baseline cells. Full-car matched default-view comparison shows the change localized at the roof/windscreen junction.
- Candidate 05 local Three.js viewer loaded at 2,220 mirrored placements. Final deployed orbit/zoom checks and physical Android checks are separate and must not be inferred from the local data audit.
- Kept as an isolated review candidate pending the user's visual approval. Nothing published; main/live/checkpoint and protected GLB untouched.

 
### Candidate 05 — deployed preview verification (30 December 2026)

- **Deployment:** READY Vercel preview `dpl_9Ljg62qmqETYFHd2wjcJQQujjAp5` at `https://obsidian-circuit-voxel-gt-preview-i6pn8hra9-new-project-d9d8.vercel.app/`. The two viewer files were uploaded directly from the preview branch after Vercel's Git-source lookup returned `git_info_fail`. The deployment has no production alias; it belongs to the separate preview project.
- **Access:** Temporary review link: `https://obsidian-circuit-voxel-gt-preview-i6pn8hra9-new-project-d9d8.vercel.app/?_vercel_share=Jh442adXqdLMlO2DJf29rt1woUBdldVl` (expires 31 December 2026 at 22:41:28 UTC).
- **Exact-deployment browser check:** HTTP 200; viewer canvas present; status reports 2,220 mirrored blocks; fetched model version is Candidate 05 with 1,117 stored tokens and part counts a464,b17,c86,d82,e5,f97,g70,h243,i30,j23. Orbit drag and wheel zoom changed the rendered canvas. No console errors or failed requests.
- **Phone-size layout check:** At 412×915 CSS pixels the same deployment continued to load, and the canvas filled the viewport. This is browser viewport emulation/resizing only, not a physical Android touch/pinch test.
- **Integrity re-check:** Main model SHA remains `79ae4e08a1b2820fd322b0e4727eb878b26145e5`; checkpoint model SHA remains `80584bd5d3237df8c094f6893bdc253d10329cfd`; protected GLB SHA remains `d0cf894e9848c5cf7ce09d8bdf706f3942708880`.
- **Final limitations:** No calibrated seven-camera 3D comparison, physical-phone test or formal reference-fit score. The matched 3D screenshot comparison used the same default camera/lighting; five orthographic masks were audited separately.
- **Publication:** Not published. Main/live, checkpoint and protected GLB unchanged.
## Candidate 06 — upper cabin side-window gap fill (31 December 2026)

- New branch: `preview/cabin-window-gap-fill-2026-12-31`, based on the accepted Candidate 05 commit. Candidate 05's branch and source remain untouched.
- Added 8 glass cuboids to part `i`: `6q49111 6p50125 6l55111 6k56131 6j57131 6i58132 6i60121 6i61111`. Existing glass is preserved. Viewer mirroring adds the matching side; the change fills 27 side-profile cells per side.
- Candidate 05 → 06: 1,117→1,125 stored tokens; 2,220→2,236 mirrored placements; 54 full-grid cells added, zero removed. Only glass changes (30→38 tokens; 835→889 glass cells). All other material parts unchanged.
- Geometry integrity: zero malformed, zero out-of-bounds, cross-material overlap count unchanged at 14. Global connected components stay at 121. Glass remains 8 components; the new side cells attach to existing panels rather than creating floating parts.
- Five-view projection audit: front/rear/top unchanged; both sides gain 27 cells; no missing baseline projection cells. Side silhouette gaps 44→17 per side, and the cabin window region's 27 gaps per side goes to zero. Remaining 17 per side are outside the cabin window and were not modified.
- Same-view 3D browser comparisons for default, orbit, zoom and rear three-quarter were completed with no console errors or failed requests. Visual change remains in the side-window region; other parts retain matching projection/geometry.
- Pending exact Candidate 06 deployment verification and the user review. No publication.

 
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
