# Project Rules

## Separation
- This is its own Godot 4.8 project and repository.
- Never nest it in Gameproject or StarterCity.
- Do not reuse or modify Gameproject's AGENT_MEMORY.md or project metadata.
- Existing projects remain untouched. Review reused assets and copy only selected assets with their dependencies.

## Production
- Work on one distinct asset at a time.
- Build reusable assets, not one-off fragments unless explicitly requested.
- Preserve clean names, origins, pivots, transforms, UVs, material assignments, and scale.
- Keep editable sources separate from engine-ready exports.
- Use descriptive snake_case names and stable asset IDs.

## Visual and mobile quality
- Aim for deliberate, high-quality modelling, materials, lighting, and readable silhouettes.
- Mobile-conscious does not mean visually simplistic; spend budget where it improves form and shading.
- Prefer efficient materials, sensible texture sizes, and LODs where useful.
- Avoid unnecessary objects, shader complexity, and hidden performance costs.
- Use appropriate simplified collision rather than detailed render meshes by default.

## Verification
- Audit resource paths, external dependencies, node paths, signals, identifiers, and scene relationships.
- Check naming/casing, scale, pivot, orientation, UVs, material slots, textures, and collisions.
- Run Godot import/editor/headless checks when available; record checks not run.
- Never claim an unrun test passed. Fix issues before marking ready.
