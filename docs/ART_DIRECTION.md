# Art Direction — MobileFPS

This document records the visual target shown in the user's five uploaded reference renders. It is the primary style authority for assets created in this workshop. The references show an **intricately modelled voxel / pixel-block 3D style**, not a comic-book illustration style.

## Core identity

Premium, high-detail voxel-built sci-fi assets presented like polished studio product renders. The forms are assembled from deliberately stepped, block-like geometry with dense mechanical layering and pixel-scale surface detail. The work should feel engineered and carefully art-directed, not like a basic low-resolution blockout.

The five references establish the target across several asset categories:
- A dark futuristic sports car with layered block-built bodywork and mint/turquoise luminous circuitry.
- A dark futuristic motorcycle with stepped fairings, glowing magenta/orange accents, and illuminated wheel details.
- A heavily equipped voxel sci-fi soldier with layered armour, a helmet/visor, weapon, and pink crystal-like energy elements.
- A detailed magenta energy rifle with bright emissive inserts and modular mechanical construction.
- A long-range rifle with a dark graphite body and vivid green/turquoise energy modules.

## Geometry and construction

- Use a deliberate voxel or pixel-block construction language: stepped edges, square bevels, layered plates, block-defined curves, and tightly controlled increments.
- Build readable primary masses first, then medium-scale mechanical forms, then small pixel-scale accents. The large silhouette must remain strong when viewed from gameplay distance.
- Complex assets should show believable assembly: body panels, armour plates, vents, joints, barrels, rails, scopes, wheel assemblies, suspension/forks, tyres, trim, fasteners, and other functional details where appropriate.
- Use dense detail selectively. Avoid random cube clutter, noisy surfaces, floating fragments with no design purpose, and tiny details that disappear on a phone display.
- A voxel aesthetic does not mean every detail must be an independent cube object. Merge geometry and use efficient meshes/materials while preserving the stepped visual language.
- Keep origins, pivots, scale, and orientation intentional so assets are reusable in-game.

## Materials and surface treatment

- The dominant structure is dark graphite, charcoal, near-black metal, and layered gunmetal, with controlled lighter metal/grey accents.
- Surface detail should read as pixel-scale patterns, segmented panels, circuit paths, geometric symbols, and deliberate blocks of contrasting material.
- Use material variation to separate rubber, metal, armour, glass, crystal, and energy components. Do not flatten every surface to one dark material.
- Avoid generic smooth photoreal surfaces that erase the voxel construction. Keep reflections and roughness controlled so edges and details remain readable.
- Use crisp pixel-like texture detail where it adds value. Keep texture references and UVs clean, portable, and documented.

## Emissive energy language

The references use bright, high-contrast emissive details as a defining feature:
- **Mint / turquoise / emerald:** circuitry, power cores, headlights, wheel hubs, optic elements, and energy channels.
- **Magenta / hot pink / violet:** weapon channels, armour runes, crystals, visor details, and high-energy accents.
- **Amber / orange:** heat, propulsion, warning elements, muzzle/engine energy, and warm secondary accents.

Treat these as asset-specific energy identities rather than forcing every asset to use every colour. Emissive markings should follow the construction of the asset: inset channels, segmented strips, pixel glyphs, geometric nodes, crystal clusters, and illuminated mechanical components. Use bloom and glow to add presence, but keep the underlying shape and pixel pattern sharp.

## Presentation and lighting

Match the reference-render presentation when creating previews:
- A warm ivory / pale beige studio background.
- A raised, square or rectangular light-beige tiled display platform with a subtle grid.
- A three-quarter isometric-style camera angle that shows the asset's top and two sides clearly.
- Soft contact shadows and a clean studio key light.
- Controlled highlights and reflections on dark surfaces so the stepped geometry is easy to inspect.
- Small floating pixels, energy motes, or streaks may reinforce a powered asset, but should be restrained and related to its energy colour.

Keep the complete asset in frame, centred, with enough negative space to read its silhouette. Avoid busy scenery, comic panels, text, watermarks, or unrelated props in asset showcase renders.

## Asset craft standard

- **Vehicles:** engineered block-built bodywork, layered wheel/tyre assemblies, glazing, lights, trims, vents, and energy details integrated into the chassis.
- **Weapons:** recognisable functional silhouette, layered receiver/barrel/stock/handle/optic components, crisp panel breaks, and coherent energy conduits or illuminated modules.
- **Characters:** deliberate block-built anatomy and proportions, layered armour, readable helmet/face/visor, equipment, weapon fit, and consistent voxel scale across the body.
- **Props and environments:** modular block construction, clear material hierarchy, repeatable tile/kit dimensions, and carefully controlled large/medium/small detail.
- **VFX:** pixel/block-shaped particles, segmented energy ribbons, crystalline forms, and a clear bright core. The effect must remain readable against both dark assets and the light showcase background.

## Mobile performance without visual compromise

- Preserve the visual density through merged meshes, shared materials, texture atlases, and instancing where practical.
- Do not create one scene node or draw call for every tiny voxel. Combine static detail into sensible mesh sections.
- Keep separate meshes only where articulation, animation, material switching, damage, or modular reuse needs them.
- Use efficient texture dimensions, selective transparency, restrained overdraw, LODs, and simplified collision.
- Check emissive/bloom cost and confirm the asset remains readable at actual gameplay size on a mobile screen.

## What to avoid

- Replacing this style with smooth realistic PBR, generic low-poly shapes, hand-painted comic cel shading, ink outlines, or a flat 2D comic look.
- Basic Minecraft-like blockouts passed off as finished assets.
- Random cubes, inconsistent block scale, and decorative noise without construction logic.
- Excessive bloom that washes out the pixel pattern or hides geometry.
- Tiny details that only read in a close-up render and vanish in gameplay.
- Copying existing branded designs or exact copyrighted character/vehicle/weapon identities. Create original assets using the visual principles in the references.

## Review questions

1. Does the asset read as a carefully built voxel / pixel-block 3D object immediately?
2. Is the main silhouette strong and recognisable at gameplay distance?
3. Do the block layers and mechanical details look intentional and connected?
4. Are dark materials differentiated enough to reveal structure?
5. Do emissive pixels/channels have a clear role and controlled glow?
6. Does the asset match the warm studio / tiled-platform presentation?
7. Has it been merged and optimised appropriately for mobile?
