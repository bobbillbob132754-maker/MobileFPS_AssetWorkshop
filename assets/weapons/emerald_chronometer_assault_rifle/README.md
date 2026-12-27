# WPN-002 — Emerald Chronometer Assault Rifle

**Status:** automated Blender build queued on `asset/emerald-chronometer-assault-rifle`.

## Design intent

A game-ready firearm variant using the ornate mechanical language and emerald energy atmosphere of GitHub Issues **#11 and #12**, while retaining a clear assault-rifle silhouette and functional weapon anatomy.

The WPN-001 rifle is the geometry baseline, not the final visual target: the long barrel and muzzle, stepped handguard, upper rail, optic, receiver, trigger, removable magazine, angled pistol grip and open stock remain recognisably firearm components. The new visual treatment adds:

- Deep emerald enamel armour over blackened gunmetal and shadow-green recesses.
- A receiver-mounted exposed brass chronometer gear with toothed outer ring, twelve index markers, eight-spoke rotor and bright mint power core.
- Four inset satellite cogs, two precision clock hands and separate rotor/hand animation tracks.
- An independently pivoted and animated inner rotor for later in-game timing / power-up behaviour.
- Three segmented fore-end energy collars retained from the weapon baseline, now emerald/mint with polished brass retention clips.
- Aged-brass fasteners and upper-rail highlights, layered micro-panels, crisp voxel edges and restrained emissive bloom.
- Emerald muzzle plasma, pixel fragments, diamond inserts and short mint energy trails.

## Source and exports

- `blender/build_emerald_chronometer_assault_rifle.py` — authoritative Python / Blender builder.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.blend` — editable Blender project.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.glb` — Godot-compatible glTF 2.0 asset, including the chronometer rotor action.
- `previews/weapons/emerald_chronometer_assault_rifle/` — eight studio review renders and a machine-readable audit.

## Validation / quality gate

GitHub Actions installs Blender, compiles the builder, creates the editable project, GLB, eight camera renders and audit, checks required weapon pivots and non-empty exports, then imports the project with Godot 4.8 headless. The pipeline stores the generated package on this branch and uploads a review artifact.

This is a style-led variant, not a claim of frame-perfect reconstruction. Final acceptance depends on inspecting the generated renders beside the Issue #11 video / Issue #12 screenshots and refining visible gaps.
