# Emerald Circuit Supercar

A reusable, self-contained voxel-style vehicle scene for Godot 4.8.

- Root scene: `emerald_circuit_supercar.tscn` — CharacterBody3D.
- Builder: `scripts/vehicles/emerald_supercar_procedural.gd` — generates the complete vehicle with native Godot meshes and PBR materials; no external GLB or texture files are required.
- Geometry groups: stepped graphite hull, raised armour panels, smoked canopy, hood vents, side circuit strips, emerald/mint lamps, rear power cassette and aero wing.
- Wheels: four separate pivot nodes with rubber tyres, block tread, alloy rims, spokes and emerald hub details.
- Reusability: instance the root scene directly in another Godot 4.8 scene. Set `drive_enabled = true` and provide a suitable gameplay camera / input context to enable the lightweight arcade movement controller.

The asset is registered as `VEH-001` in the showroom catalogue. Use OPEN FILE LOCATION to reveal its source folder, INSTALL TO GODOT PROJECT to copy the scene, controller and test files into another project's root, TEST ASSET to launch the drive scene, and UNINSTALL FROM PROJECT to remove unchanged files from the last tracked install. Current status is `in_progress` pending Godot 4.8 runtime, visual and target-device testing.
