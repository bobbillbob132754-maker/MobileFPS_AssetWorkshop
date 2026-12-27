# WPN-002 — Emerald Chronometer Assault Rifle

## Authoritative visual direction

- GitHub Issue #11 holds the source MP4 reference.
- GitHub Issue #12 holds five still frames extracted by the user from that clip.
- The stills establish the visual language: ornate circular clockwork, layered bronze/brass rings, toothed gearwork, index markers, spokes/hands, bright emerald/mint energy, luminous vortex-like effects, and a premium dark mechanical finish.
- The requested output is a **recognisable FPS firearm**, not a clock or portal prop. Translate the source style into the gun's receiver, handguard and energy systems while retaining a clear firearm silhouette and functional weapon anatomy.

## Production direction

- Asset ID: **WPN-002**.
- Asset name: **Emerald Chronometer Assault Rifle**.
- Working branch: `asset/emerald-chronometer-assault-rifle`.
- Geometry baseline: WPN-001 Magenta Pulse Assault Rifle from `asset/magenta-pulse-assault-rifle`.
- Use Python + Blender as the source of truth. Keep the original WPN-001 builder and asset unchanged.
- Preserve the long barrel and muzzle, stepped handguard, upper rail, optic, receiver, trigger, removable magazine, angled pistol grip and open stock. A viewer must read it as a gun immediately.
- Style translation: deep emerald enamel, shadow-green/black gunmetal recesses, aged and polished brass, mint emissive inserts and controlled bloom.
- Integrate the clockwork into the receiver side: exposed toothed brass ring, index markers, eight-spoke rotor, four smaller satellite cogs, two clock hands and bright mint core. Keep the assembly within the receiver envelope rather than replacing the gun's silhouette.
- Retain three segmented energy collars along the fore-end. Add brass retention clips, emerald energy conduits, muzzle plasma, floating voxel fragments and restrained energy trails.
- The inner rotor and hands are separate pivoted Blender objects with animation tracks intended for glTF export.
- Target detailed fine-grid square-faced voxel construction, exposed-face culling and logical mesh batching. Do not simplify prematurely for low-end devices; the target device is Snapdragon 8 Elite Gen 5. Validate performance after visual quality is established.

## Source and output paths

- `blender/build_emerald_chronometer_assault_rifle.py` — authoritative Blender Python builder.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.blend` — editable Blender project, pending automated generation.
- `assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.glb` — Godot-compatible glTF 2.0 export, pending automated generation.
- `previews/weapons/emerald_chronometer_assault_rifle/` — eight camera renders and machine-readable audit, pending automated generation.
- `.github/workflows/build-emerald-chronometer-assault-rifle.yml` — isolated Blender build, audit, artifact upload and Godot 4.8 import workflow.

## Validation and acceptance

- Required firearm components: Body, Mag, Slide, Trigger and MuzzlePoint.
- Required chronometer components: ChronoGearBacking, ChronoGearOuter, ChronoGearTeeth, ChronoIndexMarkers, ChronoRotor, ChronoSatelliteGears, ChronoHands and ChronoCore.
- Validate GLB structure, mesh/material counts, emerald emissive materials and the presence of the chronometer parts.
- Import into Godot 4.8. The active game scene and active showroom must remain unchanged until the user approves the completed asset.
- Passing an automated geometry/export test does not prove visual acceptance. Review hero, side, front, rear and top renders; identify any remaining silhouette, proportion, layering or readability gaps; refine before calling it finished.
- Never describe the result as a 1:1 reconstruction of the MP4 unless it has actually been compared against the video. The available still frames are the current style reference.

## Progress

### Stage 0 — reference and isolation
- Issue #11 video and Issue #12 five still frames identified.
- Dedicated branch created from the WPN-001 working branch. `main`, WPN-001 and the existing vehicle/VFX assets are not targeted for modification.
- Builder, asset README and dedicated workflow committed to the WPN-002 branch.

### Stage 1 — Blender generation and import
- Builder now carries the WPN-001 firearm geometry into WPN-002, changes the palette to emerald/mint/brass, adds the receiver-mounted chrono gear assembly, satellite cogs and clock hands, and exports animation-enabled GLB.
- Latest Actions build is run **52115349938**, on head commit `ee49160ac5f7b3c6151e5bc2aa69dbca74a75c03`. At the time of this note, the Blender build step is still running; generated .blend/.glb/previews have not yet been confirmed committed.
- Earlier run 52114459653 was cancelled during Blender generation when the build inputs changed; its later validation/export/Godot steps were skipped. Do not treat it as a successful build.
- Current outcome is pending. Update this note only after checking the actual workflow step conclusions, generated files and branch HEAD.

### Stage 2 — Issue #11 motion sampling and visual-reference refinement
- A separate GitHub Actions workflow extracted 15 timestamped stills at 1.5 fps from the original Issue #11 MP4 into artifact `issue11-video-reference-frames` (run 52116688159). The contact sheet shows the source sequence: floating concentric brass/emerald rings, a central clockwork dial with satellite gears and hands, a segmented mint outer index ring, an emerald swirling halo behind it, vertical light filaments and outward sparks during activation, then a clean inactive clockwork state.
- The first WPN-002 geometry build passed all stages in run 52116312468. It produced an editable .blend, GLB and five review renders; geometry audit measured 511,264 vertices, 127,940 faces and 46 mesh objects. Godot 4.8 import and the first showcase smoke test passed.
- First visual review confirms the firearm silhouette and emerald/brass palette read well. The receiver clockwork is too compact/blocky compared with the Issue #11 reference, and the clip's layered concentric holographic rings, radial vortex filaments and circular energy-hoop language need a stronger translation.
- Next coordinated refinement adds two segmented mint holo rings, separated brass arcs, a radial emerald vortex and sparks around the receiver chronometer, moves the brass clock hands forward for readability, and adds smaller circular mint hoops inside the three existing square handguard housings. The square housings remain as structural guards; the rifle's barrel, receiver, optic, stock, trigger, grip and magazine are preserved.

### Stage 3 — legibility refinement from V2 review
- V2 Blender build and Godot 4.8 test succeeded in run 52117246093. Its hero/side renders showed an unmistakable rifle silhouette and strong emerald/brass theme, but the receiver aperture read too much like one solid white-mint disc and visually overpowered the mechanical face.
- Third pass separates the low-energy mint enamel rails from the brighter segmented tick mesh, reduces tick density so the marks remain discrete, adds twelve brass clock indices, extends the hands, and brings the radial emerald vortex arcs forward to the outer perimeter without covering the dial. The new tick mesh is also animated and explicitly checked in the Godot showcase.

### Stage 4 — aperture contrast refinement
- V3 passed Blender geometry/audit and Godot 4.8 smoke tests in run 52118179026. V3 still rendered the large holo rails too brightly, reducing the separation between brass clockwork and the segmented mint index.
- V4 changes the two main rails to non-emissive dark emerald metal and reduces their voxel width to one cell. The 48 separated tick bars remain emissive; brass orbit arcs, clock indices/hands and the outer vortex remain distinct.

### Stage 5 — V4 completed and exported
- V4 contrast refinement passed Blender generation, the expanded geometry/material audit, Godot 4.8 import and the showcase smoke test in run 52118821127.
- Its audit reports 555,224 vertices, 138,930 faces and 56 mesh objects; the GLB is 15,506,924 bytes and the editable .blend is 28,431,928 bytes.
- V4 changed the large receiver aperture rails to thin non-emissive dark emerald metal while retaining the separately emissive mint tick marks, radial vortex filaments, brass indices/hands and circular fore-end hoops.
- V4 generated outputs are committed on the branch at the generated-output commit after the run. Review artifact: `wpn002-emerald-chronometer-rifle-review` (run 52118821127).
- V5 handoff fix sets the Blender scene end frame to 121, matching the animation's final keyframe. The workflow now parses the GLB JSON chunk and requires at least six exported animation clips before accepting the package. README was corrected to five review renders and completed status.

### Stage 6 — V5 frame-range and GLB animation verification
- V5 completed successfully in GitHub Actions run 52120270494. Blender build, expanded asset audit, review artifact upload, Godot 4.8 import, showcase smoke test and generated-output branch commit all passed.
- Builder timeline ends at frame 121, matching the final animation keyframe at frame 121.
- The workflow parses the GLB JSON chunk and verified six exported animations: `ChronoRotorAction`, `ChronoHandsAction`, `ChronoHoloRingAction`, `ChronoHoloTicksAction`, `ChronoVortexArcsAction`, and `ChronoEnergySparksAction`.
- Godot 4.8 smoke output: `WPN002_IMPORTED_GLB=OK; MESH_PARTS=56; EMISSIVE_MATERIALS=16; CHRONO_ROTOR=true; CHRONO_HANDS=true; CHRONO_HOLO_RING=true; CHRONO_VORTEX=true; CHRONO_SPARKS=true; CHRONO_TICKS=true`.
- V5 geometry audit retained 555,224 vertices, 138,930 faces, 56 mesh objects; Blender .blend is 28,431,928 bytes and GLB is 15,506,924 bytes. GLB SHA-256: `7341cd1caccc6a4490559ceeca2d22052c317a05c3fff05cacc9b204e15a39aa`.
- Review artifact: `wpn002-emerald-chronometer-rifle-review` (run 52120270494). V5 generated outputs are committed to `asset/emerald-chronometer-assault-rifle`.
- Final comparison against the WPN-001 parent shows the feature branch is 20 commits ahead and adds only WPN-002 source, outputs, preview, workflow, showcase and memory files. It does not modify or delete existing files. The `main` branch HEAD remains `15e6ab96065f8523cd110d5aaa45b98e3700d36d`.


### Stage 7 — reusable Godot scene and first-person handling harness
- V5 asset checkpoint is confirmed complete in Actions run 52120270494: Blender generation, geometry/material audit, GLB structure and six exported animation clips, Godot 4.8 import, showroom smoke test, and generated-output commit all passed. Audit: 555,224 vertices, 138,930 faces, 56 mesh objects; Blender project 28,431,928 bytes; GLB 15,506,924 bytes.
- New reusable Godot weapon root scene: assets/weapons/emerald_chronometer_assault_rifle/emerald_chronometer_assault_rifle.tscn. It instances the GLB without modifying the Blender source.
- New isolated first-person handling scene: scenes/emerald_chronometer_rifle_first_person_test.tscn; controller/test script: scripts/emerald_chronometer_rifle_first_person_test.gd.
- The harness mounts the rifle to a first-person camera, presents a ray-tested range target and HUD, supports mouse/keyboard and touch FIRE/RELOAD controls, and tests shot count/ammo consumption, recoil, bolt/trigger movement, muzzle flash, animated chronometer details and magazine removal/reseating with a 30-round magazine and reserve ammo.
- The harness is explicitly a standalone handling test. It is not a live-game FPS weapon controller, networked weapon, or final player viewmodel integration. The connected MobileFPS_AssetWorkshop repository is a standalone asset library and contains no destination FPS gameplay system; the current GitHub connection search returned no separate FPS game repository. Do not claim live-game integration until the actual game repository/project is available.
- The WPN-002 row is registered in registry/ASSET_REGISTER.csv with status in_progress, reusable root scene, install manifest and first-person test scene. The live workshop main scene remains unchanged; the catalogue will discover WPN-002 from the registry.
- Workflow was extended to compile/import the new scenes and run a first-person fire/reload smoke test. Run 52121848387 initially failed only because the scene runner quit after eight frames, before its 0.9-second reload wait elapsed; the log confirmed the imported weapon hierarchy and first shot. A retry using a 240-frame quit limit was superseded because frame-count duration depends on headless frame rate. The final smoke harness exits the SceneTree itself with explicit success/failure after checking the full reload, while CI applies a 30-second safety timeout. The rifle is rotated 90 degrees so its Blender -X barrel axis faces the first-person camera's -Z forward direction. Final validation run 52122364393 completed successfully: Blender generation, geometry/GLB audit, review artifact upload, Godot 4.8 import, turntable showcase smoke, first-person hierarchy, fire and reload checks, and generated-output commit all passed. Logs explicitly record READY with 57 meshes and all required pivots, FIRE with magazine 29, RELOAD with magazine 30/reserve 89, and FIRST_PERSON_TEST=OK. Review artifact ID 17980894921; generated-output commit 547a9ea7c06049f55393c85c1de562d0620f0441.
- Commits for this stage: wrapper scene 329c2a14fef58f96d206bd78ee6b89317604e948; first-person script 182732071a24220377e5bfc48dac2a61d94bf3d6; first-person scene 44d3e715e8a50111d9a2f0fd207d23aa2af25f55; workflow validation 4e2690291bda68df8b5f93e0cb7e00f3796b8ee7; registry row 0f04694313ac333425c1e34a2f270b0ef4ada4e9.
- Visual inspection of the new first-person mount on the target handset, real controller integration, actual firing/reload event bindings, and performance profiling remain outstanding.

### Stage 8 — corrected first-person CI validation completed
- Actions run 52122364393 passed all nine pipeline steps, including Blender generation, geometry/GLB validation, artifact upload, Godot 4.8 import, showroom test and first-person fire/reload test. Run URL: https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/actions/runs/52122364393.
- The standalone first-person log contains exact success records: READY (57 mesh instances; Mag/Slide/Trigger/Chrono pivots present), FIRE (one shot; 29 rounds remaining), RELOAD (30 rounds loaded; 89 reserve), and FIRST_PERSON_TEST=OK.
- Review artifact 17980894921 is the 21,715,714-byte wpn002-emerald-chronometer-rifle-review package; it expires 2027-01-26.
- The README now documents the finished V5 build, six GLB animations, reusable Godot wrapper, first-person controls and explicit boundary between the standalone harness and live-game integration.
- Documentation-only README edits were removed from the workflow push path list. The workflow file itself was changed and committed at 12c16b8609d7eec96abf15b33869524b99faaa04; this queued run 52122834282. It is a repeat build triggered by the workflow change, not by any change to WPN-002 model/test source.
- Generated-output build commit from run 13 is 547a9ea7c06049f55393c85c1de562d0620f0441. WPN-002 remains isolated; main HEAD stays 15e6ab96065f8523cd110d5aaa45b98e3700d36d, and WPN-001 branch HEAD stays a13ebde426a6fa74c17b25bfe805308ece724a90.
- Live-game controller integration, a rendered/visually reviewed first-person camera screenshot on the target device, and handset performance/thermal profiling remain outstanding. The connected repository is only the standalone asset workshop; do not claim integration into the FPS gameplay project without that project.


### Stage 9 — documentation and catalogue handover
- Updated assets/weapons/emerald_chronometer_assault_rifle/README.md at commit cba49462422bd7f79c0fabec2dc1f91d16b0ba0e with correct V5 audit metrics, six animation clip names, install/root/showcase/first-person scene paths, controls, smoke output and explicit live-game integration boundary.
- Updated registry/ASSET_REGISTER.csv at commit 430b322f1a50af816fdc6fab95eee3fbad19bda5; the WPN-002 row remains a valid 10-column CSV row with status in_progress, and its validation note now cites successful run 52122364393 rather than the first failed timing attempt.
- Updated build workflow at commit 12c16b8609d7eec96abf15b33869524b99faaa04 to exclude the package README from Blender build triggers. Its own push started follow-on run 52122834282; this run is a workflow-configuration rebuild only, while run 52122364393 is the successful source/model/harness validation.
