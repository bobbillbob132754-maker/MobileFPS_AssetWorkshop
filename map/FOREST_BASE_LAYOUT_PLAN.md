# Forest Military Base — Stage 1 Layout Plan

Status: draft blockout only. This layout is not approved yet.

## Approved direction
- Medium-to-large near-future military facility in a natural forest.
- Hybrid build method: controlled hand-built structures with reusable environment parts.
- The uploaded knight_walk.glb remains unchanged and is used only as the player-scale reference.

## Draft map footprint
- 160 × 140 scene units.
- Player reference height: 1.8 units.
- Main security perimeter: about 92 × 84 units.
- Dense woodland ring outside the compound, with a clear entrance approach.

## Draft placement
- Main command building: central.
- Barracks: south side of the inner compound.
- Vehicle garage: west side.
- Support building: east side.
- Landing area: north-east side.
- Main security gate: south side.
- Internal road loop connects the buildings; the entrance road approaches from the south.

## Phone performance target for this stage
- Reuse three low-poly tree shapes through scene instances.
- Blockout map geometry: 7,320 triangles, counting all repeated instances.
- Character reference: 127,085 triangles, unchanged.
- Combined stage-one scene: 134,405 triangles.
- Exported GLB: 2,371,312 bytes (about 2.37 MB).

These are measured scene counts and file size, not a phone FPS test. Actual phone performance has not been tested.

## Review gate
The first review is only the top-down layout and plain blockout with the knight for scale. Stop after showing those. Do not build the finished building or finished forest patch until the user reviews this stage. After approval, make one finished building and one forest patch, show them, and stop again before expanding the rest of the map.

## Current limits
- The current blockout is deliberately plain and is not near final art quality.
- Blender headless validation, game-engine import, collision/navigation checks, and phone performance tests have not run.
- The generated GLB and PNG previews are currently in the session working area; they have not yet been uploaded as binary files to this branch.
