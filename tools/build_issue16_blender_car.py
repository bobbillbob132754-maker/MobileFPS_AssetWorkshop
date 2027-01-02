#!/usr/bin/env python3
"""Rebuild the complete Issue 16 body on one 0.10-unit voxel grid.

The nose, hood, side body, cabin, rear deck and spoiler are separately named
meshes. All body parts share one occupied-cell grid, so their internal joins
have no duplicate faces. Protected rear parts are kept byte-for-byte unchanged.
"""
import bpy
import bmesh
import json
import math
import os
import sys
import hashlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

EDGE = 0.10
WIDTH_FACTOR = 0.927
WHEEL_BASE = 4.90
WHEEL_CENTRES = (2.35, -2.55)
OLD_WHEEL_Z = 0.83
WHEEL_Z = 0.675
OLD_TYRE_RADIUS = 0.76
TYRE_RADIUS = 0.675
ARCH_INNER_RADIUS = 0.775

def args_after_separator():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    result = {}
    key = None
    for value in values:
        if value.startswith("--"):
            key = value[2:]
            result[key] = True
        elif key:
            result[key] = value
            key = None
    return result

ARGS = args_after_separator()
BASE_SCENE = ARGS.get("scene")
OUT = os.path.abspath("build-output")
os.makedirs(OUT, exist_ok=True)
if not BASE_SCENE or not os.path.isfile(BASE_SCENE):
    raise RuntimeError("The exact saved baseline .blend scene was not supplied.")

# Open the approved Issue 16 baseline scene. All following changes stay in this
# new Actions workspace and are never written back to the protected baseline.
bpy.ops.wm.open_mainfile(filepath=BASE_SCENE)
scene = bpy.context.scene

def protected_rear_detail(name):
    low = name.lower()
    explicit = (
        "Rear light bar", "Rear light block", "Rear pink pixel tail strip",
        "Rear centre badge", "Rear diffuser", "Rear exhaust",
        "Rear bumper", "Rear lower bumper", "Rear bumper bridge",
        "Rear diffuser centre", "Rear diffuser center",
    )
    if any(name.startswith(prefix) for prefix in explicit):
        return True
    return "rear" in low and any(
        token in low for token in ("bumper", "diffuser", "taillight", "tail light", "light bar", "exhaust")
    )


def replaceable_rear_detail(name):
    # Semantic object names use underscores; inherited Blender objects use spaces.
    # Normalize both forms before deciding which unlocked preview parts to replace.
    normalized = name.lower().replace("_", " ").replace("-", " ")
    return any(token in normalized for token in (
        "rear light bar", "rear light block", "rear pink pixel tail strip",
        "rear diffuser", "rear bumper", "rear lower bumper", "rear bumper bridge",
        "rear taillight", "rear tail light"
    ))


def protected_signature(obj):
    matrix = [[round(float(obj.matrix_world[r][c]), 7) for c in range(4)] for r in range(4)]
    vertices = [[round(float(value), 7) for value in vertex.co] for vertex in obj.data.vertices]
    faces = [list(poly.vertices) for poly in obj.data.polygons]
    materials = [slot.material.name if slot.material else None for slot in obj.material_slots]
    payload = json.dumps(
        {"name": obj.name, "matrix": matrix, "vertices": vertices, "faces": faces, "materials": materials},
        sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


protected_before = {
    obj.name: protected_signature(obj)
    for obj in scene.objects
    if obj.type == "MESH" and protected_rear_detail(obj.name) and not replaceable_rear_detail(obj.name)
}
protected_names = sorted(protected_before)

# Remove only the rear bumper/diffuser/taillight meshes the user unlocked for
# this preview. The rear badge and exhausts remain untouched and checksum-locked.
for obj in list(scene.objects):
    if obj.type == "MESH" and replaceable_rear_detail(obj.name):
        bpy.data.objects.remove(obj, do_unlink=True)

# Remove the voxel body parts from the previous preview before rebuilding them.
generated_prefixes = (
    "01_base_nose_voxel_grid", "02_primary_hood_voxel_grid",
    "03_primary_sides_voxel_grid", "04_primary_cabin_voxel_grid",
    "05_primary_rear_deck_voxel_grid", "06_trim_spoiler_voxel_grid",
    "07_trim_front_wheel_arches_voxel_grid", "08_trim_rear_wheel_arches_voxel_grid",
    "09_detail_side_windows_voxel_grid", "10_primary_rear_bumper_voxel_grid",
    "11_detail_rear_diffuser_voxel_grid", "12_detail_rear_taillights_voxel_grid",
)
for obj in list(scene.objects):
    if obj.type == "MESH" and any(obj.name.startswith(prefix) for prefix in generated_prefixes):
        bpy.data.objects.remove(obj, do_unlink=True)

# Replace the old smooth arch shells with the cube-built arch pass below.
for obj in scene.objects:
    if obj.type == "MESH" and (
        obj.name.startswith("Front fender |") or obj.name.startswith("Rear fender |")
    ):
        obj.hide_render = True
        obj.hide_set(True)

# The starting preview already has the reference width and 1.35-unit wheels.
# Do not scale the inherited wheels or original detail meshes a second time.

# Hide the old smooth hull, hood and cabin loft. Existing colours, lights,
# materials and the rest of the car remain in place.
hidden_prefixes = (
    "Main tapered voxel body",
    "Mid side shoulder",
    "Long hood | sharper descending wedge",
    "Hood centre raised spine",
    "Continuous low fastback canopy",
    "One-piece swept front windscreen",
    "Long sloping fastback side glass",
    "Swept A-pillar",
    "Low B-pillar",
    "Descending C-pillar",
    "Roof neon rail front",
    "Roof neon rail fastback",
    "Flush cyan roof edge",
    "Sloped rear glass",
    "Low profile magenta roof trim",
    "Low profile cyan roof trim",
    "Rear deck",
    "Spoiler support",
    "Rear spoiler blade",
    "Spoiler upper step",
)
for obj in scene.objects:
    if any(obj.name.startswith(prefix) for prefix in hidden_prefixes):
        obj.hide_render = True
        obj.hide_set(True)

# The new five-view references show roof antennas and the blue hexagon motifs
# as separate add-ons. Exclude those from this first body-shape build.
excluded_roof_addons = []
for obj in scene.objects:
    if obj.type != "MESH":
        continue
    normalized = obj.name.lower().replace("_", " ").replace("-", " ")
    name_match = any(token in normalized for token in (
        "antenna", "hexagon", "hexagonal", "roof hex", "roof antenna",
    ))
    world_z = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    fully_above_roof = bool(world_z) and min(v.z for v in world_z) >= 2.52 and max(v.z for v in world_z) > 2.60
    if name_match or fully_above_roof:
        obj.hide_render = True
        obj.hide_set(True)
        excluded_roof_addons.append(obj.name)
print("EXCLUDED ROOF ADD-ONS:", json.dumps(sorted(excluded_roof_addons)))

# Wheel assemblies are inherited from the previous cube preview unchanged.
# Wheel diameter remains 1.35 units; wheel centres and ground datum are preserved.

# Use existing project materials; no colours or lighting are created or changed.
def material_by_name(fragment):
    for material in bpy.data.materials:
        if fragment in material.name:
            return material
    raise RuntimeError("Required existing material not found: " + fragment)

MAT_BLUE = material_by_name("Electric cobalt body")
MAT_BLUE_HI = material_by_name("Bright blue stepped panels")
MAT_GLASS = material_by_name("Smoked blue glass")

def make_collection(name):
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
    return collection

BASE_COLLECTION = make_collection("01_base_voxel_body")
CABIN_COLLECTION = make_collection("02_primary_voxel_cabin")

def add_exposed_voxel_mesh(name, cells, collection, materials, face_material, occlusion_cells=None):
    """Create exposed voxel faces; separate named parts share one occupancy grid."""
    cells = set(cells)
    occlusion = set(occlusion_cells) if occlusion_cells is not None else cells
    vertices = []
    faces = []
    material_indices = []
    vertex_map = {}

    face_specs = (
        ((1,0,0), lambda a,b,c,d: ((a,b,c),(a,d,c),(a,d,d),(a,b,d))),
    )
    # Each face is listed in outward normal winding order.
    def corners(ix, iy, iz, direction):
        h = EDGE * 0.5
        x0, x1 = ix * EDGE - h, ix * EDGE + h
        y0, y1 = iy * EDGE - h, iy * EDGE + h
        z0, z1 = iz * EDGE - h, iz * EDGE + h
        if direction == (1,0,0):
            return ((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1))
        if direction == (-1,0,0):
            return ((x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1))
        if direction == (0,1,0):
            return ((x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1))
        if direction == (0,-1,0):
            return ((x1,y0,z0),(x0,y0,z0),(x0,y0,z1),(x1,y0,z1))
        if direction == (0,0,1):
            return ((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))
        return ((x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0))

    directions = ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
    for cell in sorted(cells):
        ix, iy, iz = cell
        for direction in directions:
            neighbour = (ix + direction[0], iy + direction[1], iz + direction[2])
            if neighbour in occlusion:
                continue
            face_coords = corners(ix, iy, iz, direction)
            face = []
            for co in face_coords:
                key = tuple(round(value, 5) for value in co)
                if key not in vertex_map:
                    vertex_map[key] = len(vertices)
                    vertices.append(co)
                face.append(vertex_map[key])
            faces.append(tuple(face))
            material_indices.append(face_material(cell, direction))

    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(vertices, [], faces)
    for material in materials:
        mesh.materials.append(material)
    mesh.update()
    for polygon, material_index in zip(mesh.polygons, material_indices):
        polygon.material_index = material_index
        polygon.use_smooth = False
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.00001)
    if any(len(face.verts) > 4 for face in bm.faces):
        bmesh.ops.triangulate(bm, faces=[face for face in bm.faces if len(face.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    bevel = obj.modifiers.new("Crisp 0.10-unit voxel edge", "BEVEL")
    bevel.width = 0.006
    bevel.segments = 1
    obj["voxel_edge"] = EDGE
    obj["exposed_voxel_cells"] = len(cells)
    return obj

def interpolate_stations(stations, y):
    ordered = sorted(stations, key=lambda row: row[0])
    if y <= ordered[0][0]:
        return ordered[0][1:]
    if y >= ordered[-1][0]:
        return ordered[-1][1:]
    for a, b in zip(ordered, ordered[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, len(a)))
    return ordered[-1][1:]

# The side-view stations are measured against the 4.90-unit wheelbase. Values
# other than the wheelbase are estimates traced from the uploaded side sheet.
body_stations = [
    (-4.15,1.30,1.12),(-3.70,1.62,1.34),(-3.00,1.84,1.46),
    (-2.35,1.91,1.50),(-1.40,1.91,1.48),(-0.30,1.88,1.48),
    (0.80,1.89,1.50),(1.65,1.91,1.52),(2.40,1.91,1.50),
    (3.15,1.82,1.40),(3.72,1.55,1.25),(4.15,1.05,1.00),
]
body_cells = []
y_indices = range(math.ceil(-4.15 / EDGE), math.floor(4.15 / EDGE) + 1)
x_indices = range(-22, 23)
z_indices = range(math.floor(0.25 / EDGE), math.ceil(1.55 / EDGE) + 1)
for iy in y_indices:
    y = iy * EDGE
    half_width, top_z = interpolate_stations(body_stations, y)
    for iz in z_indices:
        z = iz * EDGE
        if z < 0.25 or z > top_z:
            continue
        height_ratio = max(0.0, min(1.0, z / max(top_z, EDGE)))
        # Front and rear cross-sections are shaped independently from their
        # respective reference views; the side stations still set length/height.
        if y >= 2.65:
            width_profile = 0.82 + 0.18 * min(1.0, height_ratio * 1.55)
        elif y <= -3.00:
            width_profile = 0.88 + 0.12 * min(1.0, height_ratio * 1.45)
        else:
            width_profile = 1.0
        width_limit = half_width * WIDTH_FACTOR * width_profile
        for ix in x_indices:
            x = ix * EDGE
            if abs(x) > width_limit:
                continue
            # Clear the full arch ring from the outer body layers. The stepped
            # voxel arches added below occupy this exact band around each tyre.
            if abs(x) > 1.40 and any(
                ARCH_INNER_RADIUS <= math.hypot(y - centre_y, z - WHEEL_Z) <= 0.975
                for centre_y in WHEEL_CENTRES
            ):
                continue
            body_cells.append((ix,iy,iz))

def body_face_material(cell, direction):
    ix, iy, iz = cell
    if direction == (0,0,1):
        return 1
    if direction in ((1,0,0),(-1,0,0)) and iz >= 11 and (iy + iz) % 5 == 0:
        return 1
    return 0

# Split the continuous main hull into separately named semantic parts.
# Every part is cut from the SAME cell grid and uses the full hull for face
# occlusion, so shared boundaries are clean and the parts remain joined.
body_parts = [
    ("01_base_nose_voxel_grid", lambda y: y >= 2.80),
    ("02_primary_hood_voxel_grid", lambda y: 0.80 <= y < 2.80),
    ("03_primary_sides_voxel_grid", lambda y: -2.60 < y < 0.80),
    ("05_primary_rear_deck_voxel_grid", lambda y: y <= -2.60),
]
body_objects = {}
for part_name, predicate in body_parts:
    part_cells = [cell for cell in body_cells if predicate(cell[1] * EDGE)]
    if not part_cells:
        raise RuntimeError("Voxel body part is empty: " + part_name)
    body_objects[part_name] = add_exposed_voxel_mesh(
        part_name, part_cells, BASE_COLLECTION, [MAT_BLUE, MAT_BLUE_HI],
        body_face_material, occlusion_cells=body_cells
    )
    body_objects[part_name]["part_role"] = part_name.split("_", 2)[-1]
    body_objects[part_name]["grid_edge"] = EDGE

# Actual upper surface stations for the new voxel hood, used by the report.
hood_report_rows = []
for y, half_width, top_z in body_stations:
    if y >= 0.80:
        hood_report_rows.append({
            "y": float(y), "top_z": float(top_z),
            "half_width": float(half_width * WIDTH_FACTOR)
        })
body_objects["02_primary_hood_voxel_grid"]["hood_report_rows"] = json.dumps(hood_report_rows)

# Cube-built stepped wheel arches replace the old smooth front/rear fender shells.
ARCH_OUTER_RADIUS = 0.975
front_arch_cells, rear_arch_cells = set(), set()
for centre_y, target in ((WHEEL_CENTRES[0], front_arch_cells), (WHEEL_CENTRES[1], rear_arch_cells)):
    for iy in range(math.floor((centre_y - ARCH_OUTER_RADIUS) / EDGE),
                    math.ceil((centre_y + ARCH_OUTER_RADIUS) / EDGE) + 1):
        y = iy * EDGE
        for iz in range(math.floor((WHEEL_Z - ARCH_OUTER_RADIUS) / EDGE),
                        math.ceil((WHEEL_Z + ARCH_OUTER_RADIUS) / EDGE) + 1):
            z = iz * EDGE
            radius = math.hypot(y - centre_y, z - WHEEL_Z)
            if ARCH_INNER_RADIUS <= radius <= ARCH_OUTER_RADIUS:
                for sign in (-1, 1):
                    for layer in (17, 18):
                        target.add((sign * layer, iy, iz))

def arch_face_material(cell, direction):
    return 1 if direction == (0,0,1) else 0

front_arch_obj = add_exposed_voxel_mesh(
    "07_trim_front_wheel_arches_voxel_grid", front_arch_cells,
    BASE_COLLECTION, [MAT_BLUE, MAT_BLUE_HI], arch_face_material
)
rear_arch_obj = add_exposed_voxel_mesh(
    "08_trim_rear_wheel_arches_voxel_grid", rear_arch_cells,
    BASE_COLLECTION, [MAT_BLUE, MAT_BLUE_HI], arch_face_material
)
for arch_obj in (front_arch_obj, rear_arch_obj):
    arch_obj["part_role"] = "cube_built_wheel_arch"
    arch_obj["grid_edge"] = EDGE
    arch_obj["inner_radius_units"] = ARCH_INNER_RADIUS
    arch_obj["outer_radius_units"] = ARCH_OUTER_RADIUS


# Cabin stations define a high, broad, block-built fastback roof. Peak roof is
# 2.55 units, excluding all antennas/roof accessories.
cabin_stations = [
    (-2.75,1.42,1.46,1.28,1.10),
    (-2.45,1.42,1.62,1.27,1.08),
    (-2.05,1.42,2.02,1.26,1.05),
    (-1.55,1.42,2.40,1.24,1.02),
    (-1.05,1.42,2.55,1.22,1.00),
    (-0.30,1.42,2.55,1.20,1.00),
    (0.35,1.42,2.52,1.20,1.00),
    (0.68,1.42,2.40,1.21,1.01),
    (1.10,1.42,1.95,1.23,1.04),
    (1.60,1.42,1.57,1.25,1.08),
]
cabin_cells = []
for iy in range(math.ceil(-2.75 / EDGE), math.floor(1.60 / EDGE) + 1):
    y = iy * EDGE
    base_z, roof_z, base_half, roof_half = interpolate_stations(cabin_stations, y)
    for iz in range(math.floor(base_z / EDGE), math.floor(roof_z / EDGE) + 1):
        z = iz * EDGE
        if not base_z <= z <= roof_z:
            continue
        t = max(0.0, min(1.0, (z - base_z) / max(0.001, roof_z - base_z)))
        half_width = (base_half + (roof_half - base_half) * t) * WIDTH_FACTOR
        for ix in range(-15, 16):
            x = ix * EDGE
            if abs(x) <= half_width:
                cabin_cells.append((ix,iy,iz))

window_polygon = [
    (1.40,1.60),(0.68,2.35),(0.42,2.43),(-0.98,2.43),
    (-1.58,2.27),(-2.36,1.72),(-1.92,1.68),(-1.10,1.72),
    (-0.12,1.72),(0.65,1.68)
]
def point_in_polygon(point, polygon):
    x, y = point
    inside = False
    j = len(polygon) - 1
    for i in range(len(polygon)):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        crossing = ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi
        )
        if crossing:
            inside = not inside
        j = i
    return inside

def cabin_face_material(cell, direction):
    ix, iy, iz = cell
    y, z = iy * EDGE, iz * EDGE
    if direction in ((1,0,0),(-1,0,0)) and point_in_polygon((y,z), window_polygon):
        return 2
    if direction == (0,0,1):
        return 1
    if direction in ((1,0,0),(-1,0,0)) and (iy - iz) % 7 == 0:
        return 1
    return 0

cabin_obj = add_exposed_voxel_mesh(
    "04_primary_cabin_voxel_grid",
    cabin_cells, CABIN_COLLECTION, [MAT_BLUE, MAT_BLUE_HI, MAT_GLASS],
    cabin_face_material
)
cabin_obj["part_role"] = "cabin"
cabin_obj["grid_edge"] = EDGE
cabin_report_rows = []
for y, base_z, roof_z, base_half, roof_half in cabin_stations:
    base_half *= WIDTH_FACTOR
    roof_half *= WIDTH_FACTOR
    cabin_report_rows.append({
        "y": float(y),
        "base_half_width": float(base_half),
        "shoulder_half_width": float((base_half + roof_half) * 0.5),
        "roof_half_width": float(roof_half),
        "ratio": float(roof_half / base_half),
        "base_z": float(base_z),
        "shoulder_z": float((base_z + roof_z) * 0.5),
        "roof_z": float(roof_z),
    })
cabin_obj["cabin_report_rows"] = json.dumps(cabin_report_rows)

# Add distinct stepped glass panes just outside the cabin side faces so the
# windows remain readable at straight-on orthographic scale.
window_cells = set()
for iy in range(math.floor(-2.36 / EDGE), math.ceil(1.40 / EDGE) + 1):
    y = iy * EDGE
    base_z, roof_z, base_half, roof_half = interpolate_stations(cabin_stations, y)
    for iz in range(math.floor(1.68 / EDGE), math.ceil(2.44 / EDGE) + 1):
        z = iz * EDGE
        if not point_in_polygon((y, z), window_polygon):
            continue
        if not base_z <= z <= roof_z:
            continue
        t = max(0.0, min(1.0, (z - base_z) / max(0.001, roof_z - base_z)))
        side_half = (base_half + (roof_half - base_half) * t) * WIDTH_FACTOR
        side_ix = max(1, int(round(side_half / EDGE)))
        window_cells.add((side_ix + 1, iy, iz))
        window_cells.add((-(side_ix + 1), iy, iz))
window_obj = add_exposed_voxel_mesh(
    "09_detail_side_windows_voxel_grid", window_cells,
    CABIN_COLLECTION, [MAT_GLASS], lambda cell, direction: 0
)
window_obj["part_role"] = "side_windows"
window_obj["grid_edge"] = EDGE


# Replace the previous smooth spoiler with a block-built wing on the same grid.
spoiler_cells = set()
for ix in range(-17, 18):
    for iy in range(-37, -33):
        for iz in (19, 20):
            spoiler_cells.add((ix, iy, iz))
for sign in (-1, 1):
    support_x = range(13, 16) if sign > 0 else range(-15, -12)
    for ix in support_x:
        for iy in range(-37, -34):
            for iz in range(16, 19):
                spoiler_cells.add((ix, iy, iz))
spoiler_obj = add_exposed_voxel_mesh(
    "06_trim_spoiler_voxel_grid",
    spoiler_cells, BASE_COLLECTION, [MAT_BLUE, MAT_BLUE_HI],
    lambda cell, direction: 1 if direction == (0,0,1) else 0
)
spoiler_obj["part_role"] = "spoiler"
spoiler_obj["grid_edge"] = EDGE

# Rebuild the rear bumper, diffuser and taillight housings as simple voxel parts.
# Their final colour work and individual light pixels are intentionally deferred.
rear_bumper_cells = set()
for iz in range(4, 10):
    half = 17 if iz >= 7 else 15
    for ix in range(-half, half + 1):
        rear_bumper_cells.add((ix, -42, iz))
rear_bumper_obj = add_exposed_voxel_mesh(
    "10_primary_rear_bumper_voxel_grid", rear_bumper_cells,
    BASE_COLLECTION, [MAT_BLUE, MAT_BLUE_HI],
    lambda cell, direction: 1 if direction == (0,0,1) else 0
)
rear_bumper_obj["part_role"] = "rear_bumper"
rear_bumper_obj["grid_edge"] = EDGE

rear_diffuser_cells = set()
for ix in range(-11, 12):
    for iz in range(1, 5):
        rear_diffuser_cells.add((ix, -43, iz))
for ix in (-9, -5, 0, 5, 9):
    for iz in range(1, 6):
        rear_diffuser_cells.add((ix, -44, iz))
rear_diffuser_obj = add_exposed_voxel_mesh(
    "11_detail_rear_diffuser_voxel_grid", rear_diffuser_cells,
    BASE_COLLECTION, [MAT_GLASS, MAT_BLUE_HI],
    lambda cell, direction: 1 if direction == (0,0,1) else 0
)
rear_diffuser_obj["part_role"] = "rear_diffuser"
rear_diffuser_obj["grid_edge"] = EDGE

rear_taillight_cells = set()
for start_x in (-16, 9):
    for ix in range(start_x, start_x + 7):
        for iz in range(7, 10):
            rear_taillight_cells.add((ix, -43, iz))
rear_taillight_obj = add_exposed_voxel_mesh(
    "12_detail_rear_taillights_voxel_grid", rear_taillight_cells,
    BASE_COLLECTION, [MAT_GLASS, MAT_BLUE_HI],
    lambda cell, direction: 1 if direction == (0,0,1) else 0
)
rear_taillight_obj["part_role"] = "rear_taillight_housings"
rear_taillight_obj["grid_edge"] = EDGE


# Render the four reference views with orthographic cameras and the
# inherited studio lights/materials. Ground datum is Z=0.
scene = bpy.context.scene
render_mode = os.environ.get("ISSUE16_RENDER_MODE", "draft").strip().lower()
if render_mode not in {"draft", "final"}:
    raise RuntimeError("ISSUE16_RENDER_MODE must be 'draft' or 'final'")
render_size = (2000, 1440) if render_mode == "final" else (1280, 922)
scene.render.resolution_x, scene.render.resolution_y = render_size
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

def make_view_camera(name, location, target, scale):
    data = bpy.data.cameras.new(name + " data")
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    data.type = "ORTHO"
    data.ortho_scale = scale
    return obj

views = [
    ("side", (-13.0, 0.0, 1.25), (0.0, 0.0, 1.25), 10.8),
    ("opposite-side", (13.0, 0.0, 1.25), (0.0, 0.0, 1.25), 10.8),
    ("front", (0.0, 13.0, 1.25), (0.0, 0.0, 1.25), 6.7),
    ("rear", (0.0, -13.0, 1.25), (0.0, 0.0, 1.25), 6.7),
    ("top", (0.0, 0.0, 13.0), (0.0, 0.0, 0.0), 13.2),
]
view_cameras = {}
camera_rows = []
def projected_crop(cam, bounds):
    coords = []
    for x in bounds["x"]:
        for y in bounds["y"]:
            for z in bounds["z"]:
                q = world_to_camera_view(scene, cam, Vector((x, y, z)))
                coords.append((q.x * render_size[0], (1.0 - q.y) * render_size[1]))
    pad = 24
    x0 = max(0, int(math.floor(min(p[0] for p in coords) - pad)))
    y0 = max(0, int(math.floor(min(p[1] for p in coords) - pad)))
    x1 = min(render_size[0], int(math.ceil(max(p[0] for p in coords) + pad)))
    y1 = min(render_size[1], int(math.ceil(max(p[1] for p in coords) + pad)))
    if x1 <= x0 or y1 <= y0:
        raise RuntimeError("Invalid projected content crop.")
    return [x0, y0, x1, y1]

crop_bounds = {
    "side": {"x": [-2.3, 2.3], "y": [-4.65, 4.65], "z": [0.0, 2.55]},
    "opposite-side": {"x": [-2.3, 2.3], "y": [-4.65, 4.65], "z": [0.0, 2.55]},
    "front": {"x": [-2.35, 2.35], "y": [3.25, 4.65], "z": [0.0, 2.55]},
    "rear": {"x": [-2.35, 2.35], "y": [-4.65, -3.05], "z": [0.0, 2.25]},
    "top": {"x": [-2.35, 2.35], "y": [-4.65, 4.65], "z": [0.0, 2.35]},
}
for name, location, target, scale in views:
    cam = make_view_camera("Issue16 " + name + " orthographic", location, target, scale)
    view_cameras[name] = cam
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    row = {
        "name": name, "camera": list(location), "target": list(target),
        "ortho_scale": scale, "resolution": list(render_size),
        "content_crop": projected_crop(cam, crop_bounds[name]),
    }
    if name == "top":
        nose = world_to_camera_view(scene, cam, Vector((0.0, 4.35, 0.42)))
        wing = world_to_camera_view(scene, cam, Vector((0.0, -3.55, 2.02)))
        h = render_size[1]
        nose_native = (1.0 - nose.y) * h
        wing_native = (1.0 - wing.y) * h
        rotation = 180 if nose_native < wing_native else 0
        nose_final = h - 1 - nose_native if rotation == 180 else nose_native
        wing_final = h - 1 - wing_native if rotation == 180 else wing_native
        verified = nose_final > wing_final
        if not verified:
            raise RuntimeError("TOP nose/rear-wing pixel anchor check failed.")
        row.update({
            "comparison_rotation_degrees": rotation,
            "native_nose_pixel_y": nose_native,
            "native_rear_wing_pixel_y": wing_native,
            "comparison_nose_pixel_y": nose_final,
            "comparison_rear_wing_pixel_y": wing_final,
            "verified_nose_below_wing": verified,
        })
        print(
            f"TOP orientation: native nose={nose_native:.1f}, rear wing={wing_native:.1f}; "
            f"comparison rotation={rotation}; final nose below wing verified."
        )
    camera_rows.append(row)

with open(os.path.join(OUT, "camera_orientation.json"), "w", encoding="utf-8") as handle:
    json.dump(camera_rows, handle, indent=2)

# Confirm that all protected rear components stayed exactly as loaded.
protected_after = {
    obj.name: protected_signature(obj)
    for obj in scene.objects
    if obj.type == "MESH" and protected_rear_detail(obj.name) and not replaceable_rear_detail(obj.name)
}
if protected_after != protected_before:
    changed = sorted(set(protected_before) ^ set(protected_after) |
                     {name for name in set(protected_before) & set(protected_after)
                      if protected_before[name] != protected_after[name]})
    raise RuntimeError("Retained rear badge/exhaust geometry changed unexpectedly: " + ", ".join(changed))
print("RETAINED REAR BADGE/EXHAUST PARTS UNCHANGED:", ", ".join(protected_names))

# Save exact geometry measurements for the existing workflow summary.
sys.path.insert(0, os.path.abspath("tools"))
from issue16_geometry_report import report_scene
geometry = report_scene("AFTER", os.path.join(OUT, "geometry_report_AFTER.json"))
state_summary = {
    "status": "draft",
    "grid_edge_units": EDGE,
    "wheel_diameter_units": TYRE_RADIUS * 2.0,
    "wheelbase_units": WHEEL_BASE,
    "body_cell_count": len(body_cells),
    "cabin_cell_count": len(cabin_cells),
    "spoiler_cell_count": len(spoiler_cells),
    "named_voxel_parts": {
        name: int(obj.get("exposed_voxel_cells", 0))
        for name, obj in body_objects.items()
    },
    "cabin_part": int(cabin_obj.get("exposed_voxel_cells", 0)),
    "spoiler_part": int(spoiler_obj.get("exposed_voxel_cells", 0)),
    "overall": geometry["overall"],
    "symmetry": geometry["symmetry"],
    "tyre_arch_checks": geometry["tyre_arch_checks"],
    "rear_preview_rebuilt": True,
    "rear_bumper_cell_count": len(rear_bumper_cells),
    "rear_diffuser_cell_count": len(rear_diffuser_cells),
    "rear_taillight_cell_count": len(rear_taillight_cells),
    "cube_arch_cell_count": len(front_arch_cells) + len(rear_arch_cells),
    "cube_arch_inner_radius_units": ARCH_INNER_RADIUS,
    "cube_arch_outer_radius_units": ARCH_OUTER_RADIUS,
    "retained_rear_badge_exhaust_unchanged": True,
    "retained_rear_parts": protected_names,
    "excluded_roof_addons": sorted(excluded_roof_addons),
    "reference_shape_inputs": ["car_left.png", "car_right.png", "car_front.png", "car_rear.png", "car_top.png"],
    "reference_roles": {"side_views": "length_and_height", "front_rear": "body_width", "top": "plan_shape_cross_check"},
}
with open(os.path.join(OUT, "state_summary.json"), "w", encoding="utf-8") as handle:
    json.dump(state_summary, handle, separators=(",", ":"))
print("STATE_SUMMARY:", json.dumps(state_summary, separators=(",", ":")))

# Keep the expected artifact name for the existing preview-GLB export step.
scene.camera = view_cameras["side"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "issue-16-blue-purple-voxel-car.blend"))
print("ISSUE 16 WHOLE-CAR CUBE REBUILD COMPLETE")
print(f"Grid edge: {EDGE:.2f}; wheel diameter: {TYRE_RADIUS * 2.0:.2f}; wheelbase: {WHEEL_BASE:.2f}")
print("Named voxel parts: nose, hood, sides, cabin, rear deck, spoiler, wheel arches, rear bumper, diffuser and taillight housings.")
