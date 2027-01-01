import bpy
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.kdtree import KDTree


def _world_bounds(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    points = [evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box]
    if not points:
        return None
    return {
        "min": [min(p[i] for p in points) for i in range(3)],
        "max": [max(p[i] for p in points) for i in range(3)],
    }


def _mean_world_x(obj):
    points = [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]
    return sum(point.x for point in points) / len(points) if points else obj.matrix_world.translation.x


def _polyline_clearance(points, centre_y, centre_z, radius):
    best = float("inf")
    for a, b in zip(points, points[1:]):
        ay, az = a
        by, bz = b
        vy, vz = by - ay, bz - az
        denom = vy * vy + vz * vz
        if denom <= 1e-12:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((centre_y - ay) * vy + (centre_z - az) * vz) / denom))
        qy, qz = ay + t * vy, az + t * vz
        best = min(best, math.hypot(centre_y - qy, centre_z - qz))
    return None if not math.isfinite(best) else best - radius


def _cabin_rows(obj):
    stored = obj.get("cabin_report_rows")
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    if stored:
        rows = json.loads(stored)
        # Older saved scenes stored X widths and upper Z levels only. Enrich
        # those rows from their actual six-vertex loft stations for comparison.
        for index, row in enumerate(rows):
            group = verts[index * 6:index * 6 + 6]
            if len(group) == 6:
                row.setdefault("base_z", (group[0].z + group[1].z) / 2.0)
                row.setdefault("shoulder_z", (group[2].z + group[5].z) / 2.0)
                row.setdefault("roof_z", (group[3].z + group[4].z) / 2.0)
                row.setdefault("shoulder_half_width", row["base_half_width"])
        return sorted(rows, key=lambda row: row["y"], reverse=True)
    rows = []
    for start in range(0, len(verts) - 5, 6):
        group = verts[start:start + 6]
        y = sum(p.y for p in group) / 6.0
        base_half = (abs(group[0].x) + abs(group[1].x)) / 2.0
        roof_half = (abs(group[3].x) + abs(group[4].x)) / 2.0
        base_z = (group[0].z + group[1].z) / 2.0
        shoulder_z = (group[2].z + group[5].z) / 2.0
        roof_z = (group[3].z + group[4].z) / 2.0
        rows.append({
            "y": y,
            "base_half_width": base_half,
            "shoulder_half_width": base_half,
            "roof_half_width": roof_half,
            "ratio": roof_half / base_half if base_half else 0.0,
            "base_z": base_z,
            "shoulder_z": shoulder_z,
            "roof_z": roof_z,
        })
    return sorted(rows, key=lambda row: row["y"], reverse=True)


def _hood_rows(obj):
    stored = obj.get("hood_report_rows")
    if stored:
        return json.loads(stored)
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    rows = []
    for start in range(0, len(verts) - 3, 4):
        group = verts[start:start + 4]
        rows.append({
            "y": sum(p.y for p in group) / 4.0,
            "top_z": max(p.z for p in group),
            "half_width": max(abs(p.x) for p in group),
        })
    return sorted(rows, key=lambda row: row["y"])


def _interp_profile(points, y):
    ordered = sorted(points, key=lambda p: p[0])
    if not ordered:
        return None
    if y <= ordered[0][0]:
        return ordered[0][1]
    if y >= ordered[-1][0]:
        return ordered[-1][1]
    for a, b in zip(ordered, ordered[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0]) if abs(b[0] - a[0]) > 1e-9 else 0.0
            return a[1] + (b[1] - a[1]) * t
    return None


def report_scene(label, output_path=None):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh_objects = [
        obj for obj in bpy.data.objects
        if obj.type == "MESH" and obj.name != "Ground" and not obj.hide_render
    ]
    bounds = [_world_bounds(obj, depsgraph) for obj in mesh_objects]
    bounds = [entry for entry in bounds if entry]
    minimum = [min(entry["min"][i] for entry in bounds) for i in range(3)]
    maximum = [max(entry["max"][i] for entry in bounds) for i in range(3)]
    dimensions = [maximum[i] - minimum[i] for i in range(3)]

    tyres = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or not obj.name.startswith("Four tread tyre"):
            continue
        b = _world_bounds(obj, depsgraph)
        radial = max(b["max"][1] - b["min"][1], b["max"][2] - b["min"][2]) / 2.0
        tyres.append({
            "name": obj.name,
            "x": obj.matrix_world.translation.x,
            "y": obj.matrix_world.translation.y,
            "z": obj.matrix_world.translation.z,
            "radius": radial,
            "bounds": b,
        })
    tyres.sort(key=lambda item: (item["y"], item["x"]))
    wheel_ys = sorted(set(round(item["y"], 4) for item in tyres))
    wheelbase = max(wheel_ys) - min(wheel_ys) if len(wheel_ys) >= 2 else None

    cabin_obj = bpy.data.objects.get("Continuous low fastback canopy") or next(
        (obj for obj in bpy.data.objects if obj.name.startswith("04_primary_cabin_voxel_grid")), None
    )
    cabin_rows = _cabin_rows(cabin_obj) if cabin_obj else []
    central_rows = [r for r in cabin_rows if -0.8 <= r["y"] <= 0.7]
    central_ratio = (
        sum(r["ratio"] for r in central_rows) / len(central_rows)
        if central_rows else None
    )
    roof_peak = max(cabin_rows, key=lambda r: r["roof_z"]) if cabin_rows else None

    hood_obj = bpy.data.objects.get("Long hood | sharper descending wedge") or next(
        (obj for obj in bpy.data.objects if obj.name.startswith("02_primary_hood_voxel_grid")), None
    )
    hood_rows = _hood_rows(hood_obj) if hood_obj else []
    hood_front = max(hood_rows, key=lambda r: r["y"]) if hood_rows else None
    hood_rear = min(hood_rows, key=lambda r: r["y"]) if hood_rows else None

    fender_alignment = []
    fenders = [
        obj for obj in bpy.data.objects
        if obj.type == "MESH" and obj.name.startswith("Front fender | angular wheel arch")
    ]
    for fender in fenders:
        verts = [fender.matrix_world @ v.co for v in fender.data.vertices]
        if len(verts) < 10:
            continue
        layer_size = len(verts) // 2
        layers = [verts[:layer_size], verts[layer_size:layer_size * 2]]
        inner_layer = min(
            layers,
            key=lambda layer: abs(sum(abs(p.x) for p in layer) / len(layer) - 1.507),
        )
        outer_count = int(fender.get("report_outer_count", 17))
        profile = [(p.y, p.z) for p in inner_layer[:outer_count]]
        for hood in hood_rows:
            fender_z = _interp_profile(profile, hood["y"])
            if fender_z is not None:
                fender_alignment.append({
                    "side": "right" if _mean_world_x(fender) > 0 else "left",
                    "y": hood["y"],
                    "hood_z": hood["top_z"],
                    "fender_inner_top_z": fender_z,
                    "absolute_delta": abs(fender_z - hood["top_z"]),
                })

    arch_objects = [
        obj for obj in bpy.data.objects
        if obj.type == "MESH" and (
            obj.name.startswith("Front fender | angular wheel arch")
            or obj.name.startswith("Rear fender | angular wheel arch")
        )
    ]
    arch_checks = []
    for tyre in tyres:
        candidates = [
            arch for arch in arch_objects
            if (arch.name.startswith("Front") and tyre["y"] > 0)
            or (arch.name.startswith("Rear") and tyre["y"] < 0)
        ]
        if not candidates:
            continue
        arch = min(
            candidates,
            key=lambda item: abs(_mean_world_x(item) - tyre["x"])
            + abs(item.matrix_world.translation.y - tyre["y"]),
        )
        raw = [arch.matrix_world @ v.co for v in arch.data.vertices]
        layer_size = len(raw) // 2
        layer = raw[:layer_size]
        inner_start = int(arch.get("report_inner_start", 17 if arch.name.startswith("Front") else 8))
        inner_points = [(p.y, p.z) for p in layer[inner_start:]]
        radial_clearance = _polyline_clearance(
            inner_points, tyre["y"], tyre["z"], tyre["radius"]
        )
        arch_bounds = _world_bounds(arch, depsgraph)
        tyre_bounds = tyre["bounds"]
        x_overlap = max(
            0.0,
            min(arch_bounds["max"][0], tyre_bounds["max"][0])
            - max(arch_bounds["min"][0], tyre_bounds["min"][0])
        )
        arch_checks.append({
            "wheel": "front" if tyre["y"] > 0 else "rear",
            "side": "right" if tyre["x"] > 0 else "left",
            "radial_clearance": radial_clearance,
            "x_span_overlap": x_overlap,
            "result": "CLEAR" if radial_clearance is not None and radial_clearance >= 0 else "OVERLAP",
        })

    point_set = set()
    for obj in mesh_objects:
        for vertex in obj.data.vertices:
            p = obj.matrix_world @ vertex.co
            point_set.add((round(p.x, 4), round(p.y, 4), round(p.z, 4)))
    symmetry_mismatches = None
    symmetry_max_error = None
    if point_set:
        points = list(point_set)
        tree = KDTree(len(points))
        for index, point in enumerate(points):
            tree.insert(Vector(point), index)
        tree.balance()
        errors = []
        for x, y, z in points:
            _, _, distance = tree.find(Vector((-x, y, z)))
            errors.append(distance)
        symmetry_max_error = max(errors) if errors else 0.0
        symmetry_mismatches = sum(1 for error in errors if error > 0.035)

    report = {
        "label": label,
        "overall": {
            "length_y": dimensions[1],
            "width_x": dimensions[0],
            "height_z": dimensions[2],
            "wheelbase": wheelbase,
        },
        "cabin": {
            "central_crest_ratio": central_ratio,
            "stations": cabin_rows,
            "roof_peak_y": roof_peak["y"] if roof_peak else None,
            "roof_peak_z": roof_peak["roof_z"] if roof_peak else None,
        },
        "hood": {
            "front_y": hood_front["y"] if hood_front else None,
            "front_z": hood_front["top_z"] if hood_front else None,
            "rear_y": hood_rear["y"] if hood_rear else None,
            "rear_z": hood_rear["top_z"] if hood_rear else None,
            "stations": hood_rows,
        },
        "fender_alignment": fender_alignment,
        "tyre_arch_checks": arch_checks,
        "symmetry": {
            "unique_vertex_positions": len(point_set),
            "mismatches_over_0_035": symmetry_mismatches,
            "maximum_mirror_error": symmetry_max_error,
        },
    }

    print("")
    print("=" * 72)
    print("ISSUE 16 GEOMETRY REPORT — " + label)
    print("=" * 72)
    if wheelbase is not None:
        print(
            f"Overall car: length Y={dimensions[1]:.4f}, width X={dimensions[0]:.4f}, "
            f"height Z={dimensions[2]:.4f}, wheelbase={wheelbase:.4f}"
        )
    if central_ratio is not None:
        print(f"Main roof crest/base width ratio (central stations): {central_ratio * 100:.2f}%")
    if roof_peak:
        print(f"Cabin roof peak: Y={roof_peak['y']:.4f}, Z={roof_peak['roof_z']:.4f}")
    if hood_front and hood_rear:
        print(
            f"Hood front edge: Y={hood_front['y']:.4f}, Z={hood_front['top_z']:.4f}; "
            f"rear edge: Y={hood_rear['y']:.4f}, Z={hood_rear['top_z']:.4f}"
        )
    print("Cabin Y-stations: X half-widths and Z heights (model units):")
    print("  Y       base-X   shoulder-X  crest-X    base-Z   shoulder-Z  crest-Z   ratio")
    for row in cabin_rows:
        shoulder_half = row.get("shoulder_half_width", row["base_half_width"])
        print(
            f"  {row['y']:7.3f}  {row['base_half_width']:7.4f}"
            f"  {shoulder_half:10.4f}  {row['roof_half_width']:7.4f}"
            f"  {row.get('base_z', 0.0):8.4f}  {row['shoulder_z']:10.4f}"
            f"  {row['roof_z']:8.4f}  {row['ratio'] * 100:6.2f}%"
        )
    print("Front-fender inner-top vs hood edge (target delta <= 0.05):")
    for row in fender_alignment:
        print(
            f"  {row['side']} Y={row['y']:.3f}: hood Z={row['hood_z']:.4f}, "
            f"fender Z={row['fender_inner_top_z']:.4f}, delta={row['absolute_delta']:.4f}"
        )
    print("Tyre-to-arch cross-section clearance (Y/Z radial gap; X-span overlap also checked):")
    for row in arch_checks:
        clearance = row["radial_clearance"]
        gap = "unavailable" if clearance is None else f"{clearance:+.4f}"
        print(
            f"  {row['wheel']} {row['side']}: {row['result']}, radial clearance={gap}, "
            f"X overlap={row['x_span_overlap']:.4f}"
        )
    print(
        "X=0 left/right symmetry: "
        f"{symmetry_mismatches} unique vertex positions exceed 0.035 units; "
        f"maximum nearest mirrored-point error={symmetry_max_error:.5f}."
    )
    print("=" * 72)
    if output_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
        print("Saved geometry report JSON: " + output_path)
    return report


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    report_label = args[0] if args else "REPORT"
    report_file = args[1] if len(args) > 1 else None
    report_scene(report_label, report_file)
