# VEH-001 — Complete exterior redesign brief

## Current authoritative V2 specification — 2026-12-26

The Issue #6 blue four-view image is the end goal for VEH-001 and supersedes the older graphite/emerald brief below. Use the top-right front-three-quarter panel when the four views disagree. Target a low, wide coupe with a pointed stepped nose, thick wheel arches, a sloped dark cockpit and black stepped louvres. Its target palette/details are royal/electric blue bodywork, black trim, grey-white stepped V stripes, cyan stepped headlights, a red square nose light, pink/magenta wheel rings and side strips, a full-width red/pink rear bar, orange exhaust cubes with purple/blue centre trail, pink/blue floating cubes, blue roof hexagon holograms, red/pink roof lights, illuminated mirrors and a grey tiled studio.

Stage 1 is a plain neutral-grey block shape. Use a fresh Blender Python builder and new V2 files, one consistent grid cube size, grid-aligned mirrored geometry and flat square faces. Remove hidden internal faces and merge static geometry by material. Do not reuse police-car or existing supercar body geometry; do not use remesh/voxel filters or hand-edit the exported GLB. Preserve the four exact wheel pivot names and current runtime/controller/boost setup. Do not change live scenes before explicit approval.

Review fixed front, side, rear, top and front-three-quarter views with reference side-by-sides and outline overlays. Side/top are inferences because Issue #6 has no true side/top view. Report the judgements and any remaining weaker areas, then wait for approval.

Only after approval add the target colours, lights and effects, including animated wheel rings, side strips, headlamps, floating cubes, roof holograms/lights, mirrors, rear bar and exhaust. Runtime effects must work in Godot. Recolour boost and ask whether to retain the unpictured rear reactor.

_Date: 2026-12-26. Scope: Emerald Circuit Supercar exterior only._

## Intent

Bring the Emerald Circuit Supercar closer to the four-view Issue #6 reference and the overall Issue #5 quality benchmark in one cohesive revision. Improve the vehicle as a complete designed object rather than accumulating small local decorations. Keep the existing low, wide wedge silhouette and high-detail voxel/pixel-block construction, but make its material identity and every major exterior assembly read as one deliberate design.

## Global body language and panel continuity

- Retain the low front nose, broad shoulders, long sloped smoked canopy, muscular rear haunches and wide supported rear aero.
- Build a continuous visual armour path from nose/bonnet into the front fender shoulders, across the door and side intake, through the rocker/sill and into the rear-quarter haunch and tail fascia.
- Avoid blank flat door/quarter slabs. Use a clear hierarchy of large graphite armour plates, inset carbon recesses, medium gunmetal structures and smaller machined edge/fastener pixels.
- Panel seams must connect meaningfully to vents, intake mouths, door seams, handles, fender transitions and rocker joints. Avoid independent floating blocks that do not appear attached to a mechanical assembly.
- Keep a consistent stepped voxel scale. Use large steps for primary armour, medium steps for mechanical layers and small pixels only for readable markings, fasteners and energy nodes.

## Front, hood and wheel shoulders

- Make the front fascia read as a deep assembly: recessed central grille, individual horizontal louvres, layered upper/lower bumper beams, lower intake pockets, splitter blades and corner returns.
- Preserve a recognizable split pixel-headlight signature. Use white light cores with emerald/mint edge or circuit accents, not broad saturated cyan/magenta glow.
- Rework the hood stripes/chevrons as broad, stepped graphite/titanium armour with a narrow inset emerald route. Their direction should visually lead into the wheel shoulders.
- Tie the front and rear fender over-arches into the body surfaces with nested carbon backing, raised graphite plates, selected titanium caps and functional fastener details.
- Retain tyre visibility and the existing detailed tyre/rim/brake assemblies. Keep the four independent pivot nodes exactly named and articulated; do not bake or merge them into the static body.

## Door, sill, rear quarter and aero

- Give each door an actual layered construction: defined perimeter/door seam, inset central armour field, a clear structural shoulder blade, lower protective rib, handle/hinge cues and a side intake that transitions naturally toward the rear quarter.
- Continue the upper shoulder armour into the rear haunch and the lower door armour into a continuous stepped rocker. Vary the plate sizes and recess depths so the side reads at both showcase distance and detail scale.
- Integrate the rear quarter vents/cooling slots into the haunch instead of scattering small cubes around them.
- Preserve a structurally supported rear wing with visible mounts, a deep rear valance/diffuser, twin low exhaust outlets and a continuous rear light bar. Keep the rear bar's light source in the Emerald Circuit family rather than red/orange police-style accents.

## Canopy, roof and deck

- Keep the interior/cockpit scope parked. Retain opaque smoked glazing as the exterior treatment.
- Strengthen the canopy frame and pillar transitions with restrained stepped armour so the greenhouse appears seated inside the body.
- Make roof cooling louvres and rear-deck vents part of a connected carbon/graphite cooling system. Do not add a tall roof spine or floating reactor element.
- Ensure hood, roof and rear-deck surface detail share a consistent direction and block rhythm.

## Material identity

- Primary body: several differentiated graphite/charcoal armour values, near-black carbon in recesses, and dark gunmetal for structural parts.
- Secondary metal: neutral titanium/alloy edge highlights, restrained and used to clarify plate boundaries rather than turn broad surfaces white.
- Glass: deep smoked charcoal with controlled reflections.
- Wheels: rubber, dark alloy, machined lips, rotor and caliper materials remain distinct.
- Energy identity: emerald and mint/turquoise only as the dominant vehicle emissive family; white for headlights. Remove the current royal-blue body treatment, magenta/purple wheel/side strips and red/orange rear bar/particle palette. Avoid introducing extra accent families just to fill empty areas.
- Do not alias material identifiers misleadingly (for example, a material called `graphite_armour` must not actually use royal blue).

## Energy details and particles

- Place emissive pixels inside recessed channels, headlamp pockets, wheel-ring segments, rear energy bar, mechanical nodes and selected fasteners.
- Use emerald as the clearly dominant signal, with mint as a brighter inner core. Keep geometry/pixel edges visible and emission strength controlled; no washout that erases nearby panel construction.
- Reposition ambient fragments so they frame the vehicle perimeter and roofline in deliberate small clusters. Remove random roof/door cubes that appear disconnected from any energy route.
- Exhaust pixels must originate at the twin low rear outlets and trail backward as a shaped, tapered wake. Do not let the exhaust wake read as a detached fire cloud around the car.
- Keep the runtime VFX scene/controller relationship intact; the vehicle controller remains the sole authority for drive and boost behavior.

## Studio preview

- Replace the current dark-navy stage with a warm ivory/pale-beige background and raised light-cream ceramic tiled plinth.
- Use a subtle, fine neutral grout grid, soft contact shadows and balanced neutral/warm studio lights. Add cool emerald reflections only as a restrained secondary highlight.
- Avoid blue/cyan/magenta rim lights that recolour the graphite body. Reduce or remove broad fog-glow; the underlying voxel pattern must remain crisp.
- Keep the complete model centred in a clean 16:9 frame and create a coherent set of views: front three-quarter hero view, front, side and rear three-quarter/rear. No text, watermark or unrelated props.

## Build-pipeline validation update

The existing `.github/workflows/build-emerald-supercar.yml` still requires the superseded V15 material names `royal_blue_body`, `electric_blue_energy`, `electric_cyan_energy`, `magenta_purple_energy` and `red_orange_rear_energy`. The coordinated redesign must update this validator in the same source change as the Blender material system. Replace those assertions with positive checks for the canonical graphite/carbon/gunmetal, emerald/mint and neutral headlight materials, and add negative checks that obsolete blue, magenta/purple and red/orange vehicle-energy materials are absent from the exported audit. Do not leave misleading aliases where a material named graphite or emerald actually contains blue or magenta values. Keep the existing GLB v2, bounds, mesh/material count, 1920×1080 preview and exactly-four-wheel-pivot gates. The particle audit should still verify the emitted particle count and the preview must visibly show a restrained, crisp result.

## Engineering preservation and review

- Preserve the four wheel pivots: `FrontLeft_WheelPivot`, `FrontRight_WheelPivot`, `RearLeft_WheelPivot`, `RearRight_WheelPivot`.
- Preserve the Godot 4.8 vehicle root scene, imported-GLB loading, controller, collision, drive test, boost triggers and VFX-only authority. Do not edit gameplay behavior for a visual pass.
- Keep editable Blender source and generated GLB synchronized. Merge static exterior geometry by sensible material batches while keeping the four wheel assemblies articulated.
- Validate GLB v2, hierarchy, mesh/material counts, transforms, real world bounds, wheel pivot count, resource paths and manifests.
- Run exact-GLB Godot import/parse, startup, standalone and integrated showcase, drive/physics/device-profile tests, all 13 captures and VFX package audit. Inspect front, front three-quarter, side, rear three-quarter and rear as one vehicle.
- Keep VEH-001 `in_progress` until the exact model passes pipeline checks, the user approves the visual result and actual target-device profiling has been recorded.
