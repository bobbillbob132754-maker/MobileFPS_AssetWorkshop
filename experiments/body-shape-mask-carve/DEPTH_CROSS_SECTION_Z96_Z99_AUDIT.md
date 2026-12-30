# Depth-aware cross-section audit — z=96–99 (no geometry change)

**Date:** 30 December 2026  
**Branch:** `experiment/body-shape-mask-carve-2026-12-30`  
**Model:** `candidate-02-front-taper.json`  
**Candidate blob SHA:** `aee66b4ea284f7a17061e4132c2e03b4340a0826`  
**Mode:** Read-only 45 × 29 voxel cross-sections and six-face connectivity inspection. No model data was changed.

## Sources re-checked

| Source | Blob SHA |
|---|---|
| Candidate 02 | `aee66b4ea284f7a17061e4132c2e03b4340a0826` |
| Five-view reference | `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c` |
| Front three-quarter reference | `df89451812c4cd5be7cbe72edba5921a4b6b098d` |
| Rear three-quarter reference | `7f733a2053369bc3f68199dc77a9b341c3ad3d6f` |
| Main viewer mirror/projection logic | `ff45660e77f7bf1782d1145230f761f71e6b16a7` |

All three approved images were opened. The five-view reference remains authoritative for the front silhouette; the two angled images are qualitative context only. No perspective camera fit was attempted.

## Method

- Re-fetched Candidate 02 directly from the experiment branch.
- Expanded every valid token to full-grid voxels using the exact viewer mirror rule.
- Built one complete x/y cross-section for each z slice 96, 97, 98 and 99. Each map is 45 columns wide; x=0 is left, x=44 is right, y=28 is the top row and y=0 is the bottom row.
- Empty cells are `.`; occupied cells use their material letter: `a` armour, `b` chrome, `c` orange light, `d` yellow light, `e` red light, `f` bronze, `g` metal, `h` tyres, `i` glass, `j` seats. A `*` would indicate a multi-material overlap; none occurred in these four slices.
- Then tested six-face (not diagonal-only) connectivity through the local z=96–98 region and compared it with the armour shell.

High z is toward the front. These are exact voxel-grid sections, not shaded 3D renders.

## Cross-section cell counts

| z slice | Armour a | Chrome b | Orange c | Yellow d | Red e | Bronze f | Metal g | Total occupied x/y cells |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 96 | 105 | 0 | 14 | 24 | 0 | 38 | 68 | 249 |
| 97 | 42 | 0 | 0 | 11 | 0 | 22 | 70 | 145 |
| 98 | 0 | 70 | 0 | 0 | 0 | 0 | 86 | 156 |
| 99 | 0 | 0 | 0 | 0 | 0 | 0 | 39 | 39 |

There are no multi-material overlap cells in these four sections.

## Slice maps

### z=96

```text
y    x=0........................................44
12   ....ccccccc.aaaaaaaaaaaaaaaaaaaaa.ccccccc....
11   .....dd.dd.ggggggggggg.ggggggggggg.dd.dd.....
10   .....dd.dd.gggggggggg...gggggggggg.dd.dd.....
09   .....dd.dd.ggggggggggg.ggggggggggg.dd.dd.....
08   ..ff........aaaaaaaaaaaaaaaaaaaaa........ff..
07   ..f.......................................f..
06   ..f.......................................f..
05   .ff.fg.....g.....................g.....gf.ff.
04   .fff........aaaaaaaaaaaaaaaaaaaaa........fff.
03   .f..ff......aaaaaaaaaaaaaaaaaaaaa......ff..f.
02   .f.........................................f.
01   .fffff......aaaaaaaaaaaaaaaaaaaaa......fffff.
```

This is the deepest of the four front sections. The central armour nose remains present around y=1–4 and y=8–12. Bronze/metal details form separate lower bands and corner pieces; the orange/yellow lights sit in the upper-front fascia area.

### z=97

```text
y    x=0........................................44
11   ......................d......................
10   .....................ddd.....................
09   ......................d......................
07   ...ggggggggggggggggggggggggggggggggggggggg...
06   ...g.....................................g...
05   ...ggg.....ggggggggggggggggggggggg.....ggg...
03   .fffff.ddd.........................ddd.fffff.
02   .f..........aaaaaaaaaaaaaaaaaaaaa..........f.
01   .fffff......aaaaaaaaaaaaaaaaaaaaa......fffff.
```

The questioned metal part g is split across three rows:

- y=7: 39 cells, x=3–41.
- y=6: 2 cells, x=3 and x=41.
- y=5: 29 cells, in two outer groups and one central group.

The 70 cells form two separate four-neighbour groups in this exact slice: a 47-cell outer rail/edge group and a 23-cell central strip. The front layer at z=98 ties those two groups together.

### z=98

```text
y    x=0........................................44
07   ...ggbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbgg...
06   ...ggbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbgg...
05   ...ggggggggggggggggggggggggggggggggggggggg...
01   ...ggggggggggggggggggggggggggggggggggggggg...
```

This is the visible front cap for much of the z=97 metal assembly. The top two rows contain chrome across the centre and metal at the outer edges; the y=5 and y=1 rows are metal.

### z=99

```text
y    x=0........................................44
01   ...ggggggggggggggggggggggggggggggggggggggg...
```

The last depth slice is a single broad low metal bar, x=3–41 at y=1.

## Is z=97 metal useful backing?

### It does back the z=98 fascia layers

- Part g at z=97 contains **70 full-grid cells**.
- All 70 have a same-x/y continuation immediately at z=98: 35 continue as metal g and 35 meet chrome b.
- Therefore the z=97 strip is not unused or floating behind the front cap. It is joined to the z=98 fascia surface across the whole strip.

### Its rear attachment to z=96 is narrow

Only **6 of the 70** z=97 metal cells have a direct same-x/y voxel at z=96:
- 2 touch bronze f.
- 4 touch metal g.

The other 64 do not have a direct rear-face contact at the same x/y coordinate. The two z=97 groups are joined by the z=98 cap; they are not one continuous strip at z=97 by themselves.

### It is not face-connected to the main armour shell

A six-face connectivity scan gives one local fascia subassembly of **193 cells** spanning z=96–98:

| Material in that subassembly | Cells |
|---|---:|
| Metal g | 121 |
| Chrome b | 70 |
| Bronze f | 2 |
| **Total** | **193** |

This subassembly contains all 70 g@97 cells and all 70 b@98 cells. It contains **no armour a cells**. Its nearest armour voxels are Manhattan distance 2 away (diagonal/edge-near, not face-sharing). Thus it is a connected bumper/fascia subassembly, but it is not face-connected to the main armour shell in this voxel model.

This is a topology check only. It does not simulate physical strength, load-bearing or collision behaviour.

## Decision

**NO-GEOMETRY-CHANGE. Keep the z=97 metal strip for now.**

It is useful as the internal connection/backing for the z=98 metal/chrome fascia cap. Removing it would break the current fascia assembly's depth continuity. However, it does not form a full rear attachment to the armour shell; the local fascia assembly is a separate voxel-connected island whose closest armour cells are only diagonally adjacent. That may be an intentional bumper gap/detail, or a missing connection, but the current references do not establish which.

Do not trim, move or add metal, chrome, bronze or armour based on this inspection alone. Candidate 02 remains an isolated armour-only experiment and is not preview-ready.

## What remains uncertain

- The flat front view shows only the frontmost z layers and cannot see behind the z=98 cap.
- The three-quarter reference pictures show the bumper in perspective but have not been camera-calibrated to the voxel model.
- A one-cell diagonal gap to the armour may be intentional separation, but the references cannot prove hidden contact.
- No structural/physics simulation was performed.

## Checks not performed

- No interactive Three.js rendering, browser console, orbit/zoom or Android device test.
- No calibrated perspective camera fit.
- No geometry, material, viewer, checkpoint, root progress, main branch, live site or protected GLB change.
- No preview or publish.

**Next diagnostic:** inspect the smallest gap between the 193-cell fascia subassembly and the armour shell in the approved front three-quarter reference, using fixed landmarks if a camera fit becomes possible. Until then, preserve the strip and avoid a material correction.
