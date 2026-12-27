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
pink = emission_material("VFX | Hot crystal core", (1.0, 0.12, 0.62), 4.8)
pale = emission_material("VFX | Arc white-hot centre", (1.0, 0.48, 0.82), 6.5)
violet = emission_material("VFX | Deep violet energy", (0.25, 0.015, 1.0), 2.5)
cyan = emission_material("VFX | Electric cyan voxel", (0.015, 0.58, 1.0), 4.2)
cyan_hot = emission_material("VFX | Ice cyan core", (0.22, 0.88, 1.0), 5.2)
mist_bright = mist_material("VFX | Pink mist bright", (1.0, 0.045, 0.48), 1.55, 0.34)
mist_mid = mist_material("VFX | Pink mist mid", (1.0, 0.045, 0.48), 1.15, 0.22)
mist_soft = mist_material("VFX | Pink mist soft", (1.0, 0.045, 0.48), 0.8, 0.12)
mist_cyan_bright = mist_material("VFX | Cyan mist bright", (0.015, 0.58, 1.0), 1.45, 0.31)
mist_cyan_mid = mist_material("VFX | Cyan mist mid", (0.015, 0.58, 1.0), 1.05, 0.19)
mist_cyan_soft = mist_material("VFX | Cyan mist soft", (0.015, 0.58, 1.0), 0.75, 0.10)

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
    # A non-rotating anchor lets the mist stay behind an upward-moving cube
    # instead of spinning with the shard. The layered puffs fade as the cube
    # drifts farther away from the soldier.
    anchor = bpy.data.objects.new(name, None)
    scene.collection.objects.link(anchor)
    trail_offset = Vector((0.0, size * 0.75, 0.0))
    anchor.location = start - trail_offset
    anchor.scale = (0.001, 0.001, 0.001)
    anchor.keyframe_insert(data_path="location", frame=1)
    anchor.keyframe_insert(data_path="scale", frame=1)
    anchor.location = start + drift * 0.38 - trail_offset
    anchor.scale = (1.0, 1.0, 1.0)
    anchor.keyframe_insert(data_path="location", frame=8 + start_frame)
    anchor.keyframe_insert(data_path="scale", frame=8 + start_frame)
    anchor.location = start + drift * 0.80 - trail_offset
    anchor.scale = (0.58, 0.58, 0.58)
    anchor.keyframe_insert(data_path="location", frame=49 + start_frame)
    anchor.keyframe_insert(data_path="scale", frame=49 + start_frame)
    anchor.scale = (0.001, 0.001, 0.001)
    anchor.keyframe_insert(data_path="scale", frame=min(73, 66 + start_frame))
    add_mist_puffs(anchor, name, layers, size * 0.82, Vector((1.0, 1.0, 1.0)))

# Use a few short, separated neon accents. Their small angular spans keep
# them reading as broken voxel-energy marks instead of continuous orbit rings.
rail_levels = (0.28, 0.68)
rail_segments = 4
for level_index, height_factor in enumerate(rail_levels):
    for segment_index in range(rail_segments):
        angle_start = math.tau * segment_index / rail_segments + level_index * 0.17
        points = []
        for sample in range(18):
            t = sample / 17.0
            angle = angle_start + (t - 0.5) * 0.12
            shell = shell_point(angle, clearance * 0.22)
            y = minimum.y + height * height_factor + math.sin(t * math.pi) * height * 0.008
            points.append(Vector((shell.x, y, shell.y)))
        rail = curve_object(
            "VFX_SegmentedNeonRail_%02d_%02d" % (level_index, segment_index),
            points,
            width * (0.0065 if segment_index % 3 else 0.0085),
            cyan if (segment_index + level_index) % 5 == 0 else magenta,
            origin=center
        )
        animate_rotation(rail, 1, 0.025 if segment_index % 2 else -0.025, angle_start)
        animate_pulse(rail, 0.94, 1.06)

# The voxel fragments remain the dominant moving effect; long perimeter slashes and arcs are omitted.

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

# Voxel bursts are distributed in clusters around the full outside silhouette.
# Every path starts beyond the radial clearance shell and then travels farther
# out while rising; no fragment is emitted from inside the character.
rng = random.Random(1809)
cluster_count = 14
fragments_per_cluster = 6
fragment_index = 0
for cluster_index in range(cluster_count):
    anchor_angle = math.tau * cluster_index / cluster_count
    height_band = (0.16, 0.29, 0.46, 0.63, 0.79, 0.91)[cluster_index % 6]
    for local_index in range(fragments_per_cluster):
        angle = anchor_angle + rng.uniform(-0.07, 0.07)
        radial = Vector((math.cos(angle), 0.0, math.sin(angle)))
        size = width * rng.uniform(0.014, 0.032)
        if local_index == 0 and cluster_index % 2 == 0:
            size *= 1.28
        shell = shell_point(angle, size * rng.uniform(0.42, 0.62))
        start = Vector((
            shell.x,
            minimum.y + height * (height_band + rng.uniform(-0.045, 0.045)),
            shell.y
        ))
        drift = Vector((
            radial.x * rng.uniform(0.04, 0.085),
            height * rng.uniform(0.11, 0.20),
            radial.z * rng.uniform(0.04, 0.085)
        ))
        dimensions = Vector((
            size * rng.uniform(0.72, 1.18),
            size * rng.uniform(0.78, 1.42),
            size * rng.uniform(0.72, 1.18)
        ))
        palette_roll = rng.random()
        if palette_roll < 0.20:
            material = cyan_hot
        elif palette_roll < 0.34:
            material = cyan
        elif palette_roll < 0.54:
            material = pale
        else:
            material = pink if local_index % 2 else magenta
        start_frame = rng.randint(0, 7)
        rotation = (
            rng.uniform(-0.8, 0.8),
            rng.uniform(-math.pi, math.pi),
            rng.uniform(-0.8, 0.8)
        )
        fragment = add_voxel_cube(
            "VFX_VoxelBurst_%03d" % fragment_index,
            start,
            dimensions,
            material,
            bevel=0.10
        )
        animate_voxel_fragment(fragment, start, drift, dimensions, rotation, start_frame)

        if material in (cyan, cyan_hot):
            mist_layers = [
                (mist_cyan_bright, size * 1.0, 0.72),
                (mist_cyan_mid, size * 2.0, 0.94),
                (mist_cyan_soft, size * 3.1, 1.14),
            ]
        else:
            mist_layers = [
                (mist_bright, size * 1.0, 0.72),
                (mist_mid, size * 2.0, 0.94),
                (mist_soft, size * 3.1, 1.14),
            ]
        make_mist_trail(
            "VFX_MistTrail_%03d" % fragment_index,
            start,
            drift,
            size,
            start_frame,
            mist_layers
        )

        # Half of the chunks leave a slim, same-colour rectangular energy tail.
        # It follows the same upward path and fades before the particle vanishes.
        if fragment_index % 2 == 0:
            trail_dimensions = Vector((size * 0.20, size * rng.uniform(2.4, 3.6), size * 0.20))
            trail_start = start - Vector((0.0, size * 1.25, 0.0))
            trail = add_voxel_cube(
                "VFX_VoxelStreak_%03d" % fragment_index,
                trail_start,
                trail_dimensions,
                material,
                bevel=0.08
            )
            trail_drift = drift * 0.88
            animate_voxel_fragment(
                trail,
                trail_start,
                trail_drift,
                trail_dimensions,
                rotation,
                start_frame
            )
        fragment_index += 1

print("VFX_VOXEL_BURSTS", fragment_index, "mist trails", fragment_index, "short neon accents", rail_levels.__len__() * rail_segments)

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
