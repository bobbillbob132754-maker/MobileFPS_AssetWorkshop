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
    for obj in scene.objects if obj.type == "MESH" and protected_rear_detail(obj.name)
}
protected_names = sorted(protected_before)

# The new sheet gives a slightly narrower front view than the previous saved
# model. Compress all unlocked mesh geometry across X only; leave the floor and
# the protected rear lamps/diffuser/exhaust geometry untouched.
for obj in list(scene.objects):
    if obj.type != "MESH" or obj.name == "Ground" or protected_rear_detail(obj.name):
        continue
    source_mesh = obj.data
    obj.data = source_mesh.copy()
    matrix = obj.matrix_world.copy()
    inverse = matrix.inverted()
    for vertex in obj.data.vertices:
        world = matrix @ vertex.co
        world.x *= WIDTH_FACTOR
        vertex.co = inverse @ world
    obj.data.update()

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

# Reduce each tyre to the reference-sheet wheel diameter while preserving the
# existing wheel materials and hub design.
tyre_factor = TYRE_RADIUS / OLD_TYRE_RADIUS
rim_factor = 0.44 / 0.48
torus_factor = 0.36 / 0.405
for obj in scene.objects:
    name = obj.name
    if obj.type != "MESH":
        continue
    if name.startswith("Four tread tyre"):
        for vertex in obj.data.vertices:
            vertex.co.x *= tyre_factor
            vertex.co.y *= tyre_factor
        obj.location.z += WHEEL_Z - OLD_WHEEL_Z
        obj.data.update()
    elif name.startswith("Alloy wheel face"):
        for vertex in obj.data.vertices:
            vertex.co.x *= rim_factor
            vertex.co.y *= rim_factor
        obj.location.z += WHEEL_Z - OLD_WHEEL_Z
        obj.data.update()
    elif name.startswith("Violet illuminated rim ring"):
        for vertex in obj.data.vertices:
            vertex.co.x *= torus_factor
            vertex.co.y *= torus_factor
        obj.location.z += WHEEL_Z - OLD_WHEEL_Z
        obj.data.update()
    elif name.startswith("Wheel hub"):
        for vertex in obj.data.vertices:
            vertex.co.x *= 0.90
            vertex.co.y *= 0.90
        obj.location.z += WHEEL_Z - OLD_WHEEL_Z
        obj.data.update()
    elif name.startswith("Wheel spoke"):
        # Spokes are separate cube meshes; bring their centres and sizes inward
        # toward the new tyre centre without changing their colour.
        nearest = min(WHEEL_CENTRES, key=lambda y: abs(obj.location.y - y))
        obj.location.y = nearest + (obj.location.y - nearest) * tyre_factor
        obj.location.z = WHEEL_Z + (obj.location.z - OLD_WHEEL_Z) * tyre_factor
        for vertex in obj.data.vertices:
            vertex.co.y *= tyre_factor
            vertex.co.z *= tyre_factor
        obj.data.update()

# Shrink only the inner arch contour to leave a 0.10-unit clearance over the
# 1.35-unit tyre. Outer fender faces and coloured markers remain unchanged.
for obj in scene.objects:
    if obj.type != "MESH" or not (
        obj.name.startswith("Front fender | angular wheel arch")
        or obj.name.startswith("Rear fender | angular wheel arch")
    ):
        continue
    centre_y = WHEEL_CENTRES[0] if obj.name.startswith("Front") else WHEEL_CENTRES[1]
    outer_count = int(obj.get("report_outer_count", 0))
    per_layer = len(obj.data.vertices) // 2
    if outer_count <= 0 or per_layer <= outer_count:
        continue
    matrix = obj.matrix_world.copy()
    inverse = matrix.inverted()
    for index, vertex in enumerate(obj.data.vertices):
        profile_index = index % per_layer
        if profile_index < outer_count:
            continue
        world = matrix @ vertex.co
        world.y = centre_y + (world.y - centre_y) * (ARCH_INNER_RADIUS / 0.83)
        world.z = WHEEL_Z + (world.z - OLD_WHEEL_Z) * (ARCH_INNER_RADIUS / 0.83)
        vertex.co = inverse @ world
    obj.data.update()

# Move the existing studio ground surface to Z=0 so the smaller tyres sit on it.
ground = bpy.data.objects.get("Ground")
if ground:
    ground.location.z += 0.12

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
    for ix in x_indices:
        x = ix * EDGE
        if abs(x) > half_width * WIDTH_FACTOR:
            continue
        for iz in z_indices:
            z = iz * EDGE
            if z < 0.25 or z > top_z:
                continue
            # Open the wheel wells through the outer side walls. The fender
            # inner edge is set at radius .775 around each .675-high tyre.
            if abs(x) > 1.40:
                if any((y - centre_y) ** 2 + (z - WHEEL_Z) ** 2 < ARCH_INNER_RADIUS ** 2
                       for centre_y in WHEEL_CENTRES):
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
            for iz in range(14, 19):
                spoiler_cells.add((ix, iy, iz))
spoiler_obj = add_exposed_voxel_mesh(
    "06_trim_spoiler_voxel_grid",
    spoiler_cells, BASE_COLLECTION, [MAT_BLUE, MAT_BLUE_HI],
    lambda cell, direction: 1 if direction == (0,0,1) else 0
)
spoiler_obj["part_role"] = "spoiler"
spoiler_obj["grid_edge"] = EDGE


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
    ("front", (0.0, 13.0, 4.3), (0.0, 0.0, 1.25), 6.7),
    ("rear", (0.0, -13.0, 4.3), (0.0, 0.0, 1.25), 6.7),
    ("top", (0.0, 0.0, 13.0), (0.0, 0.0, 0.0), 10.8),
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
    for obj in scene.objects if obj.type == "MESH" and protected_rear_detail(obj.name)
}
if protected_after != protected_before:
    changed = sorted(set(protected_before) ^ set(protected_after) |
                     {name for name in set(protected_before) & set(protected_after)
                      if protected_before[name] != protected_after[name]})
    raise RuntimeError("Protected rear geometry changed unexpectedly: " + ", ".join(changed))
print("PROTECTED REAR PARTS UNCHANGED:", ", ".join(protected_names))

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
    "protected_rear_unchanged": True,
    "protected_rear_parts": protected_names,
}
with open(os.path.join(OUT, "state_summary.json"), "w", encoding="utf-8") as handle:
    json.dump(state_summary, handle, separators=(",", ":"))
print("STATE_SUMMARY:", json.dumps(state_summary, separators=(",", ":")))

# Keep the expected artifact name for the existing preview-GLB export step.
scene.camera = view_cameras["side"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "issue-16-blue-purple-voxel-car.blend"))
print("ISSUE 16 WHOLE-CAR CUBE REBUILD COMPLETE")
print(f"Grid edge: {EDGE:.2f}; wheel diameter: {TYRE_RADIUS * 2.0:.2f}; wheelbase: {WHEEL_BASE:.2f}")
print("Named voxel parts: nose, hood, sides, cabin, rear deck and spoiler.")
