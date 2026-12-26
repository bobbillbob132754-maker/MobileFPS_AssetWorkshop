# Issue #7 — Armored Crystal Character Progress

Asset name: Armored crystal trooper (Issue #7)
Reference picture file: references/characters/issue_7_armored_character_reference.jpg
Model file: Not built yet.

## What is built
- Extracted and verified `asset_kit_universal_v3.zip` (21 archive entries; SHA-256 `eff7fbadb4168c79107c81048ec255ad2a56ef846415c295c0464298add08f1c`).
- Read `METHOD.md`, `PROMPT.txt`, `START_HERE.txt`, the kit handover template and requirements.
- Installed requirements and ran `selftest.py`: PASS. The self-test includes a four-view character fixture.
- Saved the original Issue #7 four-view reference image in the repository (JPEG, 2986 × 1280).
- Traced front, true-side, arm-removed side and back views using the v3 `trace_view.py`, with separate maps and check images in `checks/trace_views/`.
- Current map grids: front 62 × 92, true-side 32 × 92, arm-removed side 32 × 92, back 62 × 92. Initial cube pitch estimate: 12 source pixels.

## Latest scores
- No character-model scores yet. `assetcheck.py` has not been run against a character model.
- The v3 kit self-test passed. Its built-in fixture scores are harness results, not scores for this asset.

## What failed / limitations
- Earlier reference-view workflow attempts exposed incorrect extraction and crop-coordinate assumptions; these were corrected. The latest trace workflow completed successfully.
- The tracing images are algorithmic first-pass colour/shape maps. They still need manual inspection and correction before being treated as final geometry data.
- The arm-removed view retains the tool's largest connected component only; it is used to understand the exposed torso and shoulder depth, not as a separately modelled detached arm.

## Not tested
- First Blender build generated the editable .blend and four renders, with 56,869 voxels, 28 named voxel-part meshes and 22 crystal meshes. GLB export then failed because the Blender system Python could not import NumPy; the workflow now installs the system NumPy package and exposes its dist-packages to Blender for the next export attempt.
- No character assetcheck result yet.
- No Godot 4.8 Mobile import, scene launch, or turntable test yet.
- No mobile-device test.

## Next step
Build the first 3D character from the traced maps (one source map cell per voxel), add separate named armor/crystal components, render all reference views, then run `assetcheck.py` without `--save-best` only after the initial baseline is saved. Test the result in Blender and Godot 4.8 Mobile and show the renders and checks before requesting approval for refinement.
