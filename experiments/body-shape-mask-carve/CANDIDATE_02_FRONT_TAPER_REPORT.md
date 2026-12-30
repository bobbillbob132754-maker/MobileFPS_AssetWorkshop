# Candidate 02 — armour-only front taper test

**Branch:** `experiment/body-shape-mask-carve-2026-12-30`  
**Source candidate:** `candidate-01-end-trim.json`  
**Source blob SHA:** `673e0752a25f5a552999aa435897890f06eb3bfd`  
**Candidate file:** `candidate-02-front-taper.json`  
**Candidate blob SHA:** `aee66b4ea284f7a17061e4132c2e03b4340a0826`  
**Decision:** Keep as a limited armour-layer experiment. It is **not** a complete front-nose silhouette fix and is not preview-ready.

## Exact change

Only armour part `a` was changed. The stored left-half armour was narrowed by raising its minimum x coordinate at these front-end z slices:

| z | Minimum stored x kept | Reference width | Candidate 01 armour width | Candidate 02 armour width |
|---:|---:|---:|---:|---:|
| 93 | 5 | 34.88 | 37 | 35 |
| 94 | 7 | 31.24 | 37 | 31 |
| 95 | 9 | 26.72 | 37 | 27 |
| 96 | 12 | 20.24 | 37 | 21 |
| 97 | 12 | 20.15 | 33 | 21 |

The existing viewer's x-mirror rule applies the same taper to the opposite side. No other z slices or non-armour material token lists were changed.

## Geometry integrity

| Measure | Candidate 01 | Candidate 02 |
|---|---:|---:|
| Stored armour tokens | 436 | 426 |
| Total stored tokens | 1,088 | 1,078 |
| Full-model armour cells | 11,071 | 10,931 |
| Unique full-model occupied cells | 18,946 | 18,806 |
| Added full-model cells | — | 0 |
| Removed full-model cells | — | 140 |
| Cross-part overlap cells | 2 | 2 |
| Six-neighbour armour components | 277 | 275 |
| Largest armour component | 7,557 | 7,557 |

All tokens passed format and bounds validation. The only changed part is armour. The nine protected non-armour parts remain byte-for-byte identical in their token-group data.

## Reference comparison

The corrected automated masks were used with the same calibration for both candidates. These IoU values are diagnostic scores, not visual-quality grades.

| View | Candidate 01 IoU | Candidate 02 IoU | Change |
|---|---:|---:|---:|
| Top | 0.86181 | 0.86261 | +0.00079 |
| Left side | 0.82514 | 0.82571 | +0.00057 |
| Right side | 0.82588 | 0.82661 | +0.00073 |

Model-only pixels outside the 2-pixel tolerance decreased in all three views: top 67,114 → 65,372; left 24,789 → 24,008; right 24,579 → 23,946. Reference-only pixels increased slightly: top 85 → 118; left 25,670 → 25,803; right 25,389 → 25,503. The net overlap scores improved slightly in all three views.

## Important limitation discovered

The armour-only widths now closely follow the measured reference widths, but the **full model still measures 43 blocks wide** at z=93–97. Protected parts continue to define the outermost x range:

- Bronze part `f` spans x=1..43 at all five slices.
- Orange light part `c` also extends outside the armour at z=93–94.
- Yellow light part `d` and metal part `g` extend beyond the armour at z=96–97.

Therefore, this test improves the underlying armour envelope, but it does not yet correct the visible complete-car nose width. Those protected details have deliberately not been changed.

## Whole-car software regression

A same-projection comparison was generated for all seven views: front, rear, top, left side, right side, front three-quarter and rear three-quarter.

- The change is restricted to the front-end taper.
- Rear view and rear three-quarter projection are unchanged.
- Front and front three-quarter projections show only the intended subtle narrowing.
- Top and side projections show the armour taper; no unrelated roof, cabin, wheel, glass, spoiler or rear geometry changes were found.

The seven-view sheet uses a simple software voxel projection, including oblique voxel-face projections for the two three-quarter views. It is **not** a render from the interactive Three.js viewer and is not a calibrated match to the perspective reference photos.

## Protected material visibility

Exposed-face diagnostics did not decrease for any protected material. Counts were unchanged for chrome, red light, tyres, glass and seats; orange/yellow lights, bronze and metal gained exposed faces because some adjacent armour was removed. The two pre-existing overlap cells remain unchanged.

## Decision and remaining checks

Keep Candidate 02 as an isolated armour-only experiment for comparison, not as a completed shape correction. The measured armour outline is now close to the top-reference widths, but the full outline remains too wide because bronze and other protected details protrude. Do not remove or move those materials under this armour-only test.

- No preview deployed.
- No viewer model, checkpoint, main model, main progress record, live website or protected GLB changed.
- Not checked: interactive Three.js loading, browser console, real Android orbit/zoom/touch, or calibrated front/rear three-quarter camera fit.
- The local seven-view comparison sheet is available separately in this conversation.

**Next:** Inspect the protected bronze/light/metal overhang as a separate measurement-only issue before deciding whether another material-specific test is justified.


## Builder helper verification note — 30 December 2026

- The helper `build_candidate_02_front_taper.mjs` is saved on this experiment branch. Its whitespace token split and output newline were corrected after final source inspection.
- The geometry used for Candidate 02 was generated and validated by the same token-slice rule, and the committed candidate file was re-fetched and its part counts verified.
- **Not claimed:** the standalone Node helper has not yet been independently executed from a local Node command after this correction. Treat it as a reproducibility aid pending that separate run.
