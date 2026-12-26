#!/usr/bin/env python3
"""Build WPN-001 Magenta Pulse Assault Rifle with hybrid hard-surface geometry.

Primary structure uses shaped armour shells, precision bevels and turned mechanical
components. Pixel geometry is retained for the signature magenta energy accents.
"""
from __future__ import annotations

import bpy
import json
import math
import os
import hashlib
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "weapons" / "magenta_pulse_assault_rifle"
PREVIEW_DIR = ROOT / "previews" / "weapons" / "magenta_pulse_assault_rifle"
BLEND_PATH = ASSET_DIR / "magenta_pulse_assault_rifle.blend"
GLB_PATH = ASSET_DIR / "magenta_pulse_assault_rifle.glb"
AUDIT_PATH = PREVIEW_DIR / "magenta_pulse_assault_rifle_stage1_audit.json"
GRID = 0.018
SOURCE_SHA256 = "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"

# Reference-fit transforms preserve the uniform 18 mm voxel grid. The forward
# assembly is shortened toward the receiver; lower modules are proportioned and
# seated closer to the receiver; optic and grip remain separately pivotable.
FORE_END_ANCHOR = -13
FORE_END_X_SCALE = 0.85
FORE_END_ANCHOR_M = FORE_END_ANCHOR * GRID


def map_asset_voxel(name: str, x: int, y: int, z: int):
    if x < FORE_END_ANCHOR:
        x = round(FORE_END_ANCHOR + (x - FORE_END_ANCHOR) * FORE_END_X_SCALE)
    if name in ("Mag", "MagazineDetails"):
        x += 3
        z = round(-4 + (z + 4) * 0.75 + 3)
    elif name in ("PistolGrip", "GripTexture"):
        x += 4
        z = round(-8 + (z + 8) * 0.75 + 3)
    elif name in ("Optic", "OpticEnergy"):
        x += 6
        z = round(11 + (z - 11) * 0.80)
    return (x, y, z)


def map_asset_world_x(x: float) -> float:
    if x < FORE_END_ANCHOR_M:
        return FORE_END_ANCHOR_M + (x - FORE_END_ANCHOR_M) * FORE_END_X_SCALE
    return x

# Face corners are expressed in voxel-local [0, 1] coordinates, ordered outwards.
FACES = [
    ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
    ((-1, 0, 0), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0))),
    ((0, 1, 0), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0))),
    ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
    ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
    ((0, 0, -1), ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0))),
]


class Voxels:
    """Integer-grid occupancy for one logically separate, exportable mesh part."""
    def __init__(self, name: str):
        self.name = name
        self.cells: set[tuple[int, int, int]] = set()

    def box(self, x0, x1, y0, y1, z0, z1):
        """Add a half-open integer-grid cuboid."""
        for x in range(int(x0), int(x1)):
            for y in range(int(y0), int(y1)):
                for z in range(int(z0), int(z1)):
                    self.cells.add((x, y, z))

    def beam(self, a, b, width=1, depth=1):
        """Add a stepped, axis-aligned-grid beam between voxel-centre points."""
        ax, ay, az = a
        bx, by, bz = b
        steps = max(abs(bx - ax), abs(by - ay), abs(bz - az), 1)
        offsets_w = range(-(width // 2), -(width // 2) + width)
        offsets_d = range(-(depth // 2), -(depth // 2) + depth)
        for i in range(steps + 1):
            t = i / steps
            cx = round(ax + (bx - ax) * t)
            cy = round(ay + (by - ay) * t)
            cz = round(az + (bz - az) * t)
            # Choose the two cross-section axes from the dominant beam direction.
            delta = (abs(bx - ax), abs(by - ay), abs(bz - az))
            axis = delta.index(max(delta))
            if axis == 0:
                for oy in offsets_w:
                    for oz in offsets_d:
                        self.cells.add((cx, cy + oy, cz + oz))
            elif axis == 1:
                for ox in offsets_w:
                    for oz in offsets_d:
                        self.cells.add((cx + ox, cy, cz + oz))
            else:
                for ox in offsets_w:
                    for oy in offsets_d:
                        self.cells.add((cx + ox, cy + oy, cz))


def make_voxel_object(name: str, vox: Voxels, collection, material, pivot=(0, 0, 0)):
    """Create one culled, material-batched mesh and place its origin at a useful pivot."""
    if not vox.cells:
        raise RuntimeError(f"No geometry generated for {name}")
    verts = []
    faces = []
    mapped_cells = {map_asset_voxel(name, *cell) for cell in vox.cells}
    p = Vector(map_asset_voxel(name, *pivot)) * GRID
    for cell in sorted(mapped_cells):
        cx, cy, cz = cell
        for direction, corners in FACES:
            neighbor = (cx + direction[0], cy + direction[1], cz + direction[2])
            if neighbor in vox.cells:
                continue
            start = len(verts)
            for vx, vy, vz in corners:
                verts.append((
                    (cx + vx) * GRID - p.x,
                    (cy + vy) * GRID - p.y,
                    (cz + vz) * GRID - p.z,
                ))
            faces.append((start, start + 1, start + 2, start + 3))
    mesh = bpy.data.meshes.new(f"{name}_GridMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update(calc_edges=True)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = p
    obj.data.materials.append(material)
    obj["construction"] = "exposed-face-culled uniform voxel grid"
    obj["grid_size_m"] = GRID
    obj["grid_cells"] = len(vox.cells)
    obj["pivot_role"] = "origin placed at functional animation location" if pivot != (0, 0, 0) else "asset datum"
    return obj


def add_cube(name, location, scale, material, collection, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("Small square edge softening", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    return obj


def point_camera(camera, target):
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()


def make_material(name, color, metallic=0.0, roughness=0.65, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def srgb_hex(value):
    """Convert an sRGB hex colour to Blender's linear RGB values."""
    value = value.lstrip("#")
    rgb = [int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)


def make_cube_batch(name, specs, material, collection):
    """Batch many independent rectangular voxels into one draw-call-friendly mesh."""
    vertices, faces = [], []
    cube_faces = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                  (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
    for location, dimensions in specs:
        original_x, y, z = location
        x = map_asset_world_x(original_x)
        sx, sy, sz = (d * 0.5 for d in dimensions)
        base = len(vertices)
        vertices.extend(((x-sx,y-sy,z-sz),(x+sx,y-sy,z-sz),(x+sx,y+sy,z-sz),(x-sx,y+sy,z-sz),
                         (x-sx,y-sy,z+sz),(x+sx,y-sy,z+sz),(x+sx,y+sy,z+sz),(x-sx,y+sy,z+sz)))
        faces.extend(tuple(base + i for i in face) for face in cube_faces)
    mesh = bpy.data.meshes.new(name + "_BatchedMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update(calc_edges=True)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if material:
        mesh.materials.append(material)
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "batched pixel-block geometry"
    return obj


def add_profile_mesh(name, points_xz, depth, material, collection, y_center=0.0,
                     bevel=0.007, bevel_segments=3, pivot=(0.0, 0.0, 0.0)):
    """Extrude a designed X/Z armour profile, then machine the perimeter with a real bevel."""
    import bmesh
    px, py, pz = pivot
    count = len(points_xz)
    vertices = []
    for y in (y_center - depth * 0.5, y_center + depth * 0.5):
        vertices.extend((x - px, y - py, z - pz) for x, z in points_xz)
    faces = [tuple(range(count)), tuple(range(count, count * 2))[::-1]]
    for index in range(count):
        nxt = (index + 1) % count
        faces.append((index, nxt, count + nxt, count + index))
    mesh = bpy.data.meshes.new(name + "_ProfileMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update(calc_edges=True)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = pivot
    mesh.materials.append(material)
    if bevel > 0:
        mod = obj.modifiers.new("Machined perimeter radii", "BEVEL")
        mod.width = bevel
        mod.segments = bevel_segments
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(28.0)
        mod.harden_normals = True
        normal = obj.modifiers.new("Weighted hard-surface normals", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "bevelled_extruded_hard_surface_profile"
    obj["profile_depth_m"] = depth
    return obj


def add_rounded_box(name, location, dimensions, material, collection, bevel=0.006, segments=3):
    """A small number of chamfered machined parts; never used as the primary body silhouette."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for owner in list(obj.users_collection):
        owner.objects.unlink(obj)
    collection.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    if bevel > 0:
        mod = obj.modifiers.new("Precision chamfers", "BEVEL")
        mod.width = min(bevel, min(dimensions) * 0.22)
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.harden_normals = True
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "chamfered_precision_detail"
    return obj


def add_cylinder_x(name, x, y, z, radius, length, material, collection, sides=48, bevel=0.003):
    """Machined barrel/collar cylinder whose axis is the weapon's X axis."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sides, radius=radius, depth=length,
        end_fill_type="NGON", location=(x, y, z),
        rotation=(0.0, math.pi * 0.5, 0.0),
    )
    obj = bpy.context.object
    obj.name = name
    for owner in list(obj.users_collection):
        owner.objects.unlink(obj)
    collection.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    if bevel > 0:
        mod = obj.modifiers.new("Turned edge radius", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.limit_method = "ANGLE"
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "turned_cylindrical_mechanical_part"
    return obj


def add_rod_between(name, point_a, point_b, radius, material, collection, sides=12):
    """Taper-free low-poly structural strut with a rounded machined cross-section."""
    a, b = Vector(point_a), Vector(point_b)
    delta = b - a
    length = delta.length
    if length < 1e-5:
        raise ValueError("Structural rod has zero length: " + name)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sides, radius=radius, depth=length,
        location=(a + b) * 0.5,
        rotation=delta.to_track_quat("Z", "Y").to_euler(),
    )
    obj = bpy.context.object
    obj.name = name
    for owner in list(obj.users_collection):
        owner.objects.unlink(obj)
    collection.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    mod = obj.modifiers.new("Strut end radii", "BEVEL")
    mod.width = min(radius * 0.22, 0.006)
    mod.segments = 2
    obj.modifiers.new("Strut weighted normals", "WEIGHTED_NORMAL")
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "circular_section_skeletal_strut"
    return obj


def add_torus_arc(name, x, y, z, major_radius, tube_radius, angle_start, angle_end,
                  material, collection, arc_segments=36, tube_segments=10):
    """Build a true circular X-axis energy collar or a separated luminous arc segment."""
    import bmesh
    vertices, faces = [], []
    for i in range(arc_segments + 1):
        theta = angle_start + (angle_end - angle_start) * (i / arc_segments)
        ct, st = math.cos(theta), math.sin(theta)
        # Rounded-square superellipse gives the collars a machined, faceted energy profile.
        ct = math.copysign(abs(ct) ** 0.82, ct)
        st = math.copysign(abs(st) ** 0.82, st)
        for j in range(tube_segments):
            phi = (2.0 * math.pi * j) / tube_segments
            radial = major_radius + tube_radius * math.sin(phi)
            vertices.append((
                x + tube_radius * math.cos(phi),
                y + radial * ct,
                z + radial * st,
            ))
    for i in range(arc_segments):
        for j in range(tube_segments):
            jn = (j + 1) % tube_segments
            a = i * tube_segments + j
            b = (i + 1) * tube_segments + j
            c = (i + 1) * tube_segments + jn
            d = i * tube_segments + jn
            faces.append((a, b, c, d))
    mesh = bpy.data.meshes.new(name + "_ArcMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update(calc_edges=True)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    mesh.materials.append(material)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "segmented_circular_energy_collar"
    return obj


def add_small_fastener(name, location, radius, material, collection):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=8, radius=radius, location=location
    )
    obj = bpy.context.object
    obj.name = name
    for owner in list(obj.users_collection):
        owner.objects.unlink(obj)
    collection.objects.link(obj)
    obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    obj["asset_id"] = "WPN-001"
    obj["construction"] = "low_profile_fastener"
    return obj


def build_weapon(asset_collection, materials):
    """Hybrid hard-surface WPN-001: shaped shells, turned mechanisms and retained pixel-energy accents."""
    # Longitudinal X axis: muzzle negative, shoulder stock positive. Z is vertical.
    # The named receiver, magazine, slide and trigger remain independent functional parts.
    objects = {}

    # Main receiver: a single faceted, bevelled shell rather than stacked cuboids.
    body = add_profile_mesh(
        "Body",
        [(-0.345, 0.070), (-0.275, 0.132), (-0.190, 0.153),
         (0.190, 0.145), (0.315, 0.100), (0.405, 0.028),
         (0.386, -0.080), (0.275, -0.145), (-0.205, -0.145),
         (-0.300, -0.105), (-0.352, -0.018)],
        0.285, materials["Gunmetal"], asset_collection, bevel=0.012,
        bevel_segments=4,
    )
    body["pivot_role"] = "receiver centre / weapon datum"
    objects["Body"] = body

    # Forward barrel and concentric machined muzzle hardware.
    add_cylinder_x("BarrelCore", -0.665, 0.0, 0.012, 0.060, 0.970,
                   materials["BlackSteel"], asset_collection, sides=64, bevel=0.004)
    add_cylinder_x("BarrelForwardSleeve", -1.045, 0.0, 0.012, 0.073, 0.285,
                   materials["Gunmetal"], asset_collection, sides=64, bevel=0.006)
    add_cylinder_x("MuzzleBrakeOuter", -1.177, 0.0, 0.012, 0.091, 0.105,
                   materials["MachinedSteel"], asset_collection, sides=48, bevel=0.008)
    add_cylinder_x("MuzzleBrakeCore", -1.225, 0.0, 0.012, 0.059, 0.020,
                   materials["BlackSteel"], asset_collection, sides=48, bevel=0.002)
    add_cylinder_x("MuzzleInnerBore", -1.238, 0.0, 0.012, 0.035, 0.008,
                   materials["EnergyCore"], asset_collection, sides=48, bevel=0.001)
    for index, x in enumerate((-1.115, -1.070, -0.920)):
        add_cylinder_x("BarrelTurnedCollar_%02d" % index, x, 0.0, 0.012,
                       0.078, 0.012, materials["BlackSteel"], asset_collection,
                       sides=48, bevel=0.002)

    # Sculpted fore-end chassis and wine-red outer armour fairings.
    add_profile_mesh(
        "HandguardChassis",
        [(-1.005, 0.048), (-0.958, 0.105), (-0.875, 0.119),
         (-0.365, 0.116), (-0.288, 0.068), (-0.294, -0.062),
         (-0.380, -0.105), (-0.925, -0.094), (-1.015, -0.035)],
        0.218, materials["BlackSteel"], asset_collection, bevel=0.010,
        bevel_segments=4,
    )
    hand_pts = [
        (-0.975, 0.062), (-0.914, 0.094), (-0.405, 0.094),
        (-0.330, 0.056), (-0.355, -0.048), (-0.900, -0.075),
        (-0.988, -0.030),
    ]
    add_profile_mesh("HandguardArmourNear", hand_pts, 0.030,
                     materials["Burgundy"], asset_collection, y_center=-0.128,
                     bevel=0.008, bevel_segments=4)
    add_profile_mesh("HandguardArmourFar", hand_pts, 0.030,
                     materials["Burgundy"], asset_collection, y_center=0.128,
                     bevel=0.008, bevel_segments=4)
    # Lower fore-end and upper shoulder inserts break the long shell into designed surfaces.
    add_profile_mesh(
        "HandguardLowerSkid",
        [(-0.900, -0.075), (-0.820, -0.112), (-0.435, -0.112),
         (-0.355, -0.070), (-0.395, -0.052), (-0.840, -0.066)],
        0.035, materials["ArmorShadow"], asset_collection, y_center=-0.125,
        bevel=0.006, bevel_segments=3,
    )
    add_profile_mesh(
        "HandguardUpperShoulder",
        [(-0.915, 0.095), (-0.850, 0.139), (-0.425, 0.139),
         (-0.360, 0.098), (-0.400, 0.082), (-0.850, 0.086)],
        0.045, materials["PlumHighlight"], asset_collection, y_center=0.0,
        bevel=0.006, bevel_segments=3,
    )

    # True circular segmented energy collars. Six separated hot-pink arc bars per ring.
    for ring_index, x in enumerate((-0.835, -0.685, -0.535)):
        add_torus_arc("EnergyCoilFrame_%02d" % ring_index, x, 0.0, 0.010,
                      0.126, 0.014, 0.0, 2.0 * math.pi,
                      materials["BlackSteel"], asset_collection,
                      arc_segments=72, tube_segments=12)
        add_torus_arc("EnergyCoilInnerTrim_%02d" % ring_index, x, 0.0, 0.010,
                      0.112, 0.0055, 0.0, 2.0 * math.pi,
                      materials["MachinedSteel"], asset_collection,
                      arc_segments=64, tube_segments=8)
        for segment in range(6):
            start = (2.0 * math.pi * segment / 6.0) + 0.075
            end = (2.0 * math.pi * (segment + 1) / 6.0) - 0.075
            add_torus_arc(
                "EnergyCoilGlow_%02d_%02d" % (ring_index, segment),
                x, 0.0, 0.010, 0.133, 0.0095, start, end,
                materials["EnergyMagenta"], asset_collection,
                arc_segments=14, tube_segments=10,
            )
    # Discrete hot-pink terminals make the rings read as powered segmented hardware.
    for index, x in enumerate((-0.835, -0.685, -0.535)):
        add_rounded_box("CoilTerminal_%02d" % index, (x, -0.137, 0.015),
                        (0.055, 0.014, 0.020), materials["EnergyHotPink"],
                        asset_collection, bevel=0.005, segments=3)

    # Side fairing details: inset vent field, tapered rails, screws and segmented energy trace.
    add_profile_mesh(
        "HandguardVentInset",
        [(-0.845, 0.027), (-0.785, 0.050), (-0.470, 0.050),
         (-0.420, 0.022), (-0.460, -0.018), (-0.800, -0.018)],
        0.012, materials["ArmorShadow"], asset_collection, y_center=-0.151,
        bevel=0.003, bevel_segments=2,
    )
    for i in range(5):
        x = -0.785 + i * 0.064
        add_rounded_box("ForeguardVentFin_%02d" % i, (x, -0.160, 0.014),
                        (0.034, 0.010, 0.010), materials["MachinedSteel"],
                        asset_collection, bevel=0.003, segments=2)
    for i, x in enumerate((-0.910, -0.455, -0.355)):
        add_small_fastener("ForeguardFastener_%02d" % i, (x, -0.153, -0.052),
                           0.009, materials["MachinedSteel"], asset_collection)
    add_rounded_box("ForeguardEnergyChannel", (-0.665, -0.157, -0.061),
                    (0.375, 0.012, 0.009), materials["EnergyHotPink"],
                    asset_collection, bevel=0.004, segments=3)

    # Machined top and lower rails. The tooth profile remains small and deliberate.
    add_rounded_box("TopRailSpine", (-0.625, 0.0, 0.158),
                    (0.720, 0.078, 0.035), materials["BlackSteel"],
                    asset_collection, bevel=0.008, segments=3)
    for i in range(15):
        x = -0.955 + i * 0.047
        add_rounded_box("TopRailTooth_%02d" % i, (x, 0.0, 0.181),
                        (0.024, 0.094, 0.020), materials["MachinedSteel"],
                        asset_collection, bevel=0.004, segments=2)
    add_rounded_box("LowerRailSpine", (-0.650, 0.0, -0.118),
                    (0.560, 0.060, 0.026), materials["BlackSteel"],
                    asset_collection, bevel=0.006, segments=3)
    for i in range(9):
        x = -0.880 + i * 0.055
        add_rounded_box("LowerRailLug_%02d" % i, (x, 0.0, -0.137),
                        (0.022, 0.078, 0.014), materials["MachinedSteel"],
                        asset_collection, bevel=0.003, segments=2)

    # Receiver side armour is a shaped shell with bevelled shoulders and inset mechanical bays.
    receiver_pts = [
        (-0.302, 0.062), (-0.235, 0.112), (0.175, 0.113),
        (0.285, 0.070), (0.332, 0.022), (0.292, -0.040),
        (0.170, -0.076), (-0.190, -0.086), (-0.287, -0.052),
    ]
    add_profile_mesh("ReceiverArmourNear", receiver_pts, 0.034,
                     materials["Burgundy"], asset_collection, y_center=-0.157,
                     bevel=0.009, bevel_segments=4)
    add_profile_mesh("ReceiverArmourFar", receiver_pts, 0.034,
                     materials["Burgundy"], asset_collection, y_center=0.157,
                     bevel=0.009, bevel_segments=4)
    add_profile_mesh(
        "ReceiverLowerCheek",
        [(-0.190, -0.082), (-0.090, -0.127), (0.190, -0.127),
         (0.270, -0.080), (0.180, -0.060), (-0.115, -0.060)],
        0.026, materials["ArmorShadow"], asset_collection, y_center=-0.165,
        bevel=0.006, bevel_segments=3,
    )
    # Recessed ejection port and a separate raised sliding cover with a true opening.
    add_rounded_box("EjectionPortRecess", (0.124, -0.179, 0.027),
                    (0.190, 0.012, 0.070), materials["ArmorShadow"],
                    asset_collection, bevel=0.010, segments=4)
    add_rounded_box("EjectionPortWell", (0.124, -0.187, 0.027),
                    (0.138, 0.006, 0.038), materials["BlackSteel"],
                    asset_collection, bevel=0.009, segments=4)
    slide = add_profile_mesh(
        "Slide",
        [(0.005, 0.045), (0.058, 0.084), (0.215, 0.079),
         (0.267, 0.041), (0.225, -0.002), (0.055, 0.004)],
        0.026, materials["MachinedSteel"], asset_collection, y_center=-0.194,
        bevel=0.006, bevel_segments=3, pivot=(0.085, -0.194, 0.040),
    )
    slide["pivot_role"] = "charging-slide travel axis"
    objects["Slide"] = slide
    # Three angled vent apertures and narrow lower inlay, avoiding blocky ornament bands.
    for i in range(3):
        x = 0.015 + i * 0.052
        add_rod_between("ReceiverVent_%02d" % i, (x, -0.190, -0.020),
                        (x + 0.026, -0.190, 0.005), 0.0045,
                        materials["BlackSteel"], asset_collection, sides=8)
    add_rounded_box("ReceiverEnergyRoute", (0.004, -0.181, -0.058),
                    (0.285, 0.012, 0.012), materials["EnergyHotPink"],
                    asset_collection, bevel=0.005, segments=3)
    for i, x in enumerate((-0.245, -0.190, 0.245, 0.300)):
        add_small_fastener("ReceiverFastener_%02d" % i, (x, -0.180, 0.083),
                           0.008, materials["MachinedSteel"], asset_collection)

    # Optic: sloped shroud, dark glass surround and a luminous inset lens.
    add_rounded_box("OpticMount", (0.005, 0.0, 0.173),
                    (0.215, 0.112, 0.045), materials["BlackSteel"],
                    asset_collection, bevel=0.009, segments=4)
    add_profile_mesh(
        "OpticHousing",
        [(-0.145, 0.202), (-0.112, 0.285), (-0.066, 0.355),
         (0.076, 0.355), (0.137, 0.294), (0.151, 0.210),
         (0.080, 0.194), (-0.080, 0.194)],
        0.148, materials["BlackSteel"], asset_collection,
        bevel=0.012, bevel_segments=4,
    )
    add_profile_mesh(
        "OpticLensRim",
        [(-0.094, 0.290), (-0.052, 0.324), (0.055, 0.324),
         (0.100, 0.280), (0.070, 0.260), (-0.065, 0.274)],
        0.012, materials["MachinedSteel"], asset_collection,
        y_center=-0.081, bevel=0.006, bevel_segments=3,
    )
    add_profile_mesh(
        "OpticEnergyLens",
        [(-0.066, 0.294), (-0.036, 0.306), (0.040, 0.306),
         (0.074, 0.278), (0.048, 0.265), (-0.045, 0.285)],
        0.009, materials["EnergyHotPink"], asset_collection,
        y_center=-0.091, bevel=0.004, bevel_segments=3,
    )
    add_rounded_box("OpticTopArmor", (0.005, 0.0, 0.365),
                    (0.184, 0.170, 0.028), materials["ArmorShadow"],
                    asset_collection, bevel=0.009, segments=3)
    add_rounded_box("OpticTopLens", (0.005, -0.002, 0.381),
                    (0.086, 0.096, 0.010), materials["EnergyMagenta"],
                    asset_collection, bevel=0.008, segments=3)

    # Front and rear iron sights with tapered posts and thin apertures.
    add_profile_mesh(
        "FrontIronSight",
        [(-0.988, 0.177), (-0.974, 0.236), (-0.946, 0.236),
         (-0.930, 0.177), (-0.946, 0.169)],
        0.040, materials["MachinedSteel"], asset_collection,
        bevel=0.004, bevel_segments=3,
    )
    add_profile_mesh(
        "RearIronSight",
        [(0.293, 0.166), (0.309, 0.220), (0.336, 0.220),
         (0.350, 0.166), (0.333, 0.157)],
        0.040, materials["MachinedSteel"], asset_collection,
        bevel=0.004, bevel_segments=3,
    )

    # Magazine: tapered, gently swept shell with a recessed central well and slim rails.
    mag = add_profile_mesh(
        "Mag",
        [(-0.207, -0.148), (-0.172, -0.211), (-0.165, -0.365),
         (-0.120, -0.455), (-0.055, -0.500), (0.048, -0.483),
         (0.084, -0.438), (0.075, -0.210), (0.020, -0.153)],
        0.142, materials["Burgundy"], asset_collection,
        bevel=0.012, bevel_segments=4, pivot=(-0.055, 0.0, -0.160),
    )
    mag["pivot_role"] = "magazine well release / detach axis"
    objects["Mag"] = mag
    add_profile_mesh(
        "MagazineInsetNear",
        [(-0.137, -0.236), (-0.102, -0.252), (-0.092, -0.410),
         (-0.050, -0.455), (0.020, -0.438), (0.035, -0.252),
         (-0.010, -0.236)],
        0.010, materials["ArmorShadow"], asset_collection,
        y_center=-0.078, bevel=0.006, bevel_segments=3,
    )
    add_profile_mesh(
        "MagazineInsetFar",
        [(-0.137, -0.236), (-0.102, -0.278), (-0.092, -0.490),
         (-0.050, -0.540), (0.020, -0.523), (0.035, -0.278),
         (-0.010, -0.236)],
        0.010, materials["ArmorShadow"], asset_collection,
        y_center=0.078, bevel=0.006, bevel_segments=3,
    )
    for i in range(5):
        z = -0.270 - i * 0.040
        add_rounded_box("MagazineEnergySegment_%02d" % i,
                        (-0.040, -0.087, z), (0.026, 0.009, 0.022),
                        materials["EnergyHotPink"], asset_collection,
                        bevel=0.006, segments=3)
    for i, z in enumerate((-0.300, -0.380, -0.460)):
        add_rod_between("MagazineSideRib_%02d" % i,
                        (-0.153, -0.086, z), (0.047, -0.086, z - 0.010),
                        0.006, materials["PlumHighlight"], asset_collection, sides=8)
    add_profile_mesh(
        "MagazineFloorplate",
        [(-0.132, -0.475), (-0.093, -0.520), (0.020, -0.522),
         (0.092, -0.480), (0.060, -0.466), (-0.070, -0.466)],
        0.156, materials["ArmorShadow"], asset_collection,
        bevel=0.009, bevel_segments=4,
    )

    # Pistol grip: swept ergonomic outline and a shaped stippled side insert.
    grip = add_profile_mesh(
        "PistolGrip",
        [(0.130, -0.132), (0.304, -0.128), (0.365, -0.184),
         (0.408, -0.330), (0.382, -0.405), (0.300, -0.440),
         (0.225, -0.405), (0.202, -0.300), (0.164, -0.220)],
        0.150, materials["ArmorShadow"], asset_collection,
        bevel=0.014, bevel_segments=4, pivot=(0.270, 0.0, -0.180),
    )
    grip["pivot_role"] = "grip attachment / animation datum"
    add_profile_mesh(
        "GripSideInset",
        [(0.202, -0.205), (0.302, -0.196), (0.351, -0.245),
         (0.373, -0.342), (0.350, -0.378), (0.286, -0.400),
         (0.239, -0.375)],
        0.012, materials["BlackSteel"], asset_collection,
        y_center=-0.084, bevel=0.008, bevel_segments=3,
    )
    for i in range(4):
        z = -0.255 - i * 0.030
        add_rod_between("GripTextureRidge_%02d" % i,
                        (0.235, -0.094, z), (0.346, -0.094, z - 0.014),
                        0.0045, materials["PlumHighlight"], asset_collection, sides=8)

    # Trigger and a curved guard, both separate from the grip and receiver.
    trigger = add_profile_mesh(
        "Trigger",
        [(0.100, -0.145), (0.125, -0.190), (0.170, -0.245),
         (0.199, -0.238), (0.188, -0.202), (0.151, -0.155)],
        0.040, materials["MachinedSteel"], asset_collection,
        y_center=0.0, bevel=0.006, bevel_segments=3,
        pivot=(0.145, 0.0, -0.170),
    )
    trigger["pivot_role"] = "trigger pivot"
    objects["Trigger"] = trigger
    add_rod_between("TriggerGuardFront", (0.075, -0.122, -0.152),
                    (0.055, -0.122, -0.273), 0.012,
                    materials["BlackSteel"], asset_collection, sides=12)
    add_rod_between("TriggerGuardLower", (0.055, -0.122, -0.273),
                    (0.232, -0.122, -0.287), 0.012,
                    materials["BlackSteel"], asset_collection, sides=12)
    add_rod_between("TriggerGuardRear", (0.232, -0.122, -0.287),
                    (0.235, -0.122, -0.184), 0.012,
                    materials["BlackSteel"], asset_collection, sides=12)

    # Skeletal stock: a negative-space frame made from rounded struts, not voxel beams.
    add_rod_between("StockUpperRail_A", (0.365, 0.0, 0.075),
                    (0.565, 0.0, 0.123), 0.037,
                    materials["BlackSteel"], asset_collection, sides=12)
    add_rod_between("StockUpperRail_B", (0.565, 0.0, 0.123),
                    (0.955, 0.0, 0.105), 0.035,
                    materials["BlackSteel"], asset_collection, sides=12)
    add_rod_between("StockLowerRail_A", (0.385, 0.0, -0.105),
                    (0.592, 0.0, -0.210), 0.034,
                    materials["BlackSteel"], asset_collection, sides=12)
    add_rod_between("StockLowerRail_B", (0.592, 0.0, -0.210),
                    (0.955, 0.0, -0.112), 0.034,
                    materials["BlackSteel"], asset_collection, sides=12)
    add_rod_between("StockDiagonalBrace", (0.440, 0.0, -0.082),
                    (0.948, 0.0, 0.061), 0.022,
                    materials["Burgundy"], asset_collection, sides=10)
    add_rod_between("StockRearBrace", (0.715, 0.0, -0.174),
                    (0.835, 0.0, 0.090), 0.018,
                    materials["PlumHighlight"], asset_collection, sides=10)
    add_profile_mesh(
        "StockCheekShell",
        [(0.500, 0.100), (0.570, 0.151), (0.925, 0.139),
         (0.998, 0.086), (0.930, 0.055), (0.570, 0.069)],
        0.170, materials["Burgundy"], asset_collection,
        bevel=0.012, bevel_segments=4,
    )
    add_profile_mesh(
        "StockButtPad",
        [(0.955, 0.112), (1.020, 0.170), (1.105, 0.131),
         (1.115, -0.095), (1.070, -0.157), (0.985, -0.130),
         (0.947, -0.075)],
        0.188, materials["ArmorShadow"], asset_collection,
        bevel=0.014, bevel_segments=4,
    )
    add_profile_mesh(
        "StockButtOuterCap",
        [(1.060, 0.108), (1.112, 0.124), (1.123, -0.075),
         (1.087, -0.121), (1.060, -0.086)],
        0.194, materials["BlackSteel"], asset_collection,
        bevel=0.009, bevel_segments=3,
    )
    add_rounded_box("StockEnergyConduit", (0.755, -0.091, 0.090),
                    (0.315, 0.012, 0.012), materials["EnergyHotPink"],
                    asset_collection, bevel=0.005, segments=3)

    # Functional muzzle datum and the signature pixelated energy plume.
    muzzle = bpy.data.objects.new("MuzzlePoint", None)
    asset_collection.objects.link(muzzle)
    muzzle.empty_display_type = "SPHERE"
    muzzle.empty_display_size = 0.035
    muzzle.location = (-1.245, 0.0, 0.012)
    muzzle["role"] = "barrel-tip muzzle flash / projectile origin"
    muzzle["asset_id"] = "WPN-001"
    objects["MuzzlePoint"] = muzzle

    muzzle_specs = [
        ((-1.255, 0.000, 0.035), (0.115, 0.042, 0.035)),
        ((-1.320, 0.000, 0.035), (0.050, 0.054, 0.045)),
        ((-1.365, 0.000, 0.035), (0.018, 0.030, 0.030)),
    ]
    make_cube_batch("MuzzlePlasma", muzzle_specs, materials["EnergyCore"], asset_collection)
    pixels = [
        ((-1.26,-0.105,0.075),(0.020,0.020,0.020)),
        ((-1.19,-0.145,0.112),(0.016,0.016,0.016)),
        ((-1.08,-0.132,0.185),(0.022,0.022,0.022)),
        ((-1.00,-0.175,0.103),(0.018,0.018,0.018)),
        ((-0.94,-0.155,0.235),(0.017,0.017,0.017)),
        ((-0.86,-0.177,0.158),(0.022,0.022,0.022)),
        ((-0.76,-0.178,0.285),(0.014,0.014,0.014)),
        ((-0.66,-0.182,0.190),(0.019,0.019,0.019)),
        ((-0.56,-0.178,0.305),(0.016,0.016,0.016)),
        ((-0.46,-0.184,0.218),(0.022,0.022,0.022)),
        ((-0.35,-0.170,0.275),(0.014,0.014,0.014)),
        ((-1.21,0.075,0.130),(0.017,0.017,0.017)),
        ((-1.00,0.105,0.238),(0.018,0.018,0.018)),
        ((-0.77,0.100,0.310),(0.014,0.014,0.014)),
        ((-0.54,0.090,0.260),(0.018,0.018,0.018)),
    ]
    make_cube_batch("FloatingEnergyPixels", pixels, materials["EnergyHotPink"], asset_collection)
    for name, location, size in (
        ("ForeguardEnergyCrystal", (-0.50, -0.190, 0.055), 0.060),
        ("ReceiverEnergyCrystal", (0.17, -0.190, 0.135), 0.054),
        ("OpticEnergyCrystal", (-0.025, -0.100, 0.405), 0.050),
    ):
        obj = add_cube(name, location, (size, size, size), materials["EnergyHotPink"],
                       asset_collection, bevel=size * 0.16)
        obj.rotation_euler[0] = math.radians(45)
        obj["asset_id"] = "WPN-001"
        obj["detail_role"] = "faceted emissive energy insert"

    streaks = [
        ((-0.93, 0.100, 0.500), (0.008, 0.008, 0.130)),
        ((-0.65, 0.115, 0.475), (0.007, 0.007, 0.110)),
        ((-0.34, 0.100, 0.485), (0.007, 0.007, 0.120)),
        ((0.14, 0.090, 0.420), (0.008, 0.008, 0.115)),
        ((0.62, 0.100, 0.220), (0.008, 0.008, 0.100)),
    ]
    make_cube_batch("EnergyStreaks", streaks, materials["EnergyPale"], asset_collection)

    # Keep all named parts and detail objects clearly tagged for audit and Godot import.
    for obj in asset_collection.objects:
        obj["asset_id"] = "WPN-001"
        obj["stage"] = "Stage 3 — hybrid hard-surface geometry refinement"
    return {obj.name: obj for obj in asset_collection.objects}



def build_studio(stage_collection, weapon_center, platform_mat, tile_mat, floor_mat):
    """Warm tiled product studio, camera-calibrated to the supplied 16:9 hero image."""
    add_cube("StudioFloor", (0, 0, -0.95), (200, 200, 0.12), floor_mat, stage_collection)
    add_cube("TiledPlinthBase", (0, 0, -0.76), (3.30, 2.30, 0.22), platform_mat, stage_collection, bevel=0.012)
    add_cube("TiledPlinthTop", (0, 0, -0.6325), (3.27, 2.27, 0.055), tile_mat, stage_collection, bevel=0.006)
    grid_mat = make_material("TileGridSoftTaupe", srgb_hex("BBAA98"), metallic=0.0, roughness=0.92)
    tile_x = -1.60
    while tile_x <= 1.60:
        add_cube("TileLineX_%04d" % int((tile_x + 1.60) * 1000),
                 (tile_x, 0, -0.604), (0.003, 2.24, 0.0015), grid_mat, stage_collection)
        tile_x += 0.075
    tile_y = -1.10
    while tile_y <= 1.10:
        add_cube("TileLineY_%04d" % int((tile_y + 1.10) * 1000),
                 (0, tile_y, -0.604), (3.22, 0.003, 0.0015), grid_mat, stage_collection)
        tile_y += 0.075

    world = bpy.context.scene.world or bpy.data.worlds.new("WarmIvoryStudioWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb_hex("E8D8C7"), 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.48

    def area(name, location, power, size, color, target):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        stage_collection.objects.link(obj)
        obj.location = location
        point_camera(obj, target)
        return obj

    area("KeySoftbox", (-1.8, -2.5, 4.0), 430, 4.0, (1.0, 0.88, 0.82), (0, 0, -0.08))
    area("CoolFill", (1.4, -1.0, 2.6), 180, 3.2, (0.78, 0.78, 1.0), (0, 0, -0.08))
    area("RearRim", (0.6, 2.0, 3.0), 260, 3.0, (1.0, 0.86, 0.89), (0, 0, -0.08))
    area("FrontFill", (-3.0, -0.2, 1.5), 100, 2.0, (1.0, 0.94, 0.90), (-0.1, 0, -0.08))

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = int(os.environ.get("RIFLE_RENDER_SAMPLES", "96"))
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 0.26
    scene.eevee.gtao_factor = 1.25
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = False

    # Controlled compositor glow: keep bright pixel cores crisp and bloom only their edges.
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    render_layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 1.25
    glare.size = 7
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

    cameras = {
        "hero_three_quarter": ((-1.8284, -4.0244, 1.6720), (0.0716, -0.0244, -0.0580), 2.6931, -3.879),
        "side_inferred": ((0.0, -4.0, 0.80), (0.0, 0.0, -0.08), 2.35, 0.0),
        "front_inferred": ((-4.3, -0.45, 0.72), (-0.05, 0.0, -0.08), 2.15, 0.0),
        "rear_inferred": ((4.3, -0.45, 0.72), (0.05, 0.0, -0.08), 2.15, 0.0),
        "top_inferred": ((0.0, -0.05, 4.5), (0.0, 0.0, -0.08), 2.45, 0.0),
    }
    return cameras



def main():
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != "Collection":
            bpy.data.collections.remove(collection)

    root = bpy.context.scene.collection
    asset_collection = bpy.data.collections.new("WPN-001_Magenta_Pulse_Assault_Rifle")
    stage_collection = bpy.data.collections.new("STUDIO_Warm_Ivory_Reference_Match")
    root.children.link(asset_collection)
    root.children.link(stage_collection)

    materials = {
        "Gunmetal": make_material("Gunmetal", srgb_hex("34343D"), metallic=0.72, roughness=0.34),
        "BlackSteel": make_material("BlackSteel", srgb_hex("1B1B24"), metallic=0.62, roughness=0.30),
        "Burgundy": make_material("Armor_Burgundy", srgb_hex("621D37"), metallic=0.38, roughness=0.34),
        "ArmorShadow": make_material("Armor_ShadowPlum", srgb_hex("301322"), metallic=0.42, roughness=0.32),
        "PlumHighlight": make_material("Plum_Highlight", srgb_hex("742A4C"), metallic=0.45, roughness=0.30),
        "MachinedSteel": make_material("Machined_Steel", srgb_hex("8B7B83"), metallic=0.78, roughness=0.26),
        "EnergyMagenta": make_material("Energy_Magenta", srgb_hex("FF36B7"), metallic=0.12, roughness=0.22,
                                       emission=srgb_hex("FF36B7"), emission_strength=4.5),
        "EnergyHotPink": make_material("Energy_HotPink", srgb_hex("FF79D8"), metallic=0.05, roughness=0.20,
                                       emission=srgb_hex("FF46BC"), emission_strength=5.2),
        "EnergyCore": make_material("Energy_CoreWhite", srgb_hex("FFF0FB"), metallic=0.0, roughness=0.12,
                                    emission=srgb_hex("FFF0FB"), emission_strength=9.0),
        "EnergyPale": make_material("Energy_PaleTrail", srgb_hex("EBC8E7"), metallic=0.0, roughness=0.28,
                                    emission=srgb_hex("DCA5D9"), emission_strength=1.5),
    }
    platform_mat = make_material("WarmIvoryPlinthEdge", srgb_hex("D2C2B2"), metallic=0.02, roughness=0.86)
    tile_mat = make_material("WarmIvoryTiles", srgb_hex("E8DCCF"), metallic=0.0, roughness=0.92)
    floor_mat = make_material("WarmIvoryFloor", srgb_hex("EEDFCF"), metallic=0.0, roughness=0.94)

    weapon_objects = build_weapon(asset_collection, materials)
    cameras = build_studio(stage_collection, (0, 0, 0), platform_mat, tile_mat, floor_mat)
    scene = bpy.context.scene
    camera_records = {}
    for name, (location, target, ortho, roll_degrees) in cameras.items():
        data = bpy.data.cameras.new("Camera_" + name)
        data.type = "ORTHO"
        data.ortho_scale = ortho
        cam = bpy.data.objects.new("Camera_" + name, data)
        stage_collection.objects.link(cam)
        cam.location = location
        point_camera(cam, target)
        if roll_degrees:
            cam.rotation_euler.rotate_axis("Z", math.radians(roll_degrees))
        camera_records[name] = cam

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.eevee.taa_render_samples = int(os.environ.get("RIFLE_RENDER_SAMPLES", "96"))
    for name, cam in camera_records.items():
        scene.camera = cam
        scene.render.filepath = str(PREVIEW_DIR / ("magenta_pulse_rifle_final_" + name + ".png"))
        bpy.ops.render.render(write_still=True)

    # Export only the reusable weapon collection. Studio and cameras stay editable in .blend.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in asset_collection.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = weapon_objects["Body"]
    bpy.ops.export_scene.gltf(filepath=str(GLB_PATH), export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_materials="EXPORT",
                              export_cameras=False, export_lights=False)

    scene.camera = camera_records["hero_three_quarter"]
    bpy.ops.object.select_all(action="DESELECT")
    weapon_objects["Body"].select_set(True)
    bpy.context.view_layer.objects.active = weapon_objects["Body"]
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

    bpy.context.view_layer.update()
    all_mesh_objects = [o for o in asset_collection.objects if o.type == "MESH"]
    vertices = sum(len(o.data.vertices) for o in all_mesh_objects)
    faces = sum(len(o.data.polygons) for o in all_mesh_objects)
    world_points = [o.matrix_world @ v.co for o in all_mesh_objects for v in o.data.vertices]
    mins = [min(v[i] for v in world_points) for i in range(3)]
    maxs = [max(v[i] for v in world_points) for i in range(3)]
    dims = [maxs[i] - mins[i] for i in range(3)]
    material_names = sorted({m.name for o in all_mesh_objects for m in o.data.materials if m})
    audit = {
        "asset_id": "WPN-001",
        "asset_name": "Magenta Pulse Assault Rifle",
        "stage": "Stage 3 — hybrid hard-surface geometry refinement",
        "reference_sha256": SOURCE_SHA256,
        "reference_dimensions_px": [1536, 864],
        "reference_landmarks_px": {
            "muzzle_core": [222, 536], "front_sight": [365, 420], "energy_coils": [572, 389],
            "optic_top": [871, 181], "magazine_floorplate": [780, 657], "grip_floor": [1008, 572],
            "stock_butt": [1320, 174]
        },
        "hero_camera": {"location": [-1.8284, -4.0244, 1.6720], "target": [0.0716, -0.0244, -0.0580],
                        "orthographic_scale": 2.6931, "roll_degrees": -3.879},
        "construction": "hybrid hard-surface profiles, bevelled armour shells, turned cylinders, segmented superellipse energy collars and restrained pixel accents",
        "grid_size_m": GRID,
        "geometry_method": "hybrid hard-surface profile meshes and turned mechanical parts; voxel/pixel geometry reserved for emissive accents",
        "mesh_objects": len(all_mesh_objects),
        "mesh_names": [o.name for o in all_mesh_objects],
        "vertices": vertices,
        "faces": faces,
        "bounds_m": {"x": round(dims[0], 4), "y": round(dims[1], 4), "z": round(dims[2], 4)},
        "bounds_min_m": [round(v, 4) for v in mins],
        "bounds_max_m": [round(v, 4) for v in maxs],
        "required_pivots": {name: list(obj.location) for name, obj in weapon_objects.items()
                             if name in ("Body", "Mag", "Slide", "Trigger")},
        "muzzle_point_m": list(weapon_objects["MuzzlePoint"].location),
        "materials": material_names,
        "emissive_materials": ["Energy_Magenta", "Energy_HotPink", "Energy_CoreWhite", "Energy_PaleTrail"],
        "reference_views": {"hero_three_quarter": "direct source view",
                            "side/front/rear/top": "inferred from single hero reference"},
        "renders": ["magenta_pulse_rifle_final_" + n + ".png" for n in cameras],
        "blender_version": bpy.app.version_string,
        "glb_bytes": GLB_PATH.stat().st_size,
        "blend_bytes": BLEND_PATH.stat().st_size,
        "glb_sha256": hashlib.sha256(GLB_PATH.read_bytes()).hexdigest(),
        "blend_sha256": hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest(),
    }
    AUDIT_PATH = PREVIEW_DIR / "magenta_pulse_assault_rifle_final_audit.json"
    AUDIT_PATH.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("WPN001_FINAL_BUILD_OK=" + json.dumps({k: audit[k] for k in
          ("vertices", "faces", "mesh_objects", "bounds_m", "materials", "glb_bytes", "blend_bytes")}))


if __name__ == "__main__":
    main()
