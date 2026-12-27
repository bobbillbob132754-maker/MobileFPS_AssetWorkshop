import bpy
import math
import os
import sys
from mathutils import Vector

def arg_value(name, default=None):
    if "--" not in sys.argv:
        return default
    args = sys.argv[sys.argv.index("--") + 1:]
    return args[args.index(name) + 1] if name in args else default

INPUT = arg_value("--input", "issue_10_v18_soldier.glb")
OUTPUT = arg_value("--output", "issue_10_v18_soldier_vfx.glb")
BLEND = arg_value("--blend", "issue_10_v18_soldier_vfx.blend")
RENDER_DIR = arg_value("--render-dir", "vfx_frames")
os.makedirs(RENDER_DIR, exist_ok=True)

# Import the exact refined V18 mesh; never edit its geometry or materials.
bpy.ops.wm.read_factory_settings(use_empty=True)
# Ubuntu's Blender package uses its own Python path. Expose the matching
# system dist-packages directory where python3-numpy is installed by CI.
for package_path in ("/usr/lib/python3/dist-packages", "/usr/lib/python3/site-packages"):
    if os.path.isdir(package_path) and package_path not in sys.path:
        sys.path.insert(0, package_path)

try:
    import numpy as np
    print("BLENDER_NUMPY_PREFLIGHT_OK", np.__version__, sys.version.split()[0])
except Exception as exc:
    raise RuntimeError("Blender Python cannot import the NumPy dependency required by the glTF importer: %s" % exc)

bpy.ops.import_scene.gltf(filepath=INPUT)
base_objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not base_objects:
    raise RuntimeError("V18 GLB import produced no mesh objects")

# Find world-space character bounds and build all effects relative to them.
coords = []
for obj in base_objects:
    for corner in obj.bound_box:
        coords.append(obj.matrix_world @ Vector(corner))
minimum = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
maximum = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
center = (minimum + maximum) * 0.5
size = maximum - minimum
height = max(size.z, 1.0)
width = max(size.x, 0.5)
depth = max(size.y, 0.5)

scene = bpy.context.scene
# Blender 4.x uses BLENDER_EEVEE_NEXT; Blender 5.0 exposes BLENDER_EEVEE.
# Select a renderer available in the installed Blender build instead of assuming
# one specific enum identifier.
available_engines = {
    item.identifier
    for item in scene.render.bl_rna.properties["engine"].enum_items
}
for engine_name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    if engine_name in available_engines:
        scene.render.engine = engine_name
        break
else:
    raise RuntimeError(
        "No supported render engine found; available engines: %s"
        % sorted(available_engines)
    )
print("BLENDER_RENDER_ENGINE", scene.render.engine)
scene.render.resolution_x = 960
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 72
scene.render.image_settings.color_mode = "RGBA"
if scene.world is None:
    scene.world = bpy.data.worlds.new("VFX_StudioWorld")
scene.world.use_nodes = False
scene.world.color = (0.62, 0.52, 0.40)

def emission_material(name, color, strength, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, alpha)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*color, alpha)
    emission.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(emission.outputs["Emission"], out.inputs["Surface"])
    return mat

magenta = emission_material("VFX | Magenta plasma", (1.0, 0.018, 0.36), 3.2)
pink = emission_material("VFX | Hot crystal core", (1.0, 0.12, 0.62), 4.8)
pale = emission_material("VFX | Arc white-hot centre", (1.0, 0.48, 0.82), 6.5)
violet = emission_material("VFX | Deep violet energy", (0.25, 0.015, 1.0), 2.5)

def animate_rotation(obj, axis, turns=1.0, phase=0.0):
    obj.rotation_mode = "XYZ"
    start = obj.rotation_euler.copy()
    obj.rotation_euler[axis] = start[axis] + phase
    obj.keyframe_insert(data_path="rotation_euler", frame=1)
    obj.rotation_euler[axis] = start[axis] + phase + math.tau * turns
    obj.keyframe_insert(data_path="rotation_euler", frame=73)
    # Blender 5 uses layered Actions without the legacy action.fcurves API.
    # Keep the keyframes portable; cyclic motion is represented by explicit keys
    # across the 72-frame showcase range rather than legacy FCurve modifiers.

def animate_pulse(obj, low=0.86, high=1.12, phase=0.0):
    for frame, factor in ((1, low), (19, high), (37, low), (55, high), (73, low)):
        obj.scale = Vector((factor, factor, factor))
        obj.keyframe_insert(data_path="scale", frame=frame)
    # Preserve keyframed pulse animation without accessing legacy Action.fcurves.

def curve_object(name, points, bevel, material, cyclic=False):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 16
    curve.bevel_depth = bevel
    curve.bevel_resolution = 4
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (co.x, co.y, co.z, 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj

# Twin orbital energy bands with animated rotation and pulse.
for index, (z_factor, radius_factor, tilt, material) in enumerate((
    (0.52, 0.73, 0.22, magenta),
    (0.30, 0.61, -0.31, violet),
)):
    radius_x = width * radius_factor
    radius_y = max(depth * 0.9, width * 0.36)
    points = []
    for i in range(129):
        t = math.tau * i / 128
        x = math.cos(t) * radius_x
        y = math.sin(t) * radius_y
        z = center.z + (z_factor - 0.5) * height + math.sin(t * 3.0) * height * 0.025
        points.append(Vector((center.x + x, center.y + y, z)))
    ring = curve_object("VFX_OrbitBand_%02d" % index, points, width * 0.012, material, True)
    ring.rotation_mode = "XYZ"
    ring.rotation_euler[0] = tilt
    animate_rotation(ring, 2, 1.0 if index == 0 else -1.35)
    animate_pulse(ring, 0.94, 1.06)

# Twisting plasma streamers climb around the silhouette.
for index in range(3):
    points = []
    phase = index * math.tau / 3.0
    for i in range(100):
        t = i / 99.0
        angle = phase + t * math.tau * 1.25
        radius = width * (0.39 + 0.06 * math.sin(t * math.tau * 2.0))
        points.append(Vector((
            center.x + math.cos(angle) * radius,
            center.y + math.sin(angle) * max(depth * 0.75, width * 0.28),
            minimum.z + height * (0.12 + 0.76 * t)
        )))
    ribbon = curve_object("VFX_PlasmaStreamer_%02d" % index, points, width * 0.006, pink if index == 0 else violet)
    animate_rotation(ribbon, 2, 0.35 if index % 2 == 0 else -0.35, phase)

# Electrical arcs: jagged, segmented curves between shoulder/crystal zones.
for arc_index in range(7):
    points = []
    z0 = minimum.z + height * (0.61 + 0.035 * (arc_index % 3))
    z1 = min(maximum.z - height * 0.08, z0 + height * (0.12 + 0.035 * (arc_index % 2)))
    side = -1.0 if arc_index % 2 == 0 else 1.0
    x0 = center.x + side * width * (0.27 + 0.04 * (arc_index % 3))
    x1 = center.x + side * width * (0.12 + 0.06 * ((arc_index + 1) % 3))
    y = center.y - depth * 0.52
    for j in range(13):
        t = j / 12.0
        jitter = (0.0 if j in (0, 12) else math.sin(j * 17.13 + arc_index * 4.7) * width * 0.045)
        points.append(Vector((x0 * (1-t) + x1 * t + jitter, y - abs(jitter) * 0.25, z0 * (1-t) + z1*t + jitter * 0.7)))
    arc = curve_object("VFX_LightningArc_%02d" % arc_index, points, width * 0.0045, pale if arc_index % 3 == 0 else magenta)
    # Stagger four short discharges across the full 72-frame (3-second) loop.
    arc_offset = arc_index * 2
    for pulse_index in range(4):
        pulse_start = 1 + arc_offset + pulse_index * 18
        if pulse_start > 73:
            continue
        for frame, factor in (
            (pulse_start, 0.18),
            (min(pulse_start + 3, 73), 1.0),
            (min(pulse_start + 7, 73), 0.18),
        ):
            arc.scale = (factor, factor, factor)
            arc.keyframe_insert(data_path="scale", frame=frame)

# Floating faceted crystal splinters with independent orbital bobbing.
for index in range(14):
    angle = math.tau * index / 14.0
    radius = width * (0.48 + 0.12 * ((index % 4) / 3.0))
    z = center.z + height * (-0.28 + 0.58 * ((index * 5 % 14) / 13.0))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0,
        location=(center.x + math.cos(angle)*radius, center.y + math.sin(angle)*max(depth*0.75,width*0.3), z))
    shard = bpy.context.object
    shard.name = "VFX_FloatingCrystal_%02d" % index
    shard.scale = (width*0.018, width*0.014, height*(0.025 + 0.012*(index%3)))
    shard.data.materials.append(pink if index % 3 else pale)
    shard.rotation_euler = (angle*0.7, angle, angle*1.3)
    shard.keyframe_insert(data_path="location", frame=1)
    shard.location.z += height * (0.025 + 0.01*(index%3))
    shard.keyframe_insert(data_path="location", frame=37)
    shard.location.z -= height * (0.025 + 0.01*(index%3))
    shard.keyframe_insert(data_path="location", frame=73)
    animate_rotation(shard, 2, 1.0 if index%2 else -1.0, angle)

# Spark points: small glowing faceted particles with staggered rise-and-fade.
for index in range(64):
    angle = index * 2.399963
    radius = width * (0.28 + 0.55 * ((index * 13 % 64) / 63.0))
    z = minimum.z + height * (0.08 + 0.82 * ((index * 29 % 64) / 63.0))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0,
        location=(center.x + math.cos(angle)*radius, center.y + math.sin(angle)*max(depth*0.75,width*0.32), z))
    spark = bpy.context.object
    spark.name = "VFX_EnergySpark_%03d" % index
    s = width * (0.0025 + 0.0025 * ((index % 4)/3.0))
    spark.scale = (s, s, s*1.7)
    spark.data.materials.append(pale if index % 7 == 0 else magenta)
    base_z = spark.location.z
    # Three staggered rise-and-fade bursts keep every spark active throughout
    # the complete 72-frame animation instead of stopping after its first pass.
    phase = index % 8
    for pulse_index in range(3):
        start = 1 + phase + pulse_index * 24
        end = start + 16
        spark.location.z = base_z - height * 0.035
        spark.keyframe_insert(data_path="location", frame=start)
        spark.location.z = base_z + height * 0.035
        spark.keyframe_insert(data_path="location", frame=end)
        spark.scale = (0.0001, 0.0001, 0.0001)
        spark.keyframe_insert(data_path="scale", frame=start)
        spark.scale = (s, s, s*1.7)
        spark.keyframe_insert(data_path="scale", frame=start + 3)
        spark.keyframe_insert(data_path="scale", frame=start + 12)
        spark.scale = (0.0001, 0.0001, 0.0001)
        spark.keyframe_insert(data_path="scale", frame=end)

# Add a controllable animated VFX action range and timeline markers.
scene.timeline_markers.new("Energy surge", frame=19)
scene.timeline_markers.new("Arc discharge", frame=37)
scene.timeline_markers.new("Crystal pulse", frame=55)
scene.frame_set(1)

# Studio camera and lights for consistent preview renders.
target = center
camera_data = bpy.data.cameras.new("VFX_StudioCamera")
camera = bpy.data.objects.new("VFX_StudioCamera", camera_data)
scene.collection.objects.link(camera)
# Match the front three-quarter side used by the validated V18 beauty render.
camera.location = (center.x - width*2.65, center.y + height*3.15, center.z + height*0.17)
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 76
scene.camera = camera

def area_light(name, location, color, power, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj

area_light("Studio_Key", (center.x-width*2.0, center.y+height*1.6, center.z+height*1.8), (0.72,0.76,1.0), 430, height*1.2)
area_light("Studio_Magenta_Rim", (center.x+width*1.8, center.y-depth*2.0, center.z+height*0.8), (1.0,0.04,0.34), 600, height*1.1)
area_light("Studio_Fill", (center.x+width*1.2, center.y+height*1.1, center.z+height*0.1), (0.34,0.18,1.0), 180, height*1.4)

# Render 18 frames as an animation proof.
scene.render.filepath = os.path.join(RENDER_DIR, "frame_")
for frame in range(1, 73, 4):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(RENDER_DIR, "frame_%03d.png" % frame)
    bpy.ops.render.render(write_still=True)

# Export the untouched base mesh plus Blender-authored animated VFX.
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    export_format="GLB",
    export_animations=True,
    # Merge every active object action into one synchronized glTF clip so
    # Godot can play all 90 effect objects together with a single AnimationPlayer.
    export_animation_mode="ACTIVE_ACTIONS",
    export_frame_range=True,
    export_force_sampling=True,
    export_nla_strips=False,
    export_skins=True,
    export_apply=False
)
print("VFX_EXPORT_OK", OUTPUT, "base_meshes", len(base_objects), "effects", len(scene.objects)-len(base_objects))
