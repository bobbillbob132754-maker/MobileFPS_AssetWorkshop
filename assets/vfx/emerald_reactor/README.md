# VFX-001 — Emerald Reactor and Boost FX

## Purpose
Reusable, animated voxel/pixel-block energy effect for the Emerald Circuit Supercar. It is the first entry in the MobileFPS VFX library and establishes the project-wide effect construction standard.

## Visual design
- A bright, faceted reactor heart inside a compact four-window armour cassette.
- Three intersecting segmented containment rings with deliberately stepped block geometry.
- Small pixel motes orbiting the core rather than large, detached cube clusters.
- Twin nozzle halos and a tapered, multi-layer emerald boost plume.
- A segmented ground shockwave and a short burst of pixel embers.
- A staged charge, bright core release, directional exhaust, then a controlled fade.

## Integration
- Reusable scene: `assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn`
- Script: `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`
- Standalone preview: `scenes/emerald_reactor_vfx_showcase.tscn`
- Vehicle integration: child of `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.tscn`

When attached to a vehicle with `activate_boost()`, the effect reads and advances the existing charge, boost and cooldown timers while leaving acceleration authority with the vehicle controller. Standalone mode supports an automatic showcase cycle and Space-triggered bursts.

## Performance
- Static ring segments and moving pixel batches use MultiMeshInstance3D to avoid one scene node/draw call per voxel.
- FX meshes do not cast shadows.
- Quality tiers scale ambient motes and boost ember counts.
- Dedicated effect materials isolate animated emission from the vehicle's permanent paint and circuitry materials.
- No screen-space shaders or high-overdraw particle systems are required.

## Validation
- Godot 4.8 import and headless scene smoke tests are run by the VFX validation workflow.
- Visual approval and real-device profiling are still required before status can be changed to `ready`.
