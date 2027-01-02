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


## Updated plan — Approved grid chunk streaming (2 January 2027)

The user's newer grid-chunk approval supersedes the earlier first-stage-only layout review gate.

- **Chunk approach:** Split the world into 48 × 48 unit square tiles. Each tile is built from reusable kit pieces and identified by grid coordinates (for example `0,0`, `1,0`). The phone viewer checks a one-chunk radius around the player and loads only chunk files that exist in the manifest.
- **First test only:** Build one playable tile, `chunk_00_00`, with the gate and wall, tower, road, hangar shell, short forest edge and yard props. No further chunks or vehicles until the user has tested the first chunk on their phone.
- **Performance target:** At least 30 FPS, measured with the on-screen live counter and rolling 30-second minimum on the user's physical phone. Desktop or software-render checks do not count as phone FPS verification.
- **Phone controls:** Left virtual stick to walk; drag the right side of the screen to look around. HUD displays FPS, rolling 30-second low, triangles, draw calls and loaded chunk count.
- **Character:** Use a separate low-poly game copy derived from `knight_walk.glb`; keep the original file unchanged. The test copy must preserve the skeleton and `walk` animation.
- **Visual target:** Match the supplied stylised toon reference: clear dark outlines, painted-looking palette, chunky readable shapes and soft daylight. The first chunk screenshot is a test, not final-quality approval.
- **Review gate:** Show the chunk beside the supplied reference. Ask the user to open the phone test, move/look around and report the rolling 30-second low FPS. Do not add more chunks until at least 30 FPS is confirmed on the phone and the user approves the chunk's appearance.
