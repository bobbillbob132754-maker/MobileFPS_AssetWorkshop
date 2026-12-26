# Emerald Circuit Supercar V19 — isolated review

This is a versioned, review-only continuation of VEH-001 Emerald Circuit Supercar. It preserves the existing graphite / carbon / gunmetal body, deep emerald / mint energy identity, high-detail voxel construction, four articulated wheel pivots, and warm ivory tiled studio direction.

## Separation and preservation

- Working branch: `asset/emerald-circuit-supercar-v19`.
- Recovery base: `98de4d573adbffcfa3b1b0f2f2f3e44efb5a2b83` on `vfx/emerald-energy-refinement`.
- Versioned Blender builder: `blender/build_emerald_supercar_v19.py`.
- The authoritative V1 builder, editable .blend, runtime GLB and root scene are not overwritten by this review branch.
- The blue/purple four-view car reference assigned in the parallel chat is a separate asset task and is not the visual target for this Emerald revision.

## V19 changes

- Compact smoked roof glass framed by graphite rails and three cross braces.
- One nine-row stepped fastback rear-deck louvre bank behind the glasshouse.
- Recessed carbon channels, graphite cooling blades and titanium end caps remain separately assigned materials.
- Four independent wheel pivots and the existing driving/boost contract are retained.
- The V19 source writes its model, editable project, preview and audit to versioned output paths.

## Output paths

- Editable Blender project: `emerald_circuit_supercar_v19.blend`.
- Runtime interchange model: `emerald_circuit_supercar_v19_model.glb`.
- Preview: `previews/emerald_circuit_supercar_v19.png`.
- Geometry/material audit: `previews/emerald_circuit_supercar_v19_audit.json`.

## Validation status

The first Blender generation completed and produced the preview, GLB and editable project in the Actions runner. Its preservation check confirmed the original V1 builder, .blend and GLB remained unchanged. The first validation attempt stopped on an incorrect 100 KB minimum applied to the JSON audit file; the workflow has since been corrected. The current queued run will recheck GLB structure, wheel pivot names, geometry, material palette, preview dimensions, Godot 4.8 import, showcase and drive tests, 20 physics checks, device-profile scene, and 13 visual review captures.

V19 remains a review checkpoint. Do not switch the live scene/model or mark VEH-001 ready until its exact GLB has passed validation, the generated multi-angle renders have been visually inspected, the user has approved the complete vehicle, and target-device profiling has been recorded separately.
