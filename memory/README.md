# MobileFPS Project Memory

This folder is the durable continuity record for the MobileFPS Asset Workshop. Read it at the start of a substantial project session before changing assets, scripts, scenes, workflows, or project configuration.

## Read order

1. [PROJECT_MEMORY.md](PROJECT_MEMORY.md) — project identity, active branch, user priorities, architecture and repository map.
2. [DECISIONS.md](DECISIONS.md) — durable requirements and production rules.
3. [ASSET_STATUS.md](ASSET_STATUS.md) — current asset inventory, paths, known validation and documentation discrepancies.
4. [NEXT_STEPS.md](NEXT_STEPS.md) — current work queue and release gates.
5. [EXTERIOR_REDESIGN_BRIEF.md](EXTERIOR_REDESIGN_BRIEF.md) — coordinated whole-vehicle visual and modelling specification for VEH-001.
6. [WORK_LOG.md](WORK_LOG.md) — dated project milestones and branch/commit context.
7. [MAGENTA_PULSE_ASSAULT_RIFLE.md](MAGENTA_PULSE_ASSAULT_RIFLE.md) — WPN-001 direct-reference specification, branch isolation and stage gates.

## Maintenance rules

- Update these notes after every substantial asset, workflow, architecture, or validation milestone.
- Record the branch name and exact commit SHA when updating project state.
- Keep asset status consistent with `registry/ASSET_REGISTER.csv`; the registry remains the catalogue used by the showroom.
- Record what was actually tested, on which Godot version/device, and the exact result. Mark unrun checks as unrun.
- Preserve useful history. Add dated entries instead of silently deleting important decisions.
- Treat repository files and current GitHub state as the source of truth for code and implementation. Memory is continuity context, not a replacement for checking the live files before editing.
- Do not copy or depend on another project's memory files. This repository has its own memory folder.
