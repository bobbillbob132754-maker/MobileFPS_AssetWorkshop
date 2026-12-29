#!/usr/bin/env python3
"""
Non-destructive baseline inspection and studio preview for a vehicle GLB.

This script never edits or re-exports the source model. It imports the GLB,
writes a JSON geometry/material report, and renders two inspection angles.
Run with Blender 5.0.1:
  blender --background --python blender/inspect_vehicle_baseline.py -- \
    --input blender/source/vehicle_v3.glb --output-dir artifacts/veh-002-baseline
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector


def arguments():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args(values)


def bounds_for(objects):
    corners = [
        obj.matrix_world @ Vector(corner)
        for obj in objects
        for corner in obj.bound_box
    ]
    if not corners:
        raise RuntimeError("No mesh bounds were found after importing the GLB.")
    minimum = Vector((
        min(p.x for p in corners),
        min(p.y for p in corners),
        min(p.z for p in corners),
    ))
    maximum = Vector((
        max(p.x for p in corners),
        max(p.y for p in corners),
        max(p.z for p in corners),
    ))
    center = (minimum + maximum) * 0.5
    dimensions = maximum - minimum
    radius = max((p - center).length for p in corners)
    return minimum, maximum, center, dimensions, radius


def make_area_light(name, center, offset, scale, energy_factor, color, size_factor):
    data = bpy.data.lights.new(name=name, type="AREA")
    data.shape = "DISK"
    data.energy = max(25.0, scale * scale * energy_factor)
    data.color = color
    data.size = max(0.1, scale * size_factor)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = center + Vector(offset) * scale
    obj.rotation_euler = (center - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def create_camera(center, scale, radius):
    data = bpy.data.cameras.new("BaselineInspectionCamera")
    data.lens = 55.0
    data.sensor_width = 36.0
    data.clip_start = max(0.001, scale * 0.001)
    data.clip_end = max(100.0, scale * 100.0)
    camera = bpy.data.objects.new("BaselineInspectionCamera", data)
    bpy.context.collection.objects.link(camera)
    distance = max(scale * 3.35, radius * 3.85, 1.0)
    return camera, distance


def render_view(scene, camera, center, distance, direction, path):
    direction = Vector(direction).normalized()
    camera.location = center + direction * distance
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    args = arguments()
    source_path = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output_dir)
    if not os.path.isfile(source_path):
        raise FileNotFoundError("Source GLB was not found: " + source_path)
    os.makedirs(output_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=source_path)

    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError("The GLB imported but did not contain any mesh objects.")

    for obj in meshes:
        obj.data.calc_loop_triangles()

    minimum, maximum, center, dimensions, radius = bounds_for(meshes)
    scale = max(dimensions.x, dimensions.y, dimensions.z)
    vertex_count = sum(len(obj.data.vertices) for obj in meshes)
    polygon_count = sum(len(obj.data.polygons) for obj in meshes)
    triangle_count = sum(len(obj.data.loop_triangles) for obj in meshes)

    material_names = sorted({
        slot.material.name
        for obj in meshes
        for slot in obj.material_slots
        if slot.material is not None
    })
    image_info = []
    for image in bpy.data.images:
        if image.source == "GENERATED":
            continue
        image_info.append({
            "name": image.name,
            "width": int(image.size[0]),
            "height": int(image.size[1]),
            "channels": int(image.channels),
            "packed": bool(image.packed_file),
        })

    report = {
        "source_file": os.path.basename(source_path),
        "blender_version": bpy.app.version_string,
        "mesh_object_count": len(meshes),
        "vertex_count": vertex_count,
        "polygon_count": polygon_count,
        "triangle_count": triangle_count,
        "material_names": material_names,
        "images": image_info,
        "bounds": {
            "minimum": [round(v, 6) for v in minimum],
            "maximum": [round(v, 6) for v in maximum],
            "dimensions": [round(v, 6) for v in dimensions],
            "center": [round(v, 6) for v in center],
        },
        "source_modified": False,
        "exported_model": False,
        "note": "Inspection-only pass. Source geometry and materials were not modified or re-exported.",
    }
    report_path = os.path.join(output_dir, "model_report.json")
    with open(report_path, "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.render.resolution_percentage = 85
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.compression = 20

    world = bpy.data.worlds.new("BaselineStudioWorld")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.012, 0.016, 0.023, 1.0)
    background.inputs["Strength"].default_value = 0.38
    scene.world = world

    floor_z = minimum.z - scale * 0.018
    bpy.ops.mesh.primitive_plane_add(
        size=max(scale * 30.0, 10.0),
        location=(center.x, center.y, floor_z),
    )
    floor = bpy.context.object
    floor.name = "PreviewOnly_StudioFloor"
    floor_material = bpy.data.materials.new("PreviewOnly_FloorMaterial")
    floor_material.diffuse_color = (0.018, 0.023, 0.032, 1.0)
    floor_material.use_nodes = True
    floor_bsdf = next(
        node for node in floor_material.node_tree.nodes
        if node.type == "BSDF_PRINCIPLED"
    )
    floor_bsdf.inputs["Base Color"].default_value = (0.018, 0.023, 0.032, 1.0)
    floor_bsdf.inputs["Roughness"].default_value = 0.34
    floor_bsdf.inputs["Metallic"].default_value = 0.18
    floor.data.materials.append(floor_material)

    make_area_light(
        "PreviewOnly_Key", center, (1.8, -2.0, 2.1), scale,
        440.0, (0.88, 0.93, 1.0), 1.7
    )
    make_area_light(
        "PreviewOnly_Fill", center, (-2.0, -0.8, 1.1), scale,
        240.0, (0.52, 0.70, 1.0), 2.1
    )
    make_area_light(
        "PreviewOnly_Rim", center, (0.3, 2.1, 1.7), scale,
        520.0, (1.0, 0.46, 0.22), 1.4
    )
    camera, distance = create_camera(center, scale, radius)

    views = {
        "three_quarter_a.png": (1.35, -1.75, 0.82),
        "three_quarter_b.png": (-1.35, 1.75, 0.82),
    }
    for filename, direction in views.items():
        render_view(
            scene, camera, center, distance, direction,
            os.path.join(output_dir, filename),
        )

    print("[VEH-002] Baseline inspection complete.")
    print("[VEH-002] Mesh objects:", len(meshes))
    print("[VEH-002] Vertices:", vertex_count)
    print("[VEH-002] Triangles:", triangle_count)
    print("[VEH-002] Report:", report_path)
    print("[VEH-002] Source model was not modified.")


if __name__ == "__main__":
    main()
