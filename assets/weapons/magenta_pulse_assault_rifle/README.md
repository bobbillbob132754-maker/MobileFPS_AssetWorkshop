# WPN-001 — Magenta Pulse Assault Rifle

**Status:** \`in_progress\` — reference-matched final-art rebuild and review.

The authoritative 1536×864 reference is the user's attached rifle image (SHA-256 \`c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe\`). It is the magenta energy rifle, not either of the vehicle references in GitHub Issues #5 or #6.

## Source and deliverables

- \`magenta_pulse_assault_rifle.blend\` — editable Blender project.
- \`magenta_pulse_assault_rifle.glb\` — reusable Godot glTF 2.0 asset.
- \`blender/build_magenta_pulse_assault_rifle.py\` — Python/Blender source-of-truth builder.
- \`scenes/magenta_pulse_rifle_stage1_showcase.tscn\` — isolated Godot 4.8 Mobile review scene; the active Emerald Vault showroom and main scene remain unchanged.
- \`tools/validate_magenta_pulse_rifle_stage1.py\` — GLB, hierarchy, pivot, material/emission, bounds and render validator.
- \`previews/weapons/magenta_pulse_assault_rifle/\` — direct hero view, inferred side/front/rear/top views and machine-readable geometry/material audit.

## Reference construction

The model uses a consistent 18 mm voxel grid, exposed-face culling and logical mesh/material batching. The build is a coordinated parametric assembly rather than a collection of unrelated decorative cubes.

Major systems include the hollow stepped muzzle and barrel; layered burgundy handguard and receiver armour; dark rail and mechanical details; three segmented magenta energy collars; raised optic and lens; separate magazine, grip, trigger and slide pivots; open triangular stock; embedded pink energy conduits and glyphs; a muzzle plasma core and batched floating energy pixels.

The material hierarchy separates burgundy armour, shadow plum, gunmetal, black steel, machined metal, magenta energy and hot-pink/white emissive cores. Glow is deliberately restrained so the voxel construction remains legible.

## Validation and acceptance

The dedicated workflow runs Blender generation, the deterministic GLB/material/pivot audit, all five 1600×900 studio renders, Godot 4.8 import and isolated showcase smoke tests, then a 24-second Godot Mobile/Vulkan H.264 turntable.

The reference is a single hero view. Side/front/rear/top views are inferred and must remain labelled as such. Passing automated checks proves the package is technically sound; it does **not** prove 1:1 visual acceptance. The asset stays \`in_progress\` until the generated hero render and full review package have been compared with the reference and the user approves the result.

Do not switch the active showroom to WPN-001 or modify VEH-001, VEH-002 or VFX-001 as part of this rifle task.
