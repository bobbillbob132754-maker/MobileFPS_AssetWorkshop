#!/usr/bin/env python3
"""Build the Issue 10 magenta crystal soldier V2 in Blender.

The reference must match the Issue 7 four-view source used to produce the
verified trace maps. The companion GitHub Actions workflow enforces that
comparison before this script is executed.
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ISSUE7_ROOT = ROOT / "build" / "issue7"
BASE_SCRIPT = ISSUE7_ROOT / "blender" / "build_issue_007_armored_character.py"
MAP_DIR = ISSUE7_ROOT / "checks" / "trace_views"
ASSET = ROOT / "assets" / "characters" / "issue_010_magenta_crystal_soldier_v2"

if not BASE_SCRIPT.is_file():
    raise RuntimeError(f"Verified Issue 7 builder not found: {BASE_SCRIPT}")
if not MAP_DIR.is_dir():
    raise RuntimeError(f"Verified Issue 7 trace maps not found: {MAP_DIR}")

spec = importlib.util.spec_from_file_location("issue7_character_builder", BASE_SCRIPT)
if spec is None or spec.loader is None:
    raise RuntimeError("Could not load the verified Issue 7 Blender builder")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

PITCH = base.PITCH


def make_box(name, location, dimensions, material, bevel=0.012, rotation_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    obj.rotation_euler[2] = rotation_z
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel > 0:
        mod = obj.modifiers.new("Single_Step_Edge_Chamfer", "BEVEL")
        mod.width = min(bevel, min(dimensions) * 0.22)
        mod.segments = 1
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj["asset_part"] = name
    obj["build_pass"] = "Issue 10 V2 layered detail"
    return obj


def make_cylinder(name, location, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=10,
        radius=radius,
        depth=depth,
        location=location,
        rotation=(math.pi / 2, 0.0, 0.0),
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Canister_Rim_Chamfer", "BEVEL")
    bevel.width = min(0.012, radius * 0.18)
    bevel.segments = 1
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    obj["asset_part"] = "Backpack_Canister"
    obj["build_pass"] = "Issue 10 V2 backpack equipment"
    return obj


def build_detail_layers(side_map, map_width, map_height):
    depth_width = len(side_map[0])
    depth_centre = (depth_width - 1) / 2
    width_centre = (map_width - 1) / 2

    graphite = base.make_material("V2_Graphite_Armor", "35383e", 0.72, 0.31)
    graphite_light = base.make_material("V2_Edge_Armor", "55565a", 0.62, 0.34)
    warm_metal = base.make_material("V2_Warm_Metal", "92735d", 0.68, 0.32)
    leather = base.make_material("V2_Tactical_Leather", "60483b", 0.12, 0.74)
    magenta = base.make_material("V2_Magenta_Emitter", "ed45c4", 0.12, 0.24, 1.25)
    pale_energy = base.make_material("V2_Pale_Energy", "ffc7f2", 0.08, 0.18, 1.0)
    vent_dark = base.make_material("V2_Vent_Recess", "17191e", 0.38, 0.52)
    canister = base.make_material("V2_Canister_Shell", "49464b", 0.78, 0.27)

    def x_at(index):
        return (index - width_centre) * PITCH

    def y_at(row):
        return (map_height - 1 - row) * PITCH

    def row_depth(row):
        row = max(0, min(map_height - 1, row))
        filled = [i for i, ch in enumerate(side_map[row]) if ch != "."]
        if not filled:
            for delta in range(1, map_height):
                for candidate in (row - delta, row + delta):
                    if 0 <= candidate < map_height:
                        filled = [i for i, ch in enumerate(side_map[candidate]) if ch != "."]
                        if filled:
                            break
                if filled:
                    break
        if not filled:
            raise RuntimeError(f"No depth information available near trace row {row}")
        return min(filled), max(filled)

    def add_front(name, x, row, width, height, thickness, material,
                  bevel=0.012, rotation_z=0.0, gap=0.012):
        d0, _ = row_depth(row)
        body_front = (d0 - depth_centre) * PITCH - PITCH * 0.5
        z = body_front - thickness * 0.5 - gap
        return make_box(name, (x, y_at(row), z),
                        (width, height, thickness), material, bevel, rotation_z)

    def add_back(name, x, row, width, height, thickness, material,
                 bevel=0.012, gap=0.014):
        _, d1 = row_depth(row)
        body_back = (d1 - depth_centre) * PITCH + PITCH * 0.5
        z = body_back + thickness * 0.5 + gap
        return make_box(name, (x, y_at(row), z),
                        (width, height, thickness), material, bevel)

    details = []

    # Helmet: a stepped brow, cheek guards and side-mounted equipment leave
    # the original magenta visor visible.
    details.append(add_front("Helmet_Brow_Ridge", 0.0, 8, 0.34, 0.065, 0.045,
                              graphite_light, 0.010))
    for side in (-1, 1):
        x = side * 0.145
        details.append(add_front(f"Helmet_Cheek_Guard_{side}", x, 12,
                                  0.075, 0.13, 0.065, graphite, 0.014))
        details.append(add_front(f"Helmet_Temple_Clip_{side}", side * 0.205, 10,
                                  0.045, 0.09, 0.055, warm_metal, 0.008))

    # Layered shoulder pauldrons and stepped collars.
    for side in (-1, 1):
        x = side * 0.485
        details.append(add_front(f"Shoulder_Pauldron_Main_{side}", x, 21,
                                  0.285, 0.19, 0.075, graphite, 0.024))
        details.append(add_front(f"Shoulder_Pauldron_Outer_Rim_{side}", x, 19,
                                  0.235, 0.055, 0.09, graphite_light, 0.012))
        details.append(add_front(f"Shoulder_Inner_Collar_{side}", side * 0.325, 25,
                                  0.105, 0.13, 0.07, warm_metal, 0.012))

    # Chest is split into layered plates around a clear central energy unit.
    details.append(add_front("Chest_Central_Armor_Frame", 0.0, 31,
                              0.30, 0.25, 0.075, graphite_light, 0.022))
    details.append(add_front("Chest_Upper_Breast_Plate", 0.0, 27,
                              0.39, 0.12, 0.055, graphite, 0.018))
    for side in (-1, 1):
        details.append(add_front(f"Chest_Side_Plate_{side}", side * 0.205, 33,
                                  0.15, 0.20, 0.065, graphite, 0.016))
        details.append(add_front(f"Chest_Harness_Strut_{side}", side * 0.155, 32,
                                  0.048, 0.34, 0.035, warm_metal, 0.007,
                                  rotation_z=side * math.radians(17), gap=0.028))
    details.append(add_front("Chest_Emitter_Core", 0.0, 31,
                              0.115, 0.11, 0.035, magenta, 0.012, gap=0.060))
    details.append(add_front("Chest_Emitter_Highlight", 0.0, 29,
                              0.105, 0.022, 0.025, pale_energy, 0.004, gap=0.064))

    # Forearm shells, elbow blocks and wrist hardware.
    for side in (-1, 1):
        x = side * 0.575
        details.append(add_front(f"Forearm_Guard_Main_{side}", x, 41,
                                  0.18, 0.25, 0.075, graphite, 0.018))
        details.append(add_front(f"Forearm_Guard_Ridge_{side}", x, 39,
                                  0.135, 0.055, 0.085, graphite_light, 0.010))
        details.append(add_front(f"Wrist_Clamp_{side}", x, 47,
                                  0.17, 0.075, 0.06, warm_metal, 0.010))

    # Utility belt with individually modelled pouches, closures and clips.
    details.append(add_front("Utility_Belt_Core", 0.0, 53,
                              0.66, 0.075, 0.075, leather, 0.010, gap=0.018))
    for side in (-1, 1):
        x = side * 0.30
        details.append(add_front(f"Belt_Pouch_Large_{side}", x, 56,
                                  0.16, 0.17, 0.105, leather, 0.016))
        details.append(add_front(f"Belt_Pouch_Flap_{side}", x, 54,
                                  0.16, 0.052, 0.12, warm_metal, 0.008))
        details.append(add_front(f"Belt_Clip_{side}", side * 0.12, 55,
                                  0.055, 0.095, 0.05, graphite_light, 0.008))
        details.append(add_front(f"Hip_Armor_Flap_{side}", side * 0.39, 59,
                                  0.13, 0.14, 0.065, graphite, 0.014))

    # Reinforced thigh, knee and shin plates, with stepped edge layers.
    for side in (-1, 1):
        x = side * 0.205
        details.append(add_front(f"Thigh_Armor_Main_{side}", x, 64,
                                  0.205, 0.23, 0.072, graphite, 0.018))
        details.append(add_front(f"Thigh_Armor_Centre_Ridge_{side}", x, 62,
                                  0.10, 0.055, 0.09, graphite_light, 0.010))
        details.append(add_front(f"Knee_Guard_{side}", x, 72,
                                  0.205, 0.135, 0.09, graphite_light, 0.016))
        details.append(add_front(f"Shin_Armor_Main_{side}", x, 81,
                                  0.19, 0.24, 0.075, graphite, 0.018))
        details.append(add_front(f"Shin_Armor_Lower_Rim_{side}", x, 86,
                                  0.21, 0.05, 0.085, warm_metal, 0.008))
        details.append(add_front(f"Boot_Toe_Cap_{side}", x, 90,
                                  0.19, 0.065, 0.07, graphite_light, 0.010))

    # Modular rear pack: central power housing, paired canisters, side vents,
    # stepped battery covers and visible magenta energy connectors.
    details.append(add_back("Backpack_Main_Housing", 0.0, 27,
                             0.43, 0.52, 0.16, graphite, 0.022))
    details.append(add_back("Backpack_Upper_Cap", 0.0, 20,
                             0.38, 0.10, 0.19, graphite_light, 0.014))
    details.append(add_back("Backpack_Lower_Battery", 0.0, 38,
                             0.34, 0.18, 0.15, canister, 0.016))
    for side in (-1, 1):
        x = side * 0.245
        _, d1 = row_depth(26)
        z = (d1 - depth_centre) * PITCH + PITCH * 0.5 + 0.095
        details.append(make_cylinder(f"Backpack_Canister_{side}", (x, y_at(27), z),
                                     0.064, 0.42, canister))
        details.append(add_back(f"Backpack_Canister_Collar_{side}", x, 20,
                                 0.105, 0.055, 0.20, warm_metal, 0.008))
        details.append(add_back(f"Backpack_Side_Vent_{side}", side * 0.18, 34,
                                 0.11, 0.13, 0.18, vent_dark, 0.006))
        details.append(add_back(f"Backpack_Energy_Link_{side}", side * 0.12, 28,
                                 0.045, 0.12, 0.055, magenta, 0.006, gap=0.070))
    for i in range(4):
        details.append(add_back(f"Backpack_Vent_Slat_{i+1}", 0.0, 23 + i * 2,
                                 0.24, 0.018, 0.19, vent_dark, 0.003, gap=0.025))
    details.append(add_back("Backpack_Centre_Spine", 0.0, 32,
                             0.075, 0.30, 0.06, warm_metal, 0.008, gap=0.105))

    # Additional varied crystal splinters reinforce the shoulder and pack
    # clusters without changing the original traced silhouette.
    crystal_core = base.make_material("V2_Crystal_Core", "f18bdc", 0.10, 0.19, 0.75, 0.14)
    crystal_light = base.make_material("V2_Crystal_Light_Facet", "ffd5f4", 0.06, 0.16, 0.45, 0.20)
    crystal_deep = base.make_material("V2_Crystal_Deep_Facet", "bd2c9e", 0.18, 0.22, 0.85, 0.08)
    crystal_mats = [crystal_core, crystal_light, crystal_deep]
    extra_crystals = []
    crystal_specs = [
        ("V2_Shoulder_Shard_R", -0.54, 18, -0.49, 0.30, 0.047),
        ("V2_Shoulder_Shard_L",  0.54, 18, -0.49, 0.27, 0.043),
        ("V2_Backpack_Shard_R", -0.17, 18, 0.53, 0.31, 0.044),
        ("V2_Backpack_Shard_L",  0.18, 18, 0.53, 0.28, 0.040),
    ]
    for name, x, row, z, shard_height, radius in crystal_specs:
        extra_crystals.append(base.make_crystal(
            name, (x, y_at(row), z), shard_height, radius,
            lean=0.018 if "R" in name else -0.014,
            materials=crystal_mats,
        ))

    return details + extra_crystals


def create_studio(model_objects, target):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version >= (4, 2, 0) else "BLENDER_EEVEE"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    bpy.ops.mesh.primitive_plane_add(
        size=200,
        location=(0.0, -0.035, 0.0),
        rotation=(math.pi / 2, 0.0, 0.0),
    )
    floor = bpy.context.object
    floor.name = "Studio_Floor_XZ"
    floor_mat = base.make_material("V2_Warm_Studio_Backdrop", "e8e1d4", 0.0, 0.84)
    floor.data.materials.append(floor_mat)

    def area(name, location, power, size, color):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()

    area("V2_Key_Softbox", (-3.4, 4.0, -4.0), 750, 4.2, (1.0, 0.82, 0.90))
    area("V2_Front_Fill", (3.0, 2.8, -4.0), 460, 3.4, (0.78, 0.84, 1.0))
    area("V2_Back_Rim", (1.3, 3.6, 3.5), 900, 3.0, (1.0, 0.48, 0.82))
    area("V2_Top_Softbox", (-1.0, 5.0, 0.0), 520, 3.2, (1.0, 0.92, 0.78))

    world = bpy.data.worlds.new("V2_Warm_Studio_World") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = base.hex_rgba("e8e1d4")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.68

    camera_data = bpy.data.cameras.new("V2_Presentation_Camera")
    camera = bpy.data.objects.new("V2_Presentation_Camera", camera_data)
    scene.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    scene.camera = camera

    views = {
        "front": ((0.0, 1.02, -4.4), "Y", 2.48),
        "rear": ((0.0, 1.02, 4.4), "Y", 2.48),
        "side": ((4.4, 1.02, 0.0), "Y", 2.48),
        "top": ((0.0, 4.6, 0.0), "Z", 2.20),
        "three_quarter": ((3.35, 2.0, -3.8), "Y", 2.72),
    }
    render_dir = ASSET / "renders"
    render_dir.mkdir(parents=True, exist_ok=True)
    for name, (position, up_axis, scale) in views.items():
        camera.location = Vector(position)
        direction = target - camera.location
        camera.rotation_euler = direction.to_track_quat("-Z", up_axis).to_euler()
        camera.data.ortho_scale = scale
        scene.render.filepath = str(render_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)


def main():
    ASSET.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    front, front_palette = base.parse_map(MAP_DIR / "front_map.txt")
    side, side_palette = base.parse_map(MAP_DIR / "left_side_map.txt")
    back, back_palette = base.parse_map(MAP_DIR / "back_map.txt")
    base.parse_map(MAP_DIR / "left_side_arm_removed_map.txt")
    height, width = len(front), len(front[0])
    print(f"ISSUE10_TRACE_MAPS front={width}x{height} side={len(side[0])}x{len(side)} back={len(back[0])}x{len(back)}")

    parts, voxels, depth_ranges, materials = base.build_voxel_mesh(
        front, side, back, front_palette, side_palette, back_palette
    )
    crystals = base.create_crystals(voxels, side, width, height)
    details = build_detail_layers(side, width, height)
    model_objects = parts + crystals + details

    character_collection = bpy.data.collections.new("Issue_010_Magenta_Crystal_Soldier_V2")
    bpy.context.scene.collection.children.link(character_collection)
    for obj in model_objects:
        for collection in list(obj.users_collection):
            collection.objects.unlink(obj)
        character_collection.objects.link(obj)

    target = Vector((0.0, 0.99, 0.0))
    create_studio(model_objects, target)
    print(f"ISSUE10_V2_GEOMETRY voxels={len(voxels)} base_parts={len(parts)} base_crystals={len(crystals)} added_details={len(details)} total_objects={len(model_objects)}")

    blend_path = ASSET / "magenta_crystal_soldier_v2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bpy.ops.object.select_all(action="DESELECT")
    for obj in model_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0] if parts else model_objects[0]
    glb_path = ASSET / "magenta_crystal_soldier_v2.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=False,
        export_materials="EXPORT",
    )

    progress = f"""# Issue #10 — Magenta Crystal Soldier V2

## Build state
- Blender build: completed by the Issue 10 V2 GitHub Actions workflow.
- Source reference: Issue #10 attachment, checked against the Issue #7 traced reference before map reuse.
- Geometry source: verified Issue #7 front, side, and rear trace maps; one trace cell per voxel.
- V2 detail pass: layered shoulder and chest armour, helmet brow and cheek pieces, forearm guards, belt pouches and clips, reinforced thigh/knee/shin/boot plates, modular backpack, paired canisters, vents, energy links, and additional varied crystal shards.
- Exports: editable Blender project and glTF 2.0 binary.
- Views: front, rear, side, top, and three-quarter showcase (1024 × 1024 each).

## Validation and limitations
- The workflow validates the GLB v2 header and JSON scene structure, mesh primitives, materials, Blender file size, and all five PNG renders.
- This is a static, unrigged character mesh; animation and rigging are not included.
- Godot 4.8 import, scene integration, and in-game validation have not yet been performed.
- No visual assetcheck score is claimed by this build; the previous Issue 7 scoring tool failed on an empty-mask indexing edge case after its Blender model/export step had passed.
"""
    (ASSET / "PROGRESS.md").write_text(progress, encoding="utf-8")
    print(f"BLEND={blend_path} {blend_path.stat().st_size}")
    print(f"GLB={glb_path} {glb_path.stat().st_size}")
    print("BLENDER_BUILD=PASS")


if __name__ == "__main__":
    main()
