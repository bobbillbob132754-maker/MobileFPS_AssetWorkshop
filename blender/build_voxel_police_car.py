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
    material("graphite_armour", (0.027, 0.034, 0.043), 0.62, 0.30)
    material("carbon_black", (0.008, 0.012, 0.017), 0.25, 0.48)
    material("gunmetal", (0.105, 0.125, 0.145), 0.78, 0.30)
    material("titanium_edge", (0.34, 0.39, 0.42), 0.86, 0.23)
    material("police_ivory", (0.82, 0.84, 0.81), 0.22, 0.31)
    material("dark_glass", (0.018, 0.058, 0.082), 0.48, 0.14)
    material("rubber", (0.012, 0.015, 0.019), 0.02, 0.88)
    material("brake_ceramic", (0.19, 0.22, 0.24), 0.58, 0.38)
    material("mint_energy", (0.025, 0.82, 0.62), 0.05, 0.20, (0.025, 0.95, 0.70), 3.8)
    material("cyan_lamp", (0.12, 0.72, 1.0), 0.02, 0.18, (0.08, 0.68, 1.0), 5.2)
    material("police_blue", (0.015, 0.16, 1.0), 0.02, 0.16, (0.01, 0.12, 1.0), 6.0)
    material("police_red", (1.0, 0.025, 0.035), 0.02, 0.16, (1.0, 0.012, 0.02), 6.0)
    material("amber_detail", (1.0, 0.37, 0.045), 0.10, 0.22, (1.0, 0.18, 0.015), 2.0)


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
    # Cross-sections deliberately change width and height to form a low wedge.
    sections = [
        (-2.68, 0.90, 0.43, 0.77, 0.91),
        (-2.43, 1.05, 0.43, 0.91, 1.05),
        (-1.95, 1.20, 0.43, 1.02, 1.18),
        (-1.20, 1.27, 0.43, 1.01, 1.15),
        ( 0.80, 1.28, 0.43, 1.03, 1.16),
        ( 1.55, 1.22, 0.43, 1.00, 1.12),
        ( 2.28, 1.10, 0.43, 0.89, 1.00),
        ( 2.64, 0.94, 0.43, 0.79, 0.89),
    ]
    verts = []
    for z, w, bottom, shoulder, top in sections:
        ring = [
            (-w * 0.82, bottom), (-w, bottom + 0.12),
            (-w, shoulder), (-w * 0.80, top),
            ( w * 0.80, top), ( w, shoulder),
            ( w, bottom + 0.12), ( w * 0.82, bottom),
        ]
        verts.extend((x, y, z) for x, y in ring)
    faces = []
    ring_size = 8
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
    return mesh_object("Tapered_voxel_armour_hull", verts, faces, "graphite_armour", 0.018)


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
    # Carbon-rubber tyre, machined rim, stepped rings and luminous turbine hub.
    cylinder("Tyre_core", 0.545, 0.43, (x, y, z), "rubber",
             (0.0, math.pi / 2.0, 0.0), 28, 0.025)
    out = side * 0.245
    torus("Tyre_sidewall_bead", 0.468, 0.027, (x + out, y, z), "gunmetal",
          (0.0, math.pi / 2.0, 0.0))
    torus("Machined_outer_rim", 0.405, 0.023, (x + side * 0.20, y, z),
          "titanium_edge", (0.0, math.pi / 2.0, 0.0))
    cylinder("Brake_rotor", 0.344, 0.055, (x + side * 0.18, y, z),
             "brake_ceramic", (0.0, math.pi / 2.0, 0.0), 24, 0.006)
    cylinder("Turbine_rim_face", 0.355, 0.075, (x + side * 0.24, y, z),
             "gunmetal", (0.0, math.pi / 2.0, 0.0), 12, 0.012)
    torus("Mint_turbine_ring", 0.282, 0.026, (x + side * 0.26, y, z),
          "mint_energy", (0.0, math.pi / 2.0, 0.0))
    for spoke in range(8):
        angle = math.tau * spoke / 8.0
        sy = y + math.cos(angle) * 0.205
        sz = z + math.sin(angle) * 0.205
        box("Turbine_spoke", (0.082, 0.072, 0.31),
            (x + side * 0.265, sy, sz), "titanium_edge",
            rotation=(angle, 0.0, 0.0), bevel=0.012)
    cylinder("Hub_lock_ring", 0.158, 0.095, (x + side * 0.28, y, z),
             "carbon_black", (0.0, math.pi / 2.0, 0.0), 12, 0.008)
    cylinder("Mint_hub_core", 0.095, 0.105, (x + side * 0.32, y, z),
             "mint_energy", (0.0, math.pi / 2.0, 0.0), 12, 0.008)
    for bolt in range(8):
        angle = math.tau * bolt / 8.0
        by = y + math.cos(angle) * 0.32
        bz = z + math.sin(angle) * 0.32
        cylinder("Rim_fastener", 0.018, 0.025,
                 (x + side * 0.28, by, bz), "police_ivory",
                 (0.0, math.pi / 2.0, 0.0), 8, 0.002)
    # Individual block tread lugs preserve the pixel-built construction language.
    for lug in range(20):
        angle = math.tau * lug / 20.0
        ly = y + math.cos(angle) * 0.537
        lz = z + math.sin(angle) * 0.537
        box("Tread_pixel", (0.30, 0.075, 0.105),
            (x, ly, lz), "rubber", rotation=(angle, 0.0, 0.0), bevel=0.008)
    # Visible inboard suspension and the brake caliper add functional depth.
    box("Brake_caliper", (0.10, 0.20, 0.15),
        (x + side * 0.20, y + 0.20, z + 0.20), "amber_detail")
    beam("Suspension_upper_link", (side * 0.90, y + 0.48, z - 0.20),
         (side * 0.62, y + 0.15, z - 0.38), 0.055, 0.055, "titanium_edge")
    beam("Suspension_lower_link", (side * 0.92, y - 0.18, z + 0.18),
         (side * 0.62, y - 0.05, z + 0.32), 0.055, 0.055, "gunmetal")


def add_arch(side, z):
    # Segmented fender crown follows a stepped polygonal semicircle.
    for segment in range(11):
        angle = math.pi * (segment + 0.5) / 11.0
        cy = WHEEL_Y + 0.68 * math.sin(angle)
        cz = z + 0.68 * math.cos(angle)
        box("Stepped_fender_arch", (0.16, 0.12, 0.27),
            (side * 1.30, cy, cz), "gunmetal",
            rotation=(angle, 0.0, 0.0), bevel=0.018)
        if segment in (2, 5, 8):
            box("Fender_pixel_marker", (0.04, 0.05, 0.055),
                (side * 1.392, cy + 0.04, cz), "mint_energy", bevel=0.008)


def build_body_panels():
    hull = loft_hull()
    cut_wheel_wells(hull)
    # Lower chassis, front/rear impact structure and deep side sills.
    box("Underbody_carbon_skate", (1.94, 0.28, 4.58), (0.0, 0.40, 0.0),
        "carbon_black", bevel=0.06)
    for side in (-1.0, 1.0):
        box("Layered_side_sill", (0.18, 0.21, 3.62),
            (side * 1.25, 0.57, 0.02), "gunmetal")
        box("Ivory_sill_edge", (0.045, 0.055, 2.95),
            (side * 1.345, 0.52, 0.02), "police_ivory", bevel=0.012)
        # Door armour is a trapezoid, not a featureless vertical slab.
        door = [(-0.72, 0.67), (-0.58, 1.12), (0.70, 1.11),
                (0.88, 0.73), (0.55, 0.62), (-0.48, 0.62)]
        extruded_side("Ivory_police_door_armour", door, side * 1.275, 0.075,
                      "police_ivory", 0.018)
        # Black beltline and mint circuitry are deliberately aligned with panel edges.
        box("Door_upper_beltline", (0.035, 0.045, 1.10),
            (side * 1.326, 1.12, 0.08), "carbon_black", bevel=0.008)
        box("Door_energy_channel", (0.035, 0.045, 1.28),
            (side * 1.333, 0.71, 0.03), "mint_energy", bevel=0.008)
        for z_mark in (-0.38, -0.08, 0.22, 0.52):
            box("Door_circuit_node", (0.048, 0.075, 0.075),
                (side * 1.36, 0.72, z_mark), "cyan_lamp", bevel=0.01)
        # Police identity is a compact geometric crest and blue/white signal strip.
        extruded_side("Police_shield_badge",
                      [(-0.12, 1.02), (0.20, 1.02), (0.25, 0.84),
                       (0.04, 0.72), (-0.17, 0.84)],
                      side * 1.327, 0.035, "graphite_armour", 0.008)
        box("Police_badge_core", (0.04, 0.095, 0.13),
            (side * 1.355, 0.87, 0.04), "police_blue", bevel=0.008)
        box("Blue_livery_pixel", (0.035, 0.065, 0.82),
            (side * 1.355, 1.00, 0.08), "police_blue", bevel=0.006)
        for z_lamp in (-0.55, 0.62):
            box("Side_warning_strobe", (0.07, 0.12, 0.12),
                (side * 1.36, 1.01, z_lamp),
                "police_blue" if z_lamp < 0.0 else "police_red", bevel=0.01)
        # Layered front and rear haunches make the silhouette read as a supercar.
        box("Front_fender_cap", (0.17, 0.18, 1.02),
            (side * 1.25, 1.17, -1.63), "graphite_armour")
        box("Rear_fender_cap", (0.17, 0.18, 1.02),
            (side * 1.24, 1.12, 1.62), "graphite_armour")
        box("Front_fender_edge", (0.045, 0.06, 0.80),
            (side * 1.36, 1.24, -1.63), "titanium_edge", bevel=0.008)
        box("Rear_fender_edge", (0.045, 0.06, 0.80),
            (side * 1.35, 1.18, 1.62), "titanium_edge", bevel=0.008)
        for wheel_z in WHEEL_Z:
            add_arch(side, wheel_z)
            add_wheel(side, wheel_z)
    # Hood: stepped plates, paired vents, central power channel and pixel marks.
    box("Hood_main_armour", (1.84, 0.105, 1.28), (0.0, 1.205, -1.93),
        "graphite_armour", bevel=0.055)
    box("Hood_centre_spine", (0.36, 0.075, 1.18), (0.0, 1.285, -1.91),
        "gunmetal", bevel=0.03)
    box("Hood_mint_conduit", (0.065, 0.026, 1.06), (0.0, 1.335, -1.91),
        "mint_energy", bevel=0.008)
    for side in (-1.0, 1.0):
        box("Hood_vent_bed", (0.31, 0.035, 0.52),
            (side * 0.67, 1.285, -1.90), "carbon_black")
        for i in range(5):
            box("Hood_vent_fin", (0.27, 0.04, 0.055),
                (side * 0.67, 1.315, -2.09 + i * 0.095),
                "titanium_edge", bevel=0.008)
        for i in range(6):
            box("Hood_pixel_circuit", (0.045, 0.025, 0.09),
                (side * (0.93 - i * 0.035), 1.275, -2.34 + i * 0.16),
                "mint_energy", bevel=0.006)
    # Rear deck and an articulated-looking GT aero wing.
    box("Rear_deck_armour", (1.94, 0.11, 0.96), (0.0, 1.145, 1.93),
        "graphite_armour", bevel=0.045)
    box("Rear_power_cassette", (1.26, 0.19, 0.60), (0.0, 1.30, 1.94),
        "gunmetal")
    for side in (-1.0, 1.0):
        box("Rear_cassette_energy_slot", (0.05, 0.14, 0.44),
            (side * 0.66, 1.32, 1.94), "mint_energy", bevel=0.01)
        beam("Rear_wing_support", (side * 0.70, 1.30, 2.05),
             (side * 0.78, 1.74, 2.43), 0.095, 0.11, "titanium_edge")
        beam("Rear_wing_support_glow", (side * 0.70, 1.35, 2.12),
             (side * 0.78, 1.70, 2.40), 0.026, 0.035, "mint_energy", 0.004)
    box("GT_rear_wing", (2.52, 0.13, 0.35), (0.0, 1.78, 2.43),
        "graphite_armour", bevel=0.035)
    box("GT_wing_mint_edge", (2.42, 0.035, 0.055),
        (0.0, 1.84, 2.43), "mint_energy", bevel=0.008)
    # Front splitter, rear diffuser and layered bumpers.
    box("Front_carbon_splitter", (2.30, 0.12, 0.48), (0.0, 0.42, -2.55),
        "carbon_black", bevel=0.025)
    box("Front_splitter_titanium_lip", (2.17, 0.035, 0.055),
        (0.0, 0.39, -2.78), "titanium_edge", bevel=0.01)
    box("Front_impact_beam", (1.88, 0.24, 0.18), (0.0, 0.68, -2.61),
        "gunmetal")
    box("Rear_diffuser", (1.95, 0.22, 0.43), (0.0, 0.43, 2.47),
        "carbon_black")
    for i in range(7):
        box("Rear_diffuser_fin", (0.05, 0.17, 0.32),
            (-0.78 + i * 0.26, 0.33, 2.52), "titanium_edge", bevel=0.008)


def build_cockpit():
    # Deep, sloped, smoked canopy with crisp structural pillars.
    plate("Front_smoked_windscreen",
          [(-0.94, 1.17, -0.94), (0.94, 1.17, -0.94),
           (0.76, 1.69, -0.25), (-0.76, 1.69, -0.25)],
          0.045, "dark_glass", 0.012)
    plate("Rear_smoked_windscreen",
          [(-0.76, 1.69, 0.50), (0.76, 1.69, 0.50),
           (0.98, 1.17, 1.16), (-0.98, 1.17, 1.16)],
          0.045, "dark_glass", 0.012)
    for side in (-1.0, 1.0):
        # Two separate panes per side and a substantial pixel-block B-pillar.
        extruded_side("Forward_canopy_glass",
                      [(-0.86, 1.20), (-0.22, 1.68), (0.16, 1.68),
                       (0.16, 1.20)],
                      side * 1.045, 0.035, "dark_glass", 0.012)
        extruded_side("Rear_canopy_glass",
                      [(0.31, 1.20), (0.31, 1.68), (0.50, 1.68),
                       (1.09, 1.20)],
                      side * 1.045, 0.035, "dark_glass", 0.012)
        beam("A_pillar_armour", (side * 1.02, 1.16, -0.99),
             (side * 0.80, 1.72, -0.25), 0.105, 0.12, "gunmetal")
        beam("B_pillar_armour", (side * 1.05, 1.18, 0.20),
             (side * 0.82, 1.73, 0.20), 0.12, 0.12, "graphite_armour")
        beam("C_pillar_armour", (side * 1.03, 1.18, 1.12),
             (side * 0.78, 1.72, 0.52), 0.11, 0.12, "gunmetal")
    box("Canopy_roof_armour", (1.50, 0.14, 0.78),
        (0.0, 1.77, 0.12), "graphite_armour", bevel=0.055)
    box("Canopy_roof_raised_cassette", (0.72, 0.085, 0.54),
        (0.0, 1.88, 0.12), "gunmetal", bevel=0.035)
    box("Roof_mint_spine", (0.10, 0.03, 0.52),
        (0.0, 1.94, 0.12), "mint_energy", bevel=0.01)
    for side in (-1.0, 1.0):
        box("Roof_sensor_pod", (0.20, 0.065, 0.30),
            (side * 0.48, 1.91, 0.12), "titanium_edge")
    # Low-profile police lightbar with separate, inset red and blue modules.
    box("Police_lightbar_base", (1.24, 0.09, 0.23),
        (0.0, 1.99, -0.02), "carbon_black", bevel=0.035)
    for i in range(7):
        x = -0.51 + i * 0.17
        mat = "police_blue" if i < 3 else "police_red" if i > 3 else "cyan_lamp"
        box("Segmented_roof_strobe", (0.135, 0.085, 0.19),
            (x, 2.055, -0.02), mat, bevel=0.018)
    box("Roof_lightbar_centre_bridge", (0.13, 0.11, 0.27),
        (0.0, 2.065, -0.02), "titanium_edge")
    beam("Antenna_base", (0.0, 1.93, 0.57), (0.0, 2.00, 0.60),
         0.07, 0.07, "gunmetal")
    beam("Antenna_whip", (0.0, 2.00, 0.60), (0.0, 2.15, 0.70),
         0.018, 0.018, "titanium_edge", 0.003)


def build_lighting_and_badges():
    # Front lighting, functional grille, rear pixel lamps, and service details.
    box("Front_grille_recess", (1.05, 0.29, 0.07), (0.0, 0.73, -2.69),
        "carbon_black", bevel=0.02)
    for i in range(9):
        box("Grille_titanium_louvre", (0.035, 0.20, 0.035),
            (-0.44 + i * 0.11, 0.73, -2.74), "titanium_edge", bevel=0.006)
    for side in (-1.0, 1.0):
        box("Headlamp_carbon_housing", (0.57, 0.13, 0.11),
            (side * 0.73, 0.94, -2.65), "carbon_black")
        box("Headlamp_cyan_pixel_bar", (0.48, 0.045, 0.055),
            (side * 0.73, 0.95, -2.72), "cyan_lamp", bevel=0.008)
        for pixel in range(5):
            box("Headlamp_pixel_segment", (0.045, 0.055, 0.07),
                (side * 0.73 + (pixel - 2) * 0.09, 0.96, -2.77),
                "police_blue" if pixel % 2 == 0 else "cyan_lamp", bevel=0.006)
        box("Rear_lamp_housing", (0.67, 0.12, 0.10),
            (side * 0.69, 0.97, 2.55), "carbon_black")
        box("Rear_pixel_tail_lamp", (0.56, 0.045, 0.045),
            (side * 0.69, 0.98, 2.61), "police_red", bevel=0.006)
        # Layered mirror, door handle, service hatch and pixel fasteners.
        beam("Side_mirror_stalk", (side * 1.03, 1.39, -0.76),
             (side * 1.33, 1.40, -0.76), 0.055, 0.055, "titanium_edge")
        box("Side_mirror_shell", (0.18, 0.13, 0.26),
            (side * 1.39, 1.42, -0.76), "graphite_armour")
        box("Side_mirror_lens", (0.035, 0.055, 0.17),
            (side * 1.485, 1.43, -0.76), "dark_glass", bevel=0.006)
        box("Door_handle", (0.035, 0.045, 0.20),
            (side * 1.34, 1.02, 0.48), "titanium_edge", bevel=0.008)
        for idx in range(4):
            box("Lower_service_vent", (0.035, 0.045, 0.07),
                (side * 1.34, 0.66, -0.42 + idx * 0.16),
                "titanium_edge", bevel=0.006)
        for idx in range(5):
            box("Rear_quarter_pixel", (0.035, 0.045, 0.07),
                (side * 1.29, 0.93, 1.16 + idx * 0.14),
                "mint_energy" if idx % 2 == 0 else "police_blue", bevel=0.006)
    # Underbody energy rails remain restrained and do not overwhelm the silhouette.
    for side in (-1.0, 1.0):
        box("Underbody_mint_energy_rail", (0.045, 0.035, 2.72),
            (side * 1.22, 0.48, 0.02), "mint_energy", bevel=0.008)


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
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.79, 0.75, 0.68, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.62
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
    camera.location = (-5.0, 6.2, -5.9)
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
    camera_data.lens = 50.0
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 64
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 3.0
    scene.eevee.gtao_factor = 1.2
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = 1500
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
