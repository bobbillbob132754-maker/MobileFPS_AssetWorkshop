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
- Use docs/ART_DIRECTION.md as the visual authority for every asset category and showcase render.

## Visual and mobile quality
- The required look is premium high-detail voxel / pixel-block 3D: layered stepped geometry, deliberate mechanical construction, dark graphite materials, and controlled pixel-scale emissive energy details.
- Do not substitute generic low-poly, smooth photoreal PBR, or comic-book cel-shading styles.
- The modelling/detail benchmark remains the Emerald Watch showcase: layered construction, mechanical complexity where appropriate, careful material work, lighting, and finish. This benchmark does not require needless object-count inflation.
- Mobile-conscious does not mean visually simplistic; preserve the target detail through merged meshes, shared materials, atlases, instancing, efficient textures, LODs, and sensible collision.
- Avoid unnecessary objects, shader complexity, overdraw, and hidden performance costs.
- Use appropriate simplified collision rather than detailed render meshes by default.

## Verification
- Audit resource paths, external dependencies, node paths, signals, identifiers, and scene relationships.
- Check naming/casing, scale, pivot, orientation, UVs, material slots, textures, and collisions.
- Run Godot import/editor/headless checks when available; record checks not run.
- Never claim an unrun test passed. Fix issues before marking ready.
