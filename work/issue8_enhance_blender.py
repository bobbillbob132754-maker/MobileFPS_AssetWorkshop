#!/usr/bin/env python3
"""Issue 8 cyberpunk voxel car: Blender detail pass and verified exports.

Usage:
  blender --background --python issue8_enhance_blender.py -- input.glb output.glb output.blend preview.png
"""
import bpy
import math
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(argv) != 4:
    raise SystemExit("Expected input.glb output.glb output.blend preview.png")
input_glb, output_glb, output_blend, preview_png = argv

# Start with a clean scene and import the multi-view voxel reconstruction.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=input_glb)

base_meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not base_meshes:
    raise RuntimeError("The source GLB imported without any mesh objects.")

def world_bounds(objects):
    points = []
    for obj in objects:
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))
    return (
        min(p.x for p in points), max(p.x for p in points),
        min(p.y for p in points), max(p.y for p in points),
        min(p.z for p in points), max(p.z for p in points),
    )

# Blender's glTF importer converts glTF +Y-up into Blender Z-up.
# The voxel mesh therefore has X = width, Y = forward/length, Z = vertical.
# The first pass measured an under-wide 1.16 m body; modestly widen X while
# retaining the traced top, front, rear and side profiles.
initial = world_bounds(base_meshes)
cx_initial = (initial[0] + initial[1]) * 0.5
body_width_scale = 1.28
for obj in base_meshes:
    inv = obj.matrix_world.inverted()
    for vertex in obj.data.vertices:
        world_co = obj.matrix_world @ vertex.co
        world_co.x = cx_initial + (world_co.x - cx_initial) * body_width_scale
        vertex.co = inv @ world_co
    obj.data.update()

min_x, max_x, min_y, max_y, min_z, max_z = world_bounds(base_meshes)
width = max_x - min_x
length = max_y - min_y
height = max_z - min_z
if min(width, height, length) <= 0:
    raise RuntimeError(f"Invalid imported dimensions: {(width, height, length)}")

cx = (min_x + max_x) * 0.5
cy = (min_y + max_y) * 0.5
cz = (min_z + max_z) * 0.5

def material(name, colour, metallic=0.0, roughness=0.45, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*colour, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if socket:
            socket.default_value = (*emission, 1.0)
        socket = bsdf.inputs.get("Emission Strength")
        if socket:
            socket.default_value = strength
    return m

purple = material("Aero_Plum_Metal", (0.105, 0.018, 0.105), 0.78, 0.25)
purple_light = material("Candy_Plum_Edge", (0.29, 0.025, 0.20), 0.68, 0.24)
gold = material("Brushed_Copper_Gold", (0.72, 0.31, 0.075), 0.82, 0.25)
dark = material("Carbon_Black", (0.012, 0.014, 0.023), 0.48, 0.3)
rubber = material("Soft_Tire_Rubber", (0.008, 0.009, 0.014), 0.0, 0.88)
pink = material("Hot_Magenta_Emitter", (0.85, 0.012, 0.28), 0.28, 0.22, (1.0, 0.005, 0.22), 4.8)
pink_dim = material("Magenta_Trim", (0.34, 0.012, 0.105), 0.6, 0.28, (0.9, 0.004, 0.16), 1.3)
glass = material("Smoked_Violet_Glass", (0.012, 0.018, 0.043), 0.72, 0.12)
silver = material("Cool_Machined_Metal", (0.33, 0.39, 0.46), 0.88, 0.22)

def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj

def cube(name, location, dimensions, mat, rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return assign(obj, mat)

def cylinder(name, location, radius, depth, mat, vertices=32, rotation=(0.0, math.pi / 2, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    return assign(obj, mat)

def torus(name, location, major, minor, mat, rotation=(0.0, math.pi / 2, 0.0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=48, minor_segments=10, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    return assign(obj, mat)

# Wheel scale: X = width, Y = length, Z = height.
wheel_r = min(length * 0.078, height * 0.24)
tire_depth = width * 0.105
wheel_z = min_z + wheel_r * 1.10
axles = (max_y - length * 0.225, min_y + length * 0.225)
half_w = width * 0.5
wheel_x = max(half_w - tire_depth * 0.48, half_w * 0.72)
for axle_name, axle_y in zip(("Front", "Rear"), axles):
    for side_name, sign in (("Left", -1.0), ("Right", 1.0)):
        x = cx + sign * wheel_x
        cylinder(f"{axle_name}_{side_name}_Voxel_Tire", (x, axle_y, wheel_z), wheel_r, tire_depth, rubber, 40)
        face_x = x + sign * (tire_depth * 0.51)
        torus(f"{axle_name}_{side_name}_Copper_Rim", (face_x, axle_y, wheel_z), wheel_r * 0.72, wheel_r * 0.075, gold)
        torus(f"{axle_name}_{side_name}_Neon_Ring", (face_x + sign * 0.009, axle_y, wheel_z), wheel_r * 0.84, wheel_r * 0.027, pink)
        cylinder(f"{axle_name}_{side_name}_Hub", (face_x + sign * 0.018, axle_y, wheel_z), wheel_r * 0.31, tire_depth * 0.13, silver, 24)
        cylinder(f"{axle_name}_{side_name}_Hub_Glow", (face_x + sign * 0.028, axle_y, wheel_z), wheel_r * 0.12, tire_depth * 0.16, pink, 20)
        for i in range(20):
            a = math.tau * i / 20
            yy = axle_y + math.sin(a) * wheel_r * 0.965
            zz = wheel_z + math.cos(a) * wheel_r * 0.965
            cube(f"{axle_name}_{side_name}_Tread_{i:02d}", (x, yy, zz),
                 (tire_depth * 0.88, wheel_r * 0.15, wheel_r * 0.11), dark,
                 rotation=(a, 0.0, 0.0))

# Low armoured side skirts and emissive sill strips.
for sign, side_name in ((-1.0, "Left"), (1.0, "Right")):
    sx = cx + sign * (half_w * 0.91)
    cube(f"{side_name}_Armoured_Sill", (sx, cy, min_z + height * 0.17),
         (width * 0.075, length * 0.56, height * 0.075), purple_light)
    cube(f"{side_name}_Copper_Sill_Inlay", (sx + sign * width * 0.039, cy, min_z + height * 0.13),
         (width * 0.018, length * 0.49, height * 0.024), gold)
    cube(f"{side_name}_Neon_Sill_Line", (sx + sign * width * 0.049, cy, min_z + height * 0.205),
         (width * 0.018, length * 0.48, height * 0.028), pink)

# Front fascia at the low-Y nose.
front_y = max_y + length * 0.012
front_z = min_z + height * 0.255
cube("Front_Carbon_Intake", (cx, front_y, front_z),
     (width * 0.60, length * 0.025, height * 0.105), dark)
cube("Front_Copper_Splitter", (cx, front_y - length * 0.012, min_z + height * 0.12),
     (width * 0.82, length * 0.07, height * 0.035), gold)
for sign, side_name in ((-1.0, "Left"), (1.0, "Right")):
    hx = cx + sign * width * 0.315
    cube(f"Front_{side_name}_Magenta_Headlamp", (hx, front_y - length * 0.006, front_z + height * 0.045),
         (width * 0.12, length * 0.018, height * 0.042), pink)
    cube(f"Front_{side_name}_Lower_Vent", (cx + sign * width * 0.23, front_y - length * 0.018, front_z - height * 0.075),
         (width * 0.11, length * 0.02, height * 0.018), silver)
for i in range(9):
    gx = cx + (i - 4) * width * 0.055
    cube(f"Front_Grille_Slat_{i:02d}", (gx, front_y - length * 0.019, front_z),
         (width * 0.012, length * 0.008, height * 0.07), silver)

# Wider segmented magenta pixel lightbar across the front splitter.
cube("Front_Magenta_Splitter_Lip", (cx, front_y - length * 0.026, min_z + height * 0.145),
     (width * 0.76, length * 0.020, height * 0.024), pink)
for sign in (-1.0, 1.0):
    for row in range(2):
        cube(f"Front_{'L' if sign < 0 else 'R'}_Pixel_LED_{row}",
             (cx + sign * width * (0.205 + row * 0.052), front_y - length * 0.023,
              front_z - height * 0.026),
             (width * 0.060, length * 0.022, height * 0.022), pink)

# Raised exposed power unit and hood pixels.
engine_y = max_y - length * 0.265
engine_z = max_z + height * 0.055
cube("Exposed_Engine_Bed", (cx, engine_y, engine_z),
     (width * 0.34, length * 0.22, height * 0.105), dark)
cube("Engine_Copper_Block", (cx, engine_y, engine_z + height * 0.068),
     (width * 0.27, length * 0.16, height * 0.07), gold)
cube("Engine_Magenta_Core", (cx, engine_y, engine_z + height * 0.11),
     (width * 0.14, length * 0.11, height * 0.045), pink)
for sign in (-1.0, 1.0):
    ex = cx + sign * width * 0.115
    cube(f"Engine_{'L' if sign < 0 else 'R'}_Boost_Rail", (ex, engine_y, engine_z + height * 0.115),
         (width * 0.028, length * 0.19, height * 0.038), purple_light)
for i in range(7):
    yy = engine_y - length * 0.075 + i * length * 0.025
    cube(f"Engine_Cooling_Fin_{i:02d}", (cx, yy, engine_z + height * 0.154),
         (width * 0.23, length * 0.009, height * 0.012), silver)
for sign in (-1.0, 1.0):
    cube(f"Hood_Glyph_{'L' if sign < 0 else 'R'}", (cx + sign * width * 0.29, engine_y - length * 0.15, max_z + height * 0.025),
         (width * 0.022, length * 0.26, height * 0.018), pink_dim)

# Angular smoked canopy and side glazing.
roof_z = max_z + height * 0.018
cube("Armoured_Canopy_Roof", (cx, cy + length * 0.025, roof_z),
     (width * 0.43, length * 0.205, height * 0.035), glass)
for sign, side_name in ((-1.0, "Left"), (1.0, "Right")):
    wx = cx + sign * width * 0.227
    cube(f"{side_name}_Canopy_Window", (wx, cy + length * 0.025, roof_z - height * 0.035),
         (width * 0.018, length * 0.18, height * 0.13), glass,
         rotation=(0.0, 0.0, sign * math.radians(10)))
    cube(f"{side_name}_Window_Copper_Frame", (wx + sign * width * 0.012, cy + length * 0.025, roof_z - height * 0.025),
         (width * 0.012, length * 0.195, height * 0.15), gold)

# Rear wing, twin supports, endplates, diffuser and lightbar.
rear_y = min_y + length * 0.105
wing_z = max_z + height * 0.115
for sign in (-1.0, 1.0):
    cube(f"Rear_Wing_Pylon_{'L' if sign < 0 else 'R'}",
         (cx + sign * width * 0.245, rear_y, max_z + height * 0.055),
         (width * 0.045, length * 0.035, height * 0.14), gold)
cube("Rear_Aerofoil", (cx, rear_y + length * 0.015, wing_z),
     (width * 0.80, length * 0.115, height * 0.045), purple_light)
cube("Rear_Aerofoil_Neon_Edge", (cx, rear_y + length * 0.076, wing_z - height * 0.014),
     (width * 0.78, length * 0.018, height * 0.018), pink)
for sign in (-1.0, 1.0):
    cube(f"Rear_Wing_Endplate_{'L' if sign < 0 else 'R'}",
         (cx + sign * width * 0.405, rear_y + length * 0.012, wing_z),
         (width * 0.025, length * 0.11, height * 0.12), gold)
rear_lamp_z = min_z + height * 0.285
cube("Rear_Continuous_Neon_Lightbar", (cx, min_y - length * 0.01, rear_lamp_z),
     (width * 0.76, length * 0.022, height * 0.072), pink)
cube("Rear_Lower_Neon_Bar", (cx, min_y - length * 0.020, rear_lamp_z - height * 0.062),
     (width * 0.48, length * 0.020, height * 0.026), pink)
for sign in (-1.0, 1.0):
    cube(f"Rear_{'L' if sign < 0 else 'R'}_Pixel_Taillamp",
         (cx + sign * width * 0.31, min_y - length * 0.022, rear_lamp_z - height * 0.012),
         (width * 0.11, length * 0.022, height * 0.08), pink)
cube("Rear_Diffuser", (cx, min_y - length * 0.012, min_z + height * 0.11),
     (width * 0.70, length * 0.055, height * 0.055), dark)
for i in range(7):
    dx = (i - 3) * width * 0.075
    cube(f"Rear_Diffuser_Fin_{i:02d}", (cx + dx, min_y - length * 0.028, min_z + height * 0.095),
         (width * 0.018, length * 0.08, height * 0.075), gold)

# Side graphics, vents and stepped wheel-arch trim.
for sign, side_name in ((-1.0, "Left"), (1.0, "Right")):
    side_x = cx + sign * (half_w * 0.985)
    cube(f"{side_name}_Magenta_Body_Graphic", (side_x, cy, min_z + height * 0.41),
         (width * 0.014, length * 0.38, height * 0.025), pink_dim)
    for i in range(5):
        yy = min_y + length * (0.34 + i * 0.035)
        cube(f"{side_name}_Cooling_Louvre_{i:02d}", (side_x + sign * width * 0.008, yy, min_z + height * 0.47),
             (width * 0.018, length * 0.018, height * 0.012), gold)
    for axle_y, axle_name in zip(axles, ("Front", "Rear")):
        for j in range(7):
            a = math.pi * (j / 6.0)
            zz = wheel_z + math.cos(a) * wheel_r * 1.13
            yy = axle_y + math.sin(a) * wheel_r * 1.13
            cube(f"{side_name}_{axle_name}_Arch_Block_{j:02d}", (side_x, yy, zz),
                 (width * 0.026, length * 0.018, height * 0.022), gold,
                 rotation=(a, 0.0, 0.0))

# A few faceted magenta crystal shards echo the floating VFX in the concept sheet.
def shard(name, centre, scale, tilt):
    x, y, z = centre
    verts = [
        (-0.42, -0.36, -0.34), (0.38, -0.40, -0.27),
        (0.43, 0.34, -0.30), (-0.35, 0.40, -0.32),
        (0.08, -0.05, 0.78), (-0.12, 0.10, -0.92),
    ]
    verts = [(a * scale, b * scale, c * scale) for a, b, c in verts]
    faces = [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(pink)
    mesh.materials.append(pink_dim)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, z)
    obj.rotation_euler[1] = tilt
    for i, poly in enumerate(mesh.polygons):
        poly.material_index = i % 2
    return obj

shard("Magenta_Shards_Front_Left", (cx - width * 0.46, max_y - length * 0.20, max_z + height * 0.24), length * 0.055, -0.22)
shard("Magenta_Shards_Rear_Right", (cx + width * 0.43, min_y + length * 0.22, max_z + height * 0.28), length * 0.045, 0.28)
shard("Magenta_Shards_Side", (cx + width * 0.52, cy, min_z + height * 0.70), length * 0.035, -0.35)

# Export the vehicle meshes only. Studio objects are added after this point.
vehicle_meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for obj in vehicle_meshes:
    obj.select_set(True)
bpy.context.view_layer.objects.active = vehicle_meshes[0]
bpy.ops.export_scene.gltf(filepath=output_glb, export_format="GLB", use_selection=True, export_apply=True)
print("VEHICLE_EXPORT", output_glb, "mesh_objects", len(vehicle_meshes))
print("BASE_DIMENSIONS", {"width": width, "height": height, "length": length})
print("WHEEL_RADIUS", wheel_r, "AXLES", axles)

# Warm tiled-studio style render for human inspection, then save editable scene.
floor_mat = material("Warm_Beige_Studio", (0.54, 0.47, 0.38), 0.0, 0.82)
bpy.ops.mesh.primitive_plane_add(size=max(length, width) * 8.0, location=(cx, cy, min_z - 0.022))
floor = bpy.context.object
floor.name = "Studio_Floor"
assign(floor, floor_mat)

world = bpy.context.scene.world or bpy.data.worlds.new("Studio_World")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.22, 0.19, 0.17, 1.0)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.42

def area_light(name, location, energy, size, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj

target = (cx, cy, min_z + height * 0.48)
area_light("Key_Softbox", (cx + width * 1.5, cy + length * 0.65, max_z + height * 3.4), 2400, length * 1.1, target)
area_light("Fill_Softbox", (cx - width * 2.2, cy - length * 0.5, max_z + height * 1.7), 1600, length * 1.0, target)
area_light("Rim_Softbox", (cx + width * 0.1, cy - length * 1.0, max_z + height * 2.7), 2100, length * 0.9, target)

cam_data = bpy.data.cameras.new("Studio_Camera")
cam = bpy.data.objects.new("Studio_Camera", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (cx + width * 1.65, max_y + length * 1.55, min_z + height * 1.55)
cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_data.lens = 52
bpy.context.scene.camera = cam

scene = bpy.context.scene
# Use CPU Cycles for a robust headless render on GitHub runners (no EGL/GPU required).
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1440
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = preview_png
scene.view_settings.view_transform = "AgX"
scene.render.film_transparent = False
# Persist the editable model and complete studio scene before rendering, so a headless
# render failure cannot destroy the primary .blend deliverable.
bpy.ops.wm.save_as_mainfile(filepath=output_blend)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=output_blend)
print("BLEND_SAVED", output_blend)
print("PREVIEW_SAVED", preview_png)
