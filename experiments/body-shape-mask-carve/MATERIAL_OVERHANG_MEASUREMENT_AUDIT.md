# Material overhang measurement audit — Candidate 02 (no geometry change)

**Date:** 30 December 2026  
**Branch:** `experiment/body-shape-mask-carve-2026-12-30`  
**Candidate:** `candidate-02-front-taper.json`  
**Candidate blob SHA:** `aee66b4ea284f7a17061e4132c2e03b4340a0826`  
**Mode:** Read-only material-coordinate and top-surface visibility diagnostic. No voxel or viewer geometry was edited.

## Sources re-checked

| Source | Blob SHA |
|---|---|
| Candidate 02 model | `aee66b4ea284f7a17061e4132c2e03b4340a0826` |
| `REFERENCE_01_FIVE_VIEW.jpg` (2688 × 1512) | `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c` |
| `REFERENCE_02_FRONT_THREE_QUARTER.jpg` | `df89451812c4cd5be7cbe72edba5921a4b6b098d` |
| `REFERENCE_03_REAR_THREE_QUARTER.jpg` | `7f733a2053369bc3f68199dc77a9b341c3ad3d6f` |

All three approved images were opened. The five-view sheet remains the quantitative source for the top outline. The front three-quarter image is qualitative evidence for the front bumper and corner lamps; its camera is not calibrated. The rear three-quarter image does not show the front details being measured.

## Measurement method

- Parsed Candidate 02 directly and expanded each seven-character voxel token with the exact left/right mirror interval used by `analyze_reference_masks.py`.
- Counted distinct occupied `(x,y)` cells at each requested z slice for each material.
- Separately identified the top-facing surface at each `(x,z)`: the highest occupied y cell, with tied materials retained. This avoids counting every buried lower voxel as though it were visible from above.
- Compared that top-facing surface with the existing automated top-reference width samples. The calibration centre is x=22.5; cell-centre columns inside the estimated reference envelope are listed below.
- These are voxel-coordinate and mask diagnostics, not a rendered camera test. The reference widths are automated silhouette estimates, not hand-traced measurements.

## Reference envelope and top-facing material cells

| z | Reference width (blocks) | Estimated in-envelope x columns | Armour width | Bronze f: top-facing cells outside | Orange c: outside | Yellow d: outside | Metal g: outside |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 93 | 34.88 | 5–39 | 35 | 6 | 2 | 0 | 0 |
| 94 | 31.24 | 7–37 | 31 | 8 | 2 | 0 | 0 |
| 95 | 26.72 | 9–35 | 27 | 8 | 2 | 0 | 0 |
| 96 | 20.24 | 12–32 | 21 | 6 | 14 | 0 | 2 |
| 97 | 20.15 | 12–32 | 21 | 4 | 0 | 0 | 18 |

The last four columns count top-facing material cells that fall outside the estimated reference envelope, not whole voxel boxes. The Candidate 02 armour taper itself tracks the reference width closely at all five stations.

## Material-by-material findings

### Bronze — part f

- The raw x bounding range is x=1–43 at every z from 93 through 97, so its bounding-box width is 43 blocks. Compared with the estimated reference widths, that raw range is 8.12 to 22.85 blocks wider.
- That does **not** describe a continuous 43-block-wide bronze panel. The bronze occupies only 10 distinct x columns per slice, as sparse corner/edge pieces.
- Its y range is 1–8 at z=93–96 and 1–3 at z=97. Only 4–8 of its top-facing cells per slice sit outside the top reference envelope.
- Interpretation: the bronze overhang is mainly low outer-corner / lower-fascia detail. A blanket bronze trim would remove scattered details based only on a bounding-box mismatch. **No bronze edit is justified by this measurement alone.**

### Orange light — part c

- At z=93–95, the material is two isolated mirrored columns: x=3 and x=41, at y=9–11. Each station has two top-facing cells outside the target envelope.
- At z=96, it becomes two broader mirrored groups, x=4–10 and x=34–40, at y=12. All 14 top-facing cells are outside the estimated target width.
- There is no orange part-c voxel at z=97.
- Interpretation: the z=93–95 cells behave like paired corner markers; z=96 is a broader paired lamp/edge-light feature. The front three-quarter reference shows orange corner lighting, so deleting these as generic body width would be unsafe. **No orange-light edit is justified yet.**

### Yellow light — part d

- At z=96, the raw material occupies x=5, 6, 8 and 9 on each side, at y=9–11 (24 occupied cells total).
- At z=97, it occupies x=7–9 on each side at y=3, plus a small central group at x=21–23 and y=9–11 (11 occupied cells total).
- The outer yellow cells are underneath higher orange/metal surfaces at the same x/z positions, so none of those outer cells form the top-facing surface in this test. The three top-facing yellow cells at z=97 are central and inside the reference envelope.
- Interpretation: these are lamp/fascia details rather than the top outline's primary source. **Do not trim yellow based on the top silhouette.**

### Metal — part g

- At z=96, the raw x range is x=5–39, with y levels 5 and 9–11. Only two top-facing cells, at x=11 and x=33, extend beyond the estimated envelope.
- At z=97, the raw x range is x=3–41 and the main strip lies across y=5–7. It contributes 36 top-facing cells; 18 of those are outside the estimated top envelope, extending from x=3–11 and x=33–41.
- This is the clearest **top-facing** material conflict in the measured region. It is also a broad front strip, not an isolated stray voxel.
- The front three-quarter reference visibly includes a wide front bumper / fascia band. Without a calibrated front-view comparison, the top mask alone cannot establish that this metal strip is wrong. **Metal part g at z=97 is the next material to investigate, not a part to trim now.**

## Decision

**NO-GEOMETRY-CHANGE. No material-specific correction is approved by this measurement pass.**

The full-model occupancy bounding width remains 43 blocks at z=93–97 because the bronze part reaches the outer x columns. That single number exaggerates how much bronze is actually present: the outer material consists of sparse low corner pieces. Orange and yellow are identifiable lighting details, and the broad metal strip at z=97 likely belongs to the front fascia shown in the angled reference. Candidate 02 therefore remains an armour-only experiment; the protected parts stay untouched.

## Limits and checks not performed

- The top reference mask is automated, with an envelope-based transverse calibration; it is not hand traced.
- No calibrated orthographic front-panel x/y comparison was produced in this pass. That is needed to establish the width and height of the front bumper/metal strip independently of the top outline.
- No calibrated camera fit was produced for the front or rear three-quarter references.
- No Three.js viewer render, browser console test, interactive orbit/zoom test or physical-phone test was performed.
- The full Python reference-mask analyser and seven-view regression suite were not re-run; this pass parsed Candidate 02 directly and computed the per-material slice and top-surface measurements above.
- No candidate, checkpoint, main model, root progress log, live viewer or protected GLB was changed.

**Next diagnostic:** calibrate the flat front orthographic panel against the model's x/y envelope and inspect the material identities across the bumper band. Only after that comparison should part g at z=97 be considered for any separate material-specific change.
