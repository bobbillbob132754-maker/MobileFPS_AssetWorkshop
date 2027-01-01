#!/usr/bin/env python3
"""Project Issue 16 reference pixels onto voxel faces and set Y-varying depth.

This is a preview-only post-build pass. Side/front/rear/top faces sample their
matching area in the supplied reference sheet. The side-view wheelbase sets
the pixel scale; side geometry remains the height/roof authority, while the
top-view silhouette supplies a smooth per-Y width ratio.
"""
import bpy
import json
import math
import os
import sys
import time
from array import array
from mathutils import Vector

EDGE = 0.10
WHEEL_BASE = 4.90
WHEEL_Z = 0.675
FRONT_WHEEL_Y = 2.35
REAR_WHEEL_Y = -2.55
Y_FRONT = 4.46
Y_REAR = -4.46
REF_SHA = "55b887d16dab87c883560f6910ce31bc7a8ffd31"
RUN_STARTED = time.perf_counter()

def phase(label):
    print("TIMING %s %.2fs" % (label, time.perf_counter() - RUN_STARTED), flush=True)

def parse_args():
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

ARGS = parse_args()
OUT = os.path.abspath("build-output")
BLEND_PATH = os.path.join(OUT, "issue-16-blue-purple-voxel-car.blend")
REF_PATH = ARGS.get("reference")
if not REF_PATH or not os.path.isfile(REF_PATH):
    raise RuntimeError("Reference PNG path was not supplied or does not exist.")
if not os.path.isfile(BLEND_PATH):
    raise RuntimeError("The whole-car Blender baseline scene is missing.")

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
scene = bpy.context.scene
ref = bpy.data.images.load(os.path.abspath(REF_PATH), check_existing=False)
if tuple(ref.size) != (2576, 1449):
    raise RuntimeError("Unexpected reference size: " + str(tuple(ref.size)))
width, height = int(ref.size[0]), int(ref.size[1])
# Copy Blender's RNA pixel buffer once. Repeated per-pixel RNA reads were the
# main avoidable cost in the previous run.
pixels = array("f", [0.0]) * (width * height * 4)
ref.pixels.foreach_get(pixels)
phase("reference pixels copied to memory")

def rgb_at(x, y):
    x = max(0, min(width - 1, int(round(x))))
    y = max(0, min(height - 1, int(round(y))))
    # Blender image pixel arrays are bottom-up; source coordinates are top-down.
    idx = ((height - 1 - y) * width + x) * 4
    return (float(pixels[idx]), float(pixels[idx + 1]), float(pixels[idx + 2]))

def purple_wheel_center(box):
    x0, y0, x1, y1 = box
    xs, ys = [], []
    for py in range(y0, y1, 2):
        for px in range(x0, x1, 2):
            r, g, b = rgb_at(px, py)
            if r > 0.25 and b > 0.28 and g < 0.34 and r > g * 1.35 and b > g * 1.35:
                xs.append(px)
                ys.append(py)
    if len(xs) < 25:
        return None
    bounds = (min(xs), min(ys), max(xs), max(ys))
    bw, bh = bounds[2] - bounds[0], bounds[3] - bounds[1]
    if not (45 <= bw <= 170 and 45 <= bh <= 170):
        return None
    return ((bounds[0] + bounds[2]) * 0.5, (bounds[1] + bounds[3]) * 0.5)

# Wheel centres are measured from the left-side image; their known model
# separation (4.90 units) sets the projection scale for all four views.
front_wheel_px = purple_wheel_center((620, 1025, 805, 1180))
rear_wheel_px = purple_wheel_center((1000, 1025, 1190, 1180))
wheel_centres_detected = bool(front_wheel_px and rear_wheel_px)
if not wheel_centres_detected:
    # Fallback coordinates are explicitly recorded as estimated, not exact.
    front_wheel_px = (700.0, 1100.0)
    rear_wheel_px = (1105.0, 1100.0)
wheelbase_pixels = abs(rear_wheel_px[0] - front_wheel_px[0])
if wheelbase_pixels < 250:
    raise RuntimeError("Could not establish a usable reference wheelbase scale.")
PX_PER_UNIT = wheelbase_pixels / WHEEL_BASE
SIDE_GROUND_PX = (front_wheel_px[1] + rear_wheel_px[1]) * 0.5 + WHEEL_Z * PX_PER_UNIT

# The top reference is a depth guide. Its car body occupies the central
# horizontal run; the pale grid is excluded by a brightness/chroma mask.
TOP_X0, TOP_X1 = 920, 1650
TOP_CENTRE_V = 445
TOP_V0, TOP_V1 = 275, 615

def is_car_pixel(r, g, b):
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    chroma = max(r, g, b) - min(r, g, b)
    return lum < 0.70 or (chroma > 0.17 and lum < 0.92)

def raw_top_half_width(y):
    u = TOP_X0 + (Y_FRONT - y) / (Y_FRONT - Y_REAR) * (TOP_X1 - TOP_X0)
    ix = int(round(u))
    ys = []
    for py in range(TOP_V0, TOP_V1):
        r, g, b = rgb_at(ix, py)
        if is_car_pixel(r, g, b):
            ys.append(py)
    if len(ys) < 12:
        return None
    centre = (min(ys) + max(ys)) * 0.5
    half_pixels = (max(ys) - min(ys)) * 0.5
    # Reject text/grid artefacts and keep the top-view profile within the
    # known front-view width envelope.
    if half_pixels < 12 or half_pixels > 205:
        return None
    return (centre, half_pixels / PX_PER_UNIT)

PROFILE = []
for step in range(90):
    y = Y_REAR + step * 0.10
    found = raw_top_half_width(y)
    PROFILE.append([round(y, 3), float(found[1]) if found else None])

valid = [row[1] for row in PROFILE if row[1] is not None]
if len(valid) < 45:
    raise RuntimeError("Top-view depth outline was not readable enough to use.")
max_top_half = max(valid)
for i, row in enumerate(PROFILE):
    if row[1] is None:
        nearest = min(
            (candidate for candidate in PROFILE if candidate[1] is not None),
            key=lambda candidate: abs(candidate[0] - row[0])
        )
        row[1] = nearest[1]
# Smooth only the depth profile, not the side silhouette.
raw_values = [max(0.45, min(2.10, row[1])) for row in PROFILE]
smoothed = []
for i, value in enumerate(raw_values):
    window = sorted(raw_values[max(0, i - 2):min(len(raw_values), i + 3)])
    smoothed.append(window[len(window) // 2])
PROFILE = [[row[0], smoothed[i]] for i, row in enumerate(PROFILE)]
max_top_half = max(smoothed)
phase("top depth profile measured")

def top_half_width_at(y):
    pos = max(0.0, min(len(PROFILE) - 1.0, (y - Y_REAR) / 0.10))
    lo = int(math.floor(pos))
    hi = min(len(PROFILE) - 1, lo + 1)
    t = pos - lo
    return PROFILE[lo][1] * (1.0 - t) + PROFILE[hi][1] * t

def depth_ratio_at(y):
    # Preserve the source's maximum width while taking nose/tail depth changes
    # from the top silhouette. The side outline continues to set all Z heights.
    return max(0.55, min(1.0, top_half_width_at(y) / max_top_half))

def vertex_group(objects, multiplier):
    # One multiplier per Y slice keeps each slice coherent across named pieces.
    maxima = {}
    for obj in objects:
        for vert in obj.data.vertices:
            y = round(float(vert.co.y), 4)
            maxima[y] = max(maxima.get(y, 0.0), abs(float(vert.co.x)))
    if not maxima:
        return 0
    changed = 0
    for obj in objects:
        for vert in obj.data.vertices:
            y = round(float(vert.co.y), 4)
            factor = multiplier(y, maxima[y])
            vert.co.x *= factor
            changed += 1
        obj.data.update()
    return changed

voxel_objects = [
    obj for obj in scene.objects
    if obj.type == "MESH" and "voxel_grid" in obj.name
]
if not voxel_objects:
    raise RuntimeError("No named voxel-grid meshes were found in the baseline scene.")

body_objects = [
    obj for obj in voxel_objects
    if obj.name.startswith(("01_", "02_", "03_", "05_"))
]
cabin_objects = [
    obj for obj in voxel_objects
    if obj.name.startswith(("04_", "09_"))
]
body_vertices_changed = vertex_group(
    body_objects,
    lambda y, old_half: depth_ratio_at(y) * max_top_half / max(old_half, 0.001)
)
cabin_vertices_changed = vertex_group(
    cabin_objects,
    lambda y, old_half: depth_ratio_at(y)
)

# Orthographic reference projection: front/rear use their own view direction;
# each side face samples the matching left/right half of the sheet; top faces
# use the TOP projection. The side wheelbase provides one common ruler.
def sample_face_colour(center, normal):
    x, y, z = float(center.x), float(center.y), float(center.z)
    nx, ny, nz = abs(normal.x), abs(normal.y), abs(normal.z)
    if nx >= ny and nx >= nz:
        u_left = front_wheel_px[0] + (FRONT_WHEEL_Y - y) * PX_PER_UNIT
        if normal.x < 0:
            u = u_left
        else:
            u = 500 + 1280 - u_left
        v = SIDE_GROUND_PX - z * PX_PER_UNIT
        view = "side"
    elif ny >= nx and ny >= nz:
        v = SIDE_GROUND_PX - z * PX_PER_UNIT
        if normal.y > 0:
            u = 255 - x * PX_PER_UNIT
            view = "front"
        else:
            u = 2337 + x * PX_PER_UNIT
            view = "rear"
    elif normal.z > 0:
        u = TOP_X0 + (Y_FRONT - y) / (Y_FRONT - Y_REAR) * (TOP_X1 - TOP_X0)
        v = TOP_CENTRE_V - x * PX_PER_UNIT
        view = "top"
    else:
        u_left = front_wheel_px[0] + (FRONT_WHEEL_Y - y) * PX_PER_UNIT
        u = u_left if normal.x <= 0 else 500 + 1280 - u_left
        v = SIDE_GROUND_PX - max(z, 0.20) * PX_PER_UNIT
        view = "side"
    rgb = rgb_at(u, v)
    key = tuple(max(0, min(31, int(round(channel * 31)))) for channel in rgb)
    return key, view

face_keys = {}
view_counts = {"side": 0, "front": 0, "rear": 0, "top": 0}
for obj in voxel_objects:
    polygons = obj.data.polygons
    polygon_count = len(polygons)
    centers = array("f", [0.0]) * (polygon_count * 3)
    normals = array("f", [0.0]) * (polygon_count * 3)
    # Bulk-read face centres and normals instead of fetching two RNA values
    # separately for every polygon.
    polygons.foreach_get("center", centers)
    polygons.foreach_get("normal", normals)
    world = obj.matrix_world
    normal_matrix = world.to_3x3()
    rows = []
    for index in range(polygon_count):
        offset = index * 3
        center = world @ Vector((centers[offset], centers[offset + 1], centers[offset + 2]))
        normal = (normal_matrix @ Vector((normals[offset], normals[offset + 1], normals[offset + 2]))).normalized()
        key, view = sample_face_colour(center, normal)
        rows.append(key)
        view_counts[view] += 1
    face_keys[obj.name] = rows
phase("face colours sampled")

# Cache reference materials by palette key once for the entire scene.
material_cache = {
    mat.name: mat for mat in bpy.data.materials
    if mat.name.startswith("REF_PIXEL_")
}

def get_reference_material(key):
    name = "REF_PIXEL_" + "".join("%02X" % int(v * 255 / 31) for v in key)
    mat = material_cache.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (key[0] / 31.0, key[1] / 31.0, key[2] / 31.0, 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (key[0] / 31.0, key[1] / 31.0, key[2] / 31.0, 1.0)
    emission.inputs["Strength"].default_value = 1.0
    mat.node_tree.links.new(emission.outputs["Emission"], out.inputs["Surface"])
    material_cache[name] = mat
    return mat

palette_count = 0
for obj in voxel_objects:
    keys = face_keys[obj.name]
    unique_keys = sorted(set(keys))
    for i in range(len(obj.data.materials) - 1, -1, -1):
        obj.data.materials.pop(index=i)
    for key in unique_keys:
        obj.data.materials.append(get_reference_material(key))
    local = {key: index for index, key in enumerate(unique_keys)}
    # Bulk-write face attributes instead of crossing the Blender Python API
    # once per polygon.
    indices = array("i", (local[key] for key in keys))
    obj.data.polygons.foreach_set("material_index", indices)
    obj.data.polygons.foreach_set("use_smooth", array("b", [0]) * len(keys))
    palette_count = max(palette_count, len(unique_keys))
phase("shared materials assigned")

# Flatten every remaining vehicle material too. Their existing colour is
# retained; all surfaces now use emission rather than studio-light shading.
reference_material_names = {
    slot.name for obj in voxel_objects for slot in obj.data.materials if slot
}
for mat in bpy.data.materials:
    if mat.name in reference_material_names:
        continue
    colour = tuple(float(v) for v in mat.diffuse_color)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (colour[0], colour[1], colour[2], 1.0)
    emission.inputs["Strength"].default_value = 1.0
    mat.node_tree.links.new(emission.outputs["Emission"], out.inputs["Surface"])

scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0

def camera_named(fragment):
    for obj in scene.objects:
        if obj.type == "CAMERA" and fragment in obj.name.lower():
            return obj
    raise RuntimeError("Missing saved orthographic camera: " + fragment)

cameras = {
    "side": camera_named("side orthographic"),
    "front": camera_named("front orthographic"),
    "rear": camera_named("rear orthographic"),
    "top": camera_named("top orthographic"),
}
angled_data = bpy.data.cameras.new("Issue16 reference projection angled data")
angled = bpy.data.objects.new("Issue16 reference projection angled camera", angled_data)
scene.collection.objects.link(angled)
angled.location = Vector((-10.0, -10.0, 6.2))
target = Vector((0.0, 0.0, 1.20))
angled.rotation_euler = (target - angled.location).to_track_quat("-Z", "Y").to_euler()
angled_data.type = "ORTHO"
angled_data.ortho_scale = 12.0
cameras["angled"] = angled

scene.render.resolution_x = 1280
scene.render.resolution_y = 922
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False

for name, camera in cameras.items():
    scene.camera = camera
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    phase("rendered " + name)

# Preserve the prior orientation check and record the angled camera as context.
orientation_path = os.path.join(OUT, "camera_orientation.json")
try:
    with open(orientation_path, "r", encoding="utf-8") as handle:
        orientation = json.load(handle)
except (OSError, ValueError):
    orientation = []
orientation = [row for row in orientation if row.get("name") != "angled"]
orientation.append({
    "name": "angled",
    "camera": [float(v) for v in angled.location],
    "target": [float(v) for v in target],
    "ortho_scale": float(angled_data.ortho_scale),
    "resolution": [1280, 922],
    "comparison_rotation_degrees": 0,
})
with open(orientation_path, "w", encoding="utf-8") as handle:
    json.dump(orientation, handle, separators=(",", ":"))

summary_path = os.path.join(OUT, "state_summary.json")
bbox = []
for obj in scene.objects:
    if obj.type != "MESH" or obj.name.startswith("Camera"):
        continue
    for vert in obj.data.vertices:
        bbox.append(obj.matrix_world @ vert.co)
if not bbox:
    raise RuntimeError("No mesh vertices available for the experiment summary.")
min_x = min(v.x for v in bbox)
max_x = max(v.x for v in bbox)
min_y = min(v.y for v in bbox)
max_y = max(v.y for v in bbox)
min_z = min(v.z for v in bbox)
max_z = max(v.z for v in bbox)
summary = {
    "grid_edge_units": EDGE,
    "wheel_diameter_units": 1.35,
    "wheelbase_units": WHEEL_BASE,
    "bounds": {
        "length_y": round(max_y - min_y, 4),
        "width_x": round(max_x - min_x, 4),
        "height_z": round(max_z - min_z, 4)
    },
    "reference_pixel_mapping": True,
    "reference_blob_sha": REF_SHA,
    "faces_by_view": view_counts,
    "depth_profile_stations": len(PROFILE),
    "wheel_centres_detected": wheel_centres_detected,
    "unlit_emission": True
}
with open(summary_path, "w", encoding="utf-8") as handle:
    json.dump(summary, handle, separators=(",", ":"))
print("REFERENCE PIXEL MAPPING:", json.dumps(summary, separators=(",", ":")))

scene.camera = cameras["angled"]
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

