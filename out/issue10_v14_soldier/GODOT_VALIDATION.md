# Issue #10 — V14 Godot 4.8 Validation

## V14 build
- Built with the uploaded `asset_kit_v14.zip` on the fresh `temp/issue-10-v14-fresh` branch.
- Source: the original Issue #10 reference sheet, 2986 × 1280.
- V14 detected four separate views and entered its character-sheet path. The third view was treated as the side view with the near arm removed.
- Model report: 300,984 blocks; 61 long × 180 high × 121 wide.
- View comparison: front shape 96 / colour 95 / lost 2%; left shape 96 / colour 93 / lost 1%; side-with-arm-removed shape 97 / colour 96 / lost 1%; rear shape 96 / colour 96 / lost 1%.
- GLB: 6,131,136 bytes; 3 mesh primitives; 1 material as exported by V14.

## Godot 4.8 validation
- Official Godot 4.8 stable headless import: PASS.
- Standalone GLB scene test: PASS.
- Imported mesh instances: 3.
- World bounds: X 1.2, Y 1.8, Z 0.488. Y is confirmed as the upright axis.
- V14-supplied handoff viewer: PASS. The contents of `out/issue10_v14_soldier/godot/` were copied to `res://issue10_v14_soldier/`, then `res://issue10_v14_soldier/viewer.tscn` was launched in Godot 4.8 headless without script, parse, or resource errors.

## Not yet tested
- Visual inspection in an interactive Godot viewport on a physical display.
- Android device import and performance profiling.
- Rigging or animation; this is a static voxel character export.
- Blender-native .blend file: V14 emits a GLB and its Godot viewer package, not a .blend source project.

The V14 per-view scores compare the generated model to the four supplied flat views. They do not measure similarity to an angled three-quarter reference or unseen geometry.
