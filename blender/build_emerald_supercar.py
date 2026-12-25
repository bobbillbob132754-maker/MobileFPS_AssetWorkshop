"""Reference-led Emerald Circuit high-detail voxel/pixel-block supercar.

Build strategy:
- Blender is the authoring source of truth.
- A tapered lofted hull establishes the silhouette.
- Layered chamfered armour plates, glass planes, wheel modules and functional
  mechanical details are built as separate pieces.
- Static meshes are batched by material before glTF export for mobile use.
- A warm ivory tiled studio render is generated for visual review.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
GLB_PATH = ROOT / "assets" / "vehicles" / "emerald_circuit_supercar" / "emerald_circuit_supercar_model.glb"
BLEND_PATH = ROOT / "assets" / "vehicles" / "emerald_circuit_supercar" / "emerald_circuit_supercar.blend"
PREVIEW_PATH = ROOT / "previews" / "emerald_circuit_supercar.png"
AUDIT_PATH = ROOT / "previews" / "emerald_circuit_supercar_audit.json"

# Vehicle coordinates: X = width, Y = up, Z = length; nose points toward -Z.
WHEEL_Z = (-1.72, 1.72)
WHEEL_Y = 0.545
WHEEL_X = 1.22
PARTS = []
MATERIALS = {}
CAR_COLLECTION = None
STUDIO_COLLECTION = None
CURRENT_PARENT = None
WHEEL_PIVOTS = []


def move_to_collection(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)


def material(name, colour, metallic=0.0, roughness=0.4, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if name == "dark_glass":
        # Keep the fastback glazing dark and reflective, but let the authored
        # cockpit read through it in the studio render and the exported GLB.
        alpha = bsdf.inputs.get("Alpha")
        if alpha is not None:
            alpha.default_value = 0.46
        transmission = bsdf.inputs.get("Transmission Weight") or bsdf.inputs.get("Transmission")
        if transmission is not None:
            transmission.default_value = 0.18
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "DITHERED"
        mat.diffuse_color = (*colour, 0.46)
    if emission is not None:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if socket:
            socket.default_value = (*emission, 1.0)
        power = bsdf.inputs.get("Emission Strength")
        if power:
            power.default_value = strength
    MATERIALS[name] = mat
    return mat



def build_materials():
    material("graphite_armour", (0.018, 0.025, 0.030), 0.76, 0.30)
    material("graphite_mid", (0.075, 0.092, 0.100), 0.78, 0.29)
    material("carbon_black", (0.006, 0.010, 0.013), 0.24, 0.56)
    material("gunmetal", (0.19, 0.24, 0.23), 0.84, 0.27)
    material("titanium_edge", (0.48, 0.56, 0.52), 0.90, 0.22)
    material("dark_glass", (0.010, 0.040, 0.038), 0.58, 0.12)
    material("rubber", (0.008, 0.011, 0.013), 0.015, 0.94)
    material("brake_ceramic", (0.13, 0.17, 0.16), 0.62, 0.36)
    material("emerald_energy", (0.018, 0.48, 0.29), 0.03, 0.19, (0.012, 0.82, 0.42), 2.2)
    material("mint_energy", (0.20, 0.86, 0.58), 0.04, 0.17, (0.11, 0.92, 0.58), 2.3)
    material("wheel_energy", (0.025, 0.20, 0.13), 0.34, 0.28, (0.01, 0.12, 0.075), 1.15)
    material("white_emissive", (0.62, 0.88, 0.78), 0.02, 0.18, (0.25, 0.92, 0.62), 1.8)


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
                vertices=40, radius=0.675, depth=1.18,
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
    torus("Rim_EmeraldEnergyTrack", 0.312, 0.020,
          (x + side * 0.355, y, z), "wheel_energy", axle)
    for spoke in range(8):
        angle = math.tau * spoke / 8.0 + 0.12
        sy, sz = y + math.cos(angle) * 0.205, z + math.sin(angle) * 0.205
        box("Rim_SteppedAlloySpoke", (0.078, 0.072, 0.28),
            (x + side * 0.356, sy, sz), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.010)
        box("Rim_SpindleEmeraldInlay", (0.026, 0.040, 0.14),
            (x + side * 0.398, sy, sz), "wheel_energy",
            rotation=(angle, 0.0, 0.0), bevel=0.003)

    cylinder("Rim_CentralLock", 0.18, 0.10, (x + side * 0.37, y, z),
             "gunmetal", axle, 16, 0.008)
    cylinder("Rim_CentreCap", 0.11, 0.11, (x + side * 0.43, y, z),
             "wheel_energy", axle, 16, 0.007)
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


def add_arch(side, z):
    for segment in range(25):
        angle = math.pi * (segment + 0.5) / 25.0
        cy, cz = WHEEL_Y + 0.675 * math.sin(angle), z + 0.675 * math.cos(angle)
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

    box("Hood_MainArmour", (2.12, 0.115, 1.62), (0.0, 1.355, -2.00),
        "graphite_armour", bevel=0.038)
    box("Hood_CentralRidge", (0.36, 0.075, 1.42),
        (0.0, 1.435, -1.98), "gunmetal", bevel=0.018)
    box("Hood_CentralCarbonSpine", (0.11, 0.030, 1.28),
        (0.0, 1.490, -1.98), "carbon_black", bevel=0.006)
    for side in (-1.0, 1.0):
        box("Hood_OuterShoulderPanel", (0.36, 0.075, 1.34),
            (side * 0.90, 1.39, -1.98), "graphite_mid",
            rotation=(0.0, side * math.radians(5.0), 0.0), bevel=0.015)
        box("Hood_VentRecess", (0.30, 0.035, 0.48),
            (side * 0.60, 1.435, -1.96), "carbon_black", bevel=0.008)
        for slat in range(6):
            box("Hood_VentLouvre", (0.25, 0.032, 0.050),
                (side * 0.60, 1.468, -2.18 + slat * 0.088),
                "titanium_edge", bevel=0.003)
    left_v = [(-1.03, -2.50), (-0.84, -2.29), (-0.76, -2.05),
              (-0.54, -1.81), (-0.27, -1.52)]
    right_v = [(1.03, -2.50), (0.84, -2.29), (0.76, -2.05),
               (0.54, -1.81), (0.27, -1.52)]
    top_pixel_track("Hood_V_LeftCarbonBacking", left_v, 1.435, "carbon_black", 0.085)
    top_pixel_track("Hood_V_RightCarbonBacking", right_v, 1.435, "carbon_black", 0.085)
    top_pixel_track("Hood_V_LeftEmerald", left_v, 1.492, "mint_energy", 0.058)
    top_pixel_track("Hood_V_RightEmerald", right_v, 1.492, "mint_energy", 0.058)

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
        beam("Wing_SupportArm", (side * 0.76, 1.35, 2.08),
             (side * 0.82, 1.70, 2.43), 0.09, 0.10, "gunmetal", 0.010)
        beam("Wing_SupportHighlight", (side * 0.78, 1.46, 2.15),
             (side * 0.84, 1.68, 2.42), 0.032, 0.035, "titanium_edge", 0.003)
        box("Wing_Endplate", (0.12, 0.31, 0.40),
            (side * 1.22, 1.78, 2.44), "carbon_black", bevel=0.012)
    box("Emerald_GT_RearWing", (2.72, 0.12, 0.27),
        (0.0, 1.82, 2.44), "graphite_armour", bevel=0.022)
    box("Wing_EmeraldTrailingPixels", (2.45, 0.032, 0.038),
        (0.0, 1.90, 2.55), "emerald_energy", bevel=0.003)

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
    plate("Front_WindshieldGlass",
          [(-0.96, 1.30, -1.18), (0.96, 1.30, -1.18),
           (0.77, 1.59, -0.43), (-0.77, 1.59, -0.43)],
          0.045, "dark_glass", 0.010)
    plate("Rear_FastbackGlass",
          [(-0.77, 1.59, -0.43), (0.77, 1.59, -0.43),
           (0.99, 1.31, 1.23), (-0.99, 1.31, 1.23)],
          0.045, "dark_glass", 0.010)
    for side in (-1.0, 1.0):
        extruded_side("Cockpit_SideGlass",
                      [(-1.12, 1.27), (-0.48, 1.59), (0.36, 1.59),
                       (1.14, 1.28)],
                      side * 1.025, 0.040, "dark_glass", 0.008)
        beam("Canopy_A_Pillar", (side * 1.02, 1.24, -1.18),
             (side * 0.79, 1.63, -0.44), 0.115, 0.13, "titanium_edge", 0.010)
        beam("Canopy_C_Pillar", (side * 1.04, 1.28, 1.20),
             (side * 0.79, 1.63, -0.43), 0.12, 0.14, "gunmetal", 0.010)
        beam("Canopy_Beltline", (side * 1.08, 1.28, -1.08),
             (side * 1.08, 1.28, 1.10), 0.038, 0.046, "titanium_edge", 0.004)
        box("Canopy_RoofSideArmour", (0.13, 0.085, 1.05),
            (side * 0.82, 1.62, 0.04), "graphite_mid", bevel=0.012)
        box("Canopy_WindowLowerTrim", (0.055, 0.045, 1.95),
            (side * 1.095, 1.245, 0.03), "titanium_edge", bevel=0.005)
        for index in range(5):
            box("Canopy_FrameFastener", (0.025, 0.028, 0.030),
                (side * 1.11, 1.30, -0.78 + index * 0.39),
                "gunmetal", bevel=0.002)
    box("Canopy_RoofShell", (1.62, 0.105, 0.94),
        (0.0, 1.635, -0.02), "graphite_armour", bevel=0.020)
    box("Canopy_RoofInset", (1.34, 0.048, 0.73),
        (0.0, 1.715, -0.02), "graphite_mid", bevel=0.012)
    box("Canopy_EmeraldSpineBed", (0.17, 0.025, 0.70),
        (0.0, 1.748, -0.02), "carbon_black", bevel=0.004)
    for index in range(9):
        box("Canopy_EmeraldRoofPixels", (0.060, 0.025, 0.045),
            (0.0, 1.778, -0.34 + index * 0.080),
            "mint_energy" if index % 3 == 0 else "emerald_energy",
            bevel=0.002)
    for side in (-1.0, 1.0):
        box("Roof_ReactorPodBase", (0.25, 0.07, 0.31),
            (side * 0.54, 1.70, 0.08), "carbon_black", bevel=0.008)
        box("Roof_ReactorPodArmour", (0.19, 0.055, 0.24),
            (side * 0.54, 1.75, 0.08), "gunmetal", bevel=0.007)
        box("Roof_ReactorPodLens", (0.095, 0.028, 0.14),
            (side * 0.54, 1.785, 0.08), "emerald_energy", bevel=0.004)
    for index in range(10):
        z = 0.28 + index * 0.105
        y = 1.54 - index * 0.014
        box("Fastback_RearCoolingStep", (1.18, 0.032, 0.065),
            (0.0, y, z), "carbon_black", bevel=0.003)
        box("Fastback_RearCoolingFin", (1.08, 0.032, 0.025),
            (0.0, y + 0.032, z), "titanium_edge", bevel=0.002)



def build_cockpit_interior():
    """Add a readable, engineered two-seat cockpit beneath the smoked canopy."""
    # The tub, rear bulkhead and centre spine make the cabin feel constructed,
    # not like loose props floating inside a dark glass shell.
    box("Cabin_CarbonFloorTub", (1.78, 0.105, 2.02),
        (0.0, 0.835, 0.24), "carbon_black", bevel=0.024)
    box("Cabin_RearBulkhead", (1.70, 0.48, 0.12),
        (0.0, 1.105, 1.13), "graphite_armour", bevel=0.018)
    box("Cabin_RearBulkheadInset", (1.30, 0.25, 0.035),
        (0.0, 1.16, 1.058), "carbon_black", bevel=0.006)
    box("Cabin_CentreTransmissionTunnel", (0.34, 0.20, 1.22),
        (0.0, 0.965, 0.20), "graphite_armour", bevel=0.018)
    box("Cabin_CentreTunnelAlloyRail", (0.055, 0.035, 1.04),
        (0.0, 1.075, 0.22), "titanium_edge", bevel=0.004)

    # Twin sculpted bucket seats: carbon shells, stepped cushions, bolsters,
    # adjustable headrests and restrained multi-point harness hardware.
    for side in (-1.0, 1.0):
        x = side * 0.435
        seat_rotation = (math.radians(11.0), 0.0, 0.0)
        box("Seat_CarbonOuterShell", (0.66, 0.64, 0.15),
            (x, 1.185, 0.53), "carbon_black",
            rotation=seat_rotation, bevel=0.022)
        box("Seat_BackrestGraphiteCushion", (0.535, 0.54, 0.095),
            (x, 1.185, 0.515), "graphite_mid",
            rotation=seat_rotation, bevel=0.030)
        box("Seat_LumbarInset", (0.34, 0.25, 0.035),
            (x, 1.155, 0.442), "graphite_armour",
            rotation=seat_rotation, bevel=0.010)
        box("Seat_BaseCarbonPan", (0.65, 0.13, 0.74),
            (x, 0.945, 0.18), "carbon_black", bevel=0.018)
        box("Seat_BaseCushion", (0.54, 0.105, 0.63),
            (x, 0.995, 0.16), "graphite_mid", bevel=0.022)
        for bolster_side in (-1.0, 1.0):
            box("Seat_BaseSideBolster", (0.095, 0.18, 0.62),
                (x + bolster_side * 0.245, 1.035, 0.17),
                "graphite_armour", bevel=0.016)
            box("Seat_BackSideBolster", (0.105, 0.38, 0.48),
                (x + bolster_side * 0.235, 1.205, 0.535),
                "graphite_armour", rotation=seat_rotation, bevel=0.016)
        box("Seat_HeadrestCarbonShell", (0.45, 0.17, 0.15),
            (x, 1.405, 0.79), "carbon_black", bevel=0.018)
        box("Seat_HeadrestCushion", (0.34, 0.105, 0.065),
            (x, 1.405, 0.705), "graphite_mid", bevel=0.012)
        # A small, consistent shoulder-slot motif makes the seats read as
        # purposeful performance components without adding logos or text.
        box("Seat_ShoulderSlot", (0.18, 0.045, 0.025),
            (x, 1.325, 0.603), "carbon_black",
            rotation=seat_rotation, bevel=0.004)
        for harness_side in (-1.0, 1.0):
            beam("Seat_HarnessShoulderStrap",
                 (x + harness_side * 0.145, 1.345, 0.45),
                 (x + harness_side * 0.045, 1.035, 0.08),
                 0.034, 0.018, "gunmetal", 0.003)
        box("Seat_CentralHarnessLatch", (0.105, 0.055, 0.055),
            (x, 1.055, 0.07), "mint_energy", bevel=0.006)
        box("Seat_OuterMount", (0.065, 0.09, 0.34),
            (x + side * 0.33, 0.89, 0.28), "titanium_edge", bevel=0.006)

    # The upper dash follows the low windscreen line. Separate binnacles and
    # recessed displays give the driver and passenger distinct interfaces.
    box("Dashboard_CarbonMainShell", (1.88, 0.16, 0.43),
        (0.0, 1.155, -0.79), "carbon_black", bevel=0.026)
    box("Dashboard_GraphiteUpperSkin", (1.78, 0.075, 0.30),
        (0.0, 1.265, -0.765), "graphite_mid", bevel=0.016)
    box("Dashboard_AlloyLeadingRail", (1.68, 0.035, 0.045),
        (0.0, 1.305, -0.895), "titanium_edge", bevel=0.004)
    for vent_x in (-0.69, -0.34, 0.34, 0.69):
        box("Dashboard_AirVentSocket", (0.22, 0.072, 0.035),
            (vent_x, 1.295, -0.585), "carbon_black", bevel=0.004)
        for slat in range(3):
            box("Dashboard_AirVentSlat", (0.17, 0.012, 0.018),
                (vent_x, 1.295 + (slat - 1) * 0.022, -0.608),
                "gunmetal", bevel=0.002)

    # Driver instrument cluster and two centre-stack displays face the cabin.
    box("Dashboard_DriverDisplayHousing", (0.64, 0.19, 0.055),
        (-0.49, 1.355, -0.535), "graphite_armour", bevel=0.012)
    box("Dashboard_DriverDisplayGlass", (0.54, 0.125, 0.025),
        (-0.49, 1.36, -0.493), "dark_glass", bevel=0.004)
    for pixel in range(7):
        box("Dashboard_ClusterPixel", (0.045, 0.018, 0.012),
            (-0.68 + pixel * 0.063, 1.355 + (0.018 if pixel % 2 == 0 else -0.012), -0.477),
            "mint_energy" if pixel in (0, 3, 6) else "emerald_energy",
            bevel=0.0015)
    box("Dashboard_CentralDisplayHousing", (0.39, 0.28, 0.065),
        (0.0, 1.39, -0.535), "carbon_black", bevel=0.012)
    box("Dashboard_CentralDisplayGlass", (0.32, 0.215, 0.022),
        (0.0, 1.39, -0.492), "dark_glass", bevel=0.003)
    for row in range(3):
        for column in range(4):
            box("Dashboard_CentralDisplayPixel", (0.035, 0.018, 0.010),
                (-0.105 + column * 0.070, 1.445 - row * 0.050, -0.478),
                "mint_energy" if (row + column) % 3 == 0 else "emerald_energy",
                bevel=0.001)
    box("Dashboard_PassengerStatusPanel", (0.35, 0.105, 0.040),
        (0.58, 1.345, -0.535), "carbon_black", bevel=0.006)
    for pixel in range(5):
        box("Dashboard_PassengerStatusPixel", (0.035, 0.025, 0.012),
            (0.45 + pixel * 0.065, 1.345, -0.508),
            "emerald_energy", bevel=0.001)

    # A compact three-spoke steering wheel, hub and column sit in front of
    # the driver's display. Its ring plane is vertical in the Y-up vehicle.
    beam("Steering_Column", (-0.49, 1.30, -0.575),
         (-0.49, 1.315, -0.365), 0.060, 0.060, "gunmetal", 0.008)
    torus("Steering_ThreeSpokeRim", 0.178, 0.020,
          (-0.49, 1.335, -0.345), "titanium_edge")
    cylinder("Steering_CentreHub", 0.068, 0.045,
             (-0.49, 1.335, -0.345), "graphite_armour",
             vertices=16, bevel=0.004)
    beam("Steering_LeftSpoke", (-0.49, 1.335, -0.345),
         (-0.645, 1.335, -0.345), 0.032, 0.026, "gunmetal", 0.003)
    beam("Steering_RightSpoke", (-0.49, 1.335, -0.345),
         (-0.335, 1.335, -0.345), 0.032, 0.026, "gunmetal", 0.003)
    beam("Steering_LowerSpoke", (-0.49, 1.335, -0.345),
         (-0.49, 1.19, -0.345), 0.032, 0.026, "gunmetal", 0.003)
    box("Steering_EmeraldHubBadge", (0.055, 0.055, 0.018),
        (-0.49, 1.335, -0.315), "mint_energy", bevel=0.002)

    # Centre controls: stepped switch bank, selector and two covered sockets.
    box("Console_UpperControlBridge", (0.42, 0.09, 0.42),
        (0.0, 1.105, -0.095), "graphite_armour", bevel=0.012)
    box("Console_CarbonSwitchRecess", (0.32, 0.025, 0.30),
        (0.0, 1.158, -0.095), "carbon_black", bevel=0.004)
    for switch in range(5):
        x = -0.12 + switch * 0.060
        box("Console_MachinedToggle", (0.028, 0.045, 0.060),
            (x, 1.188, -0.15), "titanium_edge", bevel=0.003)
        box("Console_SwitchStatusPixel", (0.018, 0.012, 0.018),
            (x, 1.213, -0.15), "mint_energy" if switch == 2 else "emerald_energy",
            bevel=0.001)
    box("Console_GearSelectorSocket", (0.18, 0.055, 0.21),
        (0.0, 1.085, 0.32), "carbon_black", bevel=0.010)
    beam("Console_GearSelectorStem", (0.0, 1.105, 0.34),
         (0.0, 1.245, 0.42), 0.035, 0.035, "gunmetal", 0.004)
    box("Console_GearSelectorGrip", (0.12, 0.075, 0.12),
        (0.0, 1.245, 0.42), "titanium_edge", bevel=0.010)
    for side in (-1.0, 1.0):
        box("Console_CoveredControlSocket", (0.10, 0.035, 0.12),
            (side * 0.13, 1.11, 0.52), "carbon_black", bevel=0.006)
        cylinder("Console_SocketCap", 0.032, 0.028,
                 (side * 0.13, 1.135, 0.52), "emerald_energy",
                 vertices=12, bevel=0.002)

    # Under-dash pedal box and two machined pedal faces complete the driver's
    # footwell without intruding into the front wheel or chassis envelope.
    box("Footwell_PedalHousing", (0.55, 0.12, 0.32),
        (-0.46, 0.91, -1.015), "carbon_black", bevel=0.012)
    for pedal_index in range(2):
        pedal_x = -0.61 + pedal_index * 0.17
        box("Footwell_MachinedPedal", (0.095, 0.035, 0.16),
            (pedal_x, 0.945, -1.16), "titanium_edge",
            rotation=(math.radians(-12.0), 0.0, 0.0), bevel=0.006)
        for grip in range(3):
            box("Footwell_PedalGrip", (0.060, 0.012, 0.018),
                (pedal_x, 0.968, -1.19 + grip * 0.045),
                "carbon_black", bevel=0.0015)

    # Door cards are inset under the side glazing, with an armrest and pixel
    # switch strip on each side. Keep them below the window line.
    for side in (-1.0, 1.0):
        box("DoorCard_InnerArmour", (0.075, 0.23, 1.13),
            (side * 0.925, 1.055, 0.18), "graphite_armour", bevel=0.012)
        box("DoorCard_CarbonArmrest", (0.13, 0.075, 0.72),
            (side * 0.835, 1.105, 0.20), "carbon_black", bevel=0.010)
        box("DoorCard_MachinedArmrestEdge", (0.035, 0.025, 0.64),
            (side * 0.765, 1.145, 0.20), "titanium_edge", bevel=0.003)
        for control in range(4):
            box("DoorCard_WindowControlPixel", (0.025, 0.018, 0.035),
                (side * 0.79, 1.16, -0.06 + control * 0.095),
                "mint_energy" if control == 0 else "emerald_energy",
                bevel=0.0015)

    # A low, braced rear cross-member ties the shoulder area together beneath
    # the fastback glass and finishes the cabin transition into the rear deck.
    beam("Cabin_RearBraceLeft", (-0.78, 1.32, 0.96),
         (-0.72, 1.48, 1.13), 0.045, 0.045, "gunmetal", 0.006)
    beam("Cabin_RearBraceRight", (0.78, 1.32, 0.96),
         (0.72, 1.48, 1.13), 0.045, 0.045, "gunmetal", 0.006)
    beam("Cabin_RearBraceCrossbar", (-0.72, 1.48, 1.13),
         (0.72, 1.48, 1.13), 0.045, 0.045, "titanium_edge", 0.006)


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
                (x, 1.095, 2.855), "mint_energy", bevel=0.003)
            box("Rear_TailLampLowerPixel", (0.085, 0.055, 0.040),
                (x, 0.985, 2.855), "emerald_energy", bevel=0.003)
        box("Rear_ReverseLamp", (0.14, 0.045, 0.035),
            (side * 1.02, 0.90, 2.84), "white_emissive", bevel=0.003)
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
    global STUDIO_COLLECTION
    STUDIO_COLLECTION = bpy.data.collections.new("STUDIO_PREVIEW_ONLY")
    bpy.context.scene.collection.children.link(STUDIO_COLLECTION)

    def studio_obj(obj):
        move_to_collection(obj, STUDIO_COLLECTION)
        return obj

    # Match the Emerald Circuit reference stage exactly: square warm ceramic,
    # dark recessed undercut and a fine 0.5 m grout grid.
    material("Preview_grout", (0.48, 0.44, 0.37), 0.0, 1.0)
    material("Preview_ceramic", (0.72, 0.68, 0.59), 0.035, 0.88)
    material("Preview_undercut", (0.16, 0.15, 0.13), 0.20, 0.52)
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
    floor_mat.diffuse_color = (0.87, 0.83, 0.76, 1.0)
    floor_mat.use_nodes = True
    floor_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
    floor_bsdf.inputs["Base Color"].default_value = (0.87, 0.83, 0.76, 1.0)
    floor_bsdf.inputs["Roughness"].default_value = 0.92
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0.0, -0.72, 0.0))
    bpy.context.object.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    studio_obj(bpy.context.object)
    bpy.context.object.name = "Preview_floor"
    bpy.context.object.data.materials.append(floor_mat)

    world = bpy.data.worlds.new("Warm_reference_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.90, 0.84, 0.74, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.70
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

    area_light("Large_warm_key", (-5.5, 8.0, -5.0), 1250, 6.0, (1.0, 0.91, 0.79), (0, 0.8, 0))
    area_light("Cool_soft_fill", (5.0, 4.5, -1.0), 850, 5.0, (0.72, 0.86, 1.0), (0, 1.0, 0))
    area_light("Rear_edge_light", (1.0, 5.5, 5.0), 1050, 4.0, (0.75, 1.0, 0.92), (0, 0.8, 0))

    camera_data = bpy.data.cameras.new("Reference_three_quarter_camera")
    camera = bpy.data.objects.new("Reference_three_quarter_camera", camera_data)
    STUDIO_COLLECTION.objects.link(camera)
    camera.location = (-6.55, 4.85, -7.55)
    target = Vector((0.0, 0.98, 0.0))
    # Blender's scene is Z-up by default, but this model is authored Y-up.
    # Build the camera basis explicitly so the ground plane stays horizontal
    # and the vehicle's Y axis is vertical in the final review render.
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
    scene.eevee.gtao_distance = 2.4
    scene.eevee.gtao_factor = 1.35
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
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
    bounds = []
    for obj in mesh_objects:
        for corner in obj.bound_box:
            bounds.append(obj.matrix_world @ Vector(corner))
    extents = [max(v[i] for v in bounds) - min(v[i] for v in bounds) for i in range(3)]
    result = {
        "asset": "VEH-001",
        "generator": "Blender Python parametric loft, boolean wheel wells and stepped armour build",
        "mesh_batches": len(mesh_objects),
        "wheel_pivots": sorted(p.name for p in WHEEL_PIVOTS),
        "vertices": vertices,
        "faces": faces,
        "materials": material_names,
        "dimensions_xyz": [round(v, 4) for v in extents],
        "glb": str(GLB_PATH.relative_to(ROOT)),
        "preview": str(PREVIEW_PATH.relative_to(ROOT)),
    }
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("EMERALD_SUPERCAR_AUDIT=" + json.dumps(result, sort_keys=True))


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
    build_body_panels()
    build_cockpit()
    build_cockpit_interior()
    build_lighting_and_badges()
    car_objects = batch_by_material()
    make_preview(car_objects)
    export_glb(car_objects)
    write_audit(car_objects)
    assert len(WHEEL_PIVOTS) == 4, f"Expected four wheel pivots, found {len(WHEEL_PIVOTS)}"
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH), check_existing=False)
    print("Saved editable Blender project:", BLEND_PATH)
    print("Exported Emerald Circuit Supercar:", GLB_PATH)
    print("Rendered Emerald Circuit preview:", PREVIEW_PATH)

if __name__ == "__main__":
    main()
