# VFX-001 — Emerald Reactor and Boost FX

## Purpose
Reusable, animated voxel/pixel-block energy effect for the Emerald Circuit Supercar. It is the first entry in the MobileFPS VFX library and follows the user's issue #6 four-view vehicle reference.

## Visual design
- Always-on power identity: emerald energy is visible when the car is parked or driving, not only during boost.
- Animated pixel pulses travel along the bonnet spine, roof spine, side sills and rear power feeds, sitting directly on the vehicle's existing emissive channels.
- A compact emerald power lens and pixel cooling cassette sit flush within the rear deck.
- The body remains the visual focus: energy is integrated along the hood, doors, sills, roof, wheel rings and tail bar rather than surrounding the car with a large floating reactor.
- Small emerald pixel motes drift around the full vehicle perimeter, including above the roof, front corners and rear haunches.
- Twin low rear outlets remain powered at idle; boost extends them into staggered emerald blocks with a separate dispersed voxel wake and mint hot-core pixels.
- Boost-only embers travel farther behind the car, while a larger segmented ground shockwave expands under the vehicle.
- The animation progresses from continuous idle flow, into convergent charge, bright ignition, directional exhaust, then a controlled return to the same powered idle state.

## Integration
- Reusable scene: `assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn`
- Script: `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`
- Standalone preview: `scenes/emerald_reactor_vfx_showcase.tscn`
- Vehicle integration: child of `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.tscn`

When attached to a vehicle with `activate_boost()`, the effect reads and advances the existing charge, boost and cooldown timers while leaving acceleration authority with the vehicle controller. Standalone mode supports an automatic showcase cycle and Space-triggered bursts.

## Performance
- Static ring segments and moving pixel batches use MultiMeshInstance3D to avoid one scene node/draw call per voxel.
- FX meshes do not cast shadows.
- Quality tiers scale ambient motes, dispersed voxel-wake fragments and boost ember counts; the wake uses dedicated MultiMesh batches rather than individual scene nodes.
- Dedicated effect materials isolate animated emission from the vehicle's permanent paint and circuitry materials.
- No screen-space shaders or high-overdraw particle systems are required.

## Validation
- Godot 4.8 import and headless scene smoke tests are run by the VFX validation workflow.
- Visual approval and real-device profiling are still required before status can be changed to `ready`.
