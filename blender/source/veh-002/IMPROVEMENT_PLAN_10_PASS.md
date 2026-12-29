# VEH-002 — Ten-pass improvement workflow

## Guardrails
- Source of truth: `blender/source/veh-002/vehicle_v3.glb`.
- Never overwrite or re-export the baseline in place.
- Each pass starts from the preceding accepted pass and produces its own GLB, report and preview.
- Each pass has one improvement focus and ten distinct actions.
- Compare against the original silhouette and the MobileFPS art direction: premium voxel/pixel-block construction, stepped graphite bodywork, carefully layered mechanical detail, controlled emerald/mint energy accents, crisp readability and mobile-appropriate geometry.
- Do not add random cubes, generic smooth photoreal surfaces, excessive glow or details that disappear at gameplay distance.
- An action is only marked complete when the output report confirms it. If an operation cannot be identified safely from the current mesh, record it as blocked rather than inventing geometry.

## Pass 1 — Mesh integrity and topology
1. Validate mesh data before editing.
2. Merge genuinely duplicated vertices using a scale-relative tolerance.
3. Collapse degenerate edges.
4. Remove loose edges that do not belong to faces.
5. Remove isolated vertices.
6. Remove zero-area faces.
7. Remove duplicate faces.
8. Recalculate consistent face orientation.
9. Rebuild mesh and triangle data.
10. Validate the mesh again and compare bounds/counts against the baseline.

## Pass 2 — Vehicle silhouette and proportions
1. Refine overall length-to-width balance.
2. Clarify the front and rear overhangs.
3. Strengthen the low, planted stance.
4. Improve wheelbase readability.
5. Refine bonnet/hood volume.
6. Refine cabin and roof profile.
7. Improve windscreen rake.
8. Shape front and rear fender volumes.
9. Improve lower sill and underbody mass.
10. Check the complete silhouette from front, side, rear and three-quarter views.

## Pass 3 — Stepped bodywork and panel architecture
1. Add a clear primary body shell.
2. Layer upper body plates over the lower sill.
3. Refine front fender panel breaks.
4. Refine rear fender panel breaks.
5. Define bonnet/hood plate layers.
6. Define door/side panel layers.
7. Add square, controlled bevel transitions.
8. Add purposeful recesses and vents.
9. Integrate panel seams with the voxel grid.
10. Remove any noisy or floating geometry that does not support construction.

## Pass 4 — Wheel and tyre assemblies
1. Establish consistent wheel centres and alignment.
2. Refine tyre outer profile.
3. Improve tyre sidewall thickness.
4. Add tread blocks appropriate to the vehicle.
5. Refine rim barrel depth.
6. Build a layered turbine/pixel-spoke design.
7. Add hub and centre-lock detail.
8. Separate brake disc and caliper materials.
9. Add restrained concentric energy rings where they suit the design.
10. Check all four wheels for symmetry, clearance and pivot placement.

## Pass 5 — Canopy, glazing and mirrors
1. Refine canopy outline.
2. Improve windscreen shape and rake.
3. Define side-window boundaries.
4. Define rear glazing.
5. Add stepped window surrounds.
6. Apply smoked-glass material.
7. Tune glass opacity/reflection for readability.
8. Add structural window pillars.
9. Add side mirrors and mounts.
10. Verify the glazing reads clearly from gameplay distance.

## Pass 6 — Front fascia and lighting
1. Refine front bumper volume.
2. Define the central intake/grille.
3. Add coherent side intakes.
4. Shape headlight housings.
5. Add segmented light elements.
6. Integrate mint/emerald emissive accents.
7. Add lower splitter geometry.
8. Add tow/fastener details only where visually justified.
9. Improve front corner transitions.
10. Check front symmetry and emissive intensity.

## Pass 7 — Rear fascia and aerodynamics
1. Refine rear bumper volume.
2. Define rear light bar/segments.
3. Shape rear deck and engine cover.
4. Improve spoiler supports.
5. Refine spoiler profile.
6. Build a layered diffuser.
7. Integrate exhaust or power outlets into the design.
8. Add rear vents and heat outlets.
9. Add restrained amber secondary accents if appropriate.
10. Check rear symmetry and three-quarter readability.

## Pass 8 — Mechanical construction and small details
1. Add coherent side vents.
2. Refine sill-mounted mechanical layers.
3. Add suspension details only where visible.
4. Separate brake and hub elements.
5. Add purposeful fasteners.
6. Add panel latches/handles where appropriate.
7. Add pixel-scale circuit channels.
8. Add geometric power nodes.
9. Remove details that conflict with the silhouette.
10. Check detail density at both close-up and gameplay scale.

## Pass 9 — Materials, UVs and texture finish
1. Establish graphite/charcoal armour material.
2. Establish differentiated gunmetal trim.
3. Establish rubber material.
4. Establish smoked-glass material.
5. Establish accent-metal material.
6. Establish mint/emerald emissive material.
7. Establish controlled secondary amber material if needed.
8. Clean UV layout and avoid stretching.
9. Preserve sharp pixel-scale texture detail and consistent texel density.
10. Tune roughness, metallic response and emissive strength without washing out the geometry.

## Pass 10 — Game-ready finishing and validation
1. Set intentional object names.
2. Set model origin and wheel pivots.
3. Confirm scale and forward/up axis.
4. Consolidate static geometry sensibly.
5. Keep articulation-relevant parts separate.
6. Audit material slots and texture references.
7. Check mesh bounds and normals.
8. Produce the final GLB export.
9. Verify re-import and render the exported GLB.
10. Prepare a before/after comparison and record what passed, failed or remains blocked.

## Status
- Baseline inspection: complete.
- Pass 1: ready to run.
- Passes 2–10: pending Pass 1 review and geometry/component diagnostics.
