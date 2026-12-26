# Current direction override — 2026-12-26

The user wants substantial, coordinated asset improvements toward the Issue #6 reference, not slow isolated detail passes. Treat the Emerald Circuit Supercar as one complete exterior: silhouette/proportions, bonnet/fascia, arches, doors/sills, fastback glazing, rear haunch/deck, diffuser/wing, materials, energy details and presentation. Cockpit/interior work remains out of scope. Preserve the four wheel pivots, reusable Godot scene/controller and existing gameplay/boost authority.

## Current checkpoint — V14 exterior

- Active branch: `vfx/emerald-energy-refinement`.
- V14 source commit: `6feba31242fa4504b48e4b1c00064a31e225de8d`; complete exterior armour package across bonnet, front fascia, shoulders/doors, roof and rear aero.
- First V14 Blender run `51855461629` passed generation, GLB hierarchy/geometry checks, 1920×1080 preview validation and artifact upload. Generated model commit `23da39af20c45cae4d9c5f6faa1f8d681551cafe`; artifact `17876086956`. Audit: 58,406 vertices, 60,134 faces, 26 mesh batches, 12 exported materials, four named wheel pivots; bounds 3.446 × 1.5639 × 6.1865 m.
- The first audit exposed an avoidable duplicate material-name suffix. Builder cleanup commit `05a0af1e9e0601031b45187d88b8fea48577a001` removes the repeated pale-titanium declaration. Corrected Blender rebuild run `51919326454` passed generation, GLB hierarchy/geometry checks, preview validation, artifact upload and generated-file commit `e0f04c57147d42d365ebbdd3ffa8dd08800810aa`. The final audit retains 58,406 vertices, 60,134 faces, 26 batches, 12 materials, four pivots and 3.446 × 1.5639 × 6.1865 m bounds; the material now exports as `pale_titanium_armour` without `.001`. Artifact `17900903513`.
- V14 Godot 4.8 run `51920002760` passed import/parse, startup, standalone and integrated showcases, drive test, deterministic physics, device-profile smoke test, all 13 visual captures and VFX/package audit. Review artifact `17900802482` was downloaded and its full contact sheet inspected. The V14 Android arm64 profile build also passed in run `51920002760`; artifact `17900314093`. APK is 31,319,166 bytes, package `com.mobilefps.emeraldprofile`, SHA-256 `dfba9b19404c7d5218fbfd1b370f19b39b660cba5f01ffcecd328133bf8b68a6`. ZIP/APK integrity, apksigner, package ID, arm64-only ABI and `libgodot_android.so` checks passed. No actual handset performance results exist yet.
- Keep VEH-001, VEH-002 and VFX-001 as `in_progress` until their remaining approval and target-device gates pass.

## Current work queue

1. **V14 Blender build is complete.** Workflow `51919326454` passed. Its corrected artifact confirms the clean pale-titanium name, unchanged geometry audit and all four wheel pivots.
2. **V14 CI validation is complete.** Godot 4.8 and Android arm64 profile jobs both passed in run `51920002760`. The APK was downloaded and audited; artifact `17900314093`, size 31,319,166 bytes, SHA-256 `dfba9b19404c7d5218fbfd1b370f19b39b660cba5f01ffcecd328133bf8b68a6`.
3. **V14 visual checkpoint review.** The 13-view Godot review artifact `17900802482` has been downloaded and inspected as a contact sheet: front, front three-quarter, left-side, rear detail, both rear three-quarter views, wheel detail, side-body detail, roof/top and four VFX states. Initial review confirms the dark graphite/emerald identity, low-wide silhouette, wheel visibility, integrated V14 armour and pixelated boost wake. Formal user approval against Issue #6 remains outstanding.
4. **Finish documentation synchronisation.** V14 Blender, Godot and Android outcomes are recorded in the vehicle README, asset status, project memory, next steps and work log. The VEH-001 registry row was updated in commit `0e5942054ee0a246295dfdc320935a6c0164099e` with the successful Godot/Android result and APK hash. `memory/README.md` and `memory/DECISIONS.md` remain stable instructions.
5. **Target-device and user review.** Use the latest arm64 device-profile APK on the user's Snapdragon 8 Elite Gen 5 handset. Record the copied HUD report and separately observed thermal/battery behaviour. Obtain the user's visual approval against Issue #6. Do not mark VEH-001 or VFX-001 ready solely from CI.
6. **Other packages.** Finish VEH-002 police-interceptor approval, package review and target-phone profiling; finish VFX-001 standalone/integrated visual and on-device performance review.

## Standing release gates

- Godot target: 4.8 stable, Mobile renderer.
- Keep the Blender `.blend`, generated GLB, reusable scene, scripts and complete install manifest consistent.
- Preserve all four named wheel pivots and keep gameplay acceleration/boost authority in the vehicle controller; VFX remains visual only.
- Audit resource paths, scene/script links, transforms, bounds, materials, pivots, collision and install/uninstall behaviour.
- Record exactly what ran and passed. Keep unrun checks explicitly pending.
- Keep `main` and `asset/voxel-police-car` untouched. No force-pushes, branch deletions or history rewrites.
