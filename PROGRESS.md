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
