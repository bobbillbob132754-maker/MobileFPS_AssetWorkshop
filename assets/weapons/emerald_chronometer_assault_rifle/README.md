# WPN-002 — Emerald Chronometer Assault Rifle

**Status:** V4 Blender build and Godot 4.8 validation passed; generated `.blend` and `.glb` are committed on `asset/emerald-chronometer-assault-rifle`.

## Design intent

A game-ready firearm variant using the ornate mechanical language and emerald energy atmosphere of GitHub Issues **#11 and #12**, while retaining a clear assault-rifle silhouette and functional weapon anatomy.

The WPN-001 rifle is the geometry baseline, not the final visual target: the long barrel and muzzle, stepped handguard, upper rail, optic, receiver, trigger, removable magazine, angled pistol grip and open stock remain recognisably firearm components. The new visual treatment adds:

- Deep emerald enamel armour over blackened gunmetal and shadow-green recesses.
- A receiver-mounted brass chronometer gear with toothed outer ring, twelve dial indices, four satellite cogs, eight-spoke rotor, longer visible clock hands and bright mint power core.
- A layered holographic aperture with thin dark-emerald metallic rails, a separately emissive mint tick scale, brass orbital arcs, radial emerald vortex filaments, rotating energy sparks and inner circular mint hoops nested inside the three handguard housings.
- Four inset satellite cogs, two precision clock hands and separate rotor/hand animation tracks.
- Independently pivoted rotor, clock hands, holographic index ring, vortex arcs and energy sparks for in-game timing / power-up behaviour.
- Three segmented fore-end energy collars retained from the weapon baseline, now emerald/mint with polished brass retention clips.
- Aged-brass fasteners and upper-rail highlights, layered micro-panels, crisp voxel edges and restrained emissive bloom.
- Emerald muzzle plasma, pixel fragments, diamond inserts and short mint energy trails.

## Source and exports

- `blender/build_emerald_chronometer_assault_rifle.py` — authoritative Python / Blender builder.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.blend` — editable Blender project.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.glb` — Godot-compatible glTF 2.0 asset, including the chronometer rotor action.
- `previews/weapons/emerald_chronometer_assault_rifle/` — five 1280×720 studio review renders and a machine-readable audit.

## Validation / quality gate

GitHub Actions installs Blender, compiles the builder, creates the editable project, GLB, five 1280x720 camera renders and audit, checks required weapon pivots and non-empty exports, then imports and smoke-tests the dedicated Godot 4.8 showcase including the animated chronometer ring and vortex. The pipeline stores the generated package on this branch and uploads a review artifact. The Blender animation timeline includes the final keyframe at frame 121.

Style reference details were sampled from Issue #11 at 1.5 fps through the dedicated GitHub frame-extraction workflow; Issue #12 supplies additional manually selected views. The current target keeps the clockwork and vortex effects integrated into a recognisable firearm. This is not a claim of frame-perfect reconstruction; final acceptance still depends on reviewing the generated renders against the extracted contact sheet and refining visible gaps.
