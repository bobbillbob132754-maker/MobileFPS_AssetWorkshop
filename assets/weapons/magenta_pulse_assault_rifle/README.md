# WPN-001 — Magenta Pulse Assault Rifle

**Status:** \`in_progress\` — reference-matched final-art rebuild and review.

The authoritative 1536×864 reference is the user's attached rifle image (SHA-256 \`c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe\`). It is the magenta energy rifle, not either of the vehicle references in GitHub Issues #5 or #6.

## Source and deliverables

- \`magenta_pulse_assault_rifle.blend\` — editable Blender project.
- \`magenta_pulse_assault_rifle.glb\` — reusable Godot glTF 2.0 asset.
- \`blender/build_magenta_pulse_assault_rifle.py\` — Python/Blender source-of-truth builder.
- \`scenes/magenta_pulse_rifle_stage1_showcase.tscn\` — isolated Godot 4.8 Mobile review scene; the active Emerald Vault showroom and main scene remain unchanged.
- \`tools/validate_magenta_pulse_rifle_stage1.py\` — GLB, hierarchy, pivot, material/emission, bounds and render validator.
- \`previews/weapons/magenta_pulse_assault_rifle/\` — eight direct/inferred hero, side, front, rear and top reference views plus a machine-readable geometry/material audit.

## Reference construction

The design target is a fine-grained, deliberately layered voxel rifle, not a smooth hard-surface interpretation. Use a consistent small voxel grid, exposed-face culling and logical mesh/material batching. Avoid coarse undifferentiated cuboids: build up the receiver, handguard, optic, magazine, grip and stock with stepped armour tiers, recessed dark mechanical channels, inset borders, narrow rail teeth and crisp transitions. The supplied three-angle reference clarifies the front-left, side and rear-right construction. Keep the three segmented square energy hoops and pixelated muzzle effects crisp and legible.

Major systems include the hollow stepped muzzle and barrel; layered burgundy handguard and receiver armour; dark rail and mechanical details; three segmented magenta energy collars; raised optic and lens; separate magazine, grip, trigger and slide pivots; open triangular stock; embedded pink energy conduits and glyphs; a muzzle plasma core and batched floating energy pixels.

The material hierarchy separates burgundy armour, shadow plum, gunmetal, black steel, machined metal, magenta energy and hot-pink/white emissive cores. Glow is deliberately restrained so the voxel construction remains legible.

## Validation and acceptance

The dedicated workflow runs Blender generation, the deterministic GLB/material/pivot audit, all eight 1600×900 studio renders, Godot 4.8 import and isolated showcase smoke tests, then a 24-second Godot Mobile/Vulkan H.264 turntable.

The original hero reference is supplemented by a 1536×864 three-angle sheet showing front-left three-quarter, side and rear-right three-quarter views. Use those three views as direct references for geometry and depth. Front/rear/top technical renders beyond those supplied angles remain inferred and must be labelled as such. Passing automated checks proves the package is technically sound; it does **not** prove 1:1 visual acceptance. The asset stays \`in_progress\` until the generated hero render and full review package have been compared with the reference and the user approves the result.

Do not switch the active showroom to WPN-001 or modify VEH-001, VEH-002 or VFX-001 as part of this rifle task.
