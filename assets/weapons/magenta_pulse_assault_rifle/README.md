# WPN-001 — Magenta Pulse Assault Rifle

**Status:** \`in_progress\` — Stage 1 neutral-grey geometry review.

This is a separate reusable weapon asset package for Godot 4.8 Mobile. The user's uploaded 1536×864 reference is the 1:1 visual end goal (SHA-256 \`c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe\`). It must not be confused with the Issue #6 supercar reference.

## Stage 1 scope

- \`magenta_pulse_assault_rifle.blend\` — editable Blender studio project.
- \`magenta_pulse_assault_rifle.glb\` — Godot-ready glTF 2.0 binary.
- \`blender/build_magenta_pulse_assault_rifle.py\` — standalone Python/Blender source-of-truth builder.
- \`scenes/magenta_pulse_rifle_stage1_showcase.tscn\` — isolated Godot 4.8 Mobile review scene; it does not replace the project's main scene or showroom.
- Required GLB nodes: \`Body\`, \`Mag\`, \`Slide\`, \`Trigger\`, and \`MuzzlePoint\`. \`Mag\`, \`Slide\`, and \`Trigger\` have functional pivot origins; \`MuzzlePoint\` is the barrel-tip origin for a future muzzle effect.

Geometry is built from one uniform grid using square faces and exposed-face culling. Static forms are batched into named mesh parts. No remesh, voxel filter or post-export geometry edits are used.

## Stage gates

**Stage 1 — geometry only:** neutral-grey silhouette and mechanical construction; Blender \`.blend\`/\`.glb\`; front, side, rear, top and three-quarter renders; dimensions/object/pivot audit; Godot 4.8 Mobile import and full 360° turntable review. Only the high three-quarter view is directly represented by the source reference. Other views are inferred and labelled accordingly.

**Stage 2 — after explicit Stage 1 approval:** burgundy/plum/black material hierarchy, hot-pink energy channels and segmented rings, optic/glass treatment, muzzle glow, floating pixel cubes and runtime energy/muzzle animation. Do not apply Stage 2 colours or effects before geometry approval.

The asset remains \`in_progress\` until the geometry is reviewed, then Stage 2 is completed and the final Godot package is validated. Do not alter the active showroom or existing vehicle assets as part of this package.


Stage 1 hosted renders use Blender 4.0 EEVEE with TAA/GTAO. The successful proportion pass measured 75,368 vertices, 18,842 faces, eight mesh objects and 2.142 × 0.450 × 0.954 m bounds. Godot 4.8 Mobile GLB import/showcase and a 24-second H.264 turntable passed in run `51960020924`. A side-dominant camera revision is being rebuilt in run `51960804286`; no user visual approval has been recorded.
