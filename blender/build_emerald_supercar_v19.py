"""Versioned V19 Emerald Circuit supercar refinement built from the saved V1 source.

Build strategy:
- Blender is the authoring source of truth.
- A tapered hull and layered exterior establish the car silhouette.
- Static exterior batches are converted to a crisp Blender BLOCKS voxel surface.
- Four articulated wheel assemblies remain separate from the body remesh.
- Integer-grid cube markings and emissive VFX are layered onto the voxel shell.
- A dark reflective neon studio render is generated for visual review.
"""
from __future__ import annotations

import json
import math
import random
import faulthandler
import sys
from pathlib import Path

# Emit a Python traceback if Blender faults in native code; the CI wrapper
# preserves stderr and /tmp/blender.crash.txt for diagnosis.
faulthandler.enable(file=sys.stderr, all_threads=True)

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
GLB_PATH = ROOT / "assets" / "vehicles" / "emerald_circuit_supercar_v19" / "emerald_circuit_supercar_v19_model.glb"
BLEND_PATH = ROOT / "assets" / "vehicles" / "emerald_circuit_supercar_v19" / "emerald_circuit_supercar_v19.blend"
PREVIEW_PATH = ROOT / "previews" / "emerald_circuit_supercar_v19.png"
AUDIT_PATH = ROOT / "previews" / "emerald_circuit_supercar_v19_audit.json"

# Vehicle coordinates: X = width, Y = up, Z = length; nose points toward -Z.
WHEEL_Z = (-1.72, 1.72)
WHEEL_Y = 0.545
WHEEL_X = 1.31
PARTS = []
MATERIALS = {}
CAR_COLLECTION = None
STUDIO_COLLECTION = None
CURRENT_PARENT = None
WHEEL_PIVOTS = []
V15_GRID_UNIT = 0.07
V15_BLOCKS_OCTREE_DEPTH = 7
VOXELIZED_BODY_BATCHES = 0
VOXEL_PARTICLE_CUBES = 0
VOXEL_HULL_CELLS = 0
VOXEL_HULL_SURFACE_FACES = 0


def move_to_collection(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)


def material(name, colour, metallic=0.0, roughness=0.4, emission=None, strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if socket:
            socket.default_value = (*emission, 1.0)
        power = bsdf.inputs.get("Emission Strength")
        if power:
            power.default_value = strength
    coat_socket = bsdf.inputs.get("Coat Weight") or bsdf.inputs.get("Clearcoat")
    if coat_socket:
        coat_socket.default_value = coat
    MATERIALS[name] = mat
    return mat



def build_materials():
    """Create the canonical graphite / emerald material family for VEH-001."""
    material("graphite_armour", (0.024, 0.032, 0.036), 0.76, 0.31, coat=0.42)
    material("graphite_mid", (0.052, 0.066, 0.070), 0.72, 0.34, coat=0.30)
    material("carbon_black", (0.004, 0.008, 0.010), 0.48, 0.48, coat=0.12)
    material("gunmetal", (0.105, 0.128, 0.132), 0.84, 0.29, coat=0.22)
    material("deep_emerald_armour", (0.008, 0.105, 0.066), 0.68, 0.30, coat=0.46)
    material("titanium_edge", (0.32, 0.38, 0.37), 0.80, 0.27)
    material("pale_titanium_armour", (0.43, 0.48, 0.45), 0.58, 0.34, coat=0.22)
    material("dark_glass", (0.004, 0.010, 0.012), 0.66, 0.11)
    material("rubber", (0.003, 0.005, 0.006), 0.015, 0.96)
    material("brake_ceramic", (0.12, 0.15, 0.15), 0.62, 0.36)
    material("emerald_energy", (0.004, 0.22, 0.105), 0.035, 0.18,
             (0.004, 0.42, 0.18), 6.5)
    material("mint_energy", (0.065, 0.76, 0.43), 0.025, 0.15,
             (0.035, 0.90, 0.52), 8.0)
    material("wheel_energy", (0.008, 0.31, 0.15), 0.045, 0.17,
             (0.008, 0.48, 0.22), 6.0)
    material("white_headlight", (0.88, 0.94, 0.89), 0.02, 0.15,
             (0.82, 0.94, 0.86), 4.5)
    material("particle_emerald", (0.004, 0.20, 0.09), 0.02, 0.18,
             (0.006, 0.36, 0.14), 4.2)
    material("particle_mint", (0.06, 0.66, 0.38), 0.02, 0.16,
             (0.04, 0.78, 0.46), 5.0)


def register(obj, name, mat_name, bevel=0.0):
    global CURRENT_PARENT
    obj.name = name
    if mat_name:
        obj.data.materials.clear()
        obj.data.materials.append(MATERIALS[mat_name])
    if bevel > 0.0 and obj.type == "MESH":
        mod = obj.modifiers.new("Single_step_chamfer", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
        mod.profile = 0.5
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if obj.type == "MESH":
        obj.data.update()
        for poly in obj.data.polygons:
            poly.use_smooth = False
    move_to_collection(obj, CAR_COLLECTION)
    if CURRENT_PARENT is not None:
        world_matrix = obj.matrix_world.copy()
        obj.parent = CURRENT_PARENT
        obj.matrix_world = world_matrix
    PARTS.append(obj)
    return obj

def box(name, size, position, mat, rotation=(0.0, 0.0, 0.0), bevel=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=position)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = rotation
    if bevel is None:
        bevel = min(size) * 0.11
    return register(obj, name, mat, bevel)


def cylinder(name, radius, depth, position, mat, rotation=(0.0, 0.0, 0.0), vertices=24, bevel=0.012):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth,
        end_fill_type="NGON", location=position, rotation=rotation
    )
    return register(bpy.context.object, name, mat, bevel)


def torus(name, major, minor, position, mat, rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=40, minor_segments=10,
        major_radius=major, minor_radius=minor,
        location=position, rotation=rotation
    )
    return register(bpy.context.object, name, mat, 0.0)


def mesh_object(name, vertices, faces, mat, bevel=0.0):
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    CAR_COLLECTION.objects.link(obj)
    if mat:
        obj.data.materials.append(MATERIALS[mat])
    if bevel > 0:
        mod = obj.modifiers.new("Single_step_chamfer", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    PARTS.append(obj)
    return obj


def extruded_side(name, points, x_centre, thickness, mat, bevel=0.0):
    """Extrude a polygon in the YZ side plane along X. Points are (z, y)."""
    count = len(points)
    x0 = x_centre - thickness * 0.5
    x1 = x_centre + thickness * 0.5
    verts = [(x0, y, z) for z, y in points] + [(x1, y, z) for z, y in points]
    faces = [tuple(range(count)), tuple(range(count, count * 2))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, j + count, i + count))
    return mesh_object(name, verts, faces, mat, bevel)


def plate(name, points, thickness, mat, bevel=0.0):
    """Create a thin chamfered quad plate from four world-space points."""
    p = [Vector(v) for v in points]
    normal = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
    half = normal * (thickness * 0.5)
    verts = [tuple(v - half) for v in p] + [tuple(v + half) for v in p]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4),
             (0, 4, 5, 1), (1, 5, 6, 2),
             (2, 6, 7, 3), (3, 7, 4, 0)]
    return mesh_object(name, verts, faces, mat, bevel)


def beam(name, start, end, width, depth, mat, bevel=0.018):
    a, b = Vector(start), Vector(end)
    delta = b - a
    obj = box(name, (width, depth, delta.length), tuple((a + b) * 0.5), mat,
              bevel=bevel)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return obj


def loft_hull():
    # Wide, muscular police coupe shell. Each longitudinal station changes
    # width, shoulder height and crown height to make a stepped silhouette.
    sections = [
        (-2.92, 0.88, 0.54, 0.80, 0.91, 1.02),
        (-2.76, 1.04, 0.50, 0.75, 1.02, 1.18),
        (-2.48, 1.17, 0.47, 0.71, 1.12, 1.31),
        (-2.10, 1.24, 0.45, 0.69, 1.17, 1.36),
        (-1.72, 1.27, 0.44, 0.68, 1.19, 1.36),
        (-1.20, 1.29, 0.43, 0.68, 1.17, 1.31),
        (-0.62, 1.30, 0.43, 0.69, 1.15, 1.28),
        ( 0.18, 1.30, 0.43, 0.70, 1.15, 1.28),
        ( 0.92, 1.29, 0.44, 0.71, 1.17, 1.30),
        ( 1.52, 1.27, 0.46, 0.72, 1.18, 1.31),
        ( 2.06, 1.23, 0.48, 0.74, 1.14, 1.25),
        ( 2.48, 1.13, 0.51, 0.77, 1.05, 1.16),
        ( 2.76, 0.98, 0.54, 0.80, 0.93, 1.02),
        ( 2.90, 0.84, 0.56, 0.82, 0.87, 0.93),
    ]
    verts = []
    for z, width, bottom, lower, shoulder, crown in sections:
        # Twelve-sided stepped cross-section: undercut, sill, door side,
        # shoulder chamfer, flat hood/deck top and mirrored far side.
        ring = [
            (-width * 0.84, bottom),
            (-width, bottom + 0.11),
            (-width, lower),
            (-width, shoulder),
            (-width * 0.94, crown - 0.12),
            (-width * 0.72, crown),
            ( width * 0.72, crown),
            ( width * 0.94, crown - 0.12),
            ( width, shoulder),
            ( width, lower),
            ( width, bottom + 0.11),
            ( width * 0.84, bottom),
        ]
        verts.extend((x, y, z) for x, y in ring)
    faces = []
    ring_size = 12
    for section in range(len(sections) - 1):
        for i in range(ring_size):
            j = (i + 1) % ring_size
            a = section * ring_size + i
            b = section * ring_size + j
            c = (section + 1) * ring_size + j
            d = (section + 1) * ring_size + i
            faces.append((a, b, c, d))
    faces.append(tuple(range(ring_size - 1, -1, -1)))
    last = (len(sections) - 1) * ring_size
    faces.append(tuple(last + i for i in range(ring_size)))
    return mesh_object("EmeraldCircuitSupercar_SculptedVoxelHull", verts, faces,
                       "graphite_armour", 0.018)



def cut_wheel_wells(hull):
    # Real openings keep the tyres visible instead of burying them in solid hull volume.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=40, radius=0.735, depth=1.18,
                location=(side * 1.18, WHEEL_Y, wheel_z),
                rotation=(0.0, math.pi / 2.0, 0.0),
            )
            cutter = bpy.context.object
            boolean = hull.modifiers.new("Wheel_well_cutout", "BOOLEAN")
            boolean.operation = "DIFFERENCE"
            boolean.solver = "EXACT"
            boolean.object = cutter
            bpy.context.view_layer.objects.active = hull
            bpy.ops.object.modifier_apply(modifier=boolean.name)
            bpy.data.objects.remove(cutter, do_unlink=True)



def add_wheel(side, z):
    global CURRENT_PARENT
    x, y = side * WHEEL_X, WHEEL_Y
    front = z < 0.0
    side_name = "Left" if side < 0.0 else "Right"
    axle_name = "Front" if front else "Rear"
    pivot = bpy.data.objects.new(axle_name + side_name + "WheelPivot", None)
    CAR_COLLECTION.objects.link(pivot)
    pivot.empty_display_type = "PLAIN_AXES"
    pivot.empty_display_size = 0.12
    pivot.location = (x, y, z)
    WHEEL_PIVOTS.append(pivot)
    CURRENT_PARENT = pivot
    axle = (0.0, math.pi / 2.0, 0.0)

    cylinder("Tyre_Carcass", 0.565, 0.48, (x, y, z), "rubber", axle, 32, 0.022)
    for row in (-1.0, 1.0):
        for lug in range(24):
            angle = math.tau * lug / 24.0
            box("Tyre_SteppedTreadBlock", (0.19, 0.072, 0.11),
                (x + row * 0.105, y + math.cos(angle) * 0.565,
                 z + math.sin(angle) * 0.565), "rubber",
                rotation=(angle, 0.0, 0.0), bevel=0.006)

    visible_x = x + side * 0.255
    torus("Tyre_SidewallBead", 0.487, 0.022, (visible_x, y, z), "gunmetal", axle)
    torus("Tyre_OuterShoulder", 0.444, 0.018, (x + side * 0.268, y, z), "gunmetal", axle)
    for mark in range(16):
        angle = math.tau * mark / 16.0
        box("Tyre_SidewallPixel", (0.018, 0.040, 0.050),
            (x + side * 0.274, y + math.cos(angle) * 0.505,
             z + math.sin(angle) * 0.505), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.002)

    cylinder("Rim_OuterBarrel", 0.405, 0.12, (x + side * 0.270, y, z),
             "gunmetal", axle, 24, 0.012)
    torus("Rim_PolishedLip", 0.390, 0.025, (x + side * 0.338, y, z),
          "titanium_edge", axle)
    cylinder("Brake_Rotor", 0.335, 0.046, (x + side * 0.292, y, z),
             "gunmetal", axle, 32, 0.006)
    # 24 independent magenta voxel segments form the illuminated wheel ring.
    for pixel in range(24):
        angle = math.tau * pixel / 24.0
        box("V15_Rim_NeonVoxelPixel", (0.024, 0.052, 0.052),
            (x + side * 0.355,
             y + math.cos(angle) * 0.312,
             z + math.sin(angle) * 0.312),
            "wheel_energy", bevel=0.0)
    for spoke in range(8):
        angle = math.tau * spoke / 8.0 + 0.12
        sy, sz = y + math.cos(angle) * 0.205, z + math.sin(angle) * 0.205
        box("Rim_SteppedAlloySpoke", (0.078, 0.072, 0.28),
            (x + side * 0.356, sy, sz), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.010)
        box("Rim_SpindleEmeraldInlay", (0.026, 0.040, 0.14),
            (x + side * 0.398, sy, sz), "gunmetal",
            rotation=(angle, 0.0, 0.0), bevel=0.003)

    cylinder("Rim_CentralLock", 0.18, 0.10, (x + side * 0.37, y, z),
             "gunmetal", axle, 16, 0.008)
    cylinder("Rim_CentreCap", 0.11, 0.11, (x + side * 0.43, y, z),
             "gunmetal", axle, 16, 0.007)
    torus("Rim_HubRetainer", 0.135, 0.012, (x + side * 0.438, y, z),
          "titanium_edge", axle)
    for bolt in range(10):
        angle = math.tau * bolt / 10.0
        cylinder("Rim_LockBolt", 0.015, 0.026,
                 (x + side * 0.390, y + math.cos(angle) * 0.265,
                  z + math.sin(angle) * 0.265), "gunmetal", axle, 8, 0.002)

    CURRENT_PARENT = None
    box("Brake_Caliper", (0.11, 0.20, 0.17),
        (x + side * 0.18, y + 0.17, z - 0.22), "gunmetal", bevel=0.010)
    beam("Suspension_UpperControlArm",
         (side * 0.90, y + 0.45, z - 0.20),
         (side * 0.72, y + 0.15, z - 0.34),
         0.055, 0.060, "titanium_edge")
    beam("Suspension_LowerControlArm",
         (side * 0.92, y - 0.17, z + 0.20),
         (side * 0.72, y - 0.03, z + 0.34),
         0.055, 0.060, "gunmetal")
    CURRENT_PARENT = None



def add_arch_overfender(side, z):
    """Build a second sculpted armour tier around each wheel opening."""
    segment_count = 25
    for segment in range(segment_count):
        angle = math.pi * (segment + 0.5) / segment_count
        radius = 0.790
        cy = WHEEL_Y + radius * math.sin(angle)
        cz = z + radius * math.cos(angle)

        # Continuous stepped carbon backing, partially nested into the
        # existing arch so the wider fender reads as one assembled structure.
        box("Fender_OverflareCarbonBand", (0.115, 0.115, 0.17),
            (side * 1.435, cy, cz), "carbon_black",
            rotation=(angle, 0.0, 0.0), bevel=0.009)

        # Raised graphite plates create a deliberate segmented shoulder line.
        if segment % 2 == 0:
            accent_material = "deep_emerald_armour" if segment % 8 == 4 else "graphite_armour"
            box("Fender_OverflareRaisedPlate", (0.085, 0.105, 0.155),
                (side * 1.495, cy + 0.018, cz), accent_material,
                rotation=(angle, 0.0, 0.0), bevel=0.010)

        # Machined caps and emerald fasteners identify the panel joints.
        if segment % 5 == 2:
            box("Fender_OverflareMachinedCap", (0.045, 0.062, 0.090),
                (side * 1.548, cy + 0.032, cz), "titanium_edge",
                rotation=(angle, 0.0, 0.0), bevel=0.004)
        if segment % 8 == 4:
            box("Fender_OverflareEmeraldFastener", (0.026, 0.034, 0.036),
                (side * 1.578, cy + 0.055, cz), "mint_energy", bevel=0.002)



def add_arch(side, z):
    for segment in range(25):
        angle = math.pi * (segment + 0.5) / 25.0
        arch_radius = 0.730
        cy, cz = WHEEL_Y + arch_radius * math.sin(angle), z + arch_radius * math.cos(angle)
        box("Fender_OuterVoxelArch", (0.13, 0.085, 0.13),
            (side * 1.30, cy, cz), "graphite_mid",
            rotation=(angle, 0.0, 0.0), bevel=0.006)
        box("Fender_InnerMachinedLip", (0.045, 0.052, 0.105),
            (side * 1.385, cy, cz), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.0035)
        if segment % 5 == 2:
            box("Fender_EmeraldFastener", (0.025, 0.030, 0.032),
                (side * 1.415, cy + 0.016, cz), "emerald_energy", bevel=0.002)

def pixel_word(word, side, y_top, z_center, mat_name, cell=0.035):
    # Crisp 5x7 stencil glyphs provide readable door markings at showcase scale.
    glyphs = {
        "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
        "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
        "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
        "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
        "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
        "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
        "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
        "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
        "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
        "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
        "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
        " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    }
    gap = cell * 0.48
    advance = cell * 5.0 + gap
    total = len(word) * advance - gap
    z_start = z_center - total * 0.5
    z_direction = -1.0 if side > 0.0 else 1.0
    for letter_index, character in enumerate(word):
        pattern = glyphs.get(character, glyphs[" "])
        for row, line in enumerate(pattern):
            for column, filled in enumerate(line):
                if filled != "1":
                    continue
                z = z_start + z_direction * (letter_index * advance + column * cell)
                y = y_top - row * cell
                box("VoxelLetter_" + character, (0.018, cell * 0.88, cell * 0.88),
                    (side * 1.354, y, z), mat_name, bevel=0.0012)


def side_pixel_track(name, side, points, mat_name, block=0.038, y_offset=0.0):
    # Interpolated stepped light runs follow panel edges and body creases.
    for index in range(len(points) - 1):
        y0, z0 = points[index]
        y1, z1 = points[index + 1]
        distance = math.hypot(y1 - y0, z1 - z0)
        count = max(1, int(distance / (block * 1.30)))
        for step in range(count + 1):
            t = step / count
            y = y0 + (y1 - y0) * t + y_offset
            z = z0 + (z1 - z0) * t
            box(name, (0.030, block * 0.72, block),
                (side * 1.374, y, z), mat_name, bevel=0.002)


def top_pixel_track(name, points, y, mat_name, block=0.040):
    # Top-surface pixel paths are made from evenly spaced, connected blocks.
    for index in range(len(points) - 1):
        x0, z0 = points[index]
        x1, z1 = points[index + 1]
        distance = math.hypot(x1 - x0, z1 - z0)
        count = max(1, int(distance / (block * 1.25)))
        for step in range(count + 1):
            t = step / count
            x = x0 + (x1 - x0) * t
            z = z0 + (z1 - z0) * t
            box(name, (block, 0.026, block),
                (x, y, z), mat_name, bevel=0.002)




def stepped_surface_band(name, points, band_width, mat_name, thickness=0.035, bevel=0.004):
    """Build a segmented faceted strip over a 3D surface path."""
    for index in range(len(points) - 1):
        start = Vector(points[index])
        end = Vector(points[index + 1])
        direction = end - start
        planar = Vector((direction.x, 0.0, direction.z)).normalized()
        perpendicular = Vector((planar.z, 0.0, -planar.x))
        half = perpendicular * (band_width * 0.5)
        corners = [
            tuple(start - half),
            tuple(start + half),
            tuple(end + half),
            tuple(end - half),
        ]
        plate(name, corners, thickness, mat_name, bevel)


def build_body_panels():
    hull = loft_hull()
    cut_wheel_wells(hull)
    box("Carbon_Floorpan", (2.42, 0.25, 5.32), (0.0, 0.40, 0.02),
        "carbon_black", bevel=0.032)
    box("Lower_SillCrossMember", (2.60, 0.14, 4.38), (0.0, 0.50, 0.02),
        "gunmetal", bevel=0.020)

    for side in (-1.0, 1.0):
        box("Rocker_MainArmour", (0.19, 0.24, 3.68),
            (side * 1.29, 0.58, 0.08), "carbon_black", bevel=0.030)
        box("Rocker_OuterGraphiteStep", (0.15, 0.13, 3.42),
            (side * 1.37, 0.61, 0.08), "graphite_mid", bevel=0.020)
        box("Rocker_MachinedLowerEdge", (0.055, 0.048, 3.25),
            (side * 1.445, 0.48, 0.08), "titanium_edge", bevel=0.006)
        box("Rocker_EnergyRecess", (0.035, 0.055, 2.65),
            (side * 1.452, 0.69, 0.08), "carbon_black", bevel=0.004)
        for pixel in range(18):
            box("Rocker_EmeraldPixel", (0.032, 0.045, 0.075),
                (side * 1.476, 0.69, -1.24 + pixel * 0.15),
                "mint_energy" if pixel % 4 == 0 else "emerald_energy", bevel=0.002)

        door = [(-0.98, 0.75), (-0.86, 1.13), (0.70, 1.13),
                (0.96, 0.80), (0.76, 0.66), (-0.78, 0.66)]
        extruded_side("Emerald_DoorArmourPanel", door, side * 1.285, 0.080,
                      "graphite_mid", 0.018)
        door_inset = [(-0.72, 0.80), (-0.63, 1.04), (0.52, 1.04),
                      (0.73, 0.80), (0.57, 0.74), (-0.65, 0.74)]
        extruded_side("Emerald_DoorInnerPanel", door_inset, side * 1.333, 0.034,
                      "graphite_armour", 0.008)
        box("Door_UpperBeltline", (0.040, 0.042, 1.60),
            (side * 1.355, 1.16, -0.08), "gunmetal", bevel=0.004)
        box("Door_LowerMachinedBead", (0.040, 0.034, 1.42),
            (side * 1.355, 0.70, -0.02), "titanium_edge", bevel=0.004)
        box("Door_FrontSeam", (0.035, 0.34, 0.045),
            (side * 1.358, 0.91, -0.82), "carbon_black", bevel=0.004)
        box("Door_RearSeam", (0.035, 0.34, 0.045),
            (side * 1.358, 0.91, 0.73), "carbon_black", bevel=0.004)
        box("Door_HandleSocket", (0.045, 0.055, 0.18),
            (side * 1.372, 1.075, 0.52), "carbon_black", bevel=0.006)
        box("Door_HandleMetal", (0.030, 0.026, 0.13),
            (side * 1.398, 1.085, 0.52), "titanium_edge", bevel=0.003)
        for fastener in range(5):
            box("Door_ArmourFastener", (0.022, 0.026, 0.026),
                (side * 1.384, 0.82, -0.55 + fastener * 0.27),
                "titanium_edge", bevel=0.002)
        side_pixel_track("Door_EmeraldCircuit", side,
                         [(1.19, -0.98), (1.19, -0.78), (1.25, -0.62),
                          (1.25, -0.29), (1.18, -0.14)], "emerald_energy", 0.034)
        extruded_side("Door_FrontAngularFacet",
                      [(-0.82, 0.82), (-0.60, 1.11), (-0.08, 1.12),
                       (-0.26, 0.88), (-0.53, 0.78)],
                      side * 1.370, 0.038, "graphite_mid", 0.007)
        extruded_side("Door_RearAngularFacet",
                      [(0.08, 0.88), (0.26, 1.11), (0.63, 1.10),
                       (0.78, 0.82), (0.50, 0.77)],
                      side * 1.370, 0.038, "graphite_mid", 0.007)
        side_pixel_track("Door_EmeraldChevronCircuit",
                         side, [(1.10, -0.78), (1.20, -0.55), (1.22, -0.25),
                                (1.14, -0.02), (1.20, 0.23), (1.12, 0.52),
                                (1.16, 0.72)], "mint_energy", 0.040)
        # Connected door and quarter armour: stepped facets bridge the front
        # and rear arches, with a recessed mechanical intake above the sill.
        extruded_side("Door_CentralHexArmourPlate",
                      [(-0.20, 0.79), (-0.04, 1.08), (0.37, 1.09),
                       (0.66, 0.84), (0.46, 0.76)],
                      side * 1.408, 0.042, "graphite_mid", 0.010)
        extruded_side("Door_CentralCarbonInset",
                      [(0.04, 0.84), (0.16, 1.01), (0.36, 1.015),
                       (0.52, 0.85), (0.39, 0.81)],
                      side * 1.438, 0.022, "carbon_black", 0.004)
        side_pixel_track("Door_CentralEmeraldSeam",
                         side, [(1.105, -0.14), (1.15, 0.08), (1.11, 0.30),
                                (1.14, 0.50), (1.11, 0.63)],
                         "emerald_energy", 0.032)
        box("RearQuarter_SideIntakeRecess", (0.060, 0.27, 0.50),
            (side * 1.420, 1.00, 1.10), "carbon_black",
            rotation=(0.0, side * math.radians(3.0), 0.0), bevel=0.008)
        for louvre in range(7):
            box("RearQuarter_SideIntakeLouvre", (0.052, 0.028, 0.43),
                (side * 1.458, 0.875 + louvre * 0.040, 1.10),
                "titanium_edge" if louvre in (0, 6) else "gunmetal",
                rotation=(0.0, side * math.radians(3.0), 0.0), bevel=0.0035)
        for pixel in range(5):
            box("RearQuarter_IntakeEmeraldNode", (0.032, 0.045, 0.052),
                (side * 1.477, 1.18, 0.93 + pixel * 0.085),
                "mint_energy" if pixel == 2 else "emerald_energy", bevel=0.002)
        extruded_side("RearQuarter_ContourBridgePlate",
                      [(0.91, 0.84), (0.99, 1.19), (1.35, 1.27),
                       (1.55, 1.13), (1.43, 0.91)],
                      side * 1.375, 0.046, "graphite_armour", 0.009)
        extruded_side("RearQuarter_ContourBridgeInset",
                      [(1.04, 0.93), (1.12, 1.12), (1.34, 1.17),
                       (1.43, 1.09), (1.36, 0.98)],
                      side * 1.410, 0.024, "deep_emerald_armour", 0.005)
        side_pixel_track("RearQuarter_ContourMachinedPixels",
                         side, [(1.18, 0.98), (1.24, 1.11), (1.22, 1.27),
                                (1.17, 1.38)], "titanium_edge", 0.028)
        side_pixel_track("RearQuarter_MintEnergyTrace", side,
                         [(1.18, 1.00), (1.18, 1.26), (1.10, 1.45),
                          (1.10, 1.82), (1.22, 2.08)], "mint_energy", 0.036)
        side_pixel_track("FrontShoulder_EmeraldTrace", side,
                         [(1.18, -2.18), (1.18, -1.98), (1.27, -1.82),
                          (1.27, -1.54), (1.19, -1.36)], "emerald_energy", 0.034)

        box("Front_FenderCrown", (0.22, 0.16, 1.12),
            (side * 1.245, 1.275, -1.70), "graphite_armour", bevel=0.024)
        box("Front_FenderTopInset", (0.12, 0.060, 0.88),
            (side * 1.355, 1.365, -1.70), "gunmetal", bevel=0.010)
        box("Front_FenderMachinedEdge", (0.055, 0.045, 0.96),
            (side * 1.43, 1.31, -1.70), "titanium_edge", bevel=0.006)
        box("Rear_FenderCrown", (0.28, 0.18, 1.24),
            (side * 1.265, 1.265, 1.68), "graphite_armour", bevel=0.025)
        box("Rear_FenderTopInset", (0.14, 0.060, 0.94),
            (side * 1.40, 1.36, 1.68), "gunmetal", bevel=0.010)
        box("Rear_FenderMachinedEdge", (0.055, 0.045, 1.02),
            (side * 1.48, 1.31, 1.68), "titanium_edge", bevel=0.006)

        for wheel_z in WHEEL_Z:
            add_arch(side, wheel_z)
            add_arch_overfender(side, wheel_z)
            add_wheel(side, wheel_z)

        box("FrontHaunch_VentBed", (0.045, 0.18, 0.34),
            (side * 1.365, 0.92, -2.24), "carbon_black", bevel=0.005)
        for vent in range(6):
            box("FrontHaunch_VentSlat", (0.050, 0.026, 0.27),
                (side * 1.392, 0.82 + vent * 0.042, -2.24),
                "titanium_edge", bevel=0.003)
        box("RearQuarter_VentBed", (0.045, 0.20, 0.46),
            (side * 1.39, 0.99, 1.72), "carbon_black", bevel=0.005)
        for vent in range(7):
            box("RearQuarter_CoolingSlat", (0.050, 0.025, 0.36),
                (side * 1.42, 0.91 + vent * 0.038, 1.72),
                "titanium_edge", bevel=0.003)
        for fastener in range(8):
            box("RearQuarter_Fastener", (0.023, 0.028, 0.028),
                (side * 1.45, 1.10, 1.06 + fastener * 0.14),
                "titanium_edge", bevel=0.002)

    build_hood_crown_panel()
    hood_centre_path = [
        (0.0, 1.205, -2.70), (0.0, 1.285, -2.46),
        (0.0, 1.345, -2.18), (0.0, 1.375, -1.92),
        (0.0, 1.365, -1.62), (0.0, 1.330, -1.42),
    ]
    stepped_surface_band("Hood_CentralRidge", hood_centre_path, 0.30,
                         "gunmetal", 0.034, 0.006)
    hood_spine_path = [(x, y + 0.026, z) for x, y, z in hood_centre_path]
    stepped_surface_band("Hood_CentralCarbonSpine", hood_spine_path, 0.085,
                         "carbon_black", 0.020, 0.003)
    for side in (-1.0, 1.0):
        hood_outer_path = [
            (side * 0.66, 1.205, -2.62),
            (side * 0.83, 1.285, -2.34),
            (side * 0.91, 1.335, -2.02),
            (side * 0.88, 1.345, -1.72),
            (side * 0.78, 1.320, -1.48),
        ]
        stepped_surface_band("Hood_OuterShoulderPanel", hood_outer_path, 0.20,
                             "graphite_mid", 0.028, 0.005)
        vent_position = Vector((side * 0.58, 1.325, -2.18))
        box("Hood_VentRecess", (0.28, 0.026, 0.44),
            tuple(vent_position), "carbon_black", bevel=0.006)
        for slat in range(4):
            box("Hood_VentLouvre", (0.235, 0.025, 0.042),
                (side * 0.58, 1.345, -2.34 + slat * 0.105),
                "titanium_edge", bevel=0.0025)
    left_v = [(-1.03, -2.50), (-0.84, -2.29), (-0.76, -2.05),
              (-0.54, -1.81), (-0.27, -1.52)]
    right_v = [(1.03, -2.50), (0.84, -2.29), (0.76, -2.05),
               (0.54, -1.81), (0.27, -1.52)]
    left_v_surface = [
        (-1.03, 1.265, -2.50),
        (-0.84, 1.325, -2.29),
        (-0.76, 1.355, -2.05),
        (-0.54, 1.365, -1.81),
        (-0.27, 1.345, -1.52),
    ]
    right_v_surface = [
        (1.03, 1.265, -2.50),
        (0.84, 1.325, -2.29),
        (0.76, 1.355, -2.05),
        (0.54, 1.365, -1.81),
        (0.27, 1.345, -1.52),
    ]
    for surface_path in (left_v_surface, right_v_surface):
        # The dark backing is partially buried into the hood crown; the
        # emerald blade and mint inlay sit nearly flush rather than floating.
        stepped_surface_band("Hood_V_CarbonArmourBacking", surface_path, 0.32,
                             "carbon_black", 0.030, 0.008)
        emerald_path = [(x, y + 0.019, z) for x, y, z in surface_path]
        stepped_surface_band("Hood_V_DeepEmeraldArmourBlade", emerald_path, 0.205,
                             "deep_emerald_armour", 0.025, 0.006)
        mint_path = [(x, y + 0.024, z) for x, y, z in surface_path]
        stepped_surface_band("Hood_V_MintInnerInlay", mint_path, 0.075,
                             "mint_energy", 0.012, 0.0025)
        for pixel_index, (x, y, z) in enumerate(surface_path):
            box("Hood_V_JunctionPixel", (0.052, 0.020, 0.052),
                (x, y + 0.030, z),
                "mint_energy" if pixel_index in (0, 2, 4) else "emerald_energy",
                bevel=0.0018)

    for side in (-1.0, 1.0):
        for index in range(8):
            t = index / 7.0
            x = side * (1.47 - 0.40 * t)
            z = -2.18 + 0.78 * t
            box("FrontShoulder_SteppedArmour", (0.26, 0.075, 0.18),
                (x, 1.25 + 0.02 * math.sin(t * math.pi), z),
                "graphite_mid", rotation=(0.0, -side * math.radians(22.0), 0.0),
                bevel=0.008)
            box("FrontShoulder_AlloyPixel", (0.12, 0.030, 0.065),
                (x, 1.30, z), "titanium_edge",
                rotation=(0.0, -side * math.radians(22.0), 0.0), bevel=0.003)
        for index in range(7):
            t = index / 6.0
            x = side * (1.58 - 0.34 * t)
            z = 1.34 + 0.84 * t
            y = 1.30 + 0.025 * math.sin(t * math.pi)
            box("RearHaunch_SteppedFlare", (0.28, 0.10, 0.21),
                (x, y, z), "graphite_mid",
                rotation=(0.0, side * math.radians(18.0), 0.0), bevel=0.010)
            box("RearHaunch_MachinedPixel", (0.15, 0.035, 0.075),
                (x + side * 0.02, y + 0.06, z), "titanium_edge",
                rotation=(0.0, side * math.radians(18.0), 0.0), bevel=0.003)
        box("RearHaunch_OuterBlade", (0.075, 0.18, 1.25),
            (side * 1.60, 1.17, 1.68), "graphite_armour", bevel=0.014)
        box("RearHaunch_EmeraldInlay", (0.035, 0.060, 0.68),
            (side * 1.645, 1.10, 1.90), "emerald_energy", bevel=0.002)

    box("Rear_DeckArmour", (2.08, 0.13, 1.12), (0.0, 1.27, 1.82),
        "graphite_armour", bevel=0.035)
    box("Rear_DeckInset", (1.56, 0.09, 0.85), (0.0, 1.365, 1.84),
        "gunmetal", bevel=0.018)
    for row in range(8):
        z = 1.48 + row * 0.095
        box("RearDeck_CoolingFin", (1.48, 0.032, 0.052),
            (0.0, 1.425, z), "titanium_edge", bevel=0.003)
        box("RearDeck_CarbonRecess", (1.54, 0.018, 0.070),
            (0.0, 1.402, z + 0.035), "carbon_black", bevel=0.002)
    for side in (-1.0, 1.0):
        box("RearDeck_OuterVentBed", (0.35, 0.026, 0.52),
            (side * 0.78, 1.425, 1.85), "carbon_black", bevel=0.006)
        for slat in range(6):
            box("RearDeck_OuterVentFin", (0.30, 0.026, 0.045),
                (side * 0.78, 1.448, 1.61 + slat * 0.082),
                "titanium_edge", bevel=0.003)

    for side in (-1.0, 1.0):
        beam("Wing_SupportArm", (side * 0.76, 1.27, 2.08),
             (side * 0.82, 1.55, 2.43), 0.09, 0.10, "gunmetal", 0.010)
        beam("Wing_SupportHighlight", (side * 0.78, 1.38, 2.15),
             (side * 0.84, 1.54, 2.42), 0.032, 0.035, "titanium_edge", 0.003)
        box("Wing_Endplate", (0.12, 0.27, 0.40),
            (side * 1.22, 1.63, 2.44), "carbon_black", bevel=0.012)
    # Sculpted multi-layer mainplane: carbon core, raised crown, machined
    # leading edge and a restrained powered trailing lip.
    box("Wing_MainplaneCarbonCore", (2.72, 0.12, 0.27),
        (0.0, 1.67, 2.44), "carbon_black", bevel=0.018)
    box("Wing_MainplaneGraphiteCrown", (2.55, 0.055, 0.19),
        (0.0, 1.752, 2.43), "graphite_armour", bevel=0.012)
    box("Wing_LeadingEdgeTitaniumCap", (2.46, 0.028, 0.055),
        (0.0, 1.775, 2.335), "titanium_edge", bevel=0.004)
    box("Wing_TrailingEdgeCarbonGurney", (2.50, 0.038, 0.042),
        (0.0, 1.782, 2.565), "carbon_black", bevel=0.004)
    box("Wing_EmeraldTrailingPixels", (2.30, 0.020, 0.026),
        (0.0, 1.807, 2.548), "emerald_energy", bevel=0.002)

    box("Front_BumperCarbonCore", (2.40, 0.29, 0.22),
        (0.0, 0.70, -2.82), "carbon_black", bevel=0.025)
    box("Front_BumperArmourBeam", (2.23, 0.105, 0.12),
        (0.0, 0.82, -2.91), "graphite_mid", bevel=0.012)
    box("Front_Splitter", (2.70, 0.095, 0.48),
        (0.0, 0.40, -2.82), "carbon_black", bevel=0.018)
    box("Front_SplitterMachinedEdge", (2.54, 0.035, 0.045),
        (0.0, 0.36, -3.045), "titanium_edge", bevel=0.004)
    box("Rear_BumperCarbon", (2.36, 0.28, 0.20),
        (0.0, 0.69, 2.76), "carbon_black", bevel=0.024)
    box("Rear_Diffuser", (2.36, 0.23, 0.48),
        (0.0, 0.43, 2.69), "carbon_black", bevel=0.018)
    for fin in range(9):
        box("Rear_DiffuserFin", (0.052, 0.18, 0.39),
            (-1.02 + fin * 0.255, 0.31, 2.76), "gunmetal", bevel=0.005)


def build_cockpit():
    """Low, long fastback canopy with a stronger wedge-shaped glass silhouette."""
    plate("Front_WindshieldGlass",
          [(-0.98, 1.285, -1.20), (0.98, 1.285, -1.20),
           (0.78, 1.485, -0.34), (-0.78, 1.485, -0.34)],
          0.040, "dark_glass", 0.009)
    plate("Rear_FastbackGlass",
          [(-0.78, 1.485, -0.34), (0.78, 1.485, -0.34),
           (1.02, 1.275, 1.38), (-1.02, 1.275, 1.38)],
          0.040, "dark_glass", 0.009)
    for side in (-1.0, 1.0):
        extruded_side("Cockpit_SideGlass",
                      [(-1.14, 1.265), (-0.39, 1.485),
                       (0.42, 1.485), (1.31, 1.275)],
                      side * 1.025, 0.038, "dark_glass", 0.007)
        beam("Canopy_A_Pillar", (side * 1.02, 1.235, -1.20),
             (side * 0.80, 1.525, -0.34), 0.105, 0.12, "titanium_edge", 0.009)
        beam("Canopy_C_Pillar", (side * 1.04, 1.275, 1.38),
             (side * 0.80, 1.525, -0.34), 0.115, 0.13, "gunmetal", 0.009)
        beam("Canopy_Beltline", (side * 1.08, 1.265, -1.10),
             (side * 1.08, 1.265, 1.22), 0.034, 0.042, "titanium_edge", 0.004)
        box("Canopy_RoofSideArmour", (0.12, 0.072, 1.02),
            (side * 0.82, 1.515, 0.10), "graphite_mid", bevel=0.010)
        box("Canopy_WindowLowerTrim", (0.050, 0.040, 2.02),
            (side * 1.095, 1.235, 0.07), "titanium_edge", bevel=0.004)
    box("Canopy_RoofShell", (1.60, 0.092, 1.06),
        (0.0, 1.515, 0.10), "graphite_armour", bevel=0.018)
    box("Canopy_RoofInset", (1.34, 0.040, 0.83),
        (0.0, 1.585, 0.10), "graphite_mid", bevel=0.010)
    box("Canopy_EmeraldSpineBed", (0.15, 0.020, 0.74),
        (0.0, 1.614, 0.10), "carbon_black", bevel=0.003)
    for index in range(9):
        box("Canopy_EmeraldRoofPixels", (0.052, 0.020, 0.043),
            (0.0, 1.641, -0.25 + index * 0.084),
            "mint_energy" if index % 3 == 0 else "emerald_energy",
            bevel=0.0018)
    for side in (-1.0, 1.0):
        box("Roof_ReactorPodBase", (0.22, 0.055, 0.27),
            (side * 0.53, 1.565, 0.12), "carbon_black", bevel=0.007)
        box("Roof_ReactorPodArmour", (0.17, 0.045, 0.21),
            (side * 0.53, 1.606, 0.12), "gunmetal", bevel=0.006)
        box("Roof_ReactorPodLens", (0.085, 0.022, 0.12),
            (side * 0.53, 1.638, 0.12), "emerald_energy", bevel=0.003)
    for index in range(10):
        z = 0.42 + index * 0.095
        y = 1.405 - index * 0.014
        box("Fastback_RearCoolingStep", (1.12, 0.028, 0.060),
            (0.0, y, z), "carbon_black", bevel=0.0025)
        box("Fastback_RearCoolingFin", (1.02, 0.026, 0.024),
            (0.0, y + 0.028, z), "titanium_edge", bevel=0.0018)


def build_hood_crown_panel():
    """Tapered, sloped bonnet armour that follows the hull instead of a flat slab."""
    stations = [
        (-2.78, 0.78, 1.165),
        (-2.58, 0.94, 1.245),
        (-2.32, 1.055, 1.315),
        (-2.00, 1.085, 1.355),
        (-1.68, 1.030, 1.350),
        (-1.40, 0.910, 1.315),
    ]
    vertices = []
    for z, width, centre_y in stations:
        vertices.extend([
            (-width, centre_y - 0.048, z),
            (-width * 0.48, centre_y + 0.018, z),
            ( width * 0.48, centre_y + 0.018, z),
            ( width, centre_y - 0.048, z),
        ])
    top_count = len(vertices)
    for x, y, z in list(vertices):
        vertices.append((x, y - 0.048, z))
    faces = []
    for station in range(len(stations) - 1):
        for column in range(3):
            a = station * 4 + column
            b = a + 1
            c = (station + 1) * 4 + column + 1
            d = (station + 1) * 4 + column
            faces.append((a, b, c, d))
            faces.append((top_count + d, top_count + c, top_count + b, top_count + a))
    for station in range(len(stations) - 1):
        a = station * 4
        b = (station + 1) * 4
        faces.append((a, b, top_count + b, top_count + a))
        a = station * 4 + 3
        b = (station + 1) * 4 + 3
        faces.append((b, a, top_count + a, top_count + b))
    for column in range(3):
        a, b = column, column + 1
        faces.append((b, a, top_count + a, top_count + b))
        a = (len(stations) - 1) * 4 + column
        b = a + 1
        faces.append((a, b, top_count + b, top_count + a))
    mesh_object("Hood_MainArmour_SculptedWedge", vertices, faces,
                "graphite_armour", 0.010)



def build_exterior_refinement():
    """Add coherent, functional-looking exterior layers to the supercar."""
    # Hood shoulder rails sit outside the existing V channels. They create a
    # second armour tier, with recessed dark beds and short pixel inlays.
    for side in (-1.0, 1.0):
        box("Hood_OuterShoulderEmeraldArmour", (0.205, 0.052, 0.86),
            (side * 0.995, 1.452, -1.94), "deep_emerald_armour",
            rotation=(0.0, side * math.radians(4.0), 0.0), bevel=0.012)
        box("Hood_OuterShoulderCarbonInset", (0.105, 0.026, 0.70),
            (side * 0.995, 1.484, -1.94), "carbon_black",
            rotation=(0.0, side * math.radians(4.0), 0.0), bevel=0.005)
        for pixel in range(7):
            z = -2.22 + float(pixel) * 0.092
            box("Hood_OuterShoulderEmeraldPixel", (0.042, 0.022, 0.048),
                (side * 0.995, 1.501, z),
                "mint_energy" if pixel in (0, 3, 6) else "emerald_energy",
                bevel=0.0018)

        # Lower front corner canards are attached to the splitter structure;
        # each has a carbon base, raised alloy step and a restrained energy edge.
        canard_position = Vector((side * 1.205, 0.455, -2.905))
        box("Front_CanardCarbonBase", (0.40, 0.070, 0.245),
            tuple(canard_position), "carbon_black",
            rotation=(0.0, side * math.radians(17.0), 0.0), bevel=0.014)
        box("Front_CanardGraphiteUpperStep", (0.32, 0.040, 0.18),
            tuple(canard_position + Vector((0.0, 0.052, -0.012))),
            "graphite_mid",
            rotation=(0.0, side * math.radians(17.0), 0.0), bevel=0.008)
        box("Front_CanardEmeraldEdge", (0.31, 0.024, 0.032),
            tuple(canard_position + Vector((0.0, -0.044, -0.075))),
            "emerald_energy",
            rotation=(0.0, side * math.radians(17.0), 0.0), bevel=0.0025)
        box("Front_SplitterEndplate", (0.075, 0.17, 0.30),
            (side * 1.325, 0.355, -2.865), "gunmetal",
            rotation=(0.0, side * math.radians(9.0), 0.0), bevel=0.008)

        # Aerodynamic mirrors: a braced mount, faceted shell, smoked mirror
        # face and slim emerald repeater. These sit outside the window pillars.
        beam("Mirror_StructuralArm",
             (side * 1.015, 1.315, -1.075),
             (side * 1.315, 1.445, -1.105),
             0.048, 0.052, "gunmetal", 0.006)
        box("Mirror_CarbonHousing", (0.30, 0.17, 0.28),
            (side * 1.365, 1.475, -1.105), "carbon_black",
            rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.024)
        box("Mirror_GraphiteOuterShell", (0.245, 0.125, 0.225),
            (side * 1.385, 1.485, -1.105), "graphite_mid",
            rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.020)
        box("Mirror_SmokedReflector", (0.035, 0.092, 0.17),
            (side * 1.515, 1.485, -1.105), "dark_glass", bevel=0.006)
        box("Mirror_EmeraldRepeater", (0.035, 0.024, 0.13),
            (side * 1.535, 1.425, -1.105), "mint_energy", bevel=0.003)

        # Connected rocker armour fills the transition between wheel arches.
        box("Rocker_OuterCarbonAeroBlade", (0.125, 0.16, 2.82),
            (side * 1.485, 0.485, 0.02), "carbon_black", bevel=0.018)
        box("Rocker_UpperGraphiteStep", (0.085, 0.085, 2.58),
            (side * 1.535, 0.575, 0.02), "deep_emerald_armour", bevel=0.012)
        box("Rocker_MachinedOuterPinstripe", (0.028, 0.026, 2.22),
            (side * 1.585, 0.528, 0.02), "titanium_edge", bevel=0.003)
        for pixel in range(9):
            z = -1.00 + float(pixel) * 0.25
            box("Rocker_InterruptedEmeraldInlay", (0.025, 0.032, 0.11),
                (side * 1.591, 0.565, z),
                "mint_energy" if pixel % 4 == 0 else "emerald_energy",
                bevel=0.0018)

    # A second, lower splitter blade gives the nose a deeper layered profile.
    # Its edge and vertical strakes remain separate design features but are
    # merged by material by the build/export stage.
    box("Front_SplitterLowerCarbonBlade", (2.76, 0.062, 0.34),
        (0.0, 0.265, -2.905), "carbon_black", bevel=0.014)
    box("Front_SplitterLowerMachinedEdge", (2.62, 0.028, 0.038),
        (0.0, 0.232, -3.055), "titanium_edge", bevel=0.004)
    for fin in range(7):
        x = -0.90 + float(fin) * 0.30
        box("Front_SplitterVerticalStrake", (0.045, 0.105, 0.24),
            (x, 0.315, -2.91), "gunmetal", bevel=0.004)
    for side in (-1.0, 1.0):
        box("Front_BumperLowerCornerStep", (0.30, 0.12, 0.19),
            (side * 1.10, 0.535, -2.79), "deep_emerald_armour",
            rotation=(0.0, side * math.radians(12.0), 0.0), bevel=0.012)
        box("Front_BumperCornerAlloyRail", (0.24, 0.035, 0.055),
            (side * 1.105, 0.610, -2.855), "titanium_edge",
            rotation=(0.0, side * math.radians(12.0), 0.0), bevel=0.004)



def build_rear_valance_refinement():
    """Join the exhaust pods, rear corners and undertray into a layered rear assembly."""
    # The rear crossmember sits below the pixel tail lamps and bridges both
    # quarter panels; the raised centre step gives the fascia a clear structure.
    box("Rear_ValanceCarbonCrossmember", (2.34, 0.18, 0.105),
        (0.0, 0.70, 2.865), "carbon_black", bevel=0.016)
    box("Rear_ValanceGraphiteUpperStep", (2.08, 0.105, 0.075),
        (0.0, 0.825, 2.91), "graphite_armour", bevel=0.010)
    box("Rear_ValanceCentreLowerArmour", (1.34, 0.105, 0.095),
        (0.0, 0.515, 2.905), "deep_emerald_armour", bevel=0.010)
    box("Rear_ValanceCentreMachinedEdge", (1.22, 0.026, 0.032),
        (0.0, 0.445, 2.947), "titanium_edge", bevel=0.003)

    # A broader lower carbon tray fills the gap behind the old nine diffuser
    # fins. Its trailing knife edge gives the rear underside a crisp silhouette.
    box("Rear_DiffuserLowerCarbonTray", (2.30, 0.105, 0.43),
        (0.0, 0.265, 2.675), "carbon_black", bevel=0.014)
    box("Rear_DiffuserTrailingKnifeEdge", (2.48, 0.035, 0.075),
        (0.0, 0.205, 2.90), "titanium_edge", bevel=0.004)
    box("Rear_DiffuserCentreTunnel", (0.74, 0.07, 0.34),
        (0.0, 0.335, 2.70), "graphite_armour", bevel=0.010)
    for vane in range(9):
        x = -1.02 + float(vane) * 0.255
        box("Rear_DiffuserVaneMachinedCap", (0.074, 0.026, 0.085),
            (x, 0.418, 2.815), "titanium_edge", bevel=0.003)

    for side in (-1.0, 1.0):
        # Faceted outer cheeks connect the rear wing/quarter shoulder down to
        # the bumper corners without adding a bulky full-width slab.
        box("Rear_ValanceOuterCornerArmour", (0.34, 0.27, 0.16),
            (side * 1.09, 0.705, 2.865), "deep_emerald_armour",
            rotation=(0.0, side * math.radians(10.0), 0.0), bevel=0.014)
        box("Rear_ValanceOuterCornerGraphiteCap", (0.245, 0.105, 0.092),
            (side * 1.13, 0.875, 2.91), "graphite_mid",
            rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.009)
        box("Rear_ValanceOuterCornerMachinedTick", (0.18, 0.028, 0.030),
            (side * 1.13, 0.944, 2.94), "titanium_edge",
            rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.003)

        # Deep carbon diffuser endplates and their exposed machined rails.
        box("Rear_DiffuserOuterEndplate", (0.095, 0.30, 0.49),
            (side * 1.22, 0.385, 2.675), "carbon_black", bevel=0.010)
        box("Rear_DiffuserOuterEndplateRail", (0.030, 0.22, 0.405),
            (side * 1.282, 0.405, 2.68), "titanium_edge", bevel=0.003)

        # Recessed exhaust pods frame the existing circular turbine outlets.
        # The rails sit outside the openings so the inner cores remain visible.
        box("Rear_ExhaustPodCarbonBed", (0.46, 0.35, 0.055),
            (side * 0.60, 0.57, 2.735), "carbon_black", bevel=0.008)
        box("Rear_ExhaustPodUpperRail", (0.53, 0.036, 0.042),
            (side * 0.60, 0.805, 2.93), "graphite_armour", bevel=0.004)
        box("Rear_ExhaustPodLowerRail", (0.53, 0.036, 0.042),
            (side * 0.60, 0.335, 2.93), "graphite_armour", bevel=0.004)
        for edge in (-1.0, 1.0):
            box("Rear_ExhaustPodSideRail", (0.036, 0.44, 0.042),
                (side * 0.60 + edge * 0.245, 0.57, 2.93),
                "titanium_edge", bevel=0.004)
        box("Rear_ExhaustPodEmeraldContact", (0.075, 0.032, 0.028),
            (side * 0.60, 0.87, 2.94), "emerald_energy", bevel=0.002)



def build_full_asset_refinement():
    """Unify the nose, side surfacing and rear aero as one exterior design pass."""
    # The front face is intentionally broken into overlapping sculpted planes.
    # This fills the broad blank fascia without obscuring the existing lamps or grille.
    box("Front_FasciaCarbonUpperBridge", (1.48, 0.105, 0.075),
        (0.0, 1.005, -2.955), "carbon_black", bevel=0.014)
    box("Front_FasciaSculptedCentreShield", (1.20, 0.088, 0.065),
        (0.0, 1.075, -2.982), "graphite_armour", bevel=0.016)
    box("Front_FasciaEmeraldCentreKeel", (0.31, 0.050, 0.045),
        (0.0, 1.092, -3.012), "deep_emerald_armour", bevel=0.008)
    box("Front_FasciaCentreBadge", (0.105, 0.026, 0.020),
        (0.0, 1.095, -3.040), "mint_energy", bevel=0.002)

    for side in (-1.0, 1.0):
        # Diagonal ribs connect the central nose to each headlamp/bumper corner.
        beam("Front_FasciaOuterShoulderRib",
             (side * 0.48, 1.12, -2.925),
             (side * 1.22, 0.84, -2.905),
             0.090, 0.060, "graphite_mid", 0.009)
        beam("Front_FasciaLowerJawBlade",
             (side * 0.56, 0.69, -2.930),
             (side * 1.18, 0.55, -2.895),
             0.145, 0.075, "carbon_black", 0.010)
        beam("Front_FasciaEmeraldJawInset",
             (side * 0.73, 0.655, -2.968),
             (side * 1.12, 0.555, -2.935),
             0.036, 0.026, "deep_emerald_armour", 0.004)

        # Continuous upper and lower side blades link the front and rear
        # shoulders beneath the door/quarter armour already in place.
        shoulder = [
            (-1.46, 1.16), (-1.31, 1.29), (-1.06, 1.32),
            (-0.84, 1.265), (0.72, 1.255), (1.14, 1.285),
            (1.48, 1.17), (1.34, 1.105), (0.72, 1.155),
            (-0.86, 1.155),
        ]
        extruded_side("Side_ContinuousShoulderBridge", shoulder,
                      side * 1.36, 0.055, "graphite_armour", 0.009)
        shoulder_inset = [
            (-1.25, 1.185), (-1.06, 1.245), (-0.78, 1.225),
            (0.70, 1.225), (1.24, 1.25), (1.38, 1.18),
            (1.28, 1.155), (-0.85, 1.175),
        ]
        extruded_side("Side_ContinuousShoulderInset", shoulder_inset,
                      side * 1.402, 0.022, "deep_emerald_armour", 0.004)

        lower_blade = [
            (-1.26, 0.62), (-1.08, 0.80), (-0.82, 0.85),
            (0.70, 0.84), (1.08, 0.78), (1.33, 0.65),
            (1.14, 0.59), (-0.95, 0.59),
        ]
        extruded_side("Side_LowerSillConnectorBlade", lower_blade,
                      side * 1.355, 0.050, "graphite_mid", 0.008)

        # Sparse machined fasteners make the longer contour panels feel assembled.
        for index, z in enumerate((-1.02, -0.28, 0.48, 1.20)):
            box("Side_ShoulderTitaniumFastener", (0.026, 0.030, 0.030),
                (side * 1.432, 1.205, z),
                "titanium_edge" if index % 2 == 0 else "emerald_energy",
                bevel=0.002)

        # The front and rear shoulder caps overlap the arch armour deliberately,
        # so the side panel line does not appear to stop abruptly at either wheel.
        beam("Side_FrontArchShoulderTie",
             (side * 1.34, 1.20, -1.43),
             (side * 1.39, 1.27, -1.22),
             0.085, 0.060, "graphite_mid", 0.008)
        beam("Side_RearArchShoulderTie",
             (side * 1.39, 1.25, 1.24),
             (side * 1.38, 1.18, 1.53),
             0.085, 0.060, "graphite_mid", 0.008)



def build_v5_whole_body_sculpt():
    """Reference-led whole-exterior silhouette pass: large connected forms first."""
    for side in (-1.0, 1.0):
        side_name = "Left" if side < 0.0 else "Right"

        # Bonnet crown: paired tapered armour blades flow into the front shoulders.
        hood_path = [
            (side * 0.92, 1.375, -2.56),
            (side * 1.00, 1.405, -2.32),
            (side * 0.98, 1.430, -2.04),
            (side * 0.88, 1.447, -1.78),
            (side * 0.76, 1.438, -1.52),
            (side * 0.69, 1.410, -1.30),
        ]
        stepped_surface_band(
            f"V5_Hood_{side_name}_CarbonShoulder",
            hood_path, 0.32, "carbon_black", thickness=0.045, bevel=0.006
        )
        hood_armour_path = [(x, y + 0.035, z) for x, y, z in hood_path]
        stepped_surface_band(
            f"V5_Hood_{side_name}_GraphiteCrown",
            hood_armour_path, 0.235, "graphite_armour", thickness=0.038, bevel=0.005
        )
        hood_energy_path = [(x, y + 0.032, z) for x, y, z in hood_armour_path]
        stepped_surface_band(
            f"V5_Hood_{side_name}_EmeraldShoulderRail",
            hood_energy_path, 0.060, "deep_emerald_armour", thickness=0.022, bevel=0.002
        )

        # Front shoulders carry the hood volume into the front wheel arches.
        beam(
            f"V5_Front_{side_name}_ShoulderBridge",
            (side * 1.12, 1.255, -2.48),
            (side * 1.37, 1.285, -1.62),
            0.16, 0.085, "graphite_mid", 0.012
        )
        beam(
            f"V5_Front_{side_name}_ShoulderLowerFacet",
            (side * 1.18, 1.105, -2.48),
            (side * 1.39, 1.125, -1.70),
            0.105, 0.060, "carbon_black", 0.008
        )

        # Door/side surfacing is a pair of narrow, raised edge plates; keep
        # existing door centre details, handles and pixel lettering uncovered.
        extruded_side(
            f"V5_Side_{side_name}_UpperShoulderLip",
            [(-1.32, 1.115), (-1.18, 1.255), (-0.88, 1.285),
             (0.76, 1.285), (1.18, 1.295), (1.48, 1.205),
             (1.34, 1.165), (0.78, 1.225), (-0.90, 1.225)],
            side * 1.395, 0.040, "graphite_armour", 0.006
        )
        extruded_side(
            f"V5_Side_{side_name}_LowerAeroBlade",
            [(-1.20, 0.515), (-1.04, 0.695), (-0.78, 0.735),
             (0.75, 0.735), (1.08, 0.705), (1.34, 0.565),
             (1.12, 0.505), (-0.92, 0.535)],
            side * 1.515, 0.055, "carbon_black", 0.008
        )
        extruded_side(
            f"V5_Side_{side_name}_AeroUpperStep",
            [(-0.98, 0.690), (-0.80, 0.780), (0.72, 0.780),
             (0.99, 0.725), (0.88, 0.685), (-0.82, 0.695)],
            side * 1.565, 0.030, "deep_emerald_armour", 0.004
        )

        # The original segmented arches remain visible. Two large tie plates
        # bridge each arch crown into the shoulder/quarter panels.
        beam(
            f"V5_Front_{side_name}_ArchShoulderTie",
            (side * 1.37, 1.22, -1.42),
            (side * 1.43, 1.27, -1.12),
            0.18, 0.080, "graphite_armour", 0.012
        )
        beam(
            f"V5_Rear_{side_name}_ArchShoulderTie",
            (side * 1.43, 1.28, 1.34),
            (side * 1.39, 1.255, 1.63),
            0.18, 0.080, "graphite_armour", 0.012
        )

        # Reinforce the fastback buttress as a thick panel, not a thin trim rail.
        beam(
            f"V5_Canopy_{side_name}_FastbackButtress",
            (side * 0.82, 1.525, -0.34),
            (side * 1.12, 1.275, 1.38),
            0.19, 0.105, "graphite_armour", 0.014
        )
        beam(
            f"V5_Canopy_{side_name}_ButtressInnerStep",
            (side * 0.90, 1.49, -0.26),
            (side * 1.065, 1.285, 1.25),
            0.085, 0.052, "gunmetal", 0.007
        )

        # Broad rear shoulders make the rear quarter and deck read as one mass.
        extruded_side(
            f"V5_Rear_{side_name}_HaunchCrown",
            [(1.10, 1.18), (1.24, 1.33), (1.55, 1.395),
             (1.91, 1.365), (2.28, 1.275), (2.54, 1.16),
             (2.36, 1.105), (1.92, 1.205), (1.52, 1.245)],
            side * 1.455, 0.065, "graphite_armour", 0.009
        )
        extruded_side(
            f"V5_Rear_{side_name}_QuarterLowerArmour",
            [(1.34, 0.705), (1.54, 0.875), (1.95, 0.915),
             (2.42, 0.835), (2.66, 0.655), (2.38, 0.595),
             (1.88, 0.675)],
            side * 1.455, 0.055, "graphite_mid", 0.008
        )

        # Wing roots tie into the quarter shells with substantial triangular beams.
        beam(
            f"V5_Rear_{side_name}_WingRootShoulder",
            (side * 0.80, 1.29, 1.88),
            (side * 1.12, 1.61, 2.40),
            0.19, 0.12, "carbon_black", 0.014
        )
        beam(
            f"V5_Rear_{side_name}_WingRootArmourCap",
            (side * 0.88, 1.315, 1.98),
            (side * 1.13, 1.515, 2.38),
            0.105, 0.065, "titanium_edge", 0.008
        )

    # Wider centre jaw and under-nose blade give the front a stronger stance.
    box(
        "V5_Front_CentralJawArmour",
        (1.48, 0.115, 0.105), (0.0, 0.635, -2.965),
        "graphite_armour", bevel=0.014
    )
    box(
        "V5_Front_LowerSplitterBlade",
        (2.82, 0.060, 0.255), (0.0, 0.285, -2.925),
        "carbon_black", bevel=0.012
    )
    box(
        "V5_Front_SplitterEmeraldEdge",
        (2.52, 0.025, 0.035), (0.0, 0.247, -3.055),
        "deep_emerald_armour", bevel=0.003
    )

    # A raised rear deck centre panel makes the canopy-to-wing transition deliberate.
    box(
        "V5_Rear_DeckCrownCarbonBed",
        (1.78, 0.060, 0.82), (0.0, 1.405, 1.985),
        "carbon_black", bevel=0.016
    )
    box(
        "V5_Rear_DeckCrownGraphitePanel",
        (1.56, 0.075, 0.68), (0.0, 1.455, 1.985),
        "graphite_armour", bevel=0.014
    )
    box(
        "V5_Rear_DeckCrownEmeraldSpine",
        (0.105, 0.026, 0.56), (0.0, 1.507, 1.985),
        "deep_emerald_armour", bevel=0.004
    )




def build_v6_reference_finishing():
    """Large, reference-led panels that finish the low coupe silhouette."""
    for side in (-1.0, 1.0):
        side_name = "Left" if side < 0.0 else "Right"

        # Door armour is a single broad faceted assembly with a recessed core.
        extruded_side(
            f"V6_Door_{side_name}_PrimaryArmour",
            [(-0.88, 0.78), (-0.70, 1.16), (-0.43, 1.225),
             (0.43, 1.215), (0.88, 0.86), (0.70, 0.70),
             (-0.70, 0.70)],
            side * 1.405, 0.048, "graphite_mid", 0.008
        )
        extruded_side(
            f"V6_Door_{side_name}_CarbonRecess",
            [(-0.54, 0.84), (-0.42, 1.085), (0.30, 1.09),
             (0.62, 0.85), (0.48, 0.77), (-0.46, 0.77)],
            side * 1.442, 0.026, "carbon_black", 0.004
        )
        extruded_side(
            f"V6_Door_{side_name}_LowerArmourBlade",
            [(-0.94, 0.68), (-0.78, 0.79), (0.72, 0.79),
             (1.02, 0.66), (0.82, 0.60), (-0.84, 0.60)],
            side * 1.535, 0.045, "deep_emerald_armour", 0.006
        )
        beam(
            f"V6_Front_{side_name}_ShoulderSweep",
            (side * 1.10, 1.235, -2.52),
            (side * 1.42, 1.285, -1.28),
            0.15, 0.075, "graphite_armour", 0.010
        )
        beam(
            f"V6_Rear_{side_name}_ShoulderSweep",
            (side * 1.40, 1.29, 1.20),
            (side * 1.42, 1.255, 2.34),
            0.16, 0.080, "graphite_armour", 0.010
        )

    # A wide, continuous emerald rear lamp line matches the reference layout.
    box("V6_Rear_TailBarCarbonRecess", (2.14, 0.145, 0.070),
        (0.0, 1.055, 2.905), "carbon_black", bevel=0.008)
    for segment in range(25):
        x = -1.00 + segment * (2.00 / 24.0)
        material_key = "mint_energy" if segment in (0, 6, 12, 18, 24) else "emerald_energy"
        box("V6_Rear_ContinuousTailLightPixel", (0.070, 0.052, 0.035),
            (x, 1.065, 2.950), material_key, bevel=0.0025)
    box("V6_Rear_CentreBadgeFrame", (0.22, 0.12, 0.060),
        (0.0, 1.065, 2.955), "gunmetal", bevel=0.006)
    box("V6_Rear_CentreBadgeCore", (0.105, 0.075, 0.030),
        (0.0, 1.072, 2.992), "mint_energy", bevel=0.003)



def apply_v7_low_coupe_proportions():
    """Widen the static shell, lower its beltline, lift the fastback cockpit and preserve four moving wheels."""
    wheel_pivots = set(WHEEL_PIVOTS)
    vertical_scale = 0.76
    lateral_scale = 1.07
    centre_y = WHEEL_Y
    cockpit_scale = 1.28
    adjusted = 0
    raised_cockpit = 0

    for obj in list(PARTS):
        if obj.type != "MESH":
            continue

        ancestor = obj.parent
        belongs_to_wheel = False
        while ancestor is not None:
            if ancestor in wheel_pivots:
                belongs_to_wheel = True
                break
            ancestor = ancestor.parent
        if belongs_to_wheel:
            continue

        world_matrix = obj.matrix_world.copy()
        inverse_world = world_matrix.inverted()
        is_cockpit = any(token in obj.name for token in ("Canopy", "Cockpit", "Roof"))
        for vertex in obj.data.vertices:
            world_vertex = world_matrix @ vertex.co
            world_vertex.x *= lateral_scale
            world_vertex.y = centre_y + (world_vertex.y - centre_y) * vertical_scale
            if is_cockpit:
                world_vertex.y = 1.18 + (world_vertex.y - 1.18) * cockpit_scale
            vertex.co = inverse_world @ world_vertex
        obj.data.update()
        adjusted += 1
        if is_cockpit:
            raised_cockpit += 1

    bpy.context.view_layer.update()
    assert adjusted > 0, "V17 body proportion pass did not process any static mesh parts"
    assert len(WHEEL_PIVOTS) == 4, f"V17 must preserve exactly four wheel pivots, found {len(WHEEL_PIVOTS)}"
    print(
        "V17 ISSUE #6 PROPORTIONS: "
        f"widened static body x{lateral_scale:.2f}, lowered body y{vertical_scale:.2f}, "
        f"raised {raised_cockpit} cockpit/roof meshes x{cockpit_scale:.2f}; "
        "four wheel pivots and their assemblies remain independent"
    )

def build_v8_integrated_exterior():
    """Replace the V5-V7 block clusters with a connected, reference-led exterior pass."""
    global PARTS

    # Remove old overlapping detail that made the car read as stacked cubes.
    remove_prefixes = (
        "Fender_OuterVoxelArch", "Fender_InnerMachinedLip", "Fender_EmeraldFastener",
        "Fender_OverflareCarbonBand", "Fender_OverflareRaisedPlate",
        "Fender_OverflareMachinedCap", "Fender_OverflareEmeraldFastener",
        "Front_FenderCrown", "Front_FenderTopInset", "Front_FenderMachinedEdge",
        "Rear_FenderCrown", "Rear_FenderTopInset", "Rear_FenderMachinedEdge",
        "FrontShoulder_SteppedArmour", "FrontShoulder_AlloyPixel",
        "RearHaunch_SteppedFlare", "RearHaunch_MachinedPixel",
        "RearHaunch_OuterBlade", "RearHaunch_EmeraldInlay",
        "Emerald_DoorArmourPanel", "Emerald_DoorInnerPanel",
        "Door_UpperBeltline", "Door_LowerMachinedBead", "Door_FrontSeam",
        "Door_RearSeam", "Door_HandleSocket", "Door_HandleMetal",
        "Door_ArmourFastener", "Door_FrontAngularFacet", "Door_RearAngularFacet",
        "Door_CentralHexArmourPlate", "Door_CentralCarbonInset",
        "Door_EmeraldCircuit", "Door_EmeraldChevronCircuit", "Door_CentralEmeraldSeam",
        "V6_Door_", "V5_Side_", "Side_ContinuousShoulderBridge",
        "Side_ContinuousShoulderInset", "Side_LowerSillConnectorBlade",
        "Side_ShoulderTitaniumFastener",
        "Canopy_RoofShell", "Canopy_RoofInset", "Canopy_EmeraldSpineBed",
        "Canopy_EmeraldRoofPixels", "Roof_ReactorPodBase",
        "Roof_ReactorPodArmour", "Roof_ReactorPodLens",
        "Wing_", "V5_Rear_Left_WingRoot", "V5_Rear_Right_WingRoot",
        "Rear_DeckArmour", "Rear_DeckInset",
        "V5_Rear_DeckCrownCarbonBed", "V5_Rear_DeckCrownGraphitePanel",
        "V5_Rear_DeckCrownEmeraldSpine",
        "RearDeck_CoolingFin", "RearDeck_CarbonRecess",
        "RearDeck_OuterVentBed", "RearDeck_OuterVentFin",
    )
    for obj in list(PARTS):
        if any(obj.name.startswith(prefix) for prefix in remove_prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)
            PARTS.remove(obj)

    # 1) True stepped wheel-arch shells: continuous polygon bands, not rows of cubes.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            def arc_band(inner_radius, outer_radius, segments=24):
                points = []
                for index in range(segments + 1):
                    angle = math.pi * index / segments
                    points.append((
                        wheel_z + outer_radius * math.cos(angle),
                        WHEEL_Y + outer_radius * math.sin(angle),
                    ))
                for index in range(segments, -1, -1):
                    angle = math.pi * index / segments
                    points.append((
                        wheel_z + inner_radius * math.cos(angle),
                        WHEEL_Y + inner_radius * math.sin(angle),
                    ))
                return points

            extruded_side(
                "V8_Fender_ContinuousGraphiteArch",
                arc_band(0.765, 0.935), side * 1.365, 0.135,
                "graphite_armour", 0.012
            )
            extruded_side(
                "V8_Fender_CarbonArchRecess",
                arc_band(0.865, 0.900), side * 1.445, 0.035,
                "carbon_black", 0.004
            )
            extruded_side(
                "V8_Fender_MachinedInnerLip",
                arc_band(0.765, 0.790), side * 1.455, 0.025,
                "titanium_edge", 0.003
            )
            # Three small crown plates bridge the arch into the shoulder.
            for index, angle in enumerate((math.radians(48), math.pi / 2, math.radians(132))):
                radius = 0.946
                z = wheel_z + radius * math.cos(angle)
                y = WHEEL_Y + radius * math.sin(angle)
                box(
                    "V8_Fender_CrownLockPlate", (0.105, 0.046, 0.145),
                    (side * 1.455, y, z), "graphite_mid",
                    rotation=(angle, 0.0, 0.0), bevel=0.006
                )
                if index == 1:
                    box(
                        "V8_Fender_CrownEnergyNode", (0.030, 0.018, 0.050),
                        (side * 1.488, y + 0.022, z), "mint_energy", bevel=0.0018
                    )

    # 2) One connected side shoulder and a deliberately sculpted door assembly.
    for side in (-1.0, 1.0):
        shoulder = [
            (-1.43, 1.105), (-1.29, 1.255), (-1.03, 1.315),
            (-0.76, 1.285), (0.66, 1.255), (1.06, 1.315),
            (1.43, 1.225), (1.57, 1.105), (1.28, 1.105),
            (0.78, 1.165), (-0.82, 1.165),
        ]
        extruded_side(
            "V8_Side_OnePieceShoulderSweep", shoulder, side * 1.355,
            0.072, "graphite_armour", 0.010
        )
        shoulder_step = [
            (-1.24, 1.205), (-1.03, 1.270), (-0.78, 1.245),
            (0.68, 1.220), (1.20, 1.270), (1.39, 1.190),
            (1.20, 1.165), (-0.82, 1.185),
        ]
        extruded_side(
            "V8_Side_MachinedShoulderStep", shoulder_step, side * 1.405,
            0.026, "gunmetal", 0.004
        )

        door_outer = [
            (-0.98, 0.765), (-0.86, 1.075), (-0.66, 1.205),
            (-0.36, 1.235), (0.43, 1.215), (0.79, 1.055),
            (0.94, 0.845), (0.75, 0.715), (-0.72, 0.715),
        ]
        extruded_side(
            "V8_Door_SculptedOuterShell", door_outer, side * 1.405,
            0.060, "graphite_mid", 0.008
        )
        door_recess = [
            (-0.69, 0.845), (-0.56, 1.065), (-0.34, 1.125),
            (0.32, 1.115), (0.62, 0.955), (0.73, 0.845),
            (0.55, 0.795), (-0.56, 0.795),
        ]
        extruded_side(
            "V8_Door_RecessedCarbonInsert", door_recess, side * 1.442,
            0.022, "carbon_black", 0.003
        )
        door_inner = [
            (-0.50, 0.875), (-0.37, 1.035), (0.27, 1.035),
            (0.49, 0.925), (0.36, 0.865), (-0.42, 0.865),
        ]
        extruded_side(
            "V8_Door_FacetedInnerPanel", door_inner, side * 1.458,
            0.018, "graphite_armour", 0.002
        )

        # A single lower aero sill ties both arches together with a crisp edge.
        sill = [
            (-1.28, 0.555), (-1.12, 0.705), (-0.82, 0.755),
            (0.80, 0.755), (1.12, 0.705), (1.34, 0.565),
            (1.12, 0.525), (-1.02, 0.525),
        ]
        extruded_side(
            "V8_Side_ContinuousCarbonSill", sill, side * 1.405,
            0.090, "carbon_black", 0.010
        )
        sill_cap = [
            (-1.12, 0.635), (-0.86, 0.705), (0.78, 0.705),
            (1.10, 0.655), (0.92, 0.615), (-0.96, 0.615),
        ]
        extruded_side(
            "V8_Side_GraphiteSillCap", sill_cap, side * 1.455,
            0.030, "deep_emerald_armour", 0.004
        )
        side_pixel_track(
            "V8_Side_SegmentedEmeraldSill",
            side,
            [(0.685, -1.06), (0.715, -0.78), (0.715, -0.35),
             (0.715, 0.12), (0.690, 0.58), (0.640, 0.94)],
            "emerald_energy", 0.028, y_offset=0.012
        )
        # Flush latch and a restrained fastener pair finish the door.
        box("V8_Door_FlushHandleSocket", (0.025, 0.035, 0.155),
            (side * 1.475, 1.105, 0.505), "carbon_black", bevel=0.003)
        box("V8_Door_FlushHandle", (0.022, 0.018, 0.105),
            (side * 1.492, 1.115, 0.505), "titanium_edge", bevel=0.002)
        for z in (-0.73, 0.72):
            box("V8_Door_HingeCap", (0.030, 0.040, 0.065),
                (side * 1.475, 0.875, z), "gunmetal", bevel=0.003)

        # The rear shoulder is a broad haunch panel, sculpted into the arch sweep.
        rear_haunch = [
            (1.02, 1.125), (1.20, 1.315), (1.55, 1.385),
            (1.98, 1.355), (2.38, 1.245), (2.58, 1.105),
            (2.35, 1.075), (1.92, 1.175), (1.43, 1.205),
        ]
        extruded_side(
            "V8_Rear_ContinuousHaunch", rear_haunch, side * 1.385,
            0.090, "graphite_armour", 0.010
        )
        rear_haunch_inset = [
            (1.34, 1.245), (1.56, 1.325), (1.96, 1.300),
            (2.28, 1.215), (2.40, 1.145), (1.95, 1.235),
            (1.55, 1.245),
        ]
        extruded_side(
            "V8_Rear_HaunchCarbonInset", rear_haunch_inset, side * 1.435,
            0.025, "carbon_black", 0.003
        )

    # 3) A lower, faceted canopy roof replaces the oversized rectangular roof block.
    top = [
        (-0.70, 1.525, -0.37), (0.0, 1.575, -0.37), (0.70, 1.525, -0.37),
        (-0.70, 1.470, 0.47), (0.0, 1.525, 0.47), (0.70, 1.470, 0.47),
    ]
    bottom = [(x, y - 0.052, z) for x, y, z in top]
    verts = top + bottom
    faces = [
        (0, 1, 4, 3), (1, 2, 5, 4),
        (9, 10, 7, 6), (10, 11, 8, 7),
        (0, 3, 9, 6), (3, 4, 10, 9),
        (4, 5, 11, 10), (5, 2, 8, 11),
        (2, 1, 7, 8), (1, 0, 6, 7),
    ]
    mesh_object("V8_Canopy_SculptedRoofCrown", verts, faces,
                "graphite_armour", 0.009)
    roof_spine = [
        (0.0, 1.586, -0.30), (0.0, 1.568, -0.08),
        (0.0, 1.545, 0.18), (0.0, 1.520, 0.40),
    ]
    stepped_surface_band(
        "V8_Canopy_CarbonSpine", roof_spine, 0.085,
        "carbon_black", thickness=0.018, bevel=0.002
    )
    roof_energy = [(x, y + 0.010, z) for x, y, z in roof_spine]
    stepped_surface_band(
        "V8_Canopy_EmeraldSpineInlay", roof_energy, 0.026,
        "emerald_energy", thickness=0.010, bevel=0.001
    )
    for side in (-1.0, 1.0):
        plate(
            "V8_Canopy_SideEnergyModule",
            [
                (side * 0.49, 1.535, -0.16),
                (side * 0.62, 1.505, -0.10),
                (side * 0.60, 1.478, 0.19),
                (side * 0.46, 1.508, 0.14),
            ],
            0.025, "gunmetal", 0.003
        )
        box("V8_Canopy_ModuleLens", (0.045, 0.018, 0.16),
            (side * 0.535, 1.545, 0.02), "mint_energy", bevel=0.002)

    # 4) A tapered rear cooling deck and a slimmer, lower aerofoil complete the tail.
    deck = [
        (-0.78, 1.325, 1.30), (0.78, 1.325, 1.30),
        (0.69, 1.265, 2.37), (-0.69, 1.265, 2.37),
    ]
    plate("V8_RearDeck_TaperedCarbonBase", deck, 0.055, "carbon_black", 0.008)
    deck_inset = [
        (-0.62, 1.340, 1.42), (0.62, 1.340, 1.42),
        (0.54, 1.280, 2.26), (-0.54, 1.280, 2.26),
    ]
    plate("V8_RearDeck_GraphiteRaisedInset", deck_inset,
          0.035, "graphite_mid", 0.005)
    for index in range(7):
        z = 1.52 + index * 0.105
        y = 1.355 - index * 0.006
        box("V8_RearDeck_CarbonCoolingSlot", (0.96, 0.016, 0.060),
            (0.0, y, z), "carbon_black", bevel=0.002)
        box("V8_RearDeck_MachinedCoolingFin", (0.86, 0.018, 0.022),
            (0.0, y + 0.018, z - 0.004), "titanium_edge", bevel=0.0015)
    for index in range(11):
        z = 1.52 + index * 0.068
        box("V8_RearDeck_EmeraldCorePixel", (0.028, 0.018, 0.035),
            (0.0, 1.385, z),
            "mint_energy" if index in (0, 5, 10) else "emerald_energy",
            bevel=0.0015)

    for side in (-1.0, 1.0):
        beam("V8_Wing_SculptedSupport",
             (side * 0.68, 1.265, 2.00),
             (side * 0.79, 1.665, 2.35),
             0.105, 0.085, "carbon_black", 0.010)
        beam("V8_Wing_SupportMachinedFace",
             (side * 0.70, 1.315, 2.06),
             (side * 0.80, 1.670, 2.35),
             0.035, 0.035, "titanium_edge", 0.003)
        box("V8_Wing_Endplate", (0.095, 0.205, 0.245),
            (side * 1.245, 1.535, 2.43), "carbon_black", bevel=0.010)
    box("V8_Wing_AerofoilCarbonCore", (2.66, 0.105, 0.245),
        (0.0, 1.710, 2.43), "carbon_black", bevel=0.018)
    box("V8_Wing_AerofoilGraphiteCrown", (2.52, 0.045, 0.174),
        (0.0, 1.785, 2.415), "graphite_armour", bevel=0.010)
    box("V8_Wing_MachinedLeadingEdge", (2.48, 0.022, 0.035),
        (0.0, 1.807, 2.325), "titanium_edge", bevel=0.003)
    box("V8_Wing_EmeraldTrailingPixels", (2.36, 0.018, 0.025),
        (0.0, 1.807, 2.525), "emerald_energy", bevel=0.0018)

    # Final small contour seams are deliberately sparse and follow the body.
    for side in (-1.0, 1.0):
        side_pixel_track(
            "V8_RearHaunch_EmeraldContour",
            side,
            [(1.16, 1.30), (1.20, 1.50), (1.25, 1.72),
             (1.32, 1.94), (1.24, 2.18)],
            "emerald_energy", 0.026
        )


def build_lighting_and_badges():
    box("Front_GrilleRecess", (1.18, 0.22, 0.075),
        (0.0, 0.82, -2.94), "carbon_black", bevel=0.010)
    box("Front_GrilleUpperFrame", (1.30, 0.050, 0.08),
        (0.0, 0.945, -2.95), "titanium_edge", bevel=0.006)
    box("Front_GrilleLowerFrame", (1.30, 0.050, 0.08),
        (0.0, 0.695, -2.95), "gunmetal", bevel=0.006)
    for index in range(11):
        x = -0.47 + index * 0.094
        box("Front_GrilleMachinedSlat", (0.028, 0.18, 0.045),
            (x, 0.82, -2.982), "titanium_edge", bevel=0.003)
    for side in (-1.0, 1.0):
        box("Headlamp_GunmetalHousing", (0.58, 0.19, 0.13),
            (side * 0.84, 1.055, -2.87), "gunmetal", bevel=0.016)
        box("Headlamp_CarbonSocket", (0.49, 0.12, 0.060),
            (side * 0.84, 1.065, -2.945), "carbon_black", bevel=0.006)
        box("Headlamp_UpperEmeraldBrow", (0.62, 0.075, 0.13),
            (side * 0.84, 1.165, -2.855), "deep_emerald_armour",
            rotation=(0.0, side * math.radians(8.0), side * math.radians(-3.0)),
            bevel=0.012)
        box("Headlamp_UpperMachinedLip", (0.54, 0.032, 0.052),
            (side * 0.84, 1.215, -2.895), "titanium_edge",
            rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.004)
        box("Headlamp_OuterShoulderFacet", (0.24, 0.12, 0.22),
            (side * 1.24, 1.175, -2.66), "graphite_mid",
            rotation=(0.0, side * math.radians(18.0), side * math.radians(-4.0)),
            bevel=0.012)
        for optic in range(5):
            box("Headlamp_EmeraldPixel", (0.078, 0.068, 0.040),
                (side * 0.84 + (optic - 2.0) * 0.095, 1.07, -2.985),
                "mint_energy" if optic in (0, 4) else "emerald_energy",
                bevel=0.004)
        box("Front_OuterIntakePocket", (0.28, 0.25, 0.08),
            (side * 1.17, 0.78, -2.90), "carbon_black", bevel=0.008)
        for pixel in range(4):
            box("Front_OuterIntakePixel", (0.052, 0.055, 0.035),
                (side * 1.17, 0.67 + pixel * 0.064, -2.96),
                "titanium_edge", bevel=0.002)
        box("Front_BumperCornerArmour", (0.24, 0.22, 0.16),
            (side * 1.15, 0.70, -2.84), "graphite_mid", bevel=0.014)
        box("Front_BumperCornerMintMarker", (0.12, 0.055, 0.045),
            (side * 1.15, 0.835, -2.93), "mint_energy", bevel=0.003)

        box("Rear_TailLampSocket", (1.02, 0.20, 0.12),
            (side * 0.64, 1.045, 2.78), "carbon_black", bevel=0.008)
        for pixel in range(9):
            x = side * (0.24 + pixel * 0.105)
            box("Rear_TailLampUpperPixel", (0.085, 0.055, 0.040),
                (x, 1.095, 2.855),
                "mint_energy" if pixel in (0, 4, 8) else "emerald_energy",
                bevel=0.003)
            box("Rear_TailLampLowerPixel", (0.085, 0.055, 0.040),
                (x, 0.985, 2.855), "emerald_energy", bevel=0.003)
        box("Rear_ReverseLamp", (0.14, 0.045, 0.035),
            (side * 1.02, 0.90, 2.84), "white_headlight", bevel=0.003)
    box("Rear_CentreBadgePocket", (0.25, 0.16, 0.07),
        (0.0, 1.04, 2.87), "carbon_black", bevel=0.006)
    box("Rear_CentreEmeraldBadge", (0.12, 0.09, 0.035),
        (0.0, 1.045, 2.915), "mint_energy", bevel=0.003)
    for side in (-1.0, 1.0):
        cylinder("Rear_ExhaustOuter", 0.18, 0.15,
                 (side * 0.60, 0.57, 2.82), "gunmetal", vertices=16, bevel=0.008)
        cylinder("Rear_ExhaustInner", 0.12, 0.16,
                 (side * 0.60, 0.57, 2.89), "carbon_black", vertices=16, bevel=0.004)
        torus("Rear_ExhaustAlloyRim", 0.155, 0.018,
              (side * 0.60, 0.57, 2.91), "titanium_edge")
        box("Rear_ExhaustEmeraldCore", (0.07, 0.07, 0.035),
            (side * 0.60, 0.57, 2.95), "emerald_energy", bevel=0.003)


def batch_by_material():
    groups = {}
    for obj in list(PARTS):
        if obj.type != "MESH" or not obj.data.materials:
            continue
        key = (obj.parent, obj.data.materials[0].name)
        groups.setdefault(key, []).append(obj)
    batched = []
    for (parent, key), objects in groups.items():
        if len(objects) == 1:
            obj = objects[0]
        else:
            bpy.ops.object.select_all(action="DESELECT")
            for part in objects:
                part.select_set(True)
            bpy.context.view_layer.objects.active = objects[0]
            bpy.ops.object.join()
            obj = bpy.context.object
        obj.name = ("Wheel_" + parent.name + "_" + key) if parent else ("EmeraldSupercar_" + key)
        batched.append(obj)
    PARTS[:] = batched
    return batched

def make_preview(car_objects):
    """Render the car on the project's warm ivory tiled product stage."""
    global STUDIO_COLLECTION
    STUDIO_COLLECTION = bpy.data.collections.new("STUDIO_PREVIEW_ONLY")
    bpy.context.scene.collection.children.link(STUDIO_COLLECTION)

    def studio_obj(obj):
        move_to_collection(obj, STUDIO_COLLECTION)
        return obj

    material("Preview_grout", (0.32, 0.29, 0.23), 0.04, 0.72)
    material("Preview_ceramic", (0.78, 0.74, 0.65), 0.06, 0.42)
    material("Preview_undercut", (0.17, 0.17, 0.15), 0.22, 0.50)
    studio_obj(box("Preview_plinth_cream", (10.8, 0.56, 10.8),
                   (0.0, -0.28, 0.0), "Preview_ceramic", bevel=0.035))
    studio_obj(box("Preview_plinth_undercut", (10.98, 0.16, 10.98),
                   (0.0, -0.58, 0.0), "Preview_undercut", bevel=0.012))
    for i in range(-10, 11):
        offset = i * 0.5
        studio_obj(box("Preview_grout_x", (0.010, 0.004, 10.78),
                       (offset, 0.004, 0.0), "Preview_grout", bevel=0.001))
        studio_obj(box("Preview_grout_z", (10.78, 0.004, 0.010),
                       (0.0, 0.004, offset), "Preview_grout", bevel=0.001))

    floor_mat = bpy.data.materials.new("Preview_warm_ivory_background")
    floor_mat.diffuse_color = (0.66, 0.62, 0.53, 1.0)
    floor_mat.use_nodes = True
    floor_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
    floor_bsdf.inputs["Base Color"].default_value = (0.66, 0.62, 0.53, 1.0)
    floor_bsdf.inputs["Metallic"].default_value = 0.0
    floor_bsdf.inputs["Roughness"].default_value = 0.78
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0.0, -0.72, 0.0))
    bpy.context.object.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    studio_obj(bpy.context.object)
    bpy.context.object.name = "Preview_floor"
    bpy.context.object.data.materials.append(floor_mat)

    world = bpy.data.worlds.new("Warm_ivory_product_studio_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.66, 0.62, 0.53, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.42
    bpy.context.scene.world = world

    def area_light(name, location, energy, size, colour, target):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = colour
        obj = bpy.data.objects.new(name, data)
        STUDIO_COLLECTION.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

    area_light("Warm_neutral_key", (-5.5, 8.0, -5.0), 1650, 5.5, (1.0, 0.93, 0.82), (0, 0.72, 0))
    area_light("Soft_ivory_fill", (5.0, 4.5, -1.0), 950, 4.5, (1.0, 0.98, 0.90), (0, 0.84, 0))
    area_light("Emerald_rear_edge", (1.0, 5.5, 5.0), 850, 3.8, (0.42, 0.90, 0.65), (0, 0.72, 0))

    camera_data = bpy.data.cameras.new("Reference_three_quarter_camera")
    camera = bpy.data.objects.new("Reference_three_quarter_camera", camera_data)
    STUDIO_COLLECTION.objects.link(camera)
    camera.location = (-6.55, 4.85, -7.55)
    target = Vector((0.0, 0.84, 0.0))
    direction = (target - camera.location).normalized()
    world_up = Vector((0.0, 1.0, 0.0))
    camera_right = direction.cross(world_up).normalized()
    camera_up = camera_right.cross(direction).normalized()
    camera_basis = Matrix((camera_right, camera_up, -direction)).transposed()
    camera.rotation_euler = camera_basis.to_euler()
    camera_data.type = "PERSP"
    camera_data.lens = 47.0
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 64
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 1.35
    scene.eevee.gtao_factor = 1.20
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"

    # Keep the authored voxel pattern sharp: no FOG_GLOW compositor washout.
    scene.use_nodes = True
    compositor = scene.node_tree
    compositor.nodes.clear()
    render_layers = compositor.nodes.new("CompositorNodeRLayers")
    render_layers.location = (-220, 40)
    composite = compositor.nodes.new("CompositorNodeComposite")
    composite.location = (100, 40)
    compositor.links.new(render_layers.outputs["Image"], composite.inputs["Image"])
    scene.render.filepath = str(PREVIEW_PATH)
    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)


def export_glb(car_objects):
    export_collection = bpy.data.collections.new("TEMP_GLTF_EXPORT")
    bpy.context.scene.collection.children.link(export_collection)
    root = bpy.data.objects.new("EmeraldCircuitSupercar", None)
    export_collection.objects.link(root)
    root.rotation_euler = (math.radians(90.0), 0.0, 0.0)

    originals = list(WHEEL_PIVOTS) + list(car_objects)
    copied = {}
    for source in originals:
        obj = source.copy()
        if source.type == "MESH":
            obj.data = source.data.copy()
        export_collection.objects.link(obj)
        # Blender requires globally unique object names while the authoring
        # objects still exist. Keep exported pivot names ending in WheelPivot
        # so Godot's articulated-wheel discovery finds them after GLB import.
        if source in WHEEL_PIVOTS:
            obj.name = source.name.replace("WheelPivot", "_WheelPivot")
        copied[source] = obj

    for source in originals:
        obj = copied[source]
        if source.parent in copied:
            obj.parent = copied[source.parent]
            obj.matrix_parent_inverse = source.matrix_parent_inverse.copy()
            obj.matrix_basis = source.matrix_basis.copy()
        else:
            obj.parent = root
            obj.matrix_parent_inverse = Matrix.Identity(4)
            obj.matrix_basis = source.matrix_world.copy()

    bpy.ops.object.select_all(action="DESELECT")
    for obj in [root] + list(copied.values()):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    GLB_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(GLB_PATH), export_format="GLB", use_selection=True,
        export_apply=True, export_materials="EXPORT", export_yup=True,
    )
    for obj in list(copied.values()) + [root]:
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(export_collection)


def write_audit(car_objects):
    mesh_objects = [obj for obj in car_objects if obj.type == "MESH"]
    vertices = sum(len(obj.data.vertices) for obj in mesh_objects)
    faces = sum(len(obj.data.polygons) for obj in mesh_objects)
    material_names = sorted({mat.name for obj in mesh_objects for mat in obj.data.materials})
    # Evaluate actual mesh vertices in world space. A joined material batch can
    # inherit a rotated active-object transform; transforming its local AABB
    # corners can overestimate the true world bounds even when the geometry is valid.
    # Particle wakes are separate VFX and intentionally do not inflate the
    # chassis dimensions in the vehicle geometry audit.
    vehicle_mesh_objects = [
        obj for obj in mesh_objects
        if not obj.name.startswith("EmeraldSupercar_particle_")
    ]
    bounds = [
        obj.matrix_world @ vertex.co
        for obj in vehicle_mesh_objects
        for vertex in obj.data.vertices
    ]
    extents = [max(v[i] for v in bounds) - min(v[i] for v in bounds) for i in range(3)]
    result = {
        "asset": "VEH-001",
        "revision": "V19 versioned Emerald Circuit refinement",
        "design_revision": {
            "smoked_roof_glass": "compact pane with graphite edge rails and three cross braces",
            "rear_deck_louvre_rows": 9,
            "rear_deck_louvre_style": "single stepped fastback bank",
        },
        "generator": "Blender Python BLOCKS remesh with integer-grid cube accents and emissive particles",
        "voxel_build": {
            "body_mode": "BLOCKS",
            "body_octree_depth": V15_BLOCKS_OCTREE_DEPTH,
            "grid_unit_m": V15_GRID_UNIT,
            "voxelized_body_batches": VOXELIZED_BODY_BATCHES,
            "emissive_particle_cubes": VOXEL_PARTICLE_CUBES,
            "base_hull_grid": {
                "unit_m": V15_GRID_UNIT,
                "occupied_cells": VOXEL_HULL_CELLS,
                "exposed_surface_quads": VOXEL_HULL_SURFACE_FACES,
                "wheel_track_m": round(WHEEL_X * 2.0, 4),
                "wheel_arch_radius_m": 0.715,
                "construction": "single indexed exposed-face voxel mesh",
            },
        },
        "mesh_batches": len(mesh_objects),
        "wheel_pivots": sorted(p.name for p in WHEEL_PIVOTS),
        "vertices": vertices,
        "faces": faces,
        "materials": material_names,
        "material_palette": {
            mat.name: {
                "base_color": [round(float(v), 5) for v in
                    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value[:3]],
                "emission_color": [round(float(v), 5) for v in
                    (mat.node_tree.nodes.get("Principled BSDF").inputs.get("Emission Color")
                     or mat.node_tree.nodes.get("Principled BSDF").inputs.get("Emission")).default_value[:3]],
                "emission_strength": round(float(
                    mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value
                ), 4),
            }
            for mat in {mat.name: mat for obj in mesh_objects for mat in obj.data.materials}.values()
            if mat.use_nodes and mat.node_tree.nodes.get("Principled BSDF")
        },
        "dimensions_xyz": [round(v, 4) for v in extents],
        "glb": str(GLB_PATH.relative_to(ROOT)),
        "preview": str(PREVIEW_PATH.relative_to(ROOT)),
    }
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("EMERALD_SUPERCAR_AUDIT=" + json.dumps(result, sort_keys=True))



def build_v9_reference_complete_exterior():
    """Rebuild the full exterior around the Issue #6 silhouette and connected voxel construction."""
    global PARTS, CURRENT_PARENT

    wheel_pivots = set(WHEEL_PIVOTS)
    retained_wheel_meshes = []
    for obj in list(PARTS):
        ancestor = obj.parent
        wheel_mesh = False
        while ancestor is not None:
            if ancestor in wheel_pivots:
                wheel_mesh = True
                break
            ancestor = ancestor.parent
        if wheel_mesh:
            retained_wheel_meshes.append(obj)
        else:
            bpy.data.objects.remove(obj, do_unlink=True)
    PARTS[:] = retained_wheel_meshes
    CURRENT_PARENT = None

    # Full dark graphite shell with a low tapered nose, broad shoulders and
    # rear haunches. The section changes define the car before details are added.
    sections = [
        (-2.98, 0.70, 0.47, 0.69, 0.91, 1.045),
        (-2.82, 0.91, 0.45, 0.68, 1.015, 1.155),
        (-2.55, 1.10, 0.435, 0.675, 1.115, 1.255),
        (-2.16, 1.205, 0.425, 0.675, 1.175, 1.305),
        (-1.72, 1.255, 0.425, 0.685, 1.205, 1.325),
        (-1.18, 1.285, 0.425, 0.690, 1.215, 1.325),
        (-0.55, 1.295, 0.430, 0.695, 1.215, 1.320),
        ( 0.25, 1.300, 0.435, 0.700, 1.220, 1.325),
        ( 0.95, 1.305, 0.445, 0.715, 1.235, 1.345),
        ( 1.52, 1.295, 0.455, 0.730, 1.250, 1.360),
        ( 2.02, 1.265, 0.470, 0.745, 1.225, 1.330),
        ( 2.45, 1.175, 0.490, 0.765, 1.155, 1.250),
        ( 2.77, 0.985, 0.520, 0.800, 1.045, 1.135),
        ( 2.94, 0.805, 0.545, 0.825, 0.940, 1.015),
    ]
    verts = []
    for z, width, bottom_y, lower_y, shoulder_y, crown_y in sections:
        ring = [
            (-width * 0.84, bottom_y),
            (-width, bottom_y + 0.11),
            (-width, lower_y),
            (-width, shoulder_y),
            (-width * 0.94, crown_y - 0.12),
            (-width * 0.70, crown_y),
            ( width * 0.70, crown_y),
            ( width * 0.94, crown_y - 0.12),
            ( width, shoulder_y),
            ( width, lower_y),
            ( width, bottom_y + 0.11),
            ( width * 0.84, bottom_y),
        ]
        verts.extend((x, y, z) for x, y in ring)
    faces = []
    ring_size = 12
    for section_index in range(len(sections) - 1):
        for index in range(ring_size):
            next_index = (index + 1) % ring_size
            a = section_index * ring_size + index
            b = section_index * ring_size + next_index
            c = (section_index + 1) * ring_size + next_index
            d = (section_index + 1) * ring_size + index
            faces.append((a, b, c, d))
    faces.append(tuple(range(ring_size - 1, -1, -1)))
    last = (len(sections) - 1) * ring_size
    faces.append(tuple(last + index for index in range(ring_size)))
    hull = mesh_object("V9_OnePiece_LowWedgeChassisShell", verts, faces,
                       "graphite_armour", 0.014)

    # Large, real wheel-well cut-outs sit accurately around the retained wheels.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=48, radius=0.705, depth=1.45,
                location=(side * WHEEL_X, WHEEL_Y, wheel_z),
                rotation=(0.0, math.pi / 2.0, 0.0),
            )
            cutter = bpy.context.object
            modifier = hull.modifiers.new("V9_TrueWheelWell", "BOOLEAN")
            modifier.operation = "DIFFERENCE"
            modifier.solver = "EXACT"
            modifier.object = cutter
            bpy.context.view_layer.objects.active = hull
            bpy.ops.object.modifier_apply(modifier=modifier.name)
            bpy.data.objects.remove(cutter, do_unlink=True)

    # Flat, stepped undertray and integrated side rails establish a low stance.
    box("V9_CarbonFullLengthUndertray", (2.48, 0.205, 5.45),
        (0.0, 0.425, 0.02), "carbon_black", bevel=0.026)
    box("V9_CentreStructuralSpine", (0.42, 0.105, 4.75),
        (0.0, 0.535, 0.02), "gunmetal", bevel=0.012)
    for side in (-1.0, 1.0):
        box("V9_IntegratedRockerCore", (0.18, 0.19, 3.78),
            (side * 1.285, 0.565, 0.02), "carbon_black", bevel=0.018)
        box("V9_RockerArmourStep", (0.105, 0.115, 3.42),
            (side * 1.355, 0.615, 0.03), "graphite_mid", bevel=0.010)
        box("V9_RockerMachinedLowerEdge", (0.028, 0.028, 3.18),
            (side * 1.412, 0.525, 0.02), "titanium_edge", bevel=0.0025)

    # One continuous, stepped arch shell for each wheel; no floating cube arcs.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            def v9_arch_band(inner_radius, outer_radius, segments=32):
                points = []
                for index in range(segments + 1):
                    angle = math.pi * index / segments
                    points.append((
                        wheel_z + outer_radius * math.cos(angle),
                        WHEEL_Y + outer_radius * math.sin(angle),
                    ))
                for index in range(segments, -1, -1):
                    angle = math.pi * index / segments
                    points.append((
                        wheel_z + inner_radius * math.cos(angle),
                        WHEEL_Y + inner_radius * math.sin(angle),
                    ))
                return points

            extruded_side("V9_WheelArch_OuterGraphiteSculpt",
                          v9_arch_band(0.690, 0.855),
                          side * 1.305, 0.145, "graphite_mid", 0.010)
            extruded_side("V9_WheelArch_CarbonShadowChannel",
                          v9_arch_band(0.790, 0.820),
                          side * 1.390, 0.038, "carbon_black", 0.003)
            extruded_side("V9_WheelArch_MachinedInnerLip",
                          v9_arch_band(0.690, 0.718),
                          side * 1.407, 0.025, "titanium_edge", 0.0025)
            # A few stepped armour blocks anchor the continuous arch into each shoulder.
            for index, angle in enumerate((0.48, 0.92, 1.36, 1.80, 2.24, 2.66)):
                radius = 0.865
                z = wheel_z + radius * math.cos(angle)
                y = WHEEL_Y + radius * math.sin(angle)
                box("V9_WheelArch_CrownLockPlate", (0.105, 0.052, 0.145),
                    (side * 1.405, y, z), "graphite_armour",
                    rotation=(angle, 0.0, 0.0), bevel=0.006)
                if index in (1, 4):
                    box("V9_WheelArch_EnergyFastener", (0.028, 0.018, 0.036),
                        (side * 1.440, y + 0.020, z),
                        "mint_energy", bevel=0.0015)

    # Front shoulder volumes are continuous ramps from hood into the front arches.
    for side in (-1.0, 1.0):
        front_shoulder = [
            (-2.52, 1.075), (-2.31, 1.205), (-2.02, 1.275),
            (-1.74, 1.315), (-1.38, 1.320), (-1.20, 1.260),
            (-1.55, 1.205), (-2.12, 1.115),
        ]
        extruded_side("V9_FrontFender_IntegratedShoulder",
                      front_shoulder, side * 1.265, 0.105,
                      "graphite_mid", 0.010)
        front_shoulder_inset = [
            (-2.30, 1.205), (-2.02, 1.265), (-1.74, 1.285),
            (-1.48, 1.275), (-1.57, 1.235), (-2.10, 1.165),
        ]
        extruded_side("V9_FrontFender_CarbonInset",
                      front_shoulder_inset, side * 1.325, 0.025,
                      "carbon_black", 0.003)

    # Hood crown: a broad contoured centre panel plus two raised V-shaped armour rails.
    hood_stations = [
        (-2.77, 0.77, 1.145),
        (-2.56, 0.94, 1.220),
        (-2.27, 1.025, 1.285),
        (-1.96, 1.045, 1.325),
        (-1.66, 0.990, 1.325),
        (-1.40, 0.875, 1.285),
    ]
    hood_vertices = []
    for z, width, y in hood_stations:
        hood_vertices.extend([
            (-width, y - 0.043, z),
            (-width * 0.46, y + 0.018, z),
            ( width * 0.46, y + 0.018, z),
            ( width, y - 0.043, z),
        ])
    hood_bottom_start = len(hood_vertices)
    for x, y, z in list(hood_vertices):
        hood_vertices.append((x, y - 0.058, z))
    hood_faces = []
    for station_index in range(len(hood_stations) - 1):
        for column in range(3):
            a = station_index * 4 + column
            b = a + 1
            c = (station_index + 1) * 4 + column + 1
            d = (station_index + 1) * 4 + column
            hood_faces.append((a, b, c, d))
            hood_faces.append((hood_bottom_start + d, hood_bottom_start + c,
                               hood_bottom_start + b, hood_bottom_start + a))
    for station_index in range(len(hood_stations) - 1):
        a = station_index * 4
        b = (station_index + 1) * 4
        hood_faces.append((a, b, hood_bottom_start + b, hood_bottom_start + a))
        a = station_index * 4 + 3
        b = (station_index + 1) * 4 + 3
        hood_faces.append((b, a, hood_bottom_start + a, hood_bottom_start + b))
    mesh_object("V9_Hood_SculptedCrown", hood_vertices, hood_faces,
                "graphite_armour", 0.008)

    for side in (-1.0, 1.0):
        hood_path = [
            (side * 0.84, 1.255, -2.62),
            (side * 0.91, 1.315, -2.35),
            (side * 0.85, 1.365, -2.06),
            (side * 0.68, 1.375, -1.76),
            (side * 0.54, 1.345, -1.48),
        ]
        stepped_surface_band("V9_Hood_VCarbonBacking", hood_path,
                             0.255, "carbon_black", 0.035, 0.006)
        armour_path = [(x, y + 0.024, z) for x, y, z in hood_path]
        stepped_surface_band("V9_Hood_VGraphiteArmour", armour_path,
                             0.175, "graphite_mid", 0.032, 0.005)
        energy_path = [(x, y + 0.028, z) for x, y, z in hood_path]
        stepped_surface_band("V9_Hood_VEmeraldInlay", energy_path,
                             0.052, "deep_emerald_armour", 0.018, 0.002)
        for index, (x, y, z) in enumerate(hood_path):
            box("V9_Hood_VoxelJunction", (0.043, 0.022, 0.043),
                (x, y + 0.036, z),
                "mint_energy" if index in (0, 2, 4) else "emerald_energy",
                bevel=0.0015)

    stepped_surface_band(
        "V9_Hood_CentralMachinedSpine",
        [(0.0, 1.205, -2.72), (0.0, 1.290, -2.42),
         (0.0, 1.345, -2.12), (0.0, 1.350, -1.82),
         (0.0, 1.300, -1.52)],
        0.065, "titanium_edge", 0.018, 0.0025
    )

    # Nose fascia: a recessed grille, pixel headlights, corner intakes and layered splitter.
    box("V9_FrontFascia_RecessedGrilleBed", (1.20, 0.245, 0.085),
        (0.0, 0.825, -2.955), "carbon_black", bevel=0.008)
    box("V9_FrontFascia_UpperCrossbar", (1.35, 0.052, 0.082),
        (0.0, 0.985, -2.940), "graphite_mid", bevel=0.006)
    box("V9_FrontFascia_LowerCrossbar", (1.35, 0.046, 0.075),
        (0.0, 0.665, -2.940), "gunmetal", bevel=0.005)
    for index in range(13):
        x = -0.55 + index * 0.092
        box("V9_FrontGrille_VerticalMachinedSlat", (0.034, 0.205, 0.035),
            (x, 0.825, -3.002), "titanium_edge", bevel=0.0025)
    for side in (-1.0, 1.0):
        box("V9_Headlamp_GunmetalPocket", (0.62, 0.145, 0.115),
            (side * 0.835, 1.045, -2.895), "carbon_black", bevel=0.009)
        box("V9_Headlamp_UpperGraphiteBrow", (0.66, 0.055, 0.105),
            (side * 0.835, 1.140, -2.880), "graphite_mid",
            rotation=(0.0, side * math.radians(7.0), 0.0), bevel=0.008)
        box("V9_Headlamp_MachinedOuterLip", (0.59, 0.026, 0.042),
            (side * 0.835, 1.179, -2.910), "titanium_edge",
            rotation=(0.0, side * math.radians(7.0), 0.0), bevel=0.0025)
        for pixel in range(8):
            x = side * (0.59 + pixel * 0.071)
            box("V9_Headlamp_PixelEmitter", (0.058, 0.050, 0.035),
                (x, 1.055, -2.973),
                "white_headlight" if pixel in (0, 7) else ("mint_energy" if pixel in (3, 4) else "emerald_energy"),
                bevel=0.002)
        box("V9_FrontCorner_IntakeRecess", (0.275, 0.235, 0.070),
            (side * 1.16, 0.795, -2.925), "carbon_black", bevel=0.006)
        for slat in range(4):
            box("V9_FrontCorner_IntakeLouvre", (0.045, 0.155, 0.028),
                (side * 1.16, 0.725 + slat * 0.045, -2.968),
                "gunmetal", bevel=0.002)
        box("V9_FrontCorner_SculptedCheek", (0.235, 0.135, 0.145),
            (side * 1.22, 0.655, -2.865), "graphite_mid",
            rotation=(0.0, side * math.radians(10.0), 0.0), bevel=0.010)
        box("V9_FrontCanard_CarbonBase", (0.40, 0.060, 0.225),
            (side * 1.205, 0.435, -2.935), "carbon_black",
            rotation=(0.0, side * math.radians(15.0), 0.0), bevel=0.010)
        box("V9_FrontCanard_EmeraldEdge", (0.33, 0.020, 0.032),
            (side * 1.205, 0.397, -3.035), "emerald_energy", bevel=0.0015)
    box("V9_FrontSplitter_MainCarbonBlade", (2.82, 0.075, 0.335),
        (0.0, 0.335, -2.965), "carbon_black", bevel=0.012)
    box("V9_FrontSplitter_UpperGraphiteStep", (2.68, 0.044, 0.225),
        (0.0, 0.395, -2.895), "graphite_mid", bevel=0.008)
    box("V9_FrontSplitter_MachinedKnifeEdge", (2.68, 0.026, 0.038),
        (0.0, 0.285, -3.115), "titanium_edge", bevel=0.0025)
    for index in range(9):
        x = -1.02 + index * 0.255
        box("V9_FrontSplitter_VerticalStrake", (0.042, 0.090, 0.205),
            (x, 0.325, -2.985), "gunmetal", bevel=0.003)

    # Side body: connected shoulder, inset door skin, lower aero and functional intake.
    for side in (-1.0, 1.0):
        shoulder = [
            (-1.48, 1.135), (-1.28, 1.285), (-0.98, 1.335),
            (-0.70, 1.300), (0.70, 1.270), (1.12, 1.335),
            (1.48, 1.255), (1.62, 1.145), (1.32, 1.115),
            (0.76, 1.195), (-0.90, 1.205),
        ]
        extruded_side("V9_Side_OnePieceShoulderLine", shoulder,
                      side * 1.335, 0.075, "graphite_mid", 0.009)
        shoulder_inset = [
            (-1.22, 1.235), (-0.98, 1.295), (-0.72, 1.270),
            (0.70, 1.245), (1.20, 1.295), (1.42, 1.220),
            (1.25, 1.185), (-0.82, 1.190),
        ]
        extruded_side("V9_Side_MachinedShoulderInset", shoulder_inset,
                      side * 1.385, 0.026, "gunmetal", 0.0035)

        door_outer = [
            (-1.00, 0.755), (-0.88, 1.105), (-0.66, 1.235),
            (-0.34, 1.255), (0.42, 1.235), (0.78, 1.085),
            (0.96, 0.850), (0.76, 0.705), (-0.76, 0.705),
        ]
        extruded_side("V9_Door_SculptedOuterShell", door_outer,
                      side * 1.355, 0.070, "graphite_armour", 0.008)
        door_carbon = [
            (-0.72, 0.835), (-0.56, 1.085), (-0.34, 1.145),
            (0.34, 1.125), (0.63, 0.960), (0.76, 0.830),
            (0.56, 0.780), (-0.58, 0.780),
        ]
        extruded_side("V9_Door_CarbonInsetShadow", door_carbon,
                      side * 1.402, 0.024, "carbon_black", 0.003)
        door_inner = [
            (-0.50, 0.875), (-0.36, 1.045), (0.28, 1.045),
            (0.50, 0.925), (0.36, 0.855), (-0.42, 0.855),
        ]
        extruded_side("V9_Door_GraphiteInnerFacet", door_inner,
                      side * 1.420, 0.020, "graphite_mid", 0.0025)
        box("V9_Door_FlushHandleSocket", (0.025, 0.034, 0.152),
            (side * 1.435, 1.105, 0.515), "carbon_black", bevel=0.0025)
        box("V9_Door_FlushHandle", (0.020, 0.016, 0.102),
            (side * 1.452, 1.116, 0.515), "titanium_edge", bevel=0.0018)
        for seam_z in (-0.91, 0.90):
            box("V9_Door_PanelGap", (0.020, 0.205, 0.030),
                (side * 1.440, 0.925, seam_z), "carbon_black", bevel=0.0015)

        lower_side = [
            (-1.30, 0.555), (-1.14, 0.725), (-0.84, 0.785),
            (0.80, 0.770), (1.13, 0.705), (1.36, 0.565),
            (1.14, 0.515), (-1.02, 0.520),
        ]
        extruded_side("V9_Side_ContinuousLowerAeroBlade", lower_side,
                      side * 1.355, 0.085, "carbon_black", 0.009)
        lower_cap = [
            (-1.12, 0.625), (-0.86, 0.700), (0.78, 0.690),
            (1.12, 0.645), (0.94, 0.605), (-0.96, 0.605),
        ]
        extruded_side("V9_Side_LowerEmeraldArmourRail", lower_cap,
                      side * 1.405, 0.030, "deep_emerald_armour", 0.0035)
        side_pixel_track(
            "V9_Side_ContinuousPixelCircuit",
            side,
            [(0.665, -1.10), (0.700, -0.78), (0.700, -0.40),
             (0.700, 0.02), (0.680, 0.45), (0.635, 0.88)],
            "emerald_energy", 0.034, y_offset=0.010
        )
        # Deep rear-quarter intake is integrated into the shoulder, not a surface ornament.
        box("V9_RearQuarter_IntakeCarbonRecess", (0.060, 0.245, 0.535),
            (side * 1.365, 0.985, 1.285), "carbon_black", bevel=0.006)
        for slat in range(7):
            box("V9_RearQuarter_IntakeMachinedLouvre", (0.050, 0.026, 0.465),
                (side * 1.405, 0.870 + slat * 0.038, 1.285),
                "titanium_edge" if slat in (0, 6) else "gunmetal",
                bevel=0.002)
        for node in range(5):
            box("V9_RearQuarter_EmeraldIntakeNode", (0.026, 0.030, 0.045),
                (side * 1.430, 1.145, 1.09 + node * 0.085),
                "mint_energy" if node == 2 else "emerald_energy",
                bevel=0.0015)

    # Long smoked fastback glazing, low roof crown, and stepped structural pillars.
    plate("V9_Canopy_FrontWindshield",
          [(-0.91, 1.275, -1.22), (0.91, 1.275, -1.22),
           (0.70, 1.565, -0.34), (-0.70, 1.565, -0.34)],
          0.035, "dark_glass", 0.005)
    plate("V9_Canopy_RearFastbackGlass",
          [(-0.70, 1.565, -0.34), (0.70, 1.565, -0.34),
           (0.98, 1.285, 1.33), (-0.98, 1.285, 1.33)],
          0.035, "dark_glass", 0.005)
    for side in (-1.0, 1.0):
        extruded_side("V9_Canopy_SideGlazing",
                      [(-1.16, 1.265), (-0.38, 1.555),
                       (0.42, 1.535), (1.29, 1.275)],
                      side * 0.985, 0.030, "dark_glass", 0.004)
        beam("V9_Canopy_Apillar",
             (side * 0.96, 1.245, -1.23),
             (side * 0.72, 1.590, -0.34),
             0.095, 0.105, "graphite_mid", 0.008)
        beam("V9_Canopy_Cpillar",
             (side * 1.01, 1.285, 1.34),
             (side * 0.72, 1.590, -0.34),
             0.125, 0.115, "graphite_armour", 0.009)
        beam("V9_Canopy_WindowBeltline",
             (side * 1.025, 1.235, -1.13),
             (side * 1.045, 1.255, 1.21),
             0.034, 0.038, "titanium_edge", 0.003)
    roof_stations = [
        (-0.39, 0.70, 1.565),
        (-0.10, 0.77, 1.595),
        ( 0.22, 0.76, 1.585),
        ( 0.49, 0.68, 1.535),
    ]
    roof_vertices = []
    for z, width, y in roof_stations:
        roof_vertices.extend([
            (-width, y - 0.035, z), (-width * 0.75, y + 0.018, z),
            ( width * 0.75, y + 0.018, z), ( width, y - 0.035, z),
        ])
    roof_bottom = len(roof_vertices)
    for x, y, z in list(roof_vertices):
        roof_vertices.append((x, y - 0.055, z))
    roof_faces = []
    for station_index in range(len(roof_stations) - 1):
        for column in range(3):
            a = station_index * 4 + column
            b = a + 1
            c = (station_index + 1) * 4 + column + 1
            d = (station_index + 1) * 4 + column
            roof_faces.extend([
                (a, b, c, d),
                (roof_bottom + d, roof_bottom + c, roof_bottom + b, roof_bottom + a),
            ])
    for station_index in range(len(roof_stations) - 1):
        a = station_index * 4
        b = (station_index + 1) * 4
        roof_faces.append((a, b, roof_bottom + b, roof_bottom + a))
        a = station_index * 4 + 3
        b = (station_index + 1) * 4 + 3
        roof_faces.append((b, a, roof_bottom + a, roof_bottom + b))
    mesh_object("V9_Canopy_SculptedLowRoof", roof_vertices, roof_faces,
                "graphite_armour", 0.008)
    stepped_surface_band(
        "V9_Canopy_CarbonRoofSpine",
        [(0.0, 1.615, -0.32), (0.0, 1.620, -0.08),
         (0.0, 1.610, 0.17), (0.0, 1.565, 0.43)],
        0.078, "carbon_black", 0.018, 0.002
    )
    stepped_surface_band(
        "V9_Canopy_EmeraldRoofCircuit",
        [(0.0, 1.630, -0.27), (0.0, 1.635, -0.04),
         (0.0, 1.620, 0.20), (0.0, 1.580, 0.39)],
        0.026, "emerald_energy", 0.010, 0.0015
    )
    for side in (-1.0, 1.0):
        box("V9_Canopy_ReactorPodCarbonBase", (0.18, 0.045, 0.245),
            (side * 0.52, 1.565, 0.12), "carbon_black", bevel=0.005)
        box("V9_Canopy_ReactorPodGunmetalCap", (0.135, 0.032, 0.190),
            (side * 0.52, 1.600, 0.12), "gunmetal", bevel=0.004)
        box("V9_Canopy_ReactorPodLens", (0.065, 0.018, 0.115),
            (side * 0.52, 1.625, 0.12), "mint_energy", bevel=0.002)

    # Rear haunches, tapered cooling deck and a low, broad supported wing.
    for side in (-1.0, 1.0):
        rear_haunch = [
            (1.02, 1.145), (1.22, 1.335), (1.57, 1.405),
            (1.98, 1.375), (2.40, 1.255), (2.64, 1.105),
            (2.38, 1.065), (1.92, 1.190), (1.43, 1.235),
        ]
        extruded_side("V9_RearHaunch_IntegratedSculpt",
                      rear_haunch, side * 1.305, 0.115,
                      "graphite_mid", 0.010)
        rear_inset = [
            (1.35, 1.245), (1.57, 1.345), (1.96, 1.325),
            (2.30, 1.225), (2.43, 1.155), (1.96, 1.255),
            (1.55, 1.285),
        ]
        extruded_side("V9_RearHaunch_CarbonRecess",
                      rear_inset, side * 1.365, 0.026,
                      "carbon_black", 0.003)
        side_pixel_track(
            "V9_RearHaunch_EmeraldContour",
            side,
            [(1.17, 1.25), (1.24, 1.48), (1.28, 1.72),
             (1.30, 1.96), (1.20, 2.22)],
            "mint_energy", 0.028
        )

    deck_points = [
        (-0.86, 1.345, 1.27), (0.86, 1.345, 1.27),
        (0.72, 1.285, 2.54), (-0.72, 1.285, 2.54),
    ]
    plate("V9_RearDeck_TaperedCarbonShell", deck_points,
          0.060, "carbon_black", 0.008)
    deck_inset = [
        (-0.66, 1.360, 1.42), (0.66, 1.360, 1.42),
        (0.56, 1.300, 2.39), (-0.56, 1.300, 2.39),
    ]
    plate("V9_RearDeck_GraphiteCoolingPanel", deck_inset,
          0.035, "graphite_mid", 0.005)
    for index in range(11):
        z = 1.42 + index * 0.088
        y = 1.382 - index * 0.005
        box("V9_RearDeck_RecessedCoolingSlot", (1.14, 0.022, 0.062),
            (0.0, y, z), "carbon_black", bevel=0.0025)
        box("V9_RearDeck_MachinedLouvre", (1.02, 0.026, 0.030),
            (0.0, y + 0.022, z - 0.004), "titanium_edge", bevel=0.0018)

    # Continuous pixel tail bar with a centre badge and sculpted corner lamps.
    box("V9_RearFascia_TailLampCarbonPocket", (2.20, 0.155, 0.075),
        (0.0, 1.065, 2.935), "carbon_black", bevel=0.007)
    for index in range(31):
        x = -1.02 + index * 0.068
        box("V9_RearFascia_ContinuousEmeraldTailPixel", (0.052, 0.050, 0.034),
            (x, 1.075, 2.982),
            "mint_energy" if index in (0, 5, 10, 15, 20, 25, 30) else "emerald_energy",
            bevel=0.0018)
    box("V9_RearFascia_CentreBadgeFrame", (0.24, 0.125, 0.050),
        (0.0, 1.085, 2.982), "gunmetal", bevel=0.005)
    box("V9_RearFascia_CentreBadgeCore", (0.105, 0.070, 0.025),
        (0.0, 1.095, 3.010), "mint_energy", bevel=0.002)
    box("V9_RearBumper_Crossmember", (2.32, 0.16, 0.105),
        (0.0, 0.700, 2.910), "carbon_black", bevel=0.012)
    box("V9_RearBumper_CentreArmourStep", (1.42, 0.105, 0.075),
        (0.0, 0.545, 2.945), "graphite_mid", bevel=0.008)

    # Two low-set turbine exhausts and a broad layered diffuser.
    box("V9_RearDiffuser_CarbonTray", (2.35, 0.105, 0.455),
        (0.0, 0.270, 2.715), "carbon_black", bevel=0.012)
    box("V9_RearDiffuser_CentreTunnel", (0.72, 0.070, 0.345),
        (0.0, 0.350, 2.735), "graphite_mid", bevel=0.008)
    for index in range(11):
        x = -1.12 + index * 0.224
        box("V9_RearDiffuser_VerticalVane", (0.045, 0.185, 0.385),
            (x, 0.330, 2.770), "gunmetal", bevel=0.003)
        box("V9_RearDiffuser_VaneMachinedEdge", (0.020, 0.145, 0.315),
            (x + 0.026, 0.345, 2.780), "titanium_edge", bevel=0.0015)
    for side in (-1.0, 1.0):
        cylinder("V9_RearExhaust_OuterTurbine", 0.185, 0.15,
                 (side * 0.61, 0.575, 2.875), "gunmetal",
                 vertices=24, bevel=0.007)
        cylinder("V9_RearExhaust_CarbonCore", 0.128, 0.16,
                 (side * 0.61, 0.575, 2.920), "carbon_black",
                 vertices=24, bevel=0.004)
        torus("V9_RearExhaust_MachinedRim", 0.158, 0.018,
              (side * 0.61, 0.575, 2.965), "titanium_edge")
        box("V9_RearExhaust_EmeraldCore", (0.070, 0.070, 0.030),
            (side * 0.61, 0.575, 2.988), "emerald_energy", bevel=0.002)

    # Wing profile is wide and low. It is part of the rear quarter assembly.
    for side in (-1.0, 1.0):
        beam("V9_Wing_CarbonSwanNeck",
             (side * 0.72, 1.305, 2.05),
             (side * 0.79, 1.665, 2.42),
             0.105, 0.085, "carbon_black", 0.009)
        beam("V9_Wing_MachinedSupportFace",
             (side * 0.735, 1.375, 2.12),
             (side * 0.795, 1.670, 2.42),
             0.033, 0.030, "titanium_edge", 0.0025)
        box("V9_Wing_Endplate", (0.145, 0.300, 0.360),
            (side * 1.245, 1.605, 2.44), "carbon_black", bevel=0.008)
    box("V9_Wing_MainplaneCarbonCore", (2.92, 0.170, 0.350),
        (0.0, 1.690, 2.435), "carbon_black", bevel=0.016)
    box("V9_Wing_MainplaneGraphiteCrown", (2.78, 0.085, 0.255),
        (0.0, 1.765, 2.425), "graphite_mid", bevel=0.009)
    box("V9_Wing_MachinedLeadingEdge", (2.72, 0.030, 0.052),
        (0.0, 1.785, 2.328), "titanium_edge", bevel=0.0025)
    box("V9_Wing_EmeraldTrailingPixels", (2.60, 0.025, 0.035),
        (0.0, 1.790, 2.535), "emerald_energy", bevel=0.0015)



def build_v10_reference_surface_craft():
    """Add a complete, connected pixel-block surface system across the V9 body."""
    # Darker, cooler metal hierarchy makes the body read as graphite armour rather
    # than a broad silver slab under the warm studio key.
    MATERIALS["graphite_armour"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.010, 0.018, 0.034, 1.0)
    MATERIALS["graphite_armour"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.62
    MATERIALS["graphite_armour"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.36
    MATERIALS["graphite_mid"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.022, 0.036, 0.060, 1.0)
    MATERIALS["graphite_mid"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.68
    MATERIALS["graphite_mid"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.34
    MATERIALS["gunmetal"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.080, 0.115, 0.160, 1.0)
    MATERIALS["gunmetal"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.82
    MATERIALS["gunmetal"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.28
    MATERIALS["titanium_edge"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.42, 0.58, 1.0)
    MATERIALS["titanium_edge"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.90
    MATERIALS["titanium_edge"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.24

    # BONNET: stepped paired armour shoulders, nested carbon channels, louvres
    # and crisp pixel traces follow the crown rather than floating above it.
    for side in (-1.0, 1.0):
        outer_path = [
            (side * 1.00, 1.235, -2.58),
            (side * 1.08, 1.295, -2.31),
            (side * 1.00, 1.345, -2.02),
            (side * 0.88, 1.355, -1.75),
            (side * 0.78, 1.320, -1.49),
        ]
        stepped_surface_band("V10_Hood_OuterCarbonShoulder", outer_path,
                             0.225, "carbon_black", 0.038, 0.006)
        armour_path = [(x, y + 0.022, z) for x, y, z in outer_path]
        stepped_surface_band("V10_Hood_OuterGraphiteShoulder", armour_path,
                             0.155, "graphite_mid", 0.032, 0.005)
        accent_path = [(x, y + 0.025, z) for x, y, z in armour_path]
        stepped_surface_band("V10_Hood_EmeraldShoulderInlay", accent_path,
                             0.038, "deep_emerald_armour", 0.018, 0.002)
        # Paired recessed cooling banks: individual louvres read as engineered parts.
        vent_x = side * 0.545
        box("V10_Hood_CoolingBankCarbonBed", (0.255, 0.022, 0.385),
            (vent_x, 1.315, -2.175), "carbon_black", bevel=0.004)
        for slat in range(6):
            z = -2.325 + slat * 0.060
            box("V10_Hood_CoolingBankMachinedLouvre", (0.205, 0.018, 0.022),
                (vent_x, 1.335, z), "titanium_edge", bevel=0.0015)
        for pixel in range(7):
            z = -2.48 + pixel * 0.092
            box("V10_Hood_PixelTraceNode", (0.032, 0.018, 0.035),
                (side * (0.78 - pixel * 0.012), 1.355 - pixel * 0.006, z),
                "mint_energy" if pixel in (0, 3, 6) else "emerald_energy",
                bevel=0.0012)

    stepped_surface_band(
        "V10_Hood_CentralArmouredSpine",
        [(0.0, 1.230, -2.74), (0.0, 1.305, -2.46),
         (0.0, 1.355, -2.17), (0.0, 1.355, -1.88),
         (0.0, 1.315, -1.57)],
        0.105, "carbon_black", 0.030, 0.004
    )
    stepped_surface_band(
        "V10_Hood_CentralMachinedSpine",
        [(0.0, 1.255, -2.69), (0.0, 1.326, -2.43),
         (0.0, 1.376, -2.16), (0.0, 1.376, -1.90),
         (0.0, 1.336, -1.62)],
        0.034, "titanium_edge", 0.014, 0.0018
    )
    top_pixel_track(
        "V10_Hood_CentreEmeraldPixels",
        [(0.0, -2.61), (0.0, -2.38), (0.0, -2.15),
         (0.0, -1.92), (0.0, -1.70)],
        1.355, "emerald_energy", 0.036
    )

    # FRONT: a more sculpted split-lamp identity with several visible pixel rows,
    # a layered jaw and corner armour that ties directly into the wheel shoulders.
    box("V10_Front_CentreNoseShield", (0.64, 0.145, 0.080),
        (0.0, 1.045, -2.985), "graphite_armour", bevel=0.010)
    box("V10_Front_CentreNoseCarbonInset", (0.40, 0.080, 0.040),
        (0.0, 1.105, -3.015), "carbon_black", bevel=0.005)
    box("V10_Front_CentreNoseEnergyBadge", (0.105, 0.050, 0.024),
        (0.0, 1.115, -3.042), "mint_energy", bevel=0.002)
    for side in (-1.0, 1.0):
        # Lower secondary light row gives the headlamp a stacked pixel matrix.
        for row in range(2):
            for pixel in range(6):
                x = side * (0.625 + pixel * 0.072)
                y = 0.985 - row * 0.055
                box("V10_Headlamp_SecondaryPixelMatrix", (0.046, 0.036, 0.028),
                    (x, y, -2.982),
                    "mint_energy" if (pixel + row) % 4 == 0 else "emerald_energy",
                    bevel=0.0015)
        # Corner return wraps the lamps around the fender rather than leaving a line.
        for pixel in range(4):
            box("V10_Headlamp_OuterPixelReturn", (0.038, 0.047, 0.030),
                (side * (1.115 + pixel * 0.035), 1.015 - pixel * 0.045,
                 -2.915 + pixel * 0.018),
                "mint_energy" if pixel == 0 else "emerald_energy",
                bevel=0.0015)
        box("V10_Front_CornerArmourBacking", (0.30, 0.145, 0.205),
            (side * 1.18, 0.690, -2.855), "carbon_black",
            rotation=(0.0, side * math.radians(12.0), 0.0), bevel=0.010)
        box("V10_Front_CornerGraphitePlate", (0.245, 0.105, 0.155),
            (side * 1.19, 0.735, -2.890), "graphite_mid",
            rotation=(0.0, side * math.radians(12.0), 0.0), bevel=0.008)
        for node in range(4):
            box("V10_Front_CornerEmeraldNode", (0.032, 0.027, 0.035),
                (side * (1.07 + node * 0.065), 0.635, -2.970),
                "mint_energy" if node == 2 else "emerald_energy",
                bevel=0.0015)

    # Deepen the lower jaw into two distinct stepped tiers.
    box("V10_Front_JawCarbonBacking", (2.18, 0.105, 0.115),
        (0.0, 0.585, -2.985), "carbon_black", bevel=0.009)
    box("V10_Front_JawGraphiteUpperStep", (1.94, 0.065, 0.075),
        (0.0, 0.655, -3.010), "graphite_mid", bevel=0.006)
    for side in (-1.0, 1.0):
        beam("V10_Front_JawDiagonalMachinedBrace",
             (side * 0.53, 0.610, -3.035),
             (side * 1.15, 0.490, -3.010),
             0.052, 0.045, "titanium_edge", 0.003)
        box("V10_Front_SplitterCornerEndplate", (0.075, 0.135, 0.285),
            (side * 1.345, 0.325, -2.970), "graphite_mid",
            rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.006)

    # SIDE: the door receives a clearly readable outer armour shell, nested
    # carbon insert, machined joint line and stepped pixel circuit. The profile
    # bridges both wheel arches and avoids a broad unbroken side slab.
    for side in (-1.0, 1.0):
        door_armour = [
            (-0.93, 0.795), (-0.79, 1.105), (-0.55, 1.195),
            (-0.25, 1.215), (0.35, 1.195), (0.71, 1.045),
            (0.87, 0.865), (0.68, 0.755), (-0.72, 0.745),
        ]
        extruded_side("V10_Door_OuterArmourPlate", door_armour,
                      side * 1.442, 0.045, "graphite_mid", 0.006)
        door_inner = [
            (-0.63, 0.845), (-0.48, 1.075), (-0.27, 1.125),
            (0.29, 1.105), (0.56, 0.955), (0.68, 0.855),
            (0.51, 0.815), (-0.52, 0.805),
        ]
        extruded_side("V10_Door_CarbonInsetPlate", door_inner,
                      side * 1.470, 0.022, "carbon_black", 0.003)
        door_inner_step = [
            (-0.40, 0.885), (-0.29, 1.035), (0.23, 1.030),
            (0.43, 0.925), (0.30, 0.875), (-0.35, 0.865),
        ]
        extruded_side("V10_Door_GraphiteInnerFacet", door_inner_step,
                      side * 1.486, 0.018, "graphite_armour", 0.002)
        # Hinge/lock and perimeter blocks use a consistent repeat interval.
        for index, z in enumerate((-0.78, -0.42, 0.00, 0.40, 0.74)):
            box("V10_Door_TitaniumFastener", (0.022, 0.030, 0.026),
                (side * 1.502, 0.865 + (0.035 if index in (1, 3) else 0.0), z),
                "titanium_edge", bevel=0.0015)
        box("V10_Door_ArmouredHandle", (0.025, 0.026, 0.145),
            (side * 1.505, 1.095, 0.50), "titanium_edge", bevel=0.002)
        # Two integrated shoulder ribs make front and rear haunch transitions explicit.
        beam("V10_Side_FrontArchShoulderRib",
             (side * 1.28, 1.255, -1.49),
             (side * 1.36, 1.300, -1.13),
             0.095, 0.060, "graphite_armour", 0.006)
        beam("V10_Side_RearArchShoulderRib",
             (side * 1.35, 1.325, 1.12),
             (side * 1.36, 1.300, 1.51),
             0.105, 0.065, "graphite_armour", 0.007)
        # Visible side circuit uses separate, individually readable pixels.
        for index in range(16):
            z = -0.98 + index * 0.135
            y = 0.715 + 0.035 * math.sin(index * math.pi / 15.0)
            box("V10_Side_DoorCircuitPixel", (0.024, 0.038, 0.052),
                (side * 1.505, y, z),
                "mint_energy" if index in (0, 5, 10, 15) else "emerald_energy",
                bevel=0.0015)
        # Deep quarter vent and layered mechanical grille.
        box("V10_Side_RearIntakeCarbonWell", (0.032, 0.245, 0.495),
            (side * 1.460, 0.985, 1.46), "carbon_black", bevel=0.004)
        box("V10_Side_RearIntakeUpperFrame", (0.035, 0.035, 0.52),
            (side * 1.484, 1.125, 1.46), "graphite_mid", bevel=0.0025)
        for slat in range(8):
            box("V10_Side_RearIntakeLouvre", (0.028, 0.022, 0.430),
                (side * 1.490, 0.850 + slat * 0.036, 1.46),
                "titanium_edge" if slat in (0, 7) else "gunmetal",
                bevel=0.0015)
        for node in range(5):
            box("V10_Side_RearIntakeEnergyPixel", (0.020, 0.028, 0.035),
                (side * 1.510, 1.175, 1.28 + node * 0.090),
                "mint_energy" if node == 2 else "emerald_energy",
                bevel=0.0012)

    # WHEEL ARCHES: add tiered crown armour plates which visibly connect the
    # continuous arch shells to hood shoulders and rear-quarter haunches.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            for index, angle in enumerate((0.62, 0.98, 1.34, 1.78, 2.14, 2.50)):
                radius = 0.875
                z = wheel_z + radius * math.cos(angle)
                y = WHEEL_Y + radius * math.sin(angle)
                box("V10_Arch_CrownCarbonPlate", (0.092, 0.070, 0.145),
                    (side * 1.455, y, z), "carbon_black",
                    rotation=(angle, 0.0, 0.0), bevel=0.004)
                box("V10_Arch_CrownGraphiteCap", (0.060, 0.045, 0.105),
                    (side * 1.490, y + 0.012, z), "graphite_mid",
                    rotation=(angle, 0.0, 0.0), bevel=0.003)
                if index in (1, 4):
                    box("V10_Arch_CrownEmeraldFastener", (0.022, 0.018, 0.028),
                        (side * 1.525, y + 0.028, z),
                        "mint_energy", bevel=0.0012)

    # CANOPY/ROOF: layered side rails and pixel top marks frame the smoked glass.
    for side in (-1.0, 1.0):
        beam("V10_Canopy_RoofSideCarbonRail",
             (side * 0.73, 1.565, -0.31),
             (side * 0.70, 1.520, 0.48),
             0.070, 0.045, "carbon_black", 0.004)
        beam("V10_Canopy_RoofSideMachinedRail",
             (side * 0.77, 1.565, -0.27),
             (side * 0.74, 1.515, 0.42),
             0.024, 0.022, "titanium_edge", 0.0015)
        for index in range(7):
            z = -0.24 + index * 0.105
            box("V10_Canopy_RoofPixelNode", (0.036, 0.018, 0.032),
                (side * 0.36, 1.625 - index * 0.006, z),
                "mint_energy" if index in (0, 3, 6) else "emerald_energy",
                bevel=0.0012)
    # Short segmented spine gives the roof a deliberate stepped top rather than a slab.
    for index in range(9):
        z = -0.27 + index * 0.078
        box("V10_Canopy_CentreSpinePixel", (0.045, 0.018, 0.035),
            (0.0, 1.648 - index * 0.007, z),
            "mint_energy" if index in (0, 4, 8) else "emerald_energy",
            bevel=0.0012)

    # REAR: layered deck louvers, haunch caps and a higher-contrast continuous tail.
    for side in (-1.0, 1.0):
        extruded_side(
            "V10_RearHaunch_UpperArmourCap",
            [(1.30, 1.315), (1.54, 1.405), (1.95, 1.375),
             (2.32, 1.265), (2.49, 1.175), (2.20, 1.235),
             (1.72, 1.315)],
            side * 1.455, 0.045, "graphite_armour", 0.004
        )
        extruded_side(
            "V10_RearHaunch_MachinedLowerFacet",
            [(1.45, 1.185), (1.74, 1.245), (2.15, 1.195),
             (2.42, 1.085), (2.16, 1.105), (1.76, 1.155)],
            side * 1.480, 0.026, "gunmetal", 0.003
        )
        for index in range(6):
            box("V10_RearHaunch_EmeraldPixelNode", (0.026, 0.028, 0.040),
                (side * 1.510, 1.205 - index * 0.012, 1.42 + index * 0.155),
                "mint_energy" if index in (0, 3, 5) else "emerald_energy",
                bevel=0.0012)
    for index in range(31):
        x = -1.02 + index * 0.068
        box("V10_RearTailbar_SecondPixelRow", (0.050, 0.030, 0.025),
            (x, 1.010, 2.990),
            "mint_energy" if index in (0, 10, 20, 30) else "emerald_energy",
            bevel=0.0012)
    # Wing root fairings and underside blocks bring the aero into the haunch.
    for side in (-1.0, 1.0):
        beam("V10_Wing_RootFairing",
             (side * 0.78, 1.360, 2.16),
             (side * 1.12, 1.620, 2.42),
             0.125, 0.080, "graphite_mid", 0.008)
        box("V10_Wing_EndplateOuterGraphiteCap", (0.060, 0.105, 0.235),
            (side * 1.305, 1.680, 2.44), "graphite_mid", bevel=0.006)
        for index in range(5):
            box("V10_Wing_EndplatePixelMark", (0.020, 0.024, 0.032),
                (side * 1.342, 1.615 - index * 0.034, 2.38 + index * 0.022),
                "mint_energy" if index == 2 else "emerald_energy",
                bevel=0.0012)


def build_v11_hero_surface_identity():
    """Make the hood V, front lamps and door-side armour read like the reference hero vehicle."""
    # Lift the emerald/mint output slightly so the stepped pixel elements hold their
    # identity in the in-game mobile renderer without introducing another hue family.
    for material_name, strength, colour in (
        ("emerald_energy", 1.65, (0.015, 0.66, 0.38, 1.0)),
        ("mint_energy", 1.85, (0.26, 1.00, 0.70, 1.0)),
    ):
        mat = MATERIALS[material_name]
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is None:
            continue
        base = bsdf.inputs.get("Base Color")
        if base:
            base.default_value = colour
        emission = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if emission:
            emission.default_value = colour
        power = bsdf.inputs.get("Emission Strength")
        if power:
            power.default_value = strength

    # HERO BONNET V: two broad, nested stepped rails sweep from the nose corners
    # toward the rear of the hood, giving the car the reference's distinctive
    # chevron silhouette instead of thin parallel pinstripes.
    for side in (-1.0, 1.0):
        v_path = [
            (side * 1.07, 1.235, -2.69),
            (side * 1.00, 1.305, -2.44),
            (side * 0.86, 1.350, -2.20),
            (side * 0.65, 1.375, -1.98),
            (side * 0.42, 1.365, -1.76),
            (side * 0.30, 1.345, -1.60),
        ]
        stepped_surface_band("V11_Hood_ChevronCarbonShadow", v_path,
                             0.285, "carbon_black", 0.050, 0.007)
        armour_path = [(x, y + 0.025, z) for x, y, z in v_path]
        stepped_surface_band("V11_Hood_ChevronGraphiteArmour", armour_path,
                             0.205, "graphite_mid", 0.040, 0.006)
        machined_path = [(x, y + 0.027, z) for x, y, z in armour_path]
        stepped_surface_band("V11_Hood_ChevronMachinedShoulder", machined_path,
                             0.060, "titanium_edge", 0.018, 0.0025)
        energy_path = [(x, y + 0.015, z) for x, y, z in machined_path]
        stepped_surface_band("V11_Hood_ChevronEmeraldCore", energy_path,
                             0.038, "deep_emerald_armour", 0.014, 0.0018)
        # The central pixel rail is built from discrete blocks at each change in slope.
        for index in range(len(v_path) - 1):
            a = Vector(v_path[index])
            b = Vector(v_path[index + 1])
            count = 4
            for step in range(count + 1):
                t = step / count
                p = a.lerp(b, t)
                box("V11_Hood_ChevronMintPixel",
                    (0.045, 0.024, 0.052),
                    (p.x, p.y + 0.078, p.z),
                    "mint_energy" if step in (0, 4) else "emerald_energy",
                    bevel=0.0015)

    # A central front energy crest creates a strong focal point between the chevrons.
    plate("V11_Hood_CentralDiamondCarbon",
          [(-0.20, 1.355, -2.56), (0.20, 1.355, -2.56),
           (0.145, 1.385, -2.29), (-0.145, 1.385, -2.29)],
          0.035, "carbon_black", 0.004)
    plate("V11_Hood_CentralDiamondGraphite",
          [(-0.125, 1.382, -2.52), (0.125, 1.382, -2.52),
           (0.092, 1.410, -2.32), (-0.092, 1.410, -2.32)],
          0.020, "gunmetal", 0.002)
    box("V11_Hood_CentralEmeraldCore", (0.090, 0.028, 0.095),
        (0.0, 1.425, -2.42), "mint_energy", bevel=0.003)

    # FRONT LIGHT SIGNATURE: wider double-height emerald/mint matrix with a
    # sloped outer return, so the headlights read as a designed face, not grille trim.
    for side in (-1.0, 1.0):
        box("V11_Headlamp_DeepCarbonHousing", (0.78, 0.175, 0.105),
            (side * 0.835, 1.055, -3.000), "carbon_black", bevel=0.010)
        box("V11_Headlamp_GraphiteUpperBrow", (0.82, 0.052, 0.095),
            (side * 0.835, 1.175, -2.965),
            "graphite_mid", rotation=(0.0, side * math.radians(8.0), 0.0),
            bevel=0.008)
        box("V11_Headlamp_TitaniumLowerBrow", (0.77, 0.026, 0.048),
            (side * 0.835, 0.935, -2.985),
            "titanium_edge", bevel=0.0025)
        for row in range(2):
            for pixel in range(10):
                x = side * (0.49 + pixel * 0.073)
                y = 1.095 - row * 0.066
                box("V11_Headlamp_HeroPixelMatrix", (0.060, 0.052, 0.042),
                    (x, y, -3.055),
                    "mint_energy" if pixel in (0, 4, 9) else "emerald_energy",
                    bevel=0.002)
        for pixel in range(5):
            box("V11_Headlamp_OuterCornerReturn", (0.043, 0.042, 0.035),
                (side * (1.225 + pixel * 0.035),
                 1.025 - pixel * 0.043,
                 -2.965 + pixel * 0.020),
                "mint_energy" if pixel == 0 else "emerald_energy",
                bevel=0.0015)
        # Outer lamp brow extension flows into the front fender shoulder.
        beam("V11_Headlamp_OuterBrowBlade",
             (side * 1.12, 1.165, -2.89),
             (side * 1.34, 1.255, -2.57),
             0.078, 0.055, "graphite_armour", 0.006)
        beam("V11_Headlamp_OuterBrowMintEdge",
             (side * 1.13, 1.192, -2.90),
             (side * 1.34, 1.282, -2.58),
             0.022, 0.018, "mint_energy", 0.0015)

    # SIDE ARMOUR IDENTITY: add a visibly tiered door shell with angled raised
    # ribs and a continuous pixel slash; this breaks the broad flat door plane.
    for side in (-1.0, 1.0):
        door_outer = [
            (-0.86, 0.795), (-0.72, 1.105), (-0.48, 1.205),
            (-0.18, 1.225), (0.40, 1.185), (0.76, 1.030),
            (0.91, 0.845), (0.70, 0.745), (-0.66, 0.735),
        ]
        extruded_side("V11_Door_OuterGraphiteShell", door_outer,
                      side * 1.535, 0.050, "graphite_armour", 0.006)
        door_shadow = [
            (-0.65, 0.855), (-0.51, 1.085), (-0.28, 1.145),
            (0.30, 1.105), (0.62, 0.945), (0.75, 0.850),
            (0.54, 0.795), (-0.56, 0.795),
        ]
        extruded_side("V11_Door_CarbonInset", door_shadow,
                      side * 1.568, 0.024, "carbon_black", 0.003)
        door_facet = [
            (-0.42, 0.885), (-0.30, 1.045), (0.22, 1.025),
            (0.46, 0.910), (0.29, 0.855), (-0.36, 0.855),
        ]
        extruded_side("V11_Door_InnerGraphiteFacet", door_facet,
                      side * 1.585, 0.018, "graphite_mid", 0.0025)

        # Sculpted diagonal blade, carbon bed and illuminated inlay.
        beam("V11_Door_DiagonalCarbonBlade",
             (side * 1.585, 1.145, -0.72),
             (side * 1.585, 0.895, 0.34),
             0.105, 0.065, "carbon_black", 0.007)
        beam("V11_Door_DiagonalGraphiteCap",
             (side * 1.625, 1.155, -0.70),
             (side * 1.625, 0.905, 0.32),
             0.064, 0.040, "graphite_mid", 0.004)
        beam("V11_Door_DiagonalEmeraldInlay",
             (side * 1.650, 1.165, -0.68),
             (side * 1.650, 0.915, 0.30),
             0.025, 0.020, "emerald_energy", 0.0015)

        # Bright pixels run along the upper shoulder and across the rear quarter.
        for index in range(18):
            z = -1.08 + index * 0.135
            y = 1.205 + 0.035 * math.sin(index * math.pi / 17.0)
            box("V11_Side_UpperShoulderPixel", (0.028, 0.034, 0.052),
                (side * 1.585, y, z),
                "mint_energy" if index in (0, 6, 12, 17) else "emerald_energy",
                bevel=0.0015)
        # A set of machined stepped door ribs gives the side a block-constructed cadence.
        for index in range(5):
            z = -0.68 + index * 0.31
            box("V11_Door_StepRibCarbon", (0.046, 0.155, 0.205),
                (side * 1.615, 0.970, z), "carbon_black",
                rotation=(0.0, 0.0, math.radians(-12 if index % 2 else 12)),
                bevel=0.004)
            box("V11_Door_StepRibMachinedCap", (0.026, 0.120, 0.155),
                (side * 1.642, 0.970, z), "gunmetal",
                rotation=(0.0, 0.0, math.radians(-12 if index % 2 else 12)),
                bevel=0.0025)

        # The sill becomes a connected armour rail, linking front/rear wheel arches.
        box("V11_Side_SillCarbonOuterRail", (0.085, 0.155, 2.52),
            (side * 1.520, 0.595, 0.03), "carbon_black", bevel=0.010)
        box("V11_Side_SillGraphiteStep", (0.055, 0.085, 2.30),
            (side * 1.570, 0.635, 0.03), "graphite_mid", bevel=0.006)
        for index in range(20):
            z = -1.12 + index * 0.118
            box("V11_Side_SillMintPixel", (0.025, 0.026, 0.050),
                (side * 1.605, 0.690, z),
                "mint_energy" if index in (0, 5, 10, 15, 19) else "emerald_energy",
                bevel=0.0012)

    # Fender crown bridges: replace the scattered top markers with three
    # nested plates at each arch top and a visible machined edge.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            for index, angle in enumerate((0.75, 1.20, 1.65, 2.10, 2.55)):
                radius = 0.875
                z = wheel_z + radius * math.cos(angle)
                y = WHEEL_Y + radius * math.sin(angle)
                box("V11_Fender_CrownCarbonPlate", (0.120, 0.075, 0.165),
                    (side * 1.520, y, z), "carbon_black",
                    rotation=(angle, 0.0, 0.0), bevel=0.005)
                box("V11_Fender_CrownGraphiteCap", (0.080, 0.050, 0.118),
                    (side * 1.563, y + 0.010, z), "graphite_mid",
                    rotation=(angle, 0.0, 0.0), bevel=0.0035)
                if index in (0, 2, 4):
                    box("V11_Fender_CrownEnergyFastener", (0.024, 0.018, 0.032),
                        (side * 1.598, y + 0.034, z),
                        "mint_energy", bevel=0.0012)

    # REAR QUARTER: upper armour fins and paired glow channels integrate the wheel
    # haunches with the engine deck and keep the rear visually as detailed as the nose.
    for side in (-1.0, 1.0):
        rear_path = [
            (side * 1.22, 1.255, 1.23),
            (side * 1.40, 1.345, 1.55),
            (side * 1.42, 1.335, 1.88),
            (side * 1.27, 1.255, 2.22),
        ]
        stepped_surface_band("V11_RearHaunch_OuterCarbonBlade", rear_path,
                             0.195, "carbon_black", 0.038, 0.005)
        cap_path = [(x, y + 0.024, z) for x, y, z in rear_path]
        stepped_surface_band("V11_RearHaunch_GraphiteBlade", cap_path,
                             0.125, "graphite_mid", 0.030, 0.004)
        light_path = [(x, y + 0.018, z) for x, y, z in cap_path]
        stepped_surface_band("V11_RearHaunch_EmeraldBlade", light_path,
                             0.038, "deep_emerald_armour", 0.014, 0.0018)

    # Rear fascia gets a second machined lower step and brighter pixel end markers.
    box("V11_RearBumper_LowerCarbonStep", (2.48, 0.115, 0.125),
        (0.0, 0.490, 2.965), "carbon_black", bevel=0.010)
    box("V11_RearBumper_MachinedLowerEdge", (2.36, 0.026, 0.040),
        (0.0, 0.425, 3.010), "titanium_edge", bevel=0.0025)
    for side in (-1.0, 1.0):
        for index in range(5):
            box("V11_RearTailbar_CornerMintMarker", (0.035, 0.040, 0.030),
                (side * (1.10 + index * 0.045),
                 1.095 - index * 0.022, 2.995),
                "mint_energy" if index == 0 else "emerald_energy",
                bevel=0.0015)


def build_v14_reference_armour_package():
    """Add a higher-contrast connected armour package across the entire exterior."""
    # The reference uses pale stepped armour against dark blue bodywork. Keep
    # Emerald as the identity, but add a cool pale-titanium tier for the same
    # strong light/dark panel separation.
    for side in (-1.0, 1.0):
        # BONNET: broad pale caps seat over the twin V rails; emerald remains
        # visible as a thin inner circuit rather than a pair of pinstripes.
        hood_path = [
            (side * 1.06, 1.320, -2.66),
            (side * 0.99, 1.385, -2.42),
            (side * 0.84, 1.430, -2.19),
            (side * 0.64, 1.455, -1.97),
            (side * 0.42, 1.445, -1.76),
            (side * 0.31, 1.420, -1.61),
        ]
        stepped_surface_band("V14_Hood_PaleArmourShadow",
                             hood_path, 0.265, "carbon_black", 0.042, 0.006)
        pale_path = [(x, y + 0.030, z) for x, y, z in hood_path]
        stepped_surface_band("V14_Hood_PaleTitaniumChevron",
                             pale_path, 0.188, "pale_titanium_armour", 0.034, 0.0045)
        inner_path = [(x, y + 0.020, z) for x, y, z in pale_path]
        stepped_surface_band("V14_Hood_EmeraldInnerRail",
                             inner_path, 0.044, "deep_emerald_armour", 0.016, 0.002)
        # Raised hood corner locks and paired side armor plates make the
        # bonnet's voxel construction obvious from the front camera.
        for index, (x, y, z) in enumerate((
            (0.99, 1.355, -2.48), (0.86, 1.405, -2.24),
            (0.68, 1.430, -2.01), (0.46, 1.415, -1.78)
        )):
            box("V14_Hood_StepLockCarbon", (0.16, 0.055, 0.19),
                (side * x, y, z), "carbon_black", bevel=0.006)
            box("V14_Hood_StepLockTitanium", (0.12, 0.040, 0.15),
                (side * x, y + 0.035, z), "pale_titanium_armour", bevel=0.004)
            if index in (0, 2):
                box("V14_Hood_EmeraldLockPixel", (0.032, 0.020, 0.044),
                    (side * (x - 0.055), y + 0.058, z - 0.015),
                    "mint_energy", bevel=0.0014)

        # FRONT: a substantial layered bumper shell, split grille and bright
        # corner cheeks tie the lamp signature into the front wheel shoulders.
        box("V14_Front_UpperBumperCarbonShell", (2.58, 0.185, 0.115),
            (0.0, 0.815, -2.985), "carbon_black", bevel=0.014)
        box("V14_Front_UpperBumperTitaniumCap", (2.42, 0.095, 0.075),
            (0.0, 0.895, -3.020), "pale_titanium_armour", bevel=0.010)
        box("V14_Front_CentreGrilleDeepRecess", (1.10, 0.235, 0.065),
            (0.0, 0.835, -3.055), "carbon_black", bevel=0.008)
        for slat in range(5):
            y = 0.755 + slat * 0.040
            box("V14_Front_CentreGrilleTitaniumSlat", (0.98, 0.018, 0.030),
                (0.0, y, -3.085), "titanium_edge", bevel=0.0018)
        for side in (-1.0, 1.0):
            cheek = [
                (-2.76, 0.585), (-2.68, 0.805), (-2.46, 1.025),
                (-2.20, 1.145), (-2.03, 1.075), (-2.27, 0.815),
                (-2.50, 0.575),
            ]
            extruded_side("V14_Front_CornerCheekCarbon",
                          cheek, side * 1.245, 0.082, "carbon_black", 0.008)
            cheek_cap = [
                (-2.70, 0.675), (-2.60, 0.835), (-2.43, 1.005),
                (-2.23, 1.085), (-2.17, 1.015), (-2.38, 0.815),
                (-2.54, 0.665),
            ]
            extruded_side("V14_Front_CornerCheekTitanium",
                          cheek_cap, side * 1.292, 0.040,
                          "pale_titanium_armour", 0.004)
            box("V14_Front_HeadlampOuterArmorFrame", (0.105, 0.165, 0.112),
                (side * 1.225, 1.055, -2.965), "pale_titanium_armour", bevel=0.008)
            box("V14_Front_LowerIntakeCarbonPocket", (0.255, 0.215, 0.055),
                (side * 1.14, 0.625, -2.975), "carbon_black", bevel=0.006)
            for index in range(4):
                box("V14_Front_LowerIntakeTitaniumLouvre", (0.205, 0.025, 0.025),
                    (side * 1.14, 0.565 + index * 0.045, -3.010),
                    "titanium_edge", bevel=0.0018)
            box("V14_Front_SplitterEndArmor", (0.165, 0.105, 0.285),
                (side * 1.325, 0.342, -3.005), "pale_titanium_armour",
                rotation=(0.0, side * math.radians(8.0), 0.0), bevel=0.008)
            beam("V14_Front_CornerEnergyReturn",
                 (side * 1.20, 0.92, -3.02),
                 (side * 1.36, 0.68, -2.91),
                 0.035, 0.026, "emerald_energy", 0.002)

        # SIDE: a large pale shoulder/door cap, carbon shadow and emerald
        # blade create the reference's thick, connected armour hierarchy.
        shoulder_cap = [
            (-1.46, 1.205), (-1.24, 1.355), (-0.94, 1.395),
            (-0.62, 1.365), (0.65, 1.325), (1.10, 1.395),
            (1.47, 1.315), (1.60, 1.205), (1.30, 1.170),
            (0.70, 1.255), (-0.86, 1.270),
        ]
        extruded_side("V14_Side_UpperShoulderCarbonBacking",
                      shoulder_cap, side * 1.425, 0.055, "carbon_black", 0.006)
        extruded_side("V14_Side_UpperShoulderPaleCap",
                      [ (z, y + 0.018) for z, y in shoulder_cap ],
                      side * 1.462, 0.032, "pale_titanium_armour", 0.004)
        door_panel = [
            (-0.90, 0.805), (-0.77, 1.115), (-0.52, 1.225),
            (-0.20, 1.235), (0.40, 1.190), (0.77, 1.045),
            (0.92, 0.850), (0.70, 0.735), (-0.68, 0.735),
        ]
        extruded_side("V14_Door_OuterCarbonArmor",
                      door_panel, side * 1.608, 0.060, "carbon_black", 0.007)
        door_cap = [
            (-0.76, 0.885), (-0.64, 1.100), (-0.43, 1.165),
            (-0.16, 1.175), (0.34, 1.130), (0.66, 0.990),
            (0.78, 0.865), (0.58, 0.805), (-0.56, 0.805),
        ]
        extruded_side("V14_Door_PaleTitaniumArmourCap",
                      door_cap, side * 1.650, 0.030,
                      "pale_titanium_armour", 0.004)
        door_inner = [
            (-0.52, 0.880), (-0.40, 1.060), (-0.20, 1.095),
            (0.28, 1.060), (0.53, 0.935), (0.61, 0.855),
            (0.44, 0.820), (-0.44, 0.820),
        ]
        extruded_side("V14_Door_EmeraldInsetShadow",
                      door_inner, side * 1.672, 0.022, "deep_emerald_armour", 0.0025)
        for index in range(8):
            z = -0.74 + index * 0.205
            y = 0.855 + 0.04 * math.sin(index * math.pi / 7.0)
            box("V14_Door_PaleArmorLock", (0.060, 0.058, 0.092),
                (side * 1.690, y, z), "pale_titanium_armour", bevel=0.004)
            if index in (1, 4, 6):
                box("V14_Door_MintLockPixel", (0.026, 0.020, 0.034),
                    (side * 1.728, y + 0.018, z), "mint_energy", bevel=0.0013)
        beam("V14_Side_ContinuousArmoredEnergyBlade",
             (side * 1.625, 1.105, -0.95),
             (side * 1.625, 0.855, 1.03),
             0.095, 0.060, "carbon_black", 0.007)
        beam("V14_Side_ContinuousEmeraldBladeCap",
             (side * 1.666, 1.120, -0.93),
             (side * 1.666, 0.870, 1.01),
             0.050, 0.033, "deep_emerald_armour", 0.003)
        beam("V14_Side_ContinuousMintCore",
             (side * 1.690, 1.132, -0.91),
             (side * 1.690, 0.882, 0.99),
             0.020, 0.018, "mint_energy", 0.0014)

    # ROOF: five wide stepped cooling louvers with pale caps and a segmented
    # centre spine give the canopy a built, engineered top silhouette.
    box("V14_Roof_LouvreCarbonBed", (1.12, 0.045, 0.465),
        (0.0, 1.605, 0.225), "carbon_black", bevel=0.008)
    for index in range(5):
        z = 0.055 + index * 0.090
        width = 1.12 - abs(2 - index) * 0.055
        box("V14_Roof_CoolingLouvreGraphite", (width, 0.055, 0.058),
            (0.0, 1.655 - abs(2 - index) * 0.006, z),
            "graphite_mid", bevel=0.006)
        box("V14_Roof_CoolingLouvrePaleCap", (width * 0.92, 0.022, 0.030),
            (0.0, 1.692 - abs(2 - index) * 0.006, z - 0.006),
            "pale_titanium_armour", bevel=0.003)
        for side in (-1.0, 1.0):
            box("V14_Roof_CoolingLouvreEnergyPixel", (0.026, 0.016, 0.030),
                (side * (width * 0.36), 1.710 - abs(2 - index) * 0.006, z),
                "emerald_energy" if index % 2 else "mint_energy", bevel=0.0012)
    stepped_surface_band(
        "V14_Roof_CentreCarbonSpine",
        [(0.0, 1.690, -0.26), (0.0, 1.700, -0.08),
         (0.0, 1.695, 0.12), (0.0, 1.650, 0.40)],
        0.105, "carbon_black", 0.026, 0.004
    )
    stepped_surface_band(
        "V14_Roof_CentrePaleSpineCap",
        [(0.0, 1.715, -0.24), (0.0, 1.725, -0.07),
         (0.0, 1.720, 0.11), (0.0, 1.675, 0.38)],
        0.052, "pale_titanium_armour", 0.014, 0.002
    )

    # REAR: a double-plane wing and layered endplates read as a proper voxel
    # aero assembly; rear corners gain matching pale armor and diffuser keys.
    box("V14_Wing_SecondaryLowerPlane", (2.56, 0.070, 0.190),
        (0.0, 1.615, 2.245), "carbon_black", bevel=0.010)
    box("V14_Wing_SecondaryLowerPaleEdge", (2.44, 0.026, 0.044),
        (0.0, 1.655, 2.165), "pale_titanium_armour", bevel=0.003)
    box("V14_Wing_UpperPlanePaleLeadingStrip", (2.46, 0.024, 0.050),
        (0.0, 1.800, 2.345), "pale_titanium_armour", bevel=0.003)
    for side in (-1.0, 1.0):
        box("V14_Wing_EndplateCarbonOuter", (0.105, 0.285, 0.285),
            (side * 1.290, 1.655, 2.445), "carbon_black", bevel=0.010)
        box("V14_Wing_EndplatePaleInset", (0.035, 0.205, 0.215),
            (side * 1.355, 1.670, 2.445), "pale_titanium_armour", bevel=0.005)
        for index in range(6):
            box("V14_Wing_EndplateEmeraldPixel", (0.024, 0.025, 0.032),
                (side * 1.382, 1.590 + index * 0.030, 2.35 + index * 0.024),
                "mint_energy" if index in (0, 5) else "emerald_energy",
                bevel=0.0013)
        box("V14_Rear_CornerCarbonArmor", (0.245, 0.155, 0.365),
            (side * 1.245, 0.785, 2.825), "carbon_black", bevel=0.010)
        box("V14_Rear_CornerPaleArmorCap", (0.185, 0.095, 0.285),
            (side * 1.275, 0.845, 2.850), "pale_titanium_armour", bevel=0.008)
        box("V14_Diffuser_OuterEmeraldFin", (0.045, 0.145, 0.340),
            (side * 1.16, 0.345, 2.855), "deep_emerald_armour", bevel=0.004)
        box("V14_Diffuser_OuterPaleEdge", (0.020, 0.130, 0.290),
            (side * 1.19, 0.355, 2.875), "pale_titanium_armour", bevel=0.002)


def apply_v16_palette_overrides():
    """Reassert V16 graphite / emerald PBR values after legacy surface builders."""
    palette = {
        "graphite_armour": {"colour": (0.024, 0.032, 0.036), "metallic": 0.76, "roughness": 0.31, "coat": 0.42},
        "graphite_mid": {"colour": (0.052, 0.066, 0.070), "metallic": 0.72, "roughness": 0.34, "coat": 0.30},
        "carbon_black": {"colour": (0.004, 0.008, 0.010), "metallic": 0.48, "roughness": 0.48, "coat": 0.12},
        "gunmetal": {"colour": (0.105, 0.128, 0.132), "metallic": 0.84, "roughness": 0.29, "coat": 0.22},
        "deep_emerald_armour": {"colour": (0.008, 0.105, 0.066), "metallic": 0.68, "roughness": 0.30, "coat": 0.46},
        "titanium_edge": {"colour": (0.32, 0.38, 0.37), "metallic": 0.80, "roughness": 0.27, "coat": 0.0},
        "pale_titanium_armour": {"colour": (0.43, 0.48, 0.45), "metallic": 0.58, "roughness": 0.34, "coat": 0.22},
        "emerald_energy": {"colour": (0.004, 0.22, 0.105), "metallic": 0.035, "roughness": 0.18, "coat": 0.0, "emission": (0.004, 0.42, 0.18), "strength": 6.5},
        "mint_energy": {"colour": (0.065, 0.76, 0.43), "metallic": 0.025, "roughness": 0.15, "coat": 0.0, "emission": (0.035, 0.90, 0.52), "strength": 8.0},
        "wheel_energy": {"colour": (0.008, 0.31, 0.15), "metallic": 0.045, "roughness": 0.17, "coat": 0.0, "emission": (0.008, 0.48, 0.22), "strength": 6.0},
        "white_headlight": {"colour": (0.88, 0.94, 0.89), "metallic": 0.02, "roughness": 0.15, "coat": 0.0, "emission": (0.82, 0.94, 0.86), "strength": 4.5},
        "particle_emerald": {"colour": (0.004, 0.20, 0.09), "metallic": 0.02, "roughness": 0.18, "coat": 0.0, "emission": (0.006, 0.36, 0.14), "strength": 4.2},
        "particle_mint": {"colour": (0.06, 0.66, 0.38), "metallic": 0.02, "roughness": 0.16, "coat": 0.0, "emission": (0.04, 0.78, 0.46), "strength": 5.0},
    }
    for name, values in palette.items():
        mat = MATERIALS[name]
        colour = values["colour"]
        mat.diffuse_color = (*colour, 1.0)
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
        bsdf.inputs["Metallic"].default_value = values["metallic"]
        bsdf.inputs["Roughness"].default_value = values["roughness"]
        coat_socket = bsdf.inputs.get("Coat Weight") or bsdf.inputs.get("Clearcoat")
        if coat_socket:
            coat_socket.default_value = values["coat"]
        if "emission" in values:
            emission_socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
            if emission_socket:
                emission_socket.default_value = (*values["emission"], 1.0)
            strength_socket = bsdf.inputs.get("Emission Strength")
            if strength_socket:
                strength_socket.default_value = values["strength"]

    print("V16 MATERIALS: graphite / carbon / gunmetal / emerald / mint; restrained emission")


def apply_v16_exterior_finish_overrides():
    """Remove obsolete tail rows and finish cooling slots in carbon black."""
    global PARTS
    obsolete_tail_prefixes = (
        "V6_Rear_ContinuousTailLightPixel",
        "Rear_TailLampUpperPixel",
        "Rear_TailLampLowerPixel",
        "V9_RearFascia_ContinuousEmeraldTailPixel",
        "V10_RearTailbar_SecondPixelRow",
        "V11_RearTailbar_CornerMintMarker",
    )
    removed_tail_pixels = 0
    carbon_louvres = 0
    for obj in list(PARTS):
        if obj.type != "MESH":
            continue
        if any(obj.name.startswith(prefix) for prefix in obsolete_tail_prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)
            PARTS.remove(obj)
            removed_tail_pixels += 1
            continue
        if obj.name.startswith("V18_RearDeck_"):
            # Preserve the deliberate three-level material stack on the new bank:
            # recessed air channels, graphite blades, and machined titanium caps.
            if "LouvreRecess" in obj.name:
                target_material = "carbon_black"
            elif "SteppedCoolingLouvre" in obj.name:
                target_material = "graphite_mid"
            elif "LouvreEndCap" in obj.name:
                target_material = "titanium_edge"
            else:
                target_material = "carbon_black"
            obj.data.materials.clear()
            obj.data.materials.append(MATERIALS[target_material])
            carbon_louvres += 1
            continue
        if "Louvre" in obj.name or "Louver" in obj.name:
            obj.data.materials.clear()
            obj.data.materials.append(MATERIALS["carbon_black"])
            carbon_louvres += 1
    print(
        f"V16 EXTERIOR FINISH: removed {removed_tail_pixels} obsolete tail pixels; "
        f"reassigned {carbon_louvres} cooling louvres to carbon black"
    )


def build_v18_issue6_cockpit_and_rear_deck():
    """Restore the Issue #6 glasshouse and make the rear louvres a distinct deck behind it."""
    global PARTS

    removed = 0
    obsolete_tokens = (
        # Legacy base-cockpit roof slab and early fastback trim.
        "Canopy_RoofShell",
        "Canopy_RoofInset",
        "Canopy_EmeraldSpineBed",
        "Canopy_EmeraldRoofPixels",
        "Fastback_RearCoolingStep",
        "Fastback_RearCoolingFin",
        # V8 added a second faceted roof crown/spine and a separate deck shell.
        "V8_Canopy_SculptedRoofCrown",
        "V8_Canopy_CarbonSpine",
        "V8_Canopy_EmeraldSpineInlay",
        "V8_Canopy_SideEnergyModule",
        "V8_Canopy_ModuleLens",
        "V8_RearDeck_TaperedCarbonBase",
        "V8_RearDeck_GraphiteRaisedInset",
        "V8_RearDeck_CarbonCoolingSlot",
        "V8_RearDeck_MachinedCoolingFin",
        "V8_RearDeck_EmeraldCorePixel",
        # V9 canopy crown, central spine, reactor pods and old rear-deck shell.
        "V9_Canopy_SculptedLowRoof",
        "V9_Canopy_CarbonRoofSpine",
        "V9_Canopy_EmeraldRoofCircuit",
        "V9_Canopy_ReactorPodCarbonBase",
        "V9_Canopy_ReactorPodGunmetalCap",
        "V9_Canopy_ReactorPodLens",
        "V9_RearDeck_TaperedCarbonShell",
        "V9_RearDeck_GraphiteCoolingPanel",
        "V9_RearDeck_RecessedCoolingSlot",
        "V9_RearDeck_MachinedLouvre",
        # V10 roof rails/pixels and V14 roof louvre stack are duplicate roof surfaces.
        "V10_Canopy_RoofSideCarbonRail",
        "V10_Canopy_RoofSideMachinedRail",
        "V10_Canopy_RoofPixelNode",
        "V10_Canopy_CentreSpinePixel",
        "V14_Roof_LouvreCarbonBed",
        "V14_Roof_CoolingLouvreGraphite",
        "V14_Roof_CoolingLouvrePaleCap",
        "V14_Roof_CoolingLouvreEnergyPixel",
        "V14_Roof_CentreCarbonSpine",
        "V14_Roof_CentrePaleSpineCap",
    )
    for obj in list(PARTS):
        if obj.type != "MESH" or not any(token in obj.name for token in obsolete_tokens):
            continue
        mesh_data = obj.data
        PARTS.remove(obj)
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh_data.users == 0:
            bpy.data.meshes.remove(mesh_data)
        removed += 1

    # A compact smoked roof pane sits between the sloped front and rear glass.
    # The broad solid roof slab from the previous iteration obscured this break.
    plate(
        "V18_Canopy_SmokedRoofGlass",
        [
            (-0.69, 1.335, -0.385),
            ( 0.69, 1.335, -0.385),
            ( 0.625, 1.315, 0.405),
            (-0.625, 1.315, 0.405),
        ],
        0.034, "dark_glass", 0.006
    )
    for side in (-1.0, 1.0):
        beam(
            "V18_Canopy_RoofEdgeRail",
            (side * 0.715, 1.335, -0.37),
            (side * 0.650, 1.315, 0.42),
            0.055, 0.045, "graphite_armour", 0.004
        )
    for z in (-0.12, 0.15, 0.37):
        beam(
            "V18_Canopy_RoofCrossBrace",
            (-0.62, 1.345, z),
            (0.62, 1.345, z),
            0.026, 0.022, "gunmetal", 0.002
        )

    # The louvre bank begins behind the roof glass and follows the descending
    # fastback deck toward the rear wing. It is one coherent bank, not overlapping
    # roof and deck rows from multiple legacy revisions.
    for index in range(9):
        z = 0.52 + index * 0.112
        y = 1.315 - index * 0.0155
        width = 1.34 - 0.055 * max(0, index - 7)
        box(
            "V18_RearDeck_LouvreRecess",
            (width + 0.12, 0.022, 0.086),
            (0.0, y - 0.014, z),
            "carbon_black", bevel=0.002
        )
        box(
            "V18_RearDeck_SteppedCoolingLouvre",
            (width, 0.042, 0.048),
            (0.0, y + 0.012, z - 0.008),
            "graphite_mid", bevel=0.003
        )
        for side in (-1.0, 1.0):
            box(
                "V18_RearDeck_LouvreEndCap",
                (0.055, 0.042, 0.052),
                (side * (width * 0.5 + 0.008), y + 0.012, z - 0.008),
                "titanium_edge", bevel=0.002
            )

    print(
        f"V19 GLASSHOUSE: removed {removed} legacy roof/deck parts; "
        "restored compact smoked roof glazing and one 9-row stepped fastback louvre bank"
    )


def build_v17_issue6_voxel_hull():
    """Replace the lofted chassis with one watertight, exposed-face 0.07 m voxel-grid hull.

    The body is built from occupied integer cells, not a smooth loft subsequently
    disguised as blocks. Wheel openings are cut from the grid around the four
    existing pivots; the canopy, surface armour, louvers and aero remain separate
    authoring parts until the final static BLOCKS merge.
    """
    global PARTS, VOXEL_HULL_CELLS, VOXEL_HULL_SURFACE_FACES

    grid = V15_GRID_UNIT
    # z, half-width, lower edge, shoulder height, centre crown height.
    stations = [
        (-3.08, 0.66, 0.460, 0.840, 0.960),
        (-2.94, 0.90, 0.455, 0.920, 1.060),
        (-2.70, 1.14, 0.450, 1.020, 1.180),
        (-2.40, 1.31, 0.445, 1.100, 1.250),
        (-2.05, 1.43, 0.440, 1.150, 1.310),
        (-1.72, 1.50, 0.435, 1.180, 1.330),
        (-1.20, 1.47, 0.430, 1.170, 1.320),
        (-0.55, 1.45, 0.435, 1.160, 1.300),
        ( 0.25, 1.46, 0.440, 1.160, 1.300),
        ( 0.95, 1.50, 0.445, 1.180, 1.330),
        ( 1.52, 1.60, 0.460, 1.210, 1.360),
        ( 1.72, 1.66, 0.465, 1.220, 1.370),
        ( 2.02, 1.62, 0.470, 1.190, 1.330),
        ( 2.45, 1.46, 0.490, 1.120, 1.250),
        ( 2.77, 1.20, 0.520, 1.030, 1.130),
        ( 2.94, 0.96, 0.540, 0.950, 1.020),
        ( 3.08, 0.68, 0.550, 0.850, 0.900),
    ]

    removed = 0
    for obj in list(PARTS):
        if obj.type == "MESH" and obj.name.startswith("V9_OnePiece_LowWedgeChassisShell"):
            mesh_data = obj.data
            PARTS.remove(obj)
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh_data.users == 0:
                bpy.data.meshes.remove(mesh_data)
            removed += 1
    if removed != 1:
        raise RuntimeError(
            f"V17 expected to replace one V9 lofted chassis shell, removed {removed}"
        )

    occupancy = set()
    min_iz = math.ceil(stations[0][0] / grid)
    max_iz = math.floor(stations[-1][0] / grid)
    segment = 0

    for iz in range(min_iz, max_iz + 1):
        z = iz * grid
        while segment < len(stations) - 2 and z > stations[segment + 1][0]:
            segment += 1
        first = stations[segment]
        second = stations[segment + 1]
        blend = max(0.0, min(1.0, (z - first[0]) / (second[0] - first[0])))
        local = [
            first[index] + (second[index] - first[index]) * blend
            for index in range(1, 5)
        ]
        half_width, lower_raw, shoulder_raw, crown_raw = local

        # Deep, wide shoulders and rear haunches are built into the body grid.
        arch_strength = max(
            (max(0.0, 1.0 - abs(z - wheel_z) / 0.92) for wheel_z in WHEEL_Z),
            default=0.0,
        )
        half_width += 0.145 * arch_strength
        shoulder_raw += 0.042 * arch_strength
        crown_raw += 0.030 * arch_strength

        lower_y = WHEEL_Y + (lower_raw - WHEEL_Y) * 0.76
        shoulder_y = WHEEL_Y + (shoulder_raw - WHEEL_Y) * 0.76
        crown_y = WHEEL_Y + (crown_raw - WHEEL_Y) * 0.76
        max_ix = math.floor(half_width / grid)

        for ix in range(-max_ix, max_ix + 1):
            x = ix * grid
            ratio = abs(x) / max(half_width, 1e-6)
            if ratio > 1.0:
                continue
            shoulder_blend = max(0.0, min(1.0, (ratio - 0.70) / 0.30))
            top_y = crown_y + (shoulder_y - crown_y) * shoulder_blend
            min_iy = math.ceil(lower_y / grid)
            max_iy = math.floor(top_y / grid)

            for iy in range(min_iy, max_iy + 1):
                y = iy * grid
                inside_wheel_well = (
                    abs(x) >= WHEEL_X - 0.76
                    and any(
                        (z - wheel_z) ** 2 + (y - WHEEL_Y) ** 2 < 0.715 ** 2
                        for wheel_z in WHEEL_Z
                    )
                )
                if not inside_wheel_well:
                    occupancy.add((ix, iy, iz))

    if not occupancy:
        raise RuntimeError("V17 Issue #6 voxel hull generated no occupied cells")

    vertex_indices = {}
    vertices = []
    faces_by_material = {
        "graphite_armour": [],
        "graphite_mid": [],
        "carbon_black": [],
    }

    def vertex_index(key):
        index = vertex_indices.get(key)
        if index is None:
            index = len(vertices)
            vertex_indices[key] = index
            vertices.append((
                key[0] * grid * 0.5,
                key[1] * grid * 0.5,
                key[2] * grid * 0.5,
            ))
        return index

    for ix, iy, iz in occupancy:
        x0, x1 = 2 * ix - 1, 2 * ix + 1
        y0, y1 = 2 * iy - 1, 2 * iy + 1
        z0, z1 = 2 * iz - 1, 2 * iz + 1
        face_definitions = (
            ((1, 0, 0), "graphite_armour",
             ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))),
            ((-1, 0, 0), "graphite_armour",
             ((x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0))),
            ((0, 1, 0), "graphite_mid",
             ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))),
            ((0, -1, 0), "carbon_black",
             ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))),
            ((0, 0, 1), "graphite_armour",
             ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))),
            ((0, 0, -1), "graphite_armour",
             ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))),
        )
        for (dx, dy, dz), material_name, corners in face_definitions:
            if (ix + dx, iy + dy, iz + dz) in occupancy:
                continue
            faces_by_material[material_name].append(
                tuple(vertex_index(corner) for corner in corners)
            )

    mesh = bpy.data.meshes.new("EmeraldCircuit_V17_Issue6_GridVoxelHull")
    ordered_materials = ("graphite_armour", "graphite_mid", "carbon_black")
    for name in ordered_materials:
        mesh.materials.append(MATERIALS[name])
    all_faces = []
    all_material_indices = []
    for material_index, name in enumerate(ordered_materials):
        for face in faces_by_material[name]:
            all_faces.append(face)
            all_material_indices.append(material_index)
    mesh.from_pydata(vertices, [], all_faces)
    mesh.update(calc_edges=True)
    if len(mesh.polygons) != len(all_material_indices):
        raise RuntimeError("V17 grid hull face/material assignment count mismatch")
    for polygon, material_index in zip(mesh.polygons, all_material_indices):
        polygon.material_index = material_index
        polygon.use_smooth = False

    hull = bpy.data.objects.new("V17_Issue6_GridVoxelHull", mesh)
    CAR_COLLECTION.objects.link(hull)
    PARTS.append(hull)

    VOXEL_HULL_CELLS = len(occupancy)
    VOXEL_HULL_SURFACE_FACES = len(all_faces)
    hull["issue6_grid_voxel_hull"] = True
    hull["voxel_grid_unit_m"] = grid
    hull["occupied_voxel_cells"] = VOXEL_HULL_CELLS
    hull["exposed_surface_quads"] = VOXEL_HULL_SURFACE_FACES
    hull["wheel_track_m"] = round(WHEEL_X * 2.0, 4)
    hull["wheel_arch_radius_m"] = 0.715
    bpy.context.view_layer.update()
    print(
        f"V17 ISSUE #6 GRID HULL: cells={VOXEL_HULL_CELLS:,}, "
        f"exposed_quads={VOXEL_HULL_SURFACE_FACES:,}, "
        f"grid={grid:.3f} m, wheel_track={WHEEL_X * 2.0:.3f} m, "
        "nose=V-wedge, front/rear wheel wells=open"
    )


def voxel_grid_cube(name, coord, mat_name, grid_unit=V15_GRID_UNIT, scale=0.98):
    """Create one crisp cube at integer X/Y/Z grid coordinates."""
    integer_coord = tuple(int(round(value)) for value in coord)
    location = tuple(value * grid_unit for value in integer_coord)
    cube_size = grid_unit * scale
    obj = box(name, (cube_size, cube_size, cube_size), location, mat_name,
              bevel=0.0)
    obj["voxel_coord"] = list(integer_coord)
    obj["voxel_grid_unit_m"] = grid_unit
    return obj


def voxel_grid_cube_at(name, position, mat_name, grid_unit=V15_GRID_UNIT):
    coord = tuple(int(round(value / grid_unit)) for value in position)
    return voxel_grid_cube(name, coord, mat_name, grid_unit, 0.98)


def build_v16_voxel_exterior_pass():
    """Create crisp integer-grid nose, hood, side and rear emerald signatures."""
    grid = V15_GRID_UNIT
    for step in range(9):
        z = -3.22 + step * grid
        iz = int(round(z / grid))
        half_width = 3 + step
        for ix in range(-half_width, half_width + 1):
            voxel_grid_cube("V16_Nose_LowerCarbonWedge", (ix, 10, iz), "carbon_black", grid)
            voxel_grid_cube("V16_Nose_GraphiteUpperStep", (ix, 11, iz), "graphite_armour", grid)
            if step >= 3:
                voxel_grid_cube("V16_Nose_GraphiteCrownPixel", (ix, 12, iz), "graphite_mid", grid)
    for side in (-1.0, 1.0):
        for step in range(12):
            x = side * (0.84 + step * 0.045)
            y = 0.91 - step * 0.010
            z = -3.12 + step * 0.043
            light_mat = "mint_energy" if step % 3 else "emerald_energy"
            voxel_grid_cube_at("V16_Front_EmeraldLED_Pixel", (x, y, z), light_mat, grid)
        for rail in range(2):
            for step in range(24):
                z = -2.78 + step * 0.064
                x = side * (0.37 + rail * 0.105 + (step // 9) * 0.035)
                y = 1.145 - step * 0.0015
                voxel_grid_cube_at("V16_Hood_TitaniumStepStripe", (x, y, z),
                                   "pale_titanium_armour", grid)
        for wheel_z in WHEEL_Z:
            for step in range(11):
                z = wheel_z - 0.34 + step * 0.068
                y = 0.985 + 0.012 * abs(step - 5)
                voxel_grid_cube_at("V16_Fender_TitaniumStepReturn",
                                   (side * 1.29, y, z), "pale_titanium_armour", grid)
        for step in range(28):
            z = -0.98 + step * 0.105
            y = 0.83 + 0.035 * math.sin(step * math.pi / 27.0)
            mat_name = "emerald_energy" if step % 6 in (0, 1, 2, 3) else "mint_energy"
            voxel_grid_cube_at("V16_Side_EmeraldCircuitVoxel",
                               (side * 1.66, y, z), mat_name, grid)
        for step in range(27):
            x = -1.12 + step * 0.086
            voxel_grid_cube_at("V16_Rear_EmeraldTailbarVoxel",
                               (x, 1.005, 2.98), "emerald_energy", grid)
        for step in range(4):
            voxel_grid_cube_at("V16_Rear_MintCornerNode",
                               (side * (1.12 + step * 0.055),
                                0.91 + step * 0.055, 2.99),
                               "mint_energy", grid)


def voxelize_static_body_batches(car_objects):
    """Merge the static exterior and remesh it on one fixed 0.07 m VOXEL lattice.

    Material regions are restored after remeshing by assigning each new voxel
    face to the nearest pre-remesh material surface. Wheel meshes stay parented
    to their four pivots and are deliberately excluded.
    """
    global VOXELIZED_BODY_BATCHES
    # Capture articulated wheel meshes before joining, because Blender
    # removes the source static objects during bpy.ops.object.join().
    wheel_objects = [
        obj for obj in car_objects
        if obj.type == "MESH" and obj.parent is not None
    ]
    static_objects = [
        obj for obj in car_objects
        if obj.type == "MESH" and obj.parent is None and len(obj.data.vertices) > 0
    ]
    if not static_objects:
        raise RuntimeError("No static exterior batches found for V15 voxel remesh")


    # Merge the material batches without bpy.ops.object.join(). The static
    # exterior contains many large batches; Blender 4.0's join operator can
    # segfault on this combined selection in headless Linux. Build one mesh
    # from transformed source vertices/faces instead, preserving material
    # indices and applying each source object's world transform explicitly.
    all_materials = {}
    source_meshes = []
    for source in static_objects:
        source_mesh = source.data
        source_meshes.append(source_mesh)
        source_mesh.validate(verbose=False, clean_customdata=True)
        for material in source_mesh.materials:
            if material is not None:
                all_materials[material.name_full] = material

    fallback_slot = MATERIALS.get("graphite_armour")
    if fallback_slot is None:
        raise RuntimeError("V15 voxel merge requires graphite_armour fallback material")
    all_materials.setdefault(fallback_slot.name_full, fallback_slot)

    material_names = sorted(all_materials)
    merged_materials = [all_materials[name] for name in material_names]
    material_slot_index = {name: index for index, name in enumerate(material_names)}
    fallback_index = material_slot_index[fallback_slot.name_full]

    merged_vertices = []
    merged_faces = []
    merged_face_materials = []
    for source in static_objects:
        source_mesh = source.data
        vertex_offset = len(merged_vertices)
        world_matrix = source.matrix_world.copy()
        reverse_winding = world_matrix.to_3x3().determinant() < 0.0
        merged_vertices.extend(
            tuple(world_matrix @ vertex.co)
            for vertex in source_mesh.vertices
        )

        local_material_indices = [
            material_slot_index.get(material.name_full, fallback_index)
            if material is not None else fallback_index
            for material in source_mesh.materials
        ]
        for polygon in source_mesh.polygons:
            face = tuple(vertex_offset + int(index) for index in polygon.vertices)
            if len(face) < 3:
                continue
            if reverse_winding:
                face = tuple(reversed(face))
            merged_faces.append(face)
            source_material_index = int(polygon.material_index)
            if 0 <= source_material_index < len(local_material_indices):
                merged_face_materials.append(local_material_indices[source_material_index])
            else:
                merged_face_materials.append(fallback_index)

    if not merged_vertices or not merged_faces:
        raise RuntimeError("Manual V15 static-body merge produced no geometry")

    merged_mesh = bpy.data.meshes.new("EmeraldSupercar_V15_VoxelBodyMesh")
    merged_mesh.from_pydata(merged_vertices, [], merged_faces)
    merged_mesh.update(calc_edges=True)
    if len(merged_mesh.polygons) != len(merged_face_materials):
        raise RuntimeError(
            "Manual V15 static-body merge changed face count: "
            f"{len(merged_mesh.polygons)} != {len(merged_face_materials)}"
        )
    for material in merged_materials:
        merged_mesh.materials.append(material)
    for polygon, material_index in zip(merged_mesh.polygons, merged_face_materials):
        polygon.material_index = material_index
        polygon.use_smooth = False

    body = bpy.data.objects.new("EmeraldSupercar_V15_VoxelBody", merged_mesh)
    CAR_COLLECTION.objects.link(body)
    body.matrix_world = Matrix.Identity(4)
    print(
        f"V16_BLOCKS_STAGE=manual_merge vertices={len(merged_mesh.vertices)} "
        f"faces={len(merged_mesh.polygons)} materials={len(merged_mesh.materials)}",
        flush=True
    )

    # Remove source batches only after the new combined mesh has been created.
    static_object_ptrs = {source.as_pointer() for source in static_objects}
    PARTS[:] = [
        obj for obj in PARTS
        if obj.as_pointer() not in static_object_ptrs
    ]
    for source, source_mesh in zip(static_objects, source_meshes):
        bpy.data.objects.remove(source, do_unlink=True)
        if source_mesh.users == 0:
            bpy.data.meshes.remove(source_mesh)

    # The manually merged mesh is already in world space with an identity
    # object transform. Preserve original material regions through a source BVH.
    body.data.validate(verbose=True, clean_customdata=True)
    body.data.update()
    source_face_materials = [
        int(polygon.material_index) for polygon in body.data.polygons
    ]
    source_vertices = [vertex.co.copy() for vertex in body.data.vertices]
    source_polygons = [list(polygon.vertices) for polygon in body.data.polygons]
    if not source_vertices or not source_polygons or not source_face_materials:
        raise RuntimeError("Joined static exterior has no valid source geometry")
    source_tree = BVHTree.FromPolygons(
        source_vertices, source_polygons, all_triangles=False, epsilon=0.0
    )
    del source_vertices
    del source_polygons
    if source_tree is None:
        raise RuntimeError("Could not build a material-labelled BVH for the V15 source body")
    print(
        f"V16_BLOCKS_STAGE=source_bvh_ready vertices={len(body.data.vertices)} "
        f"polygons={len(source_face_materials)}",
        flush=True
    )

    remesh = body.modifiers.new("V16_TRUE_BLOCKS_REMESH", "REMESH")
    remesh.mode = "BLOCKS"
    remesh.octree_depth = V15_BLOCKS_OCTREE_DEPTH
    remesh.scale = 0.99
    remesh.use_remove_disconnected = False
    bpy.context.view_layer.objects.active = body
    print(
        f"V16_BLOCKS_STAGE=apply_voxel voxel_size={0.07} "
        f"adaptivity={0.0} "
        f"input_vertices={len(body.data.vertices)} input_faces={len(body.data.polygons)}",
        flush=True
    )
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    print(
        f"V16_BLOCKS_STAGE=voxel_applied output_vertices={len(body.data.vertices)} "
        f"output_faces={len(body.data.polygons)}",
        flush=True
    )

    # The remesher produces one coherent block grid. For each new face, one
    # nearest-source query restores its original material region.
    fallback_slot = MATERIALS.get("graphite_armour")
    fallback_index = next(
        (index for index, mat in enumerate(body.data.materials)
         if mat == fallback_slot),
        0
    )
    for polygon in body.data.polygons:
        nearest = source_tree.find_nearest(polygon.center)
        if nearest is not None and nearest[2] is not None:
            source_index = int(nearest[2])
            if 0 <= source_index < len(source_face_materials):
                polygon.material_index = source_face_materials[source_index]
            else:
                polygon.material_index = fallback_index
        else:
            polygon.material_index = fallback_index
        polygon.use_smooth = False

    # Remesh scale already leaves a fine seam between voxel faces. Avoid a
    # second body-wide bevel pass: the BLOCKS surfaces stay square and crisp.
    body.data.update()

    body["v15_voxelized"] = True
    body["v15_voxel_mode"] = "BLOCKS"
    body["v16_block_octree_depth"] = V15_BLOCKS_OCTREE_DEPTH
    static_ids = {id(obj) for obj in static_objects}
    PARTS[:] = [obj for obj in PARTS if id(obj) not in static_ids]
    PARTS.append(body)

    VOXELIZED_BODY_BATCHES = 1
    print(
        f"V17 unified static exterior: mode=BLOCKS, grid={V15_GRID_UNIT:.3f} m, "
        f"body_batches=1, source_grid_cells={VOXEL_HULL_CELLS:,}; "
        "material labels restored from source BVH; wheel pivots excluded"
    )
    return wheel_objects + [body]


def build_v16_connected_exterior_package():
    """Tie the door, sill, fenders and rear quarter into one readable armour system."""
    for side in (-1.0, 1.0):
        beam("V16_Sill_ContinuousCarbonRail", (side * 1.48, 0.660, -0.88),
             (side * 1.49, 0.680, 1.48), 0.135, 0.085, "carbon_black", 0.008)
        beam("V16_Sill_GraphiteArmourCap", (side * 1.535, 0.705, -0.80),
             (side * 1.545, 0.725, 1.42), 0.080, 0.052, "graphite_mid", 0.005)
        beam("V16_Sill_TitaniumEdge", (side * 1.578, 0.735, -0.72),
             (side * 1.588, 0.745, 1.34), 0.026, 0.020, "titanium_edge", 0.002)

        box("V16_Door_HandleCarbonRecess", (0.026, 0.078, 0.225),
            (side * 1.710, 1.075, 0.405), "carbon_black", bevel=0.004)
        box("V16_Door_MachinedHandle", (0.035, 0.025, 0.145),
            (side * 1.736, 1.102, 0.405), "titanium_edge", bevel=0.003)
        for z in (-0.735, 0.805):
            box("V16_Door_HingeCarbonBlock", (0.046, 0.105, 0.095),
                (side * 1.665, 0.955, z), "carbon_black", bevel=0.004)
            box("V16_Door_HingeTitaniumPin", (0.020, 0.068, 0.036),
                (side * 1.695, 0.955, z), "titanium_edge", bevel=0.002)

        for index in range(5):
            z = -0.62 + index * 0.275
            y = 0.895 + 0.055 * math.sin(index * math.pi / 4.0)
            box("V16_Door_SteppedGraphiteRib", (0.062, 0.075, 0.220),
                (side * 1.690, y, z), "graphite_mid", bevel=0.005)
            if index in (0, 2, 4):
                box("V16_Door_EmeraldLockPixel", (0.022, 0.026, 0.042),
                    (side * 1.727, y + 0.020, z), "emerald_energy", bevel=0.0014)

        box("V16_FrontFender_CarbonVentPocket", (0.105, 0.105, 0.390),
            (side * 1.445, 1.155, -1.475), "carbon_black", bevel=0.006)
        for index in range(3):
            box("V16_FrontFender_TitaniumVentLouvre", (0.055, 0.018, 0.315),
                (side * 1.505, 1.125 + index * 0.031, -1.475),
                "titanium_edge", bevel=0.0018)

        rear_panel = [
            (1.12, 1.175), (1.36, 1.285), (1.82, 1.295),
            (2.28, 1.145), (2.48, 0.965), (2.20, 0.905),
            (1.72, 0.985), (1.30, 1.015),
        ]
        extruded_side("V16_RearHaunch_CarbonBacking",
                      rear_panel, side * 1.390, 0.070, "carbon_black", 0.006)
        inner_panel = [
            (1.22, 1.185), (1.43, 1.255), (1.82, 1.255),
            (2.23, 1.115), (2.36, 1.000), (2.17, 0.970),
            (1.76, 1.030), (1.38, 1.065),
        ]
        extruded_side("V16_RearHaunch_GraphiteArmourCap",
                      inner_panel, side * 1.435, 0.036, "graphite_armour", 0.004)
        box("V16_RearQuarter_CarbonVentRecess", (0.105, 0.170, 0.500),
            (side * 1.480, 1.075, 2.045), "carbon_black", bevel=0.006)
        for index in range(4):
            box("V16_RearQuarter_TitaniumCoolingLouvre", (0.070, 0.020, 0.410),
                (side * 1.542, 1.006 + index * 0.041, 2.045),
                "titanium_edge", bevel=0.0018)

        for index in range(5):
            z = 1.08 + index * 0.235
            y = 1.315 - 0.026 * abs(index - 2)
            box("V16_RearHaunch_SteppedShoulderLock", (0.090, 0.050, 0.170),
                (side * 1.475, y, z), "graphite_mid", bevel=0.004)
            if index in (1, 3):
                box("V16_RearHaunch_MintFastener", (0.024, 0.018, 0.030),
                    (side * 1.525, y + 0.028, z), "mint_energy", bevel=0.0012)

    box("V16_Rear_TailbarCarbonBezel", (2.42, 0.135, 0.075),
        (0.0, 1.015, 2.965), "carbon_black", bevel=0.008)
    box("V16_Rear_CentreGraphiteBadge", (0.220, 0.135, 0.075),
        (0.0, 0.855, 2.955), "graphite_armour", bevel=0.006)
    for side in (-1.0, 1.0):
        beam("V16_Wing_CarbonSupportStay",
             (side * 0.935, 1.285, 2.120), (side * 1.075, 1.715, 2.345),
             0.160, 0.130, "carbon_black", 0.010)
        beam("V16_Wing_TitaniumSupportEdge",
             (side * 0.995, 1.430, 2.205), (side * 1.105, 1.700, 2.350),
             0.045, 0.036, "titanium_edge", 0.0025)


def add_v16_voxel_particles():
    """Add 80 deterministic, restrained emerald/mint fragments around real energy routes."""
    global VOXEL_PARTICLE_CUBES
    created = 0

    def particle(name, position, size, mat_name):
        nonlocal created
        obj = box(name, (size * 0.98,) * 3, position, mat_name, bevel=0.0)
        obj["v16_voxel_particle"] = True
        obj["v16_particle_material"] = mat_name
        obj["v16_particle_grid_coord"] = [int(round(value / 0.04)) for value in position]
        obj["v16_particle_grid_unit_m"] = 0.04
        created += 1

    for side in (-1.0, 1.0):
        for index in range(20):
            t = (index + 1) / 20.0
            position = (side * (0.60 + 0.14 * t), 0.49 + 0.055 * t, 2.88 + 1.22 * t)
            size = 0.070 - 0.030 * t
            particle("V16_Particle_ExhaustEmeraldVoxel", position, size,
                     "particle_emerald" if index % 3 else "particle_mint")

    for side in (-1.0, 1.0):
        for index in range(10):
            z = -1.10 + index * 0.315
            position = (side * (1.34 + 0.025 * (index % 2)), 1.335 + 0.025 * (index % 3), z)
            particle("V16_Particle_RooflineMintVoxel", position,
                     0.043 + 0.008 * (index % 2),
                     "particle_mint" if index % 3 == 0 else "particle_emerald")

    for side in (-1.0, 1.0):
        for index in range(10):
            z = -0.82 + index * 0.345
            position = (side * (1.715 + 0.018 * (index % 2)), 0.765 + 0.035 * (index % 3), z)
            particle("V16_Particle_SideRouteEmeraldVoxel", position,
                     0.038 + 0.008 * (index % 2),
                     "particle_emerald" if index % 3 else "particle_mint")

    VOXEL_PARTICLE_CUBES = created
    assert created == 80, f"Expected 80 V16 voxel particles, created {created}"
    print("V16 VOXEL PARTICLES: 80 restrained cubes (40 exhaust, 20 roofline, 20 side)")


def main():
    global CAR_COLLECTION, CURRENT_PARENT, WHEEL_PIVOTS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    CAR_COLLECTION = bpy.data.collections.new("VEH_001_EMERALD_CIRCUIT_SUPERCAR")
    scene.collection.children.link(CAR_COLLECTION)
    CURRENT_PARENT = None
    WHEEL_PIVOTS = []
    build_materials()
    print("V16_STAGE=materials", flush=True)

    # Retain the authored wheel assemblies; build the complete V9 exterior around them.
    for side in (-1.0, 1.0):
        for wheel_z in WHEEL_Z:
            add_wheel(side, wheel_z)
    print("V16_STAGE=wheel_assemblies", flush=True)
    build_v9_reference_complete_exterior()
    print("V16_STAGE=v9_exterior", flush=True)
    build_v10_reference_surface_craft()
    print("V16_STAGE=v10_surface", flush=True)
    build_v11_hero_surface_identity()
    print("V16_STAGE=v11_identity", flush=True)
    build_v14_reference_armour_package()
    print("V16_STAGE=v14_armour", flush=True)
    build_v16_connected_exterior_package()
    print("V16_STAGE=connected_exterior", flush=True)
    apply_v7_low_coupe_proportions()
    print("V17_STAGE=proportions_and_track", flush=True)
    build_v17_issue6_voxel_hull()
    print("V17_STAGE=issue6_grid_hull", flush=True)
    build_v18_issue6_cockpit_and_rear_deck()
    print("V19_STAGE=issue6_glasshouse_and_deck", flush=True)
    # Reassert the existing graphite / emerald / mint palette after legacy passes.
    apply_v16_palette_overrides()
    print("V16_STAGE=palette_overrides", flush=True)
    apply_v16_exterior_finish_overrides()
    print("V16_STAGE=exterior_finish_overrides", flush=True)
    build_v16_voxel_exterior_pass()
    print("V16_STAGE=voxel_details", flush=True)

    # Batch material groups first so the complete static exterior can be
    # voxel-remeshed in coherent material layers without touching wheel pivots.
    car_objects = batch_by_material()
    print("V16_STAGE=material_batches", flush=True)
    car_objects = voxelize_static_body_batches(car_objects)
    print("V16_STAGE=unified_blocks_remesh", flush=True)

    # Add the small VFX cubes after the body remesh so every particle stays a
    # discrete cube. A final material batch keeps the exported draw-call count low.
    add_v16_voxel_particles()
    print("V16_STAGE=particles", flush=True)
    car_objects = batch_by_material()
    print("V16_STAGE=final_batches", flush=True)
    make_preview(car_objects)
    print("V16_STAGE=preview_rendered", flush=True)
    export_glb(car_objects)
    print("V16_STAGE=glb_exported", flush=True)
    write_audit(car_objects)
    print("V16_STAGE=audit_written", flush=True)
    assert len(WHEEL_PIVOTS) == 4, f"Expected four wheel pivots, found {len(WHEEL_PIVOTS)}"
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH), check_existing=False)
    print("V16_STAGE=blend_saved", flush=True)
    print("Saved editable Blender project:", BLEND_PATH, flush=True)
    print("Exported Emerald Circuit Supercar:", GLB_PATH, flush=True)
    print("Rendered Emerald Circuit preview:", PREVIEW_PATH, flush=True)

if __name__ == "__main__":
    main()
