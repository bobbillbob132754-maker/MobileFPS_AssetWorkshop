import bpy
import math
import os
import sys
from mathutils import Vector, Matrix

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
# glTF soldier coordinates are X = width, Y = height, Z = depth.
height = max(size.y, 1.0)
width = max(size.x, 0.5)
depth = max(size.z, 0.5)

# Keep all effects outside the complete X/Z footprint. Y is the vertical
# axis in this imported glTF model. Use a circular envelope based on the
# footprint half-diagonal, so clearance remains safe as orbit curves rotate.
clearance = max(height * 0.06, 0.06)
shell_radius = math.hypot(width * 0.5, depth * 0.5) + clearance
shell_radius_x = shell_radius
shell_radius_z = shell_radius

def shell_point(angle, extra=0.0):
    radius = shell_radius + extra
    return Vector((
        center.x + math.cos(angle) * radius,
        center.z + math.sin(angle) * radius
    ))

print("VFX_CHARACTER_BOUNDS", tuple(minimum), tuple(maximum))
print("VFX_CLEARANCE", clearance, "SHELL_RADII", shell_radius_x, shell_radius_z)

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

def mist_material(name, color, strength, alpha):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, alpha)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.inputs["Base Color"].default_value = (*color, alpha)
    shader.inputs["Alpha"].default_value = alpha
    shader.inputs["Roughness"].default_value = 1.0
    emission_color = shader.inputs.get("Emission Color")
    if emission_color is None:
        emission_color = shader.inputs.get("Emission")
    if emission_color is not None:
        emission_color.default_value = (*color, 1.0)
    emission_strength = shader.inputs.get("Emission Strength")
    if emission_strength is not None:
        emission_strength.default_value = strength
    mat.node_tree.links.new(shader.outputs["BSDF"], out.inputs["Surface"])
    # Dithered transparency keeps soft puffs visible in the Blender preview;
    # the glTF exporter receives the Principled alpha for blended materials.
    try:
        mat.surface_render_method = "DITHERED"
    except Exception:
        pass
    return mat

magenta = emission_material("VFX | Magenta plasma", (1.0, 0.018, 0.36), 3.2)
pink = emission_material("VFX | Hot crystal core", (1.0, 0.12, 0.62), 4.8)
pale = emission_material("VFX | Arc white-hot centre", (1.0, 0.48, 0.82), 6.5)
violet = emission_material("VFX | Deep violet energy", (0.25, 0.015, 1.0), 2.5)
mist_bright = mist_material("VFX | Pink mist bright", (1.0, 0.045, 0.48), 1.7, 0.30)
mist_mid = mist_material("VFX | Pink mist mid", (1.0, 0.045, 0.48), 1.25, 0.17)
mist_soft = mist_material("VFX | Pink mist soft", (1.0, 0.045, 0.48), 0.85, 0.09)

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

def curve_object(name, points, bevel, material, cyclic=False, origin=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 16
    curve.bevel_depth = bevel
    curve.bevel_resolution = 4
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    pivot = origin if origin is not None else Vector((0.0, 0.0, 0.0))
    for p, co in zip(spline.points, points):
        local = co - pivot
        p.co = (local.x, local.y, local.z, 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.location = pivot
    obj.data.materials.append(material)
    return obj

def add_mist_puffs(parent, name_prefix, layers, base_size, parent_scale):
    # Small transparent emissive puffs form a tapered plume behind each rising
    # crystal/spark. Convert the desired world-space puff size and trail offset
    # into parent-local units so tiny animated core scales do not shrink the
    # mist to an invisible speck.
    safe_parent_scale = Vector((
        max(abs(parent_scale.x), 0.00001),
        max(abs(parent_scale.y), 0.00001),
        max(abs(parent_scale.z), 0.00001)
    ))
    for index, (material, offset, size_factor) in enumerate(layers):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12,
            ring_count=8,
            radius=1.0,
            location=(0.0, 0.0, 0.0)
        )
        puff = bpy.context.object
        puff.name = "%s_Mist_%02d" % (name_prefix, index)
        puff.parent = parent
        puff.matrix_parent_inverse = Matrix.Identity(4)
        puff.location = (0.0, -offset / safe_parent_scale.y, 0.0)
        world_size = base_size * size_factor
        puff.scale = (
            world_size / safe_parent_scale.x,
            (world_size * 1.35) / safe_parent_scale.y,
            world_size / safe_parent_scale.z
        )
        puff.data.materials.append(material)
        for polygon in puff.data.polygons:
            polygon.use_smooth = True
    return

# Orbit bands trace two circular levels around the OUTSIDE of the soldier.
# The full-footprint half-diagonal clearance remains safe through rotation.
for index, (z_factor, extra, material) in enumerate((
    (0.34, 0.00, magenta),
    (0.66, clearance * 0.10, violet),
)):
    points = []
    for i in range(161):
        t = math.tau * i / 160
        xy = shell_point(t, extra)
        y = minimum.y + height * z_factor + math.sin(t * 3.0) * height * 0.012
        points.append(Vector((xy.x, y, xy.y)))
    ring = curve_object(
        "VFX_OrbitBand_%02d" % index,
        points,
        width * 0.010,
        material,
        True,
        origin=center
    )
    animate_rotation(ring, 1, 0.36 if index == 0 else -0.48)
    animate_pulse(ring, 0.97, 1.035)

# Three upward-spiralling plasma streamers follow the same outer shell. They
# rise past the head rather than crossing the chest or passing through armour.
for index in range(3):
    points = []
    phase = index * math.tau / 3.0
    for i in range(140):
        t = i / 139.0
        angle = phase + t * math.tau * 1.22
        xy = shell_point(angle, clearance * 0.22)
        y = minimum.y - clearance * 0.20 + (height + clearance * 0.62) * t
        points.append(Vector((xy.x, y, xy.y)))
    ribbon = curve_object(
        "VFX_PlasmaStreamer_%02d" % index,
        points,
        width * 0.0055,
        pink if index == 0 else violet,
        origin=center
    )
    animate_rotation(ribbon, 1, 0.22 if index % 2 == 0 else -0.22, phase)

# Electrical discharges jump along the outside perimeter, never across the
# body-facing front plane. Each discharge fades between four short pulses.
for arc_index in range(7):
    points = []
    base_angle = math.tau * arc_index / 7.0
    y0 = minimum.y + height * (0.48 + 0.035 * (arc_index % 3))
    y1 = min(maximum.y + clearance * 0.65, y0 + height * (0.14 + 0.025 * (arc_index % 2)))
    for j in range(17):
        t = j / 16.0
        jitter = 0.075 * math.sin(j * 3.1 + arc_index * 4.7)
        xy = shell_point(base_angle + jitter, clearance * 0.28)
        y = y0 * (1.0 - t) + y1 * t + math.sin(j * 1.7 + arc_index) * height * 0.012
        points.append(Vector((xy.x, y, xy.y)))
    arc = curve_object(
        "VFX_LightningArc_%02d" % arc_index,
        points,
        width * 0.0040,
        pale if arc_index % 3 == 0 else magenta,
        origin=center
    )
    for pulse_index in range(4):
        pulse_start = 1 + arc_index * 2 + pulse_index * 18
        if pulse_start > 73:
            continue
        for frame, factor in (
            (pulse_start, 0.08),
            (min(pulse_start + 3, 73), 1.0),
            (min(pulse_start + 7, 73), 0.08),
        ):
            arc.scale = (factor, factor, factor)
            arc.keyframe_insert(data_path="scale", frame=frame)

# Floating crystals drift upward around the shell and dissolve above the
# soldier. Their short, same-colour puffs create a soft pink mist wake.
for index in range(14):
    angle = math.tau * index / 14.0
    xy = shell_point(angle, clearance * 0.30)
    y = minimum.y + height * (0.08 + 0.78 * ((index * 5 % 14) / 13.0))
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=1.0,
        location=(xy.x, y, xy.y)
    )
    shard = bpy.context.object
    shard.name = "VFX_FloatingCrystal_%02d" % index
    base_scale = Vector((
        width * 0.014,
        height * (0.021 + 0.008 * (index % 3)),
        width * 0.012
    ))
    shard.scale = base_scale
    shard.data.materials.append(pink if index % 3 else pale)
    # Keep the mist wake vertical while the crystal spins around the vertical axis.
    shard.rotation_euler = (0.0, 0.0, 0.0)
    shard.keyframe_insert(data_path="location", frame=1)
    shard.keyframe_insert(data_path="scale", frame=1)
    shard.location = Vector((xy.x, y + height * 0.22, xy.y))
    shard.keyframe_insert(data_path="location", frame=73)
    shard.scale = base_scale * 0.001
    shard.keyframe_insert(data_path="scale", frame=73)
    animate_rotation(shard, 1, 0.55 if index % 2 else -0.55, angle * 1.3)
    add_mist_puffs(
        shard,
        "VFX_CrystalTrail_%02d" % index,
        (
            # Overlapping soft puffs make a continuous plume rather than
            # isolated beads; opacity decreases farther behind the shard.
            (mist_bright, height * 0.018, 1.55),
            (mist_mid, height * 0.045, 1.85),
            (mist_mid, height * 0.075, 1.95),
            (mist_soft, height * 0.108, 1.90),
        ),
        height * 0.017,
        base_scale
    )

# Sixty-four energy sparks follow staggered rising paths around the shell.
# Each carries a tapered magenta haze trail; the bright core and its mist both
# travel upward and fade instead of spawning inside the soldier.
for index in range(64):
    angle = index * 2.399963
    extra = clearance * 0.38
    start_xy = shell_point(angle, extra)
    end_xy = shell_point(angle + 0.46, extra)
    start_y = minimum.y + height * (0.04 + 0.82 * ((index * 29 % 64) / 63.0))
    end_y = start_y + height * (0.20 + 0.08 * (index % 4) / 3.0)

    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=1.0,
        location=(start_xy.x, start_y, start_xy.y)
    )
    spark = bpy.context.object
    spark.name = "VFX_EnergySpark_%03d" % index
    core_size = width * (0.0032 + 0.0017 * ((index % 4) / 3.0))
    base_scale = Vector((core_size, core_size * 1.7, core_size))
    spark.scale = base_scale * 0.001
    spark.data.materials.append(pale if index % 7 == 0 else magenta)
    spark.keyframe_insert(data_path="location", frame=1)
    spark.keyframe_insert(data_path="scale", frame=1)

    spark.location = Vector((end_xy.x, end_y, end_xy.y))
    spark.keyframe_insert(data_path="location", frame=73)
    spark.scale = base_scale
    spark.keyframe_insert(data_path="scale", frame=9)
    spark.keyframe_insert(data_path="scale", frame=52)
    spark.scale = base_scale * 0.001
    spark.keyframe_insert(data_path="scale", frame=73)

    add_mist_puffs(
        spark,
        "VFX_SparkTrail_%03d" % index,
        (
            # Four overlapping layers form a visible tapered pink haze wake.
            (mist_bright, height * 0.018, 1.35),
            (mist_mid, height * 0.046, 1.65),
            (mist_mid, height * 0.078, 1.90),
            (mist_soft, height * 0.112, 1.95),
        ),
        height * 0.020,
        base_scale
    )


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
camera.location = (center.x - width*2.65, center.y + height*3.15, center.z + depth*0.17)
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

area_light("Studio_Key", (center.x-width*2.0, center.y+height*1.6, center.z+depth*1.8), (0.72,0.76,1.0), 430, height*1.2)
area_light("Studio_Magenta_Rim", (center.x+width*1.8, center.y+height*0.8, center.z-depth*2.0), (1.0,0.04,0.34), 600, height*1.1)
area_light("Studio_Fill", (center.x+width*1.2, center.y+height*0.1, center.z+depth*1.1), (0.34,0.18,1.0), 180, height*1.4)

# Render one representative frame as a lightweight Blender export check.
# The full 18-frame motion proof is captured later in Godot 4.8 after the
# exported GLB has passed import and runtime validation.
scene.frame_set(37)
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.filepath = os.path.join(RENDER_DIR, "frame_037.png")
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
