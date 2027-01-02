# Forest Base — Chunk 01 phone test

Open the deployed test on an Android phone in Chrome.

- Left virtual stick: walk.
- Drag the right side of the screen: look around.
- The HUD shows live FPS, rolling 30-second low FPS, triangles, draw calls and loaded chunks.
- Leave the test running for at least 30 seconds before reading the "30s low" value.
- The target is 30 FPS or higher. This has to be measured on the user's phone; desktop/software render results do not count.

This is only chunk 0,0 (48 × 48 units). The one-chunk load radius is enabled, but no neighbouring chunk assets exist yet. Movement is clamped at the tile boundary. Do not add more chunks until the user confirms that the first chunk performs at 30 FPS or better and approves the visuals.

The app loads Three.js 0.160.0 from jsDelivr, so an internet connection is required. The original knight_walk.glb remains unchanged. The game copy is simplified and retains its skeleton and walk animation.


Mobile player copy: 5,083 triangles, 198,696 bytes raw and 95,289 bytes gzip. The copy retains the 15-node skeleton and the `walk` clip. The original file remains unchanged.
