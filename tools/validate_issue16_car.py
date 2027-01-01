#!/usr/bin/env python3
"""Issue 16 Obsidian Circuit Voxel GT validation (read-only scene geometry).

Example:
  blender --background --factory-startup --python-exit-code 1 \
    --python tools/validate_issue16_car.py -- \
    --input-glb build-input/issue16-car.glb \
    --summary build-output/state_summary.json \
    --checksums tools/protected_checksums.json \
    --render-dir build-output/alpha
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def args_after_separator():
    try:
        return sys.argv[sys.argv.index("--") + 1:]
    except ValueError:
        return []


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-glb", required=True)
    parser.add_argument("--summary", default="state_summary.json")
    parser.add_argument("--checksums", default="tools/protected_checksums.json")
    parser.add_argument("--render-dir", default="alpha-views")
    parser.add_argument("--symmetry-tolerance", type=float, default=0.01)
    parser.add_argument("--area-epsilon", type=float, default=1e-10)
    parser.add_argument("--bvh-epsilon", type=float, default=1e-6)
    parser.add_argument("--render-size", type=int, default=1024)
    return parser.parse_args(args_after_separator())


def part_checksum(obj, depsgraph):
    """SHA-256 of the evaluated world-space geometry for one protected object."""
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
    try:
        points = []
        for vertex in mesh.vertices:
            p = evaluated.matrix_world @ vertex.co
            points.append(tuple(round(float(v), 6) for v in p))
        faces = []
        for poly in mesh.polygons:
            faces.append((tuple(sorted(points[i] for i in poly.vertices)),
                          int(poly.material_index)))
        payload = {
            "name": obj.name,
            "vertices": sorted(points),
            "faces": sorted(faces),
            "materials": [slot.name if slot else "" for slot in obj.material_slots],
        }
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()
    finally:
        evaluated.to_mesh_clear()


def connected_component_sizes(bm):
    unseen = set(bm.verts)
    sizes = []
    while unseen:
        seed = unseen.pop()
        stack = [seed]
        count = 0
        while stack:
            vertex = stack.pop()
            count += 1
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
        sizes.append(count)
    return sizes


def topology(bm, area_epsilon):
    return {
        "non_manifold": sum(not edge.is_manifold for edge in bm.edges),
        "boundary": sum(edge.is_boundary for edge in bm.edges),
        "loose_vertices": sum(not vertex.link_edges for vertex in bm.verts),
        "loose_edges": sum(not edge.link_faces for edge in bm.edges),
        "zero_area_faces": sum(face.calc_area() <= area_epsilon for face in bm.faces),
        "flipped_edges": sum(edge.is_manifold and not edge.is_contiguous for edge in bm.edges),
    }


def symmetry_percent(points, tolerance):
    if not points:
        return 100.0, 0
    kd = KDTree(len(points))
    for index, point in enumerate(points):
        kd.insert(point, index)
    kd.balance()
    matches = 0
    for point in points:
        _nearest, _index, distance = kd.find(Vector((-point.x, point.y, point.z)))
        if distance <= tolerance:
            matches += 1
    return 100.0 * matches / len(points), len(points)


def bounds(bm):
    if not bm.verts:
        return None
    coords = [v.co for v in bm.verts]
    return (
        tuple(min(p[i] for p in coords) for i in range(3)),
        tuple(max(p[i] for p in coords) for i in range(3)),
    )


def bounds_overlap(a, b, epsilon):
    return a is not None and b is not None and all(
        a[0][i] <= b[1][i] + epsilon and b[0][i] <= a[1][i] + epsilon
        for i in range(3)
    )


def write_summary(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"))
    size = len(raw.encode("utf-8"))
    if size >= 1024:
        raise RuntimeError("state_summary.json exceeds the 1 KB limit ({} bytes).".format(size))
    path.write_text(raw + "\n", encoding="utf-8")
    print("state_summary.json:")
    print(raw)
    print("state_summary_bytes={}".format(size))


def render_alpha_views(objects, depsgraph, output_dir, size):
    """Render temporary orthographic alpha masks; do not save scene or model edits."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    world_points = []
    for obj in objects:
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            world_points.extend(evaluated.matrix_world @ v.co for v in mesh.vertices)
        finally:
            evaluated.to_mesh_clear()
    if not world_points:
        raise RuntimeError("No evaluated car vertices were found for silhouette renders.")
    minimum = Vector(tuple(min(p[i] for p in world_points) for i in range(3)))
    maximum = Vector(tuple(max(p[i] for p in world_points) for i in range(3)))
    center = (minimum + maximum) * 0.5
    extents = maximum - minimum
    # The reference panels require a vertical-only image correction. Keep the
    # camera's screen-left/right axis unchanged so the side nose/rear order is
    # preserved; no imported geometry or saved GLB is transformed.
    directions = {
        "top": (Vector((0, 0, 1)), Vector((0, 1, 0)), max(extents.x, extents.y) * 1.12),
        "front": (Vector((0, 1, 0)), Vector((0, 0, 1)), max(extents.x, extents.z) * 1.12),
        "side": (Vector((-1, 0, 0)), Vector((0, 0, 1)), max(extents.y, extents.z) * 1.12),
    }
    scene = bpy.context.scene
    old_camera = scene.camera
    old_engine = scene.render.engine
    old_transparent = scene.render.film_transparent
    old_filepath = scene.render.filepath
    old_x, old_y, old_pct = (scene.render.resolution_x, scene.render.resolution_y,
                             scene.render.resolution_percentage)
    old_format = scene.render.image_settings.file_format
    old_mode = scene.render.image_settings.color_mode
    old_depth = scene.render.image_settings.color_depth
    old_hide = {obj.name: obj.hide_render for obj in scene.objects}
    camera_data = bpy.data.cameras.new("Issue16 validation temporary camera")
    camera = bpy.data.objects.new("Issue16 validation temporary camera", camera_data)
    scene.collection.objects.link(camera)
    try:
        scene.camera = camera
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {
            item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
        } else "BLENDER_EEVEE"
        scene.render.film_transparent = True
        scene.render.resolution_x = size
        scene.render.resolution_y = size
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "8"
        for obj in scene.objects:
            if obj.type != "MESH":
                obj.hide_render = True
            elif obj.get("issue16_validation_ignore", False):
                obj.hide_render = True
        for name, (direction, up, scale) in directions.items():
            camera.location = center + direction * max(extents.length * 3.0, 20.0)
            # Build a camera basis from view direction and world-space up.
            view_direction = -direction.normalized()
            right = view_direction.cross(up).normalized()
            true_up = right.cross(view_direction).normalized()
            # Preserve horizontal orientation. The external comparator flips
            # the saved alpha image vertically only, so front/rear stay in place.
            camera_basis = Matrix((right, true_up, -view_direction)).transposed()
            camera.rotation_euler = camera_basis.to_euler()
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = max(float(scale), 0.1)
            bpy.context.view_layer.update()
            if name == "front":
                if camera.location.y <= center.y:
                    raise RuntimeError("Front camera is not on the +Y nose side.")
                print("CAMERA_FACE_CHECK front=+Y nose-facing rear=-Y")
            if name == "side":
                camera_inverse = camera.matrix_world.inverted()
                nose_local = camera_inverse @ Vector((0.0, 4.44, 0.42))
                rear_local = camera_inverse @ Vector((0.0, -3.52, 2.03))
                nose_side = "right" if nose_local.x > rear_local.x else "left"
                print("SIDE_FRONT_REAR_CHECK nose_screen={} nose_x={:.4f} rear_x={:.4f}".format(
                    nose_side, nose_local.x, rear_local.x))
                if nose_side != "left":
                    raise RuntimeError("Side view reverses the reference direction: expected nose-left/rear-right.")
            scene.render.filepath = str(output / (name + ".png"))
            bpy.ops.render.render(write_still=True)
            print("ALPHA_RENDER_OK {} {}".format(name, scene.render.filepath))
    finally:
        for obj in scene.objects:
            if obj.name in old_hide:
                obj.hide_render = old_hide[obj.name]
        scene.camera = old_camera
        scene.render.engine = old_engine
        scene.render.film_transparent = old_transparent
        scene.render.filepath = old_filepath
        scene.render.resolution_x, scene.render.resolution_y = old_x, old_y
        scene.render.resolution_percentage = old_pct
        scene.render.image_settings.file_format = old_format
        scene.render.image_settings.color_mode = old_mode
        scene.render.image_settings.color_depth = old_depth
        bpy.data.objects.remove(camera, do_unlink=True)
        bpy.data.cameras.remove(camera_data)


def main():
    options = parse_args()
    if min(options.symmetry_tolerance, options.area_epsilon, options.bvh_epsilon) < 0:
        raise RuntimeError("Validation tolerances must be non-negative.")
    source = Path(options.input_glb)
    if not source.is_file():
        raise FileNotFoundError(source)
    bpy.ops.import_scene.gltf(filepath=str(source))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = sorted(
        (obj for obj in bpy.context.scene.objects
         if obj.type == "MESH" and not obj.get("issue16_validation_ignore", False)),
        key=lambda obj: obj.name.lower()
    )
    if not objects:
        raise RuntimeError("The Issue 16 GLB did not import any mesh objects.")

    totals = {key: 0 for key in (
        "non_manifold", "boundary", "loose_vertices", "loose_edges",
        "zero_area_faces", "flipped_edges"
    )}
    records = []
    all_points = []
    vertex_count = face_count = component_count = island_count = 0
    for obj in objects:
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bm.transform(evaluated.matrix_world)
            bm.normal_update()
            counts = topology(bm, options.area_epsilon)
            for key, value in counts.items():
                totals[key] += int(value)
            sizes = connected_component_sizes(bm)
            component_count += len(sizes)
            island_count += max(0, len(sizes) - 1)
            vertex_count += len(bm.verts)
            face_count += len(bm.faces)
            all_points.extend(v.co.copy() for v in bm.verts)
            tree = BVHTree.FromBMesh(bm, epsilon=options.bvh_epsilon) if bm.faces else None
            records.append({"name": obj.name, "bm": bm, "tree": tree, "bounds": bounds(bm),
                            "evaluated": evaluated, "mesh": mesh})
            if any(counts.values()):
                print("TOPOLOGY {} {}".format(obj.name, json.dumps(counts, sort_keys=True)))
        except Exception:
            bm.free()
            evaluated.to_mesh_clear()
            raise

    overlaps = []
    try:
        for i, first in enumerate(records):
            if first["tree"] is None:
                continue
            for second in records[i + 1:]:
                if second["tree"] is None or not bounds_overlap(
                    first["bounds"], second["bounds"], options.bvh_epsilon
                ):
                    continue
                pairs = first["tree"].overlap(second["tree"])
                if pairs:
                    overlaps.append((first["name"], second["name"], len(pairs)))
        for first, second, count in overlaps[:40]:
            print("BVH_OVERLAP {} <> {} triangle_pairs={}".format(first, second, count))
    finally:
        for record in records:
            record["bm"].free()
            record["evaluated"].to_mesh_clear()

    symmetry, symmetry_count = symmetry_percent(all_points, options.symmetry_tolerance)
    print("TOPOLOGY_TOTALS {}".format(json.dumps(totals, sort_keys=True)))
    print("CONNECTED_COMPONENTS={} FLOATING_ISLANDS={}".format(component_count, island_count))
    print("X0_SYMMETRY={:.3f}% checked_vertices={} tolerance={}".format(
        symmetry, symmetry_count, options.symmetry_tolerance))
    print("BVH_INTERSECTING_OBJECT_PAIRS={}".format(len(overlaps)))

    checksum_path = Path(options.checksums)
    checksum_data = json.loads(checksum_path.read_text(encoding="utf-8"))
    expected = checksum_data.get("checksums", {})
    locked = {obj.name: obj for obj in objects if obj.name.startswith("99_locked_")}
    checksum_failures = []
    for name, obj in sorted(locked.items()):
        actual = part_checksum(obj, depsgraph)
        wanted = expected.get(name)
        if not wanted or actual.lower() != str(wanted).lower():
            checksum_failures.append(name)
            print("LOCKED_CHECKSUM_MISMATCH {} expected={} actual={}".format(
                name, wanted or "MISSING", actual))
        else:
            print("LOCKED_CHECKSUM_OK {} {}".format(name, actual))
    for name in sorted(set(expected) - set(locked)):
        checksum_failures.append(name)
        print("LOCKED_PART_MISSING {}".format(name))

    payload = {
        "schema": 1,
        "status": "FAIL" if checksum_failures else "PASS",
        "mesh_objects": len(objects),
        "vertices": vertex_count,
        "faces": face_count,
        "topology": totals,
        "symmetry_pct": round(symmetry, 3),
        "components": component_count,
        "islands": island_count,
        "overlap_pairs": len(overlaps),
        "locked_parts": len(locked),
        "checksum": "FAIL" if checksum_failures else "PASS",
    }
    write_summary(options.summary, payload)
    render_alpha_views(objects, depsgraph, options.render_dir, options.render_size)
    if checksum_failures:
        raise SystemExit("Protected Issue 16 part checksum mismatch: {}".format(
            ", ".join(sorted(set(checksum_failures)))))


if __name__ == "__main__":
    main()
