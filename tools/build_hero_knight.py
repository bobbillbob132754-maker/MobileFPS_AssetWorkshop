import bpy
import math
import os
import traceback
from mathutils import Vector, Matrix

OUTPUT_DIR = "build-output"
GLB_OUTPUT = os.path.join(OUTPUT_DIR, "hero_knight.glb")
COLLECTION_NAME = "08_characters_hero_knight"
MAX_TRIS = 8000

os.makedirs(OUTPUT_DIR, exist_ok=True)

for default_name in ("Cube", "Camera", "Light"):
    default_obj = bpy.data.objects.get(default_name)
    if default_obj is not None:
        bpy.data.objects.remove(default_obj, do_unlink=True)

collection = bpy.data.collections.get(COLLECTION_NAME)
if collection is None:
    collection = bpy.data.collections.new(COLLECTION_NAME)
if bpy.context.scene.collection.children.get(COLLECTION_NAME) is None:
    bpy.context.scene.collection.children.link(collection)

def move_to_collection(obj):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)

def material(name, colour, metallic=0.0, roughness=0.6, emission=0.0):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*colour, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat

steel = material("Hero steel", (0.58, 0.62, 0.66), 0.9, 0.32)
steel_bright = material("Hero steel bright", (0.74, 0.77, 0.80), 0.9, 0.24)
steel_dark = material("Hero steel dark", (0.19, 0.21, 0.24), 0.85, 0.42)
cloth = material("Hero cloth dark", (0.10, 0.105, 0.115), 0.0, 0.92)
cloth_grey = material("Hero cloth grey", (0.22, 0.22, 0.235), 0.0, 0.9)
leather = material("Hero leather", (0.28, 0.155, 0.08), 0.0, 0.78)
leather_dark = material("Hero leather dark", (0.12, 0.07, 0.038), 0.0, 0.8)
tan = material("Hero tan lining", (0.48, 0.36, 0.21), 0.0, 0.75)
brass = material("Hero brass", (0.55, 0.40, 0.16), 0.8, 0.4)
wood = material("Hero shield wood", (0.33, 0.195, 0.10), 0.0, 0.85)
black = material("Hero visor black", (0.012, 0.014, 0.018), 0.2, 0.55)
glow = material("Hero glow blue", (0.06, 0.48, 1.0), 0.0, 0.3, 3.5)

def block(name, loc, size, mat, bevel=0.025, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    move_to_collection(obj)
    obj.data.materials.append(mat)
    if bevel and bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.use_clamp_overlap = True
        obj.modifiers.new("Weighted Normal", "WEIGHTED_NORMAL")
    obj.rotation_euler = rot
    return obj

def cylinder(name, loc, radius, depth, mat, verts=10, rot=(0.0, 0.0, 0.0), bevel=0.015, scale=(1.0, 1.0, 1.0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    move_to_collection(obj)
    obj.data.materials.append(mat)
    if scale != (1.0, 1.0, 1.0):
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel and bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.use_clamp_overlap = True
        obj.modifiers.new("Weighted Normal", "WEIGHTED_NORMAL")
    obj.rotation_euler = rot
    return obj

def ico(name, loc, radius, mat, subdiv=2, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = bpy.context.object
    obj.name = name
    move_to_collection(obj)
    obj.data.materials.append(mat)
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = rot
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj

def cone(name, loc, radius1, depth, mat, verts=4, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=radius1, radius2=0.0, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    move_to_collection(obj)
    obj.data.materials.append(mat)
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = rot
    return obj

for side in (-1, 1):
    x = side * 0.17
    block("thigh", (x, 0.02, 0.86), (0.21, 0.24, 0.34), cloth, 0.03)
    block("knee_guard", (x, -0.09, 0.70), (0.20, 0.16, 0.17), steel, 0.03)
    block("knee_cap", (x, -0.175, 0.71), (0.13, 0.05, 0.12), steel_bright, 0.02)
    block("greave", (x, -0.01, 0.47), (0.19, 0.20, 0.34), steel, 0.035)
    block("greave_ridge", (x, -0.115, 0.47), (0.06, 0.04, 0.28), steel_bright, 0.012)
    block("boot_main", (x, -0.06, 0.13), (0.22, 0.33, 0.16), leather, 0.03)
    block("boot_sole", (x, -0.06, 0.03), (0.23, 0.35, 0.06), leather_dark, 0.015)
    block("boot_toe", (x, -0.20, 0.115), (0.22, 0.13, 0.13), steel, 0.03)
    block("ankle_cuff", (x, 0.0, 0.265), (0.23, 0.24, 0.11), leather, 0.025)
    block("ankle_plate", (x, -0.125, 0.27), (0.14, 0.05, 0.10), steel, 0.02)

block("pelvis", (0, 0.01, 1.07), (0.46, 0.28, 0.18), cloth, 0.03)
block("belt", (0, 0.0, 1.14), (0.51, 0.34, 0.085), leather, 0.02)
block("belt_buckle", (0, -0.175, 1.14), (0.11, 0.05, 0.11), steel_bright, 0.02)
block("belt_buckle_inner", (0, -0.205, 1.14), (0.05, 0.02, 0.05), steel_dark, 0.008)
for side in (-1, 1):
    block("belt_pouch", (side * 0.21, -0.13, 1.05), (0.11, 0.08, 0.13), leather, 0.02)
    block("tasset_front", (side * 0.175, -0.155, 0.955), (0.15, 0.05, 0.19), steel, 0.03)
    block("tasset_side", (side * 0.275, -0.02, 0.96), (0.05, 0.20, 0.19), steel, 0.03)
block("tabard_front", (0, -0.17, 0.865), (0.34, 0.045, 0.50), cloth_grey, 0.02)
block("tabard_trim_front", (0, -0.172, 0.605), (0.35, 0.05, 0.06), tan, 0.015)
block("tabard_back", (0, 0.15, 0.865), (0.42, 0.045, 0.48), cloth_grey, 0.02)
block("tabard_trim_back", (0, 0.152, 0.60), (0.43, 0.05, 0.055), tan, 0.015)

block("abdomen_base", (0, 0.01, 1.24), (0.42, 0.27, 0.20), cloth, 0.03)
block("ab_plate_low", (0, -0.005, 1.215), (0.45, 0.30, 0.085), steel, 0.025)
block("ab_plate_mid", (0, -0.005, 1.303), (0.47, 0.31, 0.085), steel, 0.025)
block("chest_main", (0, 0.0, 1.49), (0.56, 0.35, 0.36), steel, 0.055)
block("collar", (0, 0.02, 1.70), (0.34, 0.30, 0.10), steel_dark, 0.03)
block("chest_pec_L", (0.15, -0.19, 1.545), (0.20, 0.06, 0.16), steel, 0.03)
block("chest_pec_R", (-0.15, -0.19, 1.545), (0.20, 0.06, 0.16), steel, 0.03)
block("core_frame", (0, -0.235, 1.50), (0.105, 0.04, 0.105), steel_dark, 0.018, rot=(0, math.radians(45), 0))
block("core_glow", (0, -0.255, 1.50), (0.065, 0.045, 0.065), glow, 0.01, rot=(0, math.radians(45), 0))

block("neck", (0, 0.01, 1.73), (0.17, 0.17, 0.12), cloth, 0.02)
ico("helmet_dome", (0, 0.015, 1.88), 0.205, steel, 2, (0.95, 0.98, 1.02))
block("helmet_face", (0, -0.155, 1.855), (0.27, 0.07, 0.23), steel, 0.03)
block("helmet_brow", (0, -0.165, 1.985), (0.30, 0.08, 0.065), steel_bright, 0.02)
block("helmet_chin", (0, -0.175, 1.765), (0.20, 0.06, 0.10), steel, 0.025)
for side in (-1, 1):
    block("helmet_cheek", (side * 0.135, -0.12, 1.82), (0.07, 0.13, 0.16), steel, 0.025)
    cylinder("helmet_ear", (side * 0.20, 0.0, 1.885), 0.065, 0.05, steel_dark, 10, rot=(0, math.pi / 2, 0), bevel=0.012)
block("helmet_crest", (0, 0.03, 2.075), (0.065, 0.32, 0.085), steel_bright, 0.02)
block("visor_recess", (0, -0.195, 1.905), (0.225, 0.035, 0.055), black, 0.01)
for side in (-1, 1):
    block("eye_glow", (side * 0.062, -0.213, 1.907), (0.07, 0.02, 0.028), glow, 0.008, rot=(0, -side * 0.22, 0))

for side in (-1, 1):
    block("shoulder_joint", (side * 0.36, 0.0, 1.60), (0.20, 0.22, 0.20), cloth, 0.03)
    ico("pauldron_dome", (side * 0.44, 0.0, 1.68), 0.175, steel, 2, (1.05, 0.95, 0.80))
    block("pauldron_lower", (side * 0.47, 0.0, 1.56), (0.24, 0.28, 0.12), steel, 0.035, rot=(0, -side * 0.12, 0))
    block("pauldron_rim", (side * 0.43, 0.0, 1.80), (0.26, 0.10, 0.05), steel_bright, 0.018, rot=(0, -side * 0.10, 0))
    arm_rot = (0, -side * 0.14, 0)
    block("upper_arm_sleeve", (side * 0.475, 0.0, 1.41), (0.16, 0.18, 0.30), leather, 0.03, rot=arm_rot)
    block("upper_arm_plate", (side * 0.475, 0.0, 1.445), (0.18, 0.20, 0.18), steel, 0.035, rot=arm_rot)
    block("elbow_joint", (side * 0.50, 0.0, 1.245), (0.15, 0.17, 0.14), cloth, 0.03, rot=arm_rot)
    fore_rot = (0, -side * 0.05, 0)
    block("forearm_bracer", (side * 0.515, 0.0, 1.10), (0.20, 0.22, 0.27), steel, 0.04, rot=fore_rot)
    block("bracer_cuff", (side * 0.51, 0.0, 1.21), (0.215, 0.235, 0.06), steel_dark, 0.02, rot=fore_rot)
    block("bracer_plate", (side * 0.515, -0.125, 1.095), (0.16, 0.05, 0.20), steel_bright, 0.025, rot=fore_rot)
    block("hand_glove", (side * 0.525, -0.005, 0.89), (0.15, 0.17, 0.17), leather, 0.03, rot=fore_rot)
    block("hand_thumb", (side * 0.465, -0.085, 0.90), (0.06, 0.075, 0.11), leather, 0.02)
    block("hand_plate", (side * 0.60, -0.005, 0.885), (0.04, 0.16, 0.12), steel, 0.015, rot=fore_rot)

shield_center = Vector((0.66, -0.17, 0.99))
shield_rot = (math.radians(90), 0.0, math.radians(20))
shield_n = Vector((math.sin(math.radians(20)), -math.cos(math.radians(20)), 0.0))

def spt(d):
    return tuple(shield_center + shield_n * d)

cylinder("shield_rim", tuple(shield_center), 0.315, 0.06, steel, 12, rot=shield_rot, bevel=0.015)
cylinder("shield_wood", spt(0.012), 0.275, 0.035, wood, 12, rot=shield_rot, bevel=0.012)
block("shield_band_h", spt(0.040), (0.52, 0.025, 0.07), steel_dark, 0.015, rot=(0, 0, math.radians(20)))
block("shield_band_v", spt(0.040), (0.07, 0.025, 0.52), steel_dark, 0.015, rot=(0, 0, math.radians(20)))
cylinder("shield_boss", spt(0.05), 0.095, 0.05, steel_bright, 10, rot=shield_rot, bevel=0.012)
block("shield_gem", spt(0.065), (0.085, 0.035, 0.085), glow, 0.012, rot=(0, math.radians(45), math.radians(20)))
block("shield_strap", (0.56, -0.105, 1.05), (0.14, 0.15, 0.18), leather, 0.02, rot=(0, 0, math.radians(20)))

block("cape_upper_grey", (0, 0.226, 1.38), (0.62, 0.032, 0.50), cloth, 0.02, rot=(0.08, 0, 0))
block("cape_upper_lining", (0, 0.198, 1.38), (0.60, 0.024, 0.48), tan, 0.012, rot=(0.08, 0, 0))
block("cape_lower_grey", (0, 0.31, 0.88), (0.74, 0.032, 0.66), cloth, 0.02, rot=(0.12, 0, 0))
block("cape_lower_lining", (0, 0.28, 0.88), (0.72, 0.024, 0.64), tan, 0.012, rot=(0.12, 0, 0))
block("satchel_bag", (0.02, 0.27, 1.23), (0.30, 0.10, 0.28), leather, 0.03)
block("satchel_flap", (0.02, 0.305, 1.345), (0.32, 0.035, 0.14), leather_dark, 0.018)
block("satchel_buckle", (-0.085, 0.325, 1.36), (0.06, 0.018, 0.07), brass, 0.01)

T = Vector((-0.20, 0.235, 1.83))
u = Vector((-0.50, -0.185, 1.03)).normalized()
x_axis = Vector((u.z, 0.0, -u.x)).normalized()
y_axis = u.cross(x_axis).normalized()
sword_mat = Matrix((x_axis, y_axis, u)).transposed()
sword_rot = sword_mat.to_euler()
gem_rot = (sword_mat @ Matrix.Rotation(math.radians(45), 3, "Y")).to_euler()
tip_rot = (sword_mat @ Matrix.Rotation(math.pi, 3, "Y")).to_euler()

blade_center = T - u * 0.48
block("sword_blade", tuple(blade_center), (0.115, 0.03, 0.92), steel_bright, 0.012, rot=sword_rot)
block("sword_ridge", tuple(blade_center + y_axis * 0.017), (0.04, 0.012, 0.80), steel, 0.008, rot=sword_rot)
for frac in (-0.20, 0.0, 0.20):
    p = blade_center + u * frac + y_axis * 0.022
    block("sword_rune", tuple(p), (0.035, 0.012, 0.055), glow, 0.008, rot=sword_rot)
blade_bottom = blade_center - u * 0.46
tip_center = blade_bottom - u * 0.10
cone("sword_tip", tuple(tip_center), 0.095, 0.20, steel_bright, 4, rot=tip_rot, scale=(0.61, 0.16, 1.0))
block("sword_guard", tuple(T), (0.30, 0.06, 0.07), steel_dark, 0.02, rot=sword_rot)
block("sword_guard_gem_back", tuple(T + y_axis * 0.045), (0.075, 0.045, 0.075), glow, 0.012, rot=gem_rot)
block("sword_guard_gem_front", tuple(T - y_axis * 0.050), (0.075, 0.045, 0.075), glow, 0.012, rot=gem_rot)
cylinder("sword_grip", tuple(T + u * 0.17), 0.032, 0.26, leather, 10, rot=sword_rot, bevel=0.008)
cylinder("sword_ferrule_low", tuple(T + u * 0.05), 0.038, 0.04, brass, 10, rot=sword_rot, bevel=0.006)
cylinder("sword_ferrule_high", tuple(T + u * 0.30), 0.038, 0.04, brass, 10, rot=sword_rot, bevel=0.006)
pommel_center = T + u * 0.345
block("sword_pommel", tuple(pommel_center), (0.095, 0.08, 0.095), steel, 0.02, rot=gem_rot)
block("sword_pommel_gem", tuple(pommel_center), (0.05, 0.10, 0.05), glow, 0.01, rot=gem_rot)
block("sword_strap_upper", (-0.079, 0.279, 1.580), (0.19, 0.13, 0.055), leather_dark, 0.015, rot=sword_rot)
block("sword_strap_lower", (0.130, 0.354, 1.150), (0.19, 0.13, 0.055), leather_dark, 0.015, rot=sword_rot)

bpy.ops.object.select_all(action="DESELECT")
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = next(iter(collection.objects), None)
bpy.ops.object.convert(target="MESH")
bpy.ops.object.select_all(action="DESELECT")
for obj in collection.objects:
    obj.select_set(True)

triangles = 0
mesh_count = 0
for obj in collection.objects:
    if obj.type == "MESH":
        mesh_count += 1
        obj.data.calc_loop_triangles()
        triangles += len(obj.data.loop_triangles)

print(f"OBJECT_COUNT={mesh_count}")
print(f"FINAL_TRIANGLE_COUNT={triangles}")
if triangles >= MAX_TRIS:
    raise RuntimeError(f"Triangle budget exceeded: {triangles} >= {MAX_TRIS}")

bpy.ops.export_scene.gltf(
    filepath=GLB_OUTPUT,
    export_format="GLB",
    use_selection=True,
)
if not os.path.isfile(GLB_OUTPUT) or os.path.getsize(GLB_OUTPUT) == 0:
    raise RuntimeError("GLB export missing or empty")
print(f"GLB_PATH={GLB_OUTPUT}")
print(f"GLB_BYTES={os.path.getsize(GLB_OUTPUT)}")

def look_at(obj, target):
    direction = Vector(target) - Vector(obj.location)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

def render_previews():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 720
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    world = bpy.data.worlds.get("HeroPreviewWorld")
    if world is None:
        world = bpy.data.worlds.new("HeroPreviewWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs["Color"].default_value = (0.045, 0.05, 0.06, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    ground = bpy.context.object
    ground.name = "preview_ground"
    ground.data.materials.append(material("Hero preview ground", (0.16, 0.17, 0.185), 0.0, 0.9))

    cam_data = bpy.data.cameras.new("PreviewCamData")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.7
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    def add_area(name, loc, energy, size):
        ld = bpy.data.lights.new(name + "Data", "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        scene.collection.objects.link(lo)
        look_at(lo, (0, 0, 1.15))
        return lo

    add_area("PreviewKey", (-3.5, -4.0, 4.2), 700, 3.0)
    add_area("PreviewFill", (4.0, -2.5, 2.6), 250, 3.0)
    add_area("PreviewRim", (0.0, 4.0, 3.6), 450, 2.5)
    add_area("PreviewTop", (0.5, 0.5, 5.0), 350, 4.0)
    add_area("PreviewLow", (-1.0, -3.0, 0.8), 120, 2.0)

    views = [
        ("front", (0.0, -6.0, 1.55), (0.05, 0.0, 1.04)),
        ("back", (0.0, 6.0, 1.55), (0.05, 0.0, 1.04)),
        ("side", (-6.0, 0.0, 1.55), (0.0, 0.0, 1.04)),
        ("threeq", (-3.6, -4.6, 2.1), (0.06, 0.0, 1.03)),
    ]
    for name, loc, target in views:
        cam.location = loc
        look_at(cam, target)
        scene.render.filepath = os.path.join(OUTPUT_DIR, f"preview_{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED={scene.render.filepath}")

try:
    render_previews()
    print("RENDER_RESULT=OK")
except Exception:
    print("RENDER_RESULT=FAILED")
    traceback.print_exc()
