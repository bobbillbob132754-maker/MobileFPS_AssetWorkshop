#!/usr/bin/env python3
"""Conservative first improvement pass for VEH-002.

Pass 01 changes mesh integrity/topology only. It does not alter the model's
design, materials, UV layout, scale, orientation or original source file.
"""
import argparse
import json
import os
import sys

import bpy
import bmesh
from mathutils import Vector


def parse_args():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args(values)


def mesh_stats(objects):
    vertex_count = sum(len(o.data.vertices) for o in objects)
    edge_count = sum(len(o.data.edges) for o in objects)
    polygon_count = sum(len(o.data.polygons) for o in objects)
    triangle_count = 0
    for obj in objects:
        obj.data.calc_loop_triangles()
        triangle_count += len(obj.data.loop_triangles)
    return {
        "mesh_objects": len(objects),
        "vertices": vertex_count,
        "edges": edge_count,
        "polygons": polygon_count,
        "triangles": triangle_count,
    }


def world_bounds(objects):
    corners = [
        obj.matrix_world @ Vector(corner)
        for obj in objects
        for corner in obj.bound_box
    ]
    if not corners:
        return None
    lo = Vector((min(v.x for v in corners), min(v.y for v in corners), min(v.z for v in corners)))
    hi = Vector((max(v.x for v in corners), max(v.y for v in corners), max(v.z for v in corners)))
    return {
        "minimum": [round(v, 7) for v in lo],
        "maximum": [round(v, 7) for v in hi],
        "dimensions": [round(v, 7) for v in (hi - lo)],
    }


def connected_component_report(obj):
    mesh = obj.data
    parent = list(range(len(mesh.vertices)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for edge in mesh.edges:
        a, b = edge.vertices
        union(a, b)

    groups = {}
    for vertex in mesh.vertices:
        groups.setdefault(find(vertex.index), []).append(vertex.index)

    rows = []
    for indices in groups.values():
        coords = [obj.matrix_world @ mesh.vertices[i].co for i in indices]
        lo = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
        hi = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
        centre = (lo + hi) * 0.5
        rows.append({
            "vertices": len(indices),
            "center": [round(v, 6) for v in centre],
            "dimensions": [round(v, 6) for v in (hi - lo)],
        })
    rows.sort(key=lambda row: row["vertices"], reverse=True)
    return rows[:100]


def material_report():
    result = []
    for mat in bpy.data.materials:
        entry = {"name": mat.name, "use_nodes": bool(mat.use_nodes), "nodes": []}
        if mat.use_nodes and mat.node_tree:
            for node in mat.node_tree.nodes:
                item = {"type": node.type, "name": node.name}
                if node.type == "TEX_IMAGE" and node.image:
                    item["image"] = {
                        "name": node.image.name,
                        "size": [int(node.image.size[0]), int(node.image.size[1])],
                        "colorspace": node.image.colorspace_settings.name,
                        "packed": bool(node.image.packed_file),
                    }
                if node.type == "BSDF_PRINCIPLED":
                    for socket_name in ("Base Color", "Metallic", "Roughness", "Alpha", "Emission Color", "Emission Strength"):
                        socket = node.inputs.get(socket_name)
                        if socket is not None:
                            item[socket_name] = {
                                "linked": bool(socket.is_linked),
                                "default": list(socket.default_value) if hasattr(socket.default_value, "__len__") else float(socket.default_value),
                            }
                entry["nodes"].append(item)
        result.append(entry)
    return result


def remove_duplicate_faces(bm):
    bm.verts.index_update()
    seen = set()
    duplicate_faces = []
    for face in bm.faces:
        key = tuple(sorted(v.index for v in face.verts))
        if key in seen:
            duplicate_faces.append(face)
        else:
            seen.add(key)
    if duplicate_faces:
        bmesh.ops.delete(bm, geom=duplicate_faces, context="FACES")
    return len(duplicate_faces)


def clean_mesh(obj, scale):
    mesh = obj.data
    actions = []
    tolerance = max(scale * 1.0e-6, 1.0e-8)
    area_tolerance = max(scale * scale * 1.0e-12, 1.0e-16)

    # 1. Validate source mesh data before editing.
    pre_changed = mesh.validate(verbose=True, clean_customdata=False)
    actions.append({
        "step": 1,
        "action": "Validate source mesh data",
        "status": "completed",
        "changed": bool(pre_changed),
    })

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # 2. Merge only vertices that are effectively coincident.
    old_v = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=tolerance)
    actions.append({
        "step": 2,
        "action": "Merge duplicate vertices",
        "status": "completed",
        "removed": old_v - len(bm.verts),
        "tolerance": tolerance,
    })

    # 3. Collapse degenerate edges at the same scale-relative tolerance.
    old_e = len(bm.edges)
    try:
        bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=tolerance)
        deg_removed = max(0, old_e - len(bm.edges))
        deg_status = "completed"
    except Exception as exc:
        deg_removed = 0
        deg_status = "skipped"
        deg_error = str(exc)
    edge_action = {
        "step": 3,
        "action": "Collapse degenerate edges",
        "status": deg_status,
        "removed": deg_removed,
        "tolerance": tolerance,
    }
    if deg_status == "skipped":
        edge_action["reason"] = deg_error
    actions.append(edge_action)

    # 4. Remove edges that do not contribute to any face.
    loose_edges = [edge for edge in bm.edges if len(edge.link_faces) == 0]
    loose_edge_count = len(loose_edges)
    if loose_edges:
        bmesh.ops.delete(bm, geom=loose_edges, context="EDGES")
    actions.append({
        "step": 4,
        "action": "Remove loose edges",
        "status": "completed",
        "removed": loose_edge_count,
    })

    # 5. Remove vertices that are no longer connected to an edge.
    loose_verts = [vert for vert in bm.verts if len(vert.link_edges) == 0]
    loose_vert_count = len(loose_verts)
    if loose_verts:
        bmesh.ops.delete(bm, geom=loose_verts, context="VERTS")
    actions.append({
        "step": 5,
        "action": "Remove isolated vertices",
        "status": "completed",
        "removed": loose_vert_count,
    })

    # 6. Remove faces with effectively zero area.
    tiny_faces = [face for face in bm.faces if face.calc_area() <= area_tolerance]
    tiny_face_count = len(tiny_faces)
    if tiny_faces:
        bmesh.ops.delete(bm, geom=tiny_faces, context="FACES")
    actions.append({
        "step": 6,
        "action": "Remove zero-area faces",
        "status": "completed",
        "removed": tiny_face_count,
        "area_tolerance": area_tolerance,
    })

    # 7. Remove exact duplicate faces.
    duplicate_face_count = remove_duplicate_faces(bm)
    actions.append({
        "step": 7,
        "action": "Remove duplicate faces",
        "status": "completed",
        "removed": duplicate_face_count,
    })

    # 8. Recalculate consistent face orientation.
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    actions.append({
        "step": 8,
        "action": "Recalculate consistent face normals",
        "status": "completed",
    })

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    # 9. Rebuild triangle data and update the mesh datablock.
    mesh.calc_loop_triangles()
    mesh.update()
    actions.append({
        "step": 9,
        "action": "Rebuild mesh and triangle data",
        "status": "completed",
        "triangles": len(mesh.loop_triangles),
    })

    # 10. Validate the resulting mesh after cleanup.
    post_changed = mesh.validate(verbose=True, clean_customdata=False)
    mesh.update()
    actions.append({
        "step": 10,
        "action": "Validate cleaned mesh",
        "status": "completed",
        "changed": bool(post_changed),
    })
    return actions


def main():
    args = parse_args()
    source = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output_dir)
    if not os.path.isfile(source):
        raise FileNotFoundError(source)
    os.makedirs(output_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=source)
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError("VEH-002 GLB contains no mesh objects.")

    before = mesh_stats(meshes)
    bounds_before = world_bounds(meshes)
    dimensions = bounds_before["dimensions"]
    scale = max(dimensions) if dimensions else 1.0
    component_before = {
        obj.name: connected_component_report(obj)
        for obj in meshes
    }
    materials_before = material_report()

    actions = []
    for obj in meshes:
        actions.extend(clean_mesh(obj, scale))

    after = mesh_stats(meshes)
    bounds_after = world_bounds(meshes)
    component_after = {
        obj.name: connected_component_report(obj)
        for obj in meshes
    }

    out_glb = os.path.join(output_dir, "vehicle_v3_pass01_geometry.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format="GLB",
        export_apply=False,
    )

    report = {
        "asset": "VEH-002",
        "pass": 1,
        "pass_focus": "Mesh integrity and topology",
        "source_file": os.path.basename(source),
        "output_file": os.path.basename(out_glb),
        "blender_version": bpy.app.version_string,
        "source_preserved": True,
        "pass_plan": [
            "Validate source mesh data",
            "Merge duplicate vertices",
            "Collapse degenerate edges",
            "Remove loose edges",
            "Remove isolated vertices",
            "Remove zero-area faces",
            "Remove duplicate faces",
            "Recalculate consistent face orientation",
            "Rebuild mesh and triangle data",
            "Validate cleaned mesh",
        ],
        "actions": actions,
        "before": before,
        "after": after,
        "bounds_before": bounds_before,
        "bounds_after": bounds_after,
        "connected_components_before": component_before,
        "connected_components_after": component_after,
        "materials_before": materials_before,
        "materials_after": material_report(),
        "geometry_changes": {
            "vertices_delta": after["vertices"] - before["vertices"],
            "edges_delta": after["edges"] - before["edges"],
            "polygons_delta": after["polygons"] - before["polygons"],
            "triangles_delta": after["triangles"] - before["triangles"],
        },
        "note": "This pass is deliberately conservative. It only repairs invalid or redundant mesh data; it does not redesign the vehicle or change materials/UVs.",
    }
    report_path = os.path.join(output_dir, "pass_01_report.json")
    with open(report_path, "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)

    print("[VEH-002] PASS 01 complete: Mesh integrity and topology")
    print("[VEH-002] Before:", before)
    print("[VEH-002] After:", after)
    print("[VEH-002] Output:", out_glb)
    print("[VEH-002] Report:", report_path)


if __name__ == "__main__":
    main()
