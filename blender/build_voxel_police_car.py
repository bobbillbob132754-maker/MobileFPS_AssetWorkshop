"""Reference-led, high-detail voxel/pixel-block police interceptor.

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
GLB_PATH = ROOT / "godot" / "assets" / "voxel_police_car.glb"
PREVIEW_PATH = ROOT / "previews" / "voxel_police_interceptor.png"
AUDIT_PATH = ROOT / "previews" / "voxel_police_interceptor_audit.json"

# Vehicle coordinates: X = width, Y = up, Z = length; nose points toward -Z.
WHEEL_Z = (-1.62, 1.62)
WHEEL_Y = 0.545
WHEEL_X = 1.18
PARTS = []
MATERIALS = {}
CAR_COLLECTION = None
STUDIO_COLLECTION = None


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
    # Reference palette: near-black graphite and charcoal metal, cool police
    # ivory panels, smoked glazing, blue/red emergency light and cyan wheel energy.
    material("graphite_armour", (0.018, 0.025, 0.034), 0.70, 0.34)
    material("graphite_mid", (0.065, 0.078, 0.092), 0.74, 0.31)
    material("carbon_black", (0.006, 0.009, 0.013), 0.28, 0.52)
    material("gunmetal", (0.105, 0.125, 0.15), 0.82, 0.27)
    material("titanium_edge", (0.43, 0.49, 0.54), 0.90, 0.22)
    material("police_ivory", (0.88, 0.89, 0.85), 0.24, 0.30)
    material("dark_glass", (0.006, 0.024, 0.039), 0.62, 0.12)
    material("rubber", (0.008, 0.010, 0.013), 0.015, 0.94)
    material("brake_ceramic", (0.16, 0.19, 0.22), 0.62, 0.36)
    material("mint_energy", (0.025, 0.48, 0.61), 0.02, 0.18, (0.015, 0.44, 0.70), 2.5)
    material("cyan_lamp", (0.16, 0.72, 0.92), 0.02, 0.18, (0.08, 0.56, 0.82), 2.6)
    # Wheel rings use a darker, lower-energy cyan so the machined rim stays visible.
    material("wheel_energy", (0.018, 0.17, 0.21), 0.34, 0.30, (0.006, 0.085, 0.12), 1.15)
    material("police_blue", (0.012, 0.12, 0.88), 0.02, 0.17, (0.008, 0.08, 0.86), 4.6)
    material("police_red", (0.92, 0.022, 0.032), 0.02, 0.17, (0.88, 0.009, 0.015), 4.6)
    material("amber_detail", (1.0, 0.36, 0.045), 0.12, 0.23, (1.0, 0.19, 0.018), 2.0)
    material("white_emissive", (0.92, 0.97, 1.0), 0.02, 0.16, (0.68, 0.83, 1.0), 3.4)



def register(obj, name, mat_name, bevel=0.0):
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
    return mesh_object("PoliceMuscleCar_SculptedVoxelHull", verts, faces,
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
    x = side * WHEEL_X
    y = WHEEL_Y
    axle = (0.0, math.pi / 2.0, 0.0)

    # Wide rubber carcass with two staggered rows of raised block tread.
    cylinder("Tyre_Carcass", 0.535, 0.47, (x, y, z), "rubber", axle, 32, 0.022)
    for row in (-1.0, 1.0):
        tread_x = x + row * 0.095
        for lug in range(28):
            angle = math.tau * lug / 28.0
            lug_y = y + math.cos(angle) * 0.535
            lug_z = z + math.sin(angle) * 0.535
            box("Tyre_SteppedTreadBlock", (0.205, 0.075, 0.115),
                (tread_x, lug_y, lug_z), "rubber",
                rotation=(angle, 0.0, 0.0), bevel=0.007)

    # Sidewall ring, raised lettering-like pads and rim shoulder.
    visible_x = x + side * 0.255
    torus("Tyre_SidewallBead", 0.462, 0.025, (visible_x, y, z),
          "gunmetal", axle)
    torus("Tyre_OuterShoulder", 0.414, 0.018, (x + side * 0.265, y, z),
          "carbon_black", axle)
    for mark in range(16):
        angle = math.tau * mark / 16.0
        my = y + math.cos(angle) * 0.485
        mz = z + math.sin(angle) * 0.485
        box("Tyre_SidewallPixel", (0.018, 0.045, 0.052),
            (x + side * 0.269, my, mz), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.003)

    # Layered machined rim, rotor, turbine hub and chunky six-spoke geometry.
    cylinder("Rim_OuterBarrel", 0.394, 0.10, (x + side * 0.267, y, z),
             "gunmetal", axle, 16, 0.012)
    torus("Rim_PolishedLip", 0.378, 0.025, (x + side * 0.325, y, z),
          "titanium_edge", axle)
    cylinder("Brake_Rotor", 0.330, 0.045, (x + side * 0.292, y, z),
             "brake_ceramic", axle, 32, 0.006)
    torus("Rim_CyanEnergyTrack", 0.305, 0.022,
          (x + side * 0.345, y, z), "wheel_energy", axle)

    for spoke in range(6):
        angle = math.tau * spoke / 6.0 + 0.16
        spoke_y = y + math.cos(angle) * 0.205
        spoke_z = z + math.sin(angle) * 0.205
        box("Rim_TurbineSpoke", (0.085, 0.075, 0.285),
            (x + side * 0.348, spoke_y, spoke_z), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.012)
        # Segmented light pixels are embedded in the spoke ends, not floating.
        for offset in (-0.055, 0.055):
            sy = y + math.cos(angle) * (0.345 + offset)
            sz = z + math.sin(angle) * (0.345 + offset)
            box("Rim_EmitterPixel", (0.045, 0.045, 0.055),
                (x + side * 0.365, sy, sz), "wheel_energy", bevel=0.004)

    cylinder("Rim_CentralLock", 0.175, 0.10,
             (x + side * 0.365, y, z), "carbon_black", axle, 16, 0.008)
    cylinder("Rim_CentreCap", 0.105, 0.11,
             (x + side * 0.425, y, z), "wheel_energy", axle, 16, 0.008)
    torus("Rim_HubRetainer", 0.132, 0.012,
          (x + side * 0.425, y, z), "titanium_edge", axle)
    for bolt in range(10):
        angle = math.tau * bolt / 10.0
        by = y + math.cos(angle) * 0.265
        bz = z + math.sin(angle) * 0.265
        cylinder("Rim_LockBolt", 0.016, 0.028,
                 (x + side * 0.382, by, bz), "police_ivory", axle, 8, 0.002)

    # Brake caliper and visible suspension arms behind the wheel face.
    box("Brake_Caliper", (0.12, 0.22, 0.18),
        (x + side * 0.18, y + 0.18, z - 0.22), "amber_detail", bevel=0.012)
    beam("Suspension_UpperControlArm",
         (side * 0.89, y + 0.47, z - 0.20),
         (side * 0.70, y + 0.16, z - 0.35),
         0.060, 0.065, "titanium_edge")
    beam("Suspension_LowerControlArm",
         (side * 0.92, y - 0.18, z + 0.20),
         (side * 0.70, y - 0.04, z + 0.34),
         0.060, 0.065, "gunmetal")


def add_arch(side, z):
    # Fine stepped fender lips use a smaller voxel scale, so they read as one
    # continuous rolled wheel arch rather than a row of oversized cubes.
    for segment in range(21):
        angle = math.pi * (segment + 0.5) / 21.0
        cy = WHEEL_Y + 0.665 * math.sin(angle)
        cz = z + 0.665 * math.cos(angle)
        box("Fender_OuterVoxelArch", (0.125, 0.082, 0.135),
            (side * 1.285, cy, cz), "graphite_mid",
            rotation=(angle, 0.0, 0.0), bevel=0.007)
        box("Fender_InnerGunmetalLip", (0.045, 0.052, 0.105),
            (side * 1.365, cy, cz), "gunmetal",
            rotation=(angle, 0.0, 0.0), bevel=0.004)
        if segment % 4 == 1:
            box("Fender_RedBlueFastener", (0.026, 0.030, 0.034),
                (side * 1.402, cy + 0.018, cz),
                "police_blue" if segment % 2 else "police_red", bevel=0.0025)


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

    # Deep lower chassis and stepped rocker protection.
    box("Carbon_Floorpan", (2.20, 0.28, 4.92), (0.0, 0.42, 0.0),
        "carbon_black", bevel=0.035)
    box("Lower_SillCrossMember", (2.42, 0.16, 4.10), (0.0, 0.48, 0.08),
        "gunmetal", bevel=0.025)

    for side in (-1.0, 1.0):
        box("Rocker_Armour", (0.18, 0.22, 3.58),
            (side * 1.265, 0.58, 0.04), "carbon_black", bevel=0.035)
        box("Rocker_TitaniumEdge", (0.055, 0.055, 3.34),
            (side * 1.365, 0.51, 0.04), "titanium_edge", bevel=0.008)
        box("Rocker_WhitePoliceStripe", (0.035, 0.075, 2.65),
            (side * 1.372, 0.68, 0.10), "police_ivory", bevel=0.005)

        # Central white police door armour is inset between graphite body seams.
        door = [(-0.98, 0.75), (-0.88, 1.13), (0.72, 1.13),
                (0.98, 0.78), (0.75, 0.66), (-0.79, 0.66)]
        extruded_side("Police_DoorIvoryArmour", door, side * 1.285, 0.075,
                      "police_ivory", 0.018)
        # Individual front/rear door seams and raised beltline trims.
        box("Door_FrontSeam", (0.035, 0.36, 0.045),
            (side * 1.333, 0.88, -0.82), "gunmetal", bevel=0.004)
        box("Door_RearSeam", (0.035, 0.36, 0.045),
            (side * 1.333, 0.88, 0.73), "gunmetal", bevel=0.004)
        box("Door_UpperBeltline", (0.035, 0.040, 1.62),
            (side * 1.337, 1.15, -0.08), "carbon_black", bevel=0.004)
        box("Door_LowerBead", (0.035, 0.035, 1.42),
            (side * 1.337, 0.69, -0.02), "titanium_edge", bevel=0.004)

        # Readable POLICE wordmark and a smaller unit code are voxel geometry.
        pixel_word("POLICE", side, 1.045, 0.03, "graphite_armour", 0.035)
        pixel_word("UNIT 07", side, 0.785, 0.03, "gunmetal", 0.021)

        # Shield crest, handles, hinge blocks and inset door-mounted equipment.
        extruded_side("Police_ShieldBadge",
                      [(-0.73, 1.08), (-0.48, 1.08), (-0.43, 0.91),
                       (-0.60, 0.80), (-0.78, 0.91)],
                      side * 1.345, 0.030, "graphite_armour", 0.006)
        box("Police_ShieldBlueCore", (0.028, 0.085, 0.10),
            (side * 1.366, 0.945, -0.605), "police_blue", bevel=0.005)
        box("Door_HandleHousing", (0.045, 0.055, 0.18),
            (side * 1.366, 1.075, 0.53), "carbon_black", bevel=0.008)
        box("Door_HandleAlloy", (0.030, 0.025, 0.13),
            (side * 1.393, 1.085, 0.53), "titanium_edge", bevel=0.004)
        for hinge_z in (-0.72, 0.58):
            for hinge_y in (0.76, 1.05):
                box("Door_HingeBlock", (0.035, 0.070, 0.055),
                    (side * 1.36, hinge_y, hinge_z), "gunmetal", bevel=0.004)

        # Side circuits alternate red/blue in short, deliberate stepped runs.
        side_pixel_track("Door_BlueCircuit", side,
                         [(1.20, -1.02), (1.20, -0.80), (1.26, -0.63),
                          (1.26, -0.30), (1.20, -0.17)], "police_blue", 0.036)
        side_pixel_track("Door_RedCircuit", side,
                         [(1.18, 0.98), (1.18, 0.76), (1.26, 0.61),
                          (1.26, 0.35), (1.20, 0.20)], "police_red", 0.036)
        side_pixel_track("RearQuarterBlueTrace", side,
                         [(1.22, 1.02), (1.22, 1.25), (1.12, 1.42),
                          (1.12, 1.82), (1.19, 2.04)], "police_blue", 0.037)
        side_pixel_track("FrontFenderRedTrace", side,
                         [(1.19, -2.18), (1.19, -1.98), (1.27, -1.82),
                          (1.27, -1.52), (1.19, -1.35)], "police_red", 0.037)

        # Stepped fender caps sit over the wheel openings and connect into
        # the shoulder line, with separate dark and alloy edge layers.
        box("Front_FenderCrown", (0.18, 0.16, 1.10),
            (side * 1.245, 1.265, -1.68), "graphite_armour", bevel=0.025)
        box("Front_FenderTopInset", (0.10, 0.055, 0.82),
            (side * 1.34, 1.365, -1.68), "gunmetal", bevel=0.012)
        box("Rear_FenderCrown", (0.18, 0.16, 1.12),
            (side * 1.235, 1.245, 1.68), "graphite_armour", bevel=0.025)
        box("Rear_FenderTopInset", (0.10, 0.055, 0.82),
            (side * 1.33, 1.345, 1.68), "gunmetal", bevel=0.012)
        for wheel_z in WHEEL_Z:
            add_arch(side, wheel_z)
            add_wheel(side, wheel_z)

        # Fender side vents and small fastener rows add assembly depth.
        box("FrontHaunch_VentBed", (0.038, 0.17, 0.30),
            (side * 1.345, 0.91, -2.27), "carbon_black", bevel=0.006)
        for vent in range(5):
            box("FrontHaunch_VentSlat", (0.045, 0.028, 0.25),
                (side * 1.37, 0.82 + vent * 0.045, -2.27),
                "titanium_edge", bevel=0.004)
        for fastener in range(8):
            box("QuarterPanel_Fastener", (0.025, 0.030, 0.030),
                (side * 1.30, 1.04, 1.02 + fastener * 0.15),
                "titanium_edge", bevel=0.003)

    # Hood is a stack of large panels with smaller vent bridges and pixel tracks.
    box("Hood_MainPanel", (2.05, 0.105, 1.45), (0.0, 1.355, -2.00),
        "graphite_armour", bevel=0.045)
    box("Hood_CentreSpine", (0.30, 0.075, 1.23),
        (0.0, 1.445, -1.98), "gunmetal", bevel=0.022)
    box("Hood_CentreReflectiveRidge", (0.065, 0.030, 1.13),
        (0.0, 1.495, -1.98), "titanium_edge", bevel=0.008)
    for side in (-1.0, 1.0):
        box("Hood_VentRecess", (0.34, 0.035, 0.52),
            (side * 0.69, 1.425, -1.96), "carbon_black", bevel=0.012)
        for slat in range(6):
            box("Hood_VentLouvre", (0.285, 0.045, 0.050),
                (side * 0.69, 1.463, -2.19 + slat * 0.092),
                "titanium_edge", bevel=0.006)
        box("Hood_AuxiliaryVent", (0.20, 0.035, 0.42),
            (side * 0.91, 1.405, -2.42), "gunmetal", bevel=0.012)
        for slat in range(4):
            box("Hood_AuxiliaryVentSlat", (0.16, 0.025, 0.045),
                (side * 0.91, 1.432, -2.55 + slat * 0.09),
                "titanium_edge", bevel=0.004)

    # Blue and red pixel routes travel across the bonnet and meet the light units.
    top_pixel_track("Hood_BlueCircuit", [(-0.96, -2.58), (-0.82, -2.45),
                    (-0.82, -2.22), (-0.58, -2.02), (-0.58, -1.50),
                    (-0.42, -1.34)], 1.432, "police_blue", 0.038)
    top_pixel_track("Hood_RedCircuit", [(0.96, -2.58), (0.82, -2.45),
                    (0.82, -2.22), (0.58, -2.02), (0.58, -1.50),
                    (0.42, -1.34)], 1.432, "police_red", 0.038)
    top_pixel_track("Hood_BlueInnerTrace", [(-0.32, -2.52), (-0.24, -2.37),
                    (-0.24, -1.72), (-0.12, -1.50)], 1.503, "cyan_lamp", 0.034)
    top_pixel_track("Hood_RedInnerTrace", [(0.32, -2.52), (0.24, -2.37),
                    (0.24, -1.72), (0.12, -1.50)], 1.503, "police_red", 0.034)

    # Raised central induction scoop and pixel-tile armour fields give the hood
    # a second mechanical layer without turning the top into random cube clutter.
    box("Hood_ScoopArmourBase", (0.76, 0.095, 0.53),
        (0.0, 1.455, -1.58), "graphite_mid", bevel=0.024)
    box("Hood_ScoopRaisedCowl", (0.58, 0.105, 0.36),
        (0.0, 1.555, -1.58), "gunmetal", bevel=0.020)
    box("Hood_ScoopIntakeRecess", (0.44, 0.045, 0.095),
        (0.0, 1.625, -1.70), "carbon_black", bevel=0.008)
    for scoop_fin in range(7):
        box("Hood_ScoopIntakeFin", (0.035, 0.025, 0.075),
            (-0.165 + scoop_fin * 0.055, 1.651, -1.705),
            "titanium_edge", bevel=0.003)
    for side in (-1.0, 1.0):
        for row in range(7):
            for column in range(2):
                box("Hood_ArmourMicroTile", (0.066, 0.020, 0.062),
                    (side * (0.43 + column * 0.095), 1.423,
                     -2.42 + row * 0.135), "graphite_mid", bevel=0.004)

    # Rear deck cooling and a compact, structurally supported police aero wing.
    box("Rear_DeckArmour", (2.02, 0.12, 0.92),
        (0.0, 1.285, 1.96), "graphite_armour", bevel=0.038)
    box("Rear_DeckInset", (1.38, 0.09, 0.63),
        (0.0, 1.37, 1.98), "gunmetal", bevel=0.022)
    for row in range(5):
        for column in range(8):
            box("RearDeck_ArmourPixelTile", (0.072, 0.022, 0.058),
                (-0.49 + column * 0.14, 1.425, 1.72 + row * 0.105),
                "graphite_mid", bevel=0.004)
    for side in (-1.0, 1.0):
        box("RearDeck_VentBed", (0.34, 0.025, 0.45),
            (side * 0.69, 1.425, 1.93), "carbon_black", bevel=0.008)
        for slat in range(5):
            box("RearDeck_CoolingFin", (0.29, 0.026, 0.045),
                (side * 0.69, 1.446, 1.77 + slat * 0.08),
                "titanium_edge", bevel=0.004)
        beam("Wing_SupportArm", (side * 0.76, 1.34, 2.13),
             (side * 0.84, 1.75, 2.43), 0.085, 0.095, "gunmetal", 0.010)
        beam("Wing_SupportHighlight", (side * 0.78, 1.44, 2.16),
             (side * 0.85, 1.72, 2.42), 0.028, 0.038, "titanium_edge", 0.003)
    box("Police_GT_RearWing", (2.34, 0.12, 0.30),
        (0.0, 1.79, 2.45), "graphite_armour", bevel=0.022)
    box("Wing_BlueSignalStrip", (0.55, 0.035, 0.035),
        (-0.82, 1.855, 2.45), "police_blue", bevel=0.004)
    box("Wing_RedSignalStrip", (0.55, 0.035, 0.035),
        (0.82, 1.855, 2.45), "police_red", bevel=0.004)
    for side in (-1.0, 1.0):
        for pixel in range(6):
            box("Wing_EndplatePixel", (0.030, 0.032, 0.045),
                (side * 1.15, 1.80 + pixel * 0.030, 2.45),
                "police_blue" if pixel % 2 == 0 else "police_red", bevel=0.003)

    # Front and rear underbody hardware: layered bumpers, impact bars and diffuser.
    box("Front_BumperCarbonCore", (2.34, 0.29, 0.20),
        (0.0, 0.70, -2.80), "carbon_black", bevel=0.028)
    box("Front_BumperIvoryBeam", (2.20, 0.105, 0.10),
        (0.0, 0.79, -2.91), "police_ivory", bevel=0.015)
    box("Front_Splitter", (2.48, 0.105, 0.46),
        (0.0, 0.405, -2.79), "carbon_black", bevel=0.020)
    box("Front_SplitterEdge", (2.36, 0.035, 0.045),
        (0.0, 0.365, -3.005), "titanium_edge", bevel=0.006)
    box("Rear_BumperCarbon", (2.15, 0.28, 0.19),
        (0.0, 0.67, 2.78), "carbon_black", bevel=0.025)
    box("Rear_Diffuser", (2.05, 0.23, 0.46),
        (0.0, 0.43, 2.67), "carbon_black", bevel=0.020)
    for fin in range(9):
        box("Rear_DiffuserFin", (0.045, 0.16, 0.36),
            (-0.90 + fin * 0.225, 0.31, 2.74), "titanium_edge", bevel=0.006)
    for side in (-1.0, 1.0):
        cylinder("Rear_ExhaustOuter", 0.105, 0.16,
                 (side * 0.78, 0.59, 2.82), "gunmetal",
                 (0.0, 0.0, 0.0), 12, 0.008)
        cylinder("Rear_ExhaustInner", 0.067, 0.17,
                 (side * 0.78, 0.59, 2.84), "carbon_black",
                 (0.0, 0.0, 0.0), 12, 0.004)



def build_cockpit():
    # Separate smoked windshield and rear glass planes with wide stepped framing.
    plate("Front_WindshieldGlass",
          [(-0.98, 1.30, -1.18), (0.98, 1.30, -1.18),
           (0.79, 1.96, -0.47), (-0.79, 1.96, -0.47)],
          0.050, "dark_glass", 0.012)
    plate("Rear_WindscreenGlass",
          [(-0.79, 1.96, 0.62), (0.79, 1.96, 0.62),
           (0.99, 1.31, 1.27), (-0.99, 1.31, 1.27)],
          0.050, "dark_glass", 0.012)

    for side in (-1.0, 1.0):
        extruded_side("Front_DoorGlass",
                      [(-1.08, 1.29), (-0.48, 1.90), (0.06, 1.90),
                       (0.06, 1.29)],
                      side * 1.035, 0.045, "dark_glass", 0.010)
        extruded_side("Rear_QuarterGlass",
                      [(0.18, 1.29), (0.18, 1.90), (0.60, 1.90),
                       (1.20, 1.29)],
                      side * 1.035, 0.045, "dark_glass", 0.010)

        beam("A_PillarArmour", (side * 1.08, 1.25, -1.21),
             (side * 0.82, 1.99, -0.46), 0.13, 0.15, "gunmetal", 0.012)
        beam("B_PillarArmour", (side * 1.08, 1.28, 0.10),
             (side * 0.84, 1.99, 0.10), 0.14, 0.15, "graphite_armour", 0.012)
        beam("C_PillarArmour", (side * 1.07, 1.29, 1.26),
             (side * 0.82, 1.98, 0.62), 0.13, 0.15, "gunmetal", 0.012)
        beam("Window_BeltlineAlloy", (side * 1.10, 1.31, -1.08),
             (side * 1.10, 1.31, 1.15), 0.045, 0.055, "titanium_edge", 0.006)
        # Raised rain gutters and pixel-fastener details.
        box("Roof_RainGutter", (0.055, 0.060, 1.55),
            (side * 0.92, 1.995, 0.10), "titanium_edge", bevel=0.006)
        for index in range(5):
            box("Window_FrameFastener", (0.028, 0.032, 0.035),
                (side * 1.13, 1.34, -0.75 + index * 0.39),
                "police_ivory", bevel=0.003)

    # The roof wears an ivory police stripe, dark roof cassette and instrument rails.
    box("Police_RoofIvoryPanel", (1.72, 0.13, 1.18),
        (0.0, 1.985, 0.08), "police_ivory", bevel=0.032)
    box("Roof_CarbonCentrePanel", (0.88, 0.07, 0.91),
        (0.0, 2.085, 0.10), "carbon_black", bevel=0.018)
    box("Roof_CyanCentreTrace", (0.055, 0.025, 0.78),
        (0.0, 2.13, 0.10), "cyan_lamp", bevel=0.004)
    for side in (-1.0, 1.0):
        for row in range(7):
            for column in range(2):
                box("Roof_ArmourMicroTile", (0.055, 0.020, 0.050),
                    (side * (0.25 + column * 0.095), 2.128,
                     -0.25 + row * 0.11), "graphite_mid", bevel=0.0035)
    for side in (-1.0, 1.0):
        box("Roof_SensorHousing", (0.14, 0.055, 0.25),
            (side * 0.61, 2.045, 0.10), "gunmetal", bevel=0.010)
        box("Roof_SensorLens", (0.075, 0.022, 0.13),
            (side * 0.61, 2.084, 0.10), "dark_glass", bevel=0.004)
        for pixel in range(3):
            box("Roof_SensorPixel", (0.030, 0.018, 0.035),
                (side * (0.56 + pixel * 0.045), 2.101, -0.01 + pixel * 0.055),
                "police_blue" if pixel % 2 == 0 else "police_red", bevel=0.002)

    # Low-profile segmented red/blue emergency bar with small stepped optics.
    box("Police_LightbarBase", (1.30, 0.075, 0.20),
        (0.0, 2.105, -0.30), "carbon_black", bevel=0.018)
    for index in range(8):
        x = -0.56 + index * 0.16
        material_name = "police_blue" if index < 4 else "police_red"
        box("Police_LightbarOptic", (0.112, 0.050, 0.125),
            (x, 2.168, -0.30), material_name, bevel=0.009)
        box("Police_LightbarLensRim", (0.120, 0.020, 0.138),
            (x, 2.136, -0.30), "titanium_edge", bevel=0.005)

    # A short, swept radio whip keeps the roof equipment compact.
    beam("Police_AntennaBase", (0.0, 2.045, 0.58),
         (0.0, 2.105, 0.61), 0.055, 0.055, "gunmetal", 0.006)
    beam("Police_AntennaWhip", (0.0, 2.105, 0.61),
         (0.0, 2.245, 0.70), 0.012, 0.012, "titanium_edge", 0.001)



def build_lighting_and_badges():
    # Deep recessed front grille with individually stepped horizontal/vertical
    # bars, segmented headlights and additional red/blue emergency modules.
    box("Front_GrilleRecess", (1.28, 0.33, 0.075),
        (0.0, 0.88, -2.93), "carbon_black", bevel=0.012)
    box("Front_GrilleUpperFrame", (1.42, 0.065, 0.08),
        (0.0, 1.055, -2.94), "titanium_edge", bevel=0.008)
    box("Front_GrilleLowerFrame", (1.42, 0.055, 0.08),
        (0.0, 0.705, -2.94), "gunmetal", bevel=0.008)
    for index in range(13):
        x = -0.57 + index * 0.095
        box("Front_GrilleVerticalSlat", (0.035, 0.265, 0.045),
            (x, 0.88, -2.975), "titanium_edge", bevel=0.004)
    for side in (-1.0, 1.0):
        # Main headlamp housing, three bright pixel optics and lower corner lamp.
        box("Headlamp_GunmetalHousing", (0.54, 0.20, 0.14),
            (side * 0.83, 1.055, -2.86), "gunmetal", bevel=0.020)
        box("Headlamp_CarbonSocket", (0.46, 0.12, 0.065),
            (side * 0.83, 1.065, -2.93), "carbon_black", bevel=0.008)
        for optic in range(4):
            box("Headlamp_WhitePixelOptic", (0.085, 0.075, 0.045),
                (side * 0.83 + (optic - 1.5) * 0.105, 1.07, -2.975),
                "white_emissive", bevel=0.006)
        box("Headlamp_OuterBlueMarker", (0.075, 0.15, 0.07),
            (side * 1.14, 0.98, -2.87), "police_blue", bevel=0.008)
        box("Front_BumperCornerArmor", (0.20, 0.23, 0.18),
            (side * 1.12, 0.69, -2.81), "gunmetal", bevel=0.020)
        box("Front_BumperPixelStrobe", (0.13, 0.06, 0.04),
            (side * 1.12, 0.82, -2.91),
            "police_blue" if side < 0 else "police_red", bevel=0.004)

        # Rear lamp clusters are layered into the rear quarter, not floating.
        box("Rear_TailLampSocket", (0.60, 0.17, 0.12),
            (side * 0.69, 1.045, 2.76), "carbon_black", bevel=0.012)
        box("Rear_TailLampRedBar", (0.48, 0.065, 0.045),
            (side * 0.69, 1.06, 2.835), "police_red", bevel=0.006)
        for pixel in range(5):
            box("Rear_TailLampPixel", (0.055, 0.075, 0.035),
                (side * 0.69 + (pixel - 2) * 0.09, 1.07, 2.86),
                "police_red", bevel=0.004)
        box("Rear_ReverseLamp", (0.18, 0.055, 0.04),
            (side * 0.91, 0.89, 2.83), "white_emissive", bevel=0.004)

        # Side mirror, mirror lens and a small blue/red repeater module.
        beam("Mirror_Support", (side * 1.03, 1.38, -0.92),
             (side * 1.34, 1.39, -0.92), 0.060, 0.060, "titanium_edge", 0.006)
        box("Mirror_OuterShell", (0.19, 0.14, 0.27),
            (side * 1.40, 1.41, -0.92), "graphite_armour", bevel=0.022)
        box("Mirror_Glass", (0.035, 0.078, 0.19),
            (side * 1.505, 1.42, -0.92), "dark_glass", bevel=0.006)
        box("Mirror_Repeater", (0.025, 0.045, 0.11),
            (side * 1.52, 1.39, -0.92),
            "police_blue" if side < 0 else "police_red", bevel=0.004)

        # Side skirts, door handle, service hatches and underbody details.
        box("Door_HandleSocket", (0.055, 0.060, 0.19),
            (side * 1.36, 1.09, 0.54), "carbon_black", bevel=0.006)
        box("Door_HandleMetal", (0.030, 0.027, 0.13),
            (side * 1.392, 1.10, 0.54), "titanium_edge", bevel=0.004)
        for index in range(5):
            box("Side_ServiceVent", (0.035, 0.045, 0.10),
                (side * 1.37, 0.77, -0.46 + index * 0.15),
                "titanium_edge", bevel=0.004)
        for index in range(4):
            box("Side_ArmorFastener", (0.025, 0.035, 0.035),
                (side * 1.37, 0.62, -0.75 + index * 0.48),
                "police_ivory", bevel=0.003)

        # Rear-quarter energy fragments continue the two-tone emergency trace.
        for index in range(9):
            box("RearQuarter_PolicePixel", (0.045, 0.05, 0.055),
                (side * 1.32, 1.03 + (index % 3) * 0.055, 1.18 + index * 0.12),
                "police_blue" if index % 2 == 0 else "police_red", bevel=0.004)

    # Twin front tow eyes, plate recess and lower intake trim.
    box("Front_NumberPlateSocket", (0.56, 0.12, 0.04),
        (0.0, 0.62, -2.92), "carbon_black", bevel=0.008)
    box("Front_NumberPlate", (0.46, 0.07, 0.025),
        (0.0, 0.63, -2.95), "police_ivory", bevel=0.004)
    for side in (-1.0, 1.0):
        box("Front_TowHook", (0.07, 0.09, 0.08),
            (side * 0.78, 0.48, -2.91), "titanium_edge", bevel=0.008)

    # Lower side emergency strip follows the sill in individual red/blue pixels.
    for side in (-1.0, 1.0):
        for index in range(18):
            mat_name = "police_blue" if index < 9 else "police_red"
            z = -1.30 + index * 0.12
            box("Rocker_EmergencyPixel", (0.025, 0.030, 0.040),
                (side * 1.385, 0.57, z), mat_name, bevel=0.002)



def batch_by_material():
    groups = {}
    for obj in list(PARTS):
        if obj.type != "MESH" or not obj.data.materials:
            continue
        key = obj.data.materials[0].name
        groups.setdefault(key, []).append(obj)
    batched = []
    for key, objects in groups.items():
        if len(objects) == 1:
            obj = objects[0]
        else:
            bpy.ops.object.select_all(action="DESELECT")
            for part in objects:
                part.select_set(True)
            bpy.context.view_layer.objects.active = objects[0]
            bpy.ops.object.join()
            obj = bpy.context.object
        obj.name = "VoxelPoliceInterceptor_" + key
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
    # The model is authored with Y as its convenient vertical axis for the
    # preview. Convert a copy to Blender's Z-up before glTF's Y-up conversion,
    # keeping the exported Godot model upright with its long axis along Z.
    export_collection = bpy.data.collections.new("TEMP_GLTF_EXPORT")
    bpy.context.scene.collection.children.link(export_collection)
    z_up_rotation = Matrix.Rotation(math.radians(90.0), 4, "X")
    export_objects = []
    for source in car_objects:
        obj = source.copy()
        obj.data = source.data.copy()
        export_collection.objects.link(obj)
        obj.data.transform(source.matrix_world)
        obj.data.transform(z_up_rotation)
        obj.matrix_world.identity()
        obj.name = source.name + "_Export"
        export_objects.append(obj)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in export_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = export_objects[0]
    GLB_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(GLB_PATH),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_yup=True,
    )
    for obj in export_objects:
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
        "asset": "VEH-002",
        "generator": "Blender parametric stepped-panel build",
        "mesh_batches": len(mesh_objects),
        "vertices": vertices,
        "faces": faces,
        "materials": material_names,
        "dimensions_xyz": [round(v, 4) for v in extents],
        "glb": str(GLB_PATH.relative_to(ROOT)),
        "preview": str(PREVIEW_PATH.relative_to(ROOT)),
    }
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("POLICE_CAR_AUDIT=" + json.dumps(result, sort_keys=True))


def main():
    global CAR_COLLECTION
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    CAR_COLLECTION = bpy.data.collections.new("VEH_002_POLICE_INTERCEPTOR")
    scene.collection.children.link(CAR_COLLECTION)
    build_materials()
    build_body_panels()
    build_cockpit()
    build_lighting_and_badges()
    car_objects = batch_by_material()
    make_preview(car_objects)
    export_glb(car_objects)
    write_audit(car_objects)
    print("Exported reference-led police interceptor:", GLB_PATH)
    print("Rendered art-direction preview:", PREVIEW_PATH)


if __name__ == "__main__":
    main()
