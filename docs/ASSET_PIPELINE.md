# Asset Production Pipeline

1. **Define:** category, in-game role, camera distance, scale, interaction, variants, triangle/texture/material budgets, transparency, animation, and collision needs.
2. **Model:** maintain clean topology, meaningful object names, intentional transforms, UVs, texel density, and material slots. Separate high-poly bake sources from runtime meshes when needed.
3. **Export:** prefer glTF 2.0 binary (.glb) for Blender-to-Godot interchange. Use relative portable texture references.
4. **Integrate:** create a reusable .tscn with a clear root, stable pivots, appropriate collision, and exposed adjustment points when useful.
5. **Preview:** test with the Mobile renderer; inspect silhouette, roughness/metalness, normals, filtering, transparency sorting, scale, and representative gameplay distance.
6. **Audit:** verify every resource and node/script/signal reference; inspect bounds, collision, UVs, material slots, and texture sizes. Run Godot validation when available and record exact outcomes.
7. **Register/package:** update ASSET_REGISTER.csv. Mark ready only after required checks pass; otherwise use in_progress or blocked. Include reusable scenes, required resources, previews, and requested source files; remove temporary/duplicate files.
