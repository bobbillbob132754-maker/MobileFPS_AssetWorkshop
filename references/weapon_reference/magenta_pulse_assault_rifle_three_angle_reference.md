# WPN-001 canonical reference and traced side map

- Asset: Magenta Pulse Assault Rifle.
- Canonical design reference: the user's original three-view image uploaded 2026-12-26.
- Original image dimensions: 1536 × 864.
- Original image SHA-256: `04065b30a40f925318143017b480f014b050d698715e89217ada4b4b22c88c49`.
- View layout: front-left three-quarter on the left, side view in the centre, rear-right three-quarter on the right.
- Use the centre view together with the user's 162 × 60 side voxel map for the exact side silhouette.
- Use the front-left and rear-right three-quarter views to establish the depth and cross-section of each individual part. Do not guess depth from the side map alone.
- The glow tube and segmented energy collars must be authored as explicit 3D geometry; they cannot remain flat map pixels.
- Side voxel map: `magenta_pulse_assault_rifle_side_voxel_map_162x60.txt`.
- Map dimensions: 162 columns × 60 rows; one character represents one cube. Muzzle is on the left.
- Palette codes and RGB hex colours are defined in the map header. The map is preserved as uploaded.
- The separate trace-check composite is not an authoritative reference image; do not use it as the source for silhouette or depth.

## Source image repository status

The original raster is identified and verified by the SHA-256 above, but its binary is not yet present in this branch. It remains the original uploaded conversation attachment, not the trace-check image. Add that exact raster as `magenta_pulse_assault_rifle_three_view_reference.webp` under this directory when binary upload is available. Do not substitute a crop, regenerated image, or trace-check composite.

## Visual construction direction

Preserve crisp voxel construction with fine, deliberate stepped detail, layered mechanical panels, the raised optic, angled magazine and pistol grip, open triangular stock, three segmented energy collars, and magenta emissive accents. Build separate depth for components using the two oblique views rather than converting the side map into a uniformly thick extruded slab.
