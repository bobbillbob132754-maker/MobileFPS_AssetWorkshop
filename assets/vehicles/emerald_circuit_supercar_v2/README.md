# Emerald Circuit Supercar V2 — Issue #6 geometry stage

This is a separate, approval-gated replacement candidate for VEH-001. The blue four-view image in GitHub Issue #6 is the end goal. Its top-right front-three-quarter panel takes priority if the four views disagree.

## Stage 1 — plain block shape

- Authoritative builder: `blender/build_emerald_supercar_v2.py`.
- Editable Blender source: `emerald_circuit_supercar_v2.blend`.
- Godot model: `emerald_circuit_supercar_v2_model.glb`.
- Builder uses grid-aligned 0.10 m cubes, mirrored body construction and exposed-face culling. Static body/cockpit/sills/wing geometry is one mesh batch. The four wheel assemblies remain separately attached to the exact controller pivot names.
- The builder does not import or reuse the old supercar or police car geometry, and uses no remesh/voxel filter.
- Stage 1 contains a single neutral-grey material and no vehicle lights, particles, holograms, emissive details or boost effects.
- `scenes/emerald_supercar_v2_showcase.tscn` is the Godot Mobile renderer review scene. `scenes/emerald_supercar_v2_drive_test.tscn` uses the existing driving controller.

The Issue #6 sheet has no true side or top orthographic view. Those views are inferred from its top-right panel and left/right symmetry and are labelled as such in the audit. The build must not be connected to the active catalogue or replace V1 before explicit user approval.

## Rebuild

From the repository root:

```bash
python3 tools/prepare_issue6_reference.py
blender --background --python-use-system-env --python-exit-code 1 --python blender/build_emerald_supercar_v2.py
python3 tools/validate_emerald_supercar_v2.py
python3 tools/compare_issue6_v2.py
```

Every improvement belongs in the builder script; never edit the exported GLB by hand.
