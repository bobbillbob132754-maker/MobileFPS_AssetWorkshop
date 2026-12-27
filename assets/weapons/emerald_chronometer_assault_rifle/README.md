# WPN-002 — Emerald Chronometer Assault Rifle

**Status:** `in_progress` — V5 Blender/GLB production, Godot 4.8 import, six exported chronometer animations and the standalone first-person fire/reload test have passed. Remaining acceptance includes visual review on the target handset and integration into the actual FPS gameplay project.

## Design intent

A recognisable assault rifle that translates the ornate emerald clockwork and energy language of GitHub Issues #11 and #12 into a functional firearm silhouette. It retains the long barrel and muzzle, stepped handguard, upper rail, optic, receiver, trigger, removable magazine, angled pistol grip and open stock.

The visual treatment combines:
- Deep emerald enamel armour over blackened gunmetal and shadow-green recesses.
- A receiver-mounted brass chronometer with toothed outer ring, twelve dial indices, four satellite cogs, eight-spoke rotor, separate clock hands and a mint power core.
- A layered holographic aperture with thin dark-emerald metallic rails, discrete emissive mint ticks, brass orbital arcs, radial vortex filaments and animated energy sparks.
- Three segmented emerald/mint fore-end energy collars with polished brass retention clips.
- Aged-brass fasteners and rail highlights, fine stepped armour details, emerald muzzle plasma and floating voxel energy fragments.

The clockwork and energy effects are integrated into the firearm; they do not replace the weapon's silhouette or major gun components.

## Authoring source and exports

- `blender/build_emerald_chronometer_assault_rifle.py` — authoritative Python + Blender builder.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.blend` — editable Blender source project.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.glb` — Godot-compatible glTF 2.0 model.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.tscn` — reusable Godot Node3D wrapper around the GLB.
- `scenes/emerald_chronometer_rifle_showcase.tscn` and `scripts/emerald_chronometer_rifle_showcase.gd` — studio turntable showcase.
- `previews/weapons/emerald_chronometer_assault_rifle/` — five 1280×720 studio renders and machine-readable geometry/material audit.

The GLB contains six chronometer animation clips:
1. `ChronoRotorAction`
2. `ChronoHandsAction`
3. `ChronoHoloRingAction`
4. `ChronoHoloTicksAction`
5. `ChronoVortexArcsAction`
6. `ChronoEnergySparksAction`

## First-person handling test

- Scene: `res://scenes/emerald_chronometer_rifle_first_person_test.tscn`
- Script: `res://scripts/emerald_chronometer_rifle_first_person_test.gd`
- Select WPN-002 in the Emerald Vault showroom and use **TEST ASSET** to open the first-person test scene.
- Desktop controls: **F** or left mouse button to fire; **R** to reload.
- Touch controls: on-screen **FIRE** and **RELOAD** buttons.
- Test features: first-person camera mount aligned to the rifle's barrel axis, fixed raycast range target, 30-round magazine and 90-round reserve, shot count and target-hit feedback, recoil, slide/trigger motion, mint muzzle flash/light, animated chronometer details and a magazine release/reseat reload.
- The automated smoke test consumes one round, runs the timed reload, and verifies the magazine returns to 30 with 89 reserve rounds remaining.

This first-person scene is a standalone handling/validation harness, not a live gameplay weapon controller. It does not yet connect to a player character, the destination game's input/weapon manager, real damage systems, inventory/ammo rules, game audio or final hand/arm viewmodel rig. The available connected repository is the independent asset workshop; actual FPS gameplay integration remains a separate step once the destination game project is available.

## V5 geometry and validation

V5 and the first-person harness passed in GitHub Actions run [52122364393](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52122364393).

| Audit item | Result |
|---|---:|
| Vertices | 555,224 |
| Faces | 138,930 |
| Mesh objects | 56 |
| Materials | 14 |
| GLB animations | 6 |
| Blender project | 28,431,928 bytes |
| GLB export | 15,506,924 bytes |

Validation covers Blender generation, geometry/material and firearm hierarchy audit, GLB structure and animation presence, review artifact upload, Godot 4.8 project import, turntable showcase smoke test, first-person scene hierarchy, firing and reload smoke test.

The first-person log confirms:
- `WPN002_FIRST_PERSON_READY=OK; MESH_PARTS=57; MAG=true; SLIDE=true; TRIGGER=true; CHRONO=true`
- `WPN002_FIRE=OK; SHOTS=1; MAG=29`
- `WPN002_RELOAD=OK; MAG=30; RESERVE=89`
- `WPN002_FIRST_PERSON_TEST=OK; FIRE=OK; RELOAD=OK; MAG=30; RESERVE=89`

The CI package proves technical import and scripted handling checks; it does not establish final visual approval, actual device FPS/thermal performance or live-game integration. Keep the asset status `in_progress` until those checks are completed.
