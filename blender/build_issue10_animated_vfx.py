import bpy
import math
import os
import sys
import random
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
clearance = max(height * 0.045, 0.05)
shell_radius_x = width * 0.5 + clearance
shell_radius_z = depth * 0.5 + clearance

def shell_point(angle, extra=0.0):
    # Intersect the radial direction with an expanded rectangle around the
    # complete X/Z footprint. This hugs the armour more closely than a
    # half-diagonal circle while retaining a measured clearance on every side.
    c = math.cos(angle)
    s = math.sin(angle)
    limit_x = shell_radius_x + extra
    limit_z = shell_radius_z + extra
    radial_scale = min(
        limit_x / max(abs(c), 0.00001),
        limit_z / max(abs(s), 0.00001)
    )
    return Vector((
        center.x + c * radial_scale,
        center.z + s * radial_scale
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
    # Use blended transparency so the same soft puffs remain translucent
    # in both the Blender render and the exported glTF material.
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        try:
            mat.surface_render_method = "DITHERED"
        except Exception:
            pass
    return mat

magenta = emission_material("VFX | Magenta plasma", (1.0, 0.018, 0.36), 3.2)
pink = emission_material("VFX | Hot crystal core", (1.0, 0.12, 0.62), 6.2)
pale = emission_material("VFX | Arc white-hot centre", (1.0, 0.48, 0.82), 8.0)
violet = emission_material("VFX | Deep violet energy", (0.25, 0.015, 1.0), 3.3)
cyan = emission_material("VFX | Electric cyan voxel", (0.015, 0.58, 1.0), 5.2)
cyan_hot = emission_material("VFX | Ice cyan core", (0.22, 0.88, 1.0), 6.4)
mist_bright = mist_material("VFX | Pink mist bright", (1.0, 0.045, 0.48), 0.55, 0.12)
mist_mid = mist_material("VFX | Pink mist mid", (1.0, 0.045, 0.48), 0.30, 0.06)
mist_soft = mist_material("VFX | Pink mist soft", (1.0, 0.045, 0.48), 0.15, 0.03)
mist_cyan_bright = mist_material("VFX | Cyan mist bright", (0.015, 0.58, 1.0), 0.50, 0.11)
mist_cyan_mid = mist_material("VFX | Cyan mist mid", (0.015, 0.58, 1.0), 0.28, 0.055)
mist_cyan_soft = mist_material("VFX | Cyan mist soft", (0.015, 0.58, 1.0), 0.14, 0.028)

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

def make_mist_trail(name, start, drift, size, start_frame, layers):
    # The local +Y axis follows the particle's outward/upward travel so the
    # puffs sit behind it along the same trajectory, like the reference exhaust.
    anchor = bpy.data.objects.new(name, None)
    scene.collection.objects.link(anchor)
    direction = drift.normalized()
    anchor.rotation_euler = direction.to_track_quat("Y", "Z").to_euler()
    # Place the mist anchor ahead of the fragment so its puffs trail backward
    # but remain outside the body clearance shell even at the first visible frame.
    trail_ahead = size * 2.10
    anchor.location = start + direction * trail_ahead
    anchor.scale = (0.001, 0.001, 0.001)
    anchor.keyframe_insert(data_path="location", frame=1)
    anchor.keyframe_insert(data_path="scale", frame=1)
    anchor.location = start + drift * 0.45 + direction * trail_ahead
    anchor.scale = (1.0, 1.0, 1.0)
    anchor.keyframe_insert(data_path="location", frame=8 + start_frame)
    anchor.keyframe_insert(data_path="scale", frame=8 + start_frame)
    anchor.location = start + drift + direction * trail_ahead
    anchor.scale = (0.62, 0.62, 0.62)
    anchor.keyframe_insert(data_path="location", frame=49 + start_frame)
    anchor.keyframe_insert(data_path="scale", frame=49 + start_frame)
    anchor.scale = (0.001, 0.001, 0.001)
    anchor.keyframe_insert(data_path="scale", frame=min(73, 66 + start_frame))
    add_mist_puffs(anchor, name, layers, size * 0.68, Vector((1.0, 1.0, 1.0)))

# No orbit bands, perimeter rails, or continuous arcs: the effect is built
# from directional voxel plumes emitted at a handful of points on the armour.

def add_voxel_cube(name, location, dimensions, material, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    bevel_modifier = obj.modifiers.new("VoxelEdgeChamfer", "BEVEL")
    bevel_modifier.width = bevel
    bevel_modifier.segments = 1
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel_modifier.name)
    obj.scale = dimensions
    obj.data.materials.append(material)
    return obj

def animate_voxel_fragment(obj, start, drift, dimensions, rotation, start_frame):
    # Staggered scale-in/out makes each chunk blink into a bright cube, then
    # drift up/outward and disappear like the voxel debris in the reference.
    obj.location = start
    obj.rotation_euler = rotation
    obj.scale = dimensions * 0.001
    obj.keyframe_insert(data_path="location", frame=1)
    obj.keyframe_insert(data_path="rotation_euler", frame=1)
    obj.keyframe_insert(data_path="scale", frame=1)
    obj.location = start + drift * 0.45
    obj.rotation_euler = (
        rotation[0] + 0.85,
        rotation[1] + 1.15,
        rotation[2] - 0.72
    )
    obj.scale = dimensions
    obj.keyframe_insert(data_path="location", frame=8 + start_frame)
    obj.keyframe_insert(data_path="rotation_euler", frame=8 + start_frame)
    obj.keyframe_insert(data_path="scale", frame=8 + start_frame)
    obj.location = start + drift
    obj.rotation_euler = (
        rotation[0] + 1.55,
        rotation[1] + 2.2,
        rotation[2] - 1.35
    )
    obj.scale = dimensions * 0.82
    obj.keyframe_insert(data_path="location", frame=49 + start_frame)
    obj.keyframe_insert(data_path="rotation_euler", frame=49 + start_frame)
    obj.keyframe_insert(data_path="scale", frame=49 + start_frame)
    obj.scale = dimensions * 0.001
    obj.keyframe_insert(data_path="scale", frame=min(73, 66 + start_frame))

# Concentrated energy jets inspired by the reference image:
# two shoulder crystal emitters, two lower-leg/boot emitters, and a small
# crest fountain. Each emits a tapered stream of cubes and gem-like shards.
# All emitters use the measured outer X/Z shell, so particles never start
# inside the soldier's armour.
rng = random.Random(1810)
emitter_specs = [
    {"name":"LeftShoulder",  "angle":0.0,       "height":0.79, "count":22, "up":0.27, "out":0.17, "palette":"pink"},
    {"name":"RightShoulder", "angle":math.pi,   "height":0.79, "count":22, "up":0.27, "out":0.17, "palette":"pink"},
    {"name":"LeftBoot",      "angle":0.0,       "height":0.105,"count":16, "up":0.37, "out":0.20, "palette":"pink"},
    {"name":"RightBoot",     "angle":math.pi,   "height":0.105,"count":16, "up":0.37, "out":0.20, "palette":"pink"},
    {"name":"CrestFountain", "angle":math.pi/2, "height":0.965,"count":18, "up":0.20, "out":0.11, "palette":"mixed"},
]
fragment_index = 0
mist_count = 0

for emitter in emitter_specs:
    base_angle = emitter["angle"]
    emitter_y = minimum.y + height * emitter["height"]
    tangential = Vector((-math.sin(base_angle), 0.0, math.cos(base_angle)))
    for local_index in range(emitter["count"]):
        # A narrow cone keeps each emitter visually coherent, with a few wider
        # pieces around its edges like the separated cubes in the car reference.
        angle = base_angle + rng.gauss(0.0, 0.085)
        radial = Vector((math.cos(angle), 0.0, math.sin(angle)))
        size = width * rng.uniform(0.021, 0.052)
        if local_index % 9 == 0:
            size *= rng.uniform(1.28, 1.52)  # larger hero crystal
        elif local_index % 5 == 0:
            size *= rng.uniform(0.58, 0.78)  # fine sparks
        extra = size * 0.72 + clearance * 0.12
        cross_spread = tangential * rng.uniform(-width * 0.022, width * 0.022)
        if emitter["name"] == "CrestFountain":
            # The crown source starts above the helmet instead of on the body shell.
            start = Vector((
                center.x + cross_spread.x,
                maximum.y + clearance + size * 0.82,
                center.z + cross_spread.z
            ))
        else:
            shell = shell_point(angle, extra)
            start = Vector((
                shell.x + cross_spread.x,
                emitter_y + rng.uniform(-height * 0.028, height * 0.028),
                shell.y + cross_spread.z
            ))
        if emitter["name"] == "CrestFountain":
            drift = Vector((
                rng.uniform(-width * 0.045, width * 0.045),
                height * rng.uniform(emitter["up"] * 0.80, emitter["up"] * 1.35),
                rng.uniform(-depth * 0.045, depth * 0.045)
            ))
        else:
            drift = (
                radial * rng.uniform(emitter["out"] * 0.68, emitter["out"] * 1.22)
                + Vector((0.0, height * rng.uniform(emitter["up"] * 0.70, emitter["up"] * 1.28), 0.0))
                + tangential * rng.uniform(-width * 0.018, width * 0.018)
            )
        dimensions = Vector((
            size * rng.uniform(0.76, 1.22),
            size * rng.uniform(0.82, 1.38),
            size * rng.uniform(0.76, 1.22)
        ))
        palette_roll = rng.random()
        if emitter["palette"] == "mixed" and palette_roll < 0.24:
            material = cyan_hot if palette_roll < 0.10 else cyan
            mist_layers = [
                (mist_cyan_bright, size * 0.28, 0.50),
                (mist_cyan_mid, size * 0.72, 0.70),
                (mist_cyan_soft, size * 1.20, 0.85),
            ]
        elif palette_roll < 0.12:
            material = pale
            mist_layers = [
                (mist_bright, size * 0.28, 0.50),
                (mist_mid, size * 0.72, 0.70),
                (mist_soft, size * 1.20, 0.85),
            ]
        else:
            material = pink if local_index % 2 else magenta
            mist_layers = [
                (mist_bright, size * 0.28, 0.50),
                (mist_mid, size * 0.72, 0.70),
                (mist_soft, size * 1.20, 0.85),
            ]

        # Alternate beveled cubes with sharper diamonds to echo the floating
        # crystal chunks. The original soldier model stays completely unchanged.
        rotation = (
            rng.uniform(-0.65, 0.65),
            rng.uniform(-math.pi, math.pi),
            rng.uniform(-0.65, 0.65)
        )
        if local_index % 7 == 3:
            rotation = (
                rotation[0] + math.pi * 0.22,
                rotation[1] + math.pi * 0.25,
                rotation[2] + math.pi * 0.22
            )
        fragment = add_voxel_cube(
            "VFX_%s_Voxel_%03d" % (emitter["name"], fragment_index),
            start,
            dimensions,
            material,
            bevel=0.055
        )
        start_frame = rng.randint(0, 7)
        animate_voxel_fragment(fragment, start, drift, dimensions, rotation, start_frame)
        make_mist_trail(
            "VFX_%s_Mist_%03d" % (emitter["name"], fragment_index),
            start,
            drift,
            size,
            start_frame,
            mist_layers
        )
        mist_count += 1

        fragment_index += 1

print("VFX_EMITTER_COUNT", len(emitter_specs), "VOXEL_FRAGMENTS", fragment_index, "DIRECTIONAL_MIST_TRAILS", mist_count)

# Add a controllable animated VFX action range and timeline markers.
scene.timeline_markers.new("Shoulder crystal burst", frame=19)
scene.timeline_markers.new("Boot jet pulse", frame=37)
scene.timeline_markers.new("Crest sparkle fountain", frame=55)
scene.frame_set(1)

# Studio camera and lights for consistent preview renders.
target = center
camera_data = bpy.data.cameras.new("VFX_StudioCamera")
camera = bpy.data.objects.new("VFX_StudioCamera", camera_data)
scene.collection.objects.link(camera)
# Match the front three-quarter side used by the validated V18 beauty render.
camera.location = (center.x - width*1.55, center.y + height*0.90, center.z - depth*7.3)
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.dof.use_dof = False
camera.data.lens = 42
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
