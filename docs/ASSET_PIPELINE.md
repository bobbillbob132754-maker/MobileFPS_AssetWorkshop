# Asset Production Pipeline

1. **Define:** category, in-game role, gameplay camera distance, scale, interaction, variants, mobile budgets, and the asset's energy-colour identity. Read docs/ART_DIRECTION.md first.
2. **Design the voxel language:** set a consistent block/grid scale; define the primary silhouette, major masses, medium mechanical layers, and small pixel accents. Plan which details must remain separate for animation or reuse.
3. **Model:** create deliberate stepped surfaces and connected block-built forms. Maintain clean transforms, meaningful object names, UVs, material slots, and sensible mesh sections. Avoid random cube clutter.
4. **Material and light:** separate graphite, metal, rubber, glass, crystal, and energy materials. Integrate pixel-like emissive motifs into the construction. Use controlled bloom so the luminous detail remains sharp.
5. **Export:** prefer glTF 2.0 binary (.glb) for Blender-to-Godot interchange. Use portable relative texture references.
6. **Integrate:** create a reusable .tscn with a clear root, stable pivots, appropriate collision, and exposed adjustment points when useful.
7. **Preview:** use the Mobile renderer and the warm studio / tiled-platform presentation. Inspect the asset from a three-quarter view and at gameplay scale; check silhouette, surface hierarchy, emissive readability, shadows, and mobile cost.
8. **Audit:** verify every resource and node/script/signal reference; inspect bounds, collision, UVs, material slots, texture sizes, and naming. Run Godot validation when available and record exact outcomes.
9. **Register/package:** update ASSET_REGISTER.csv. Mark ready only after required checks pass; otherwise use in_progress or blocked. Include reusable scenes, required resources, previews, and requested source files; remove temporary/duplicate files.
