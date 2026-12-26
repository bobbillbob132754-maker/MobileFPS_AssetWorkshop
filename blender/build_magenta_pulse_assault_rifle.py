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
GRID = 0.009
SOURCE_SHA256 = "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"

# Reference-fit transforms use a 9 mm detail grid. The legacy 18 mm silhouette
# blocks are represented as 2x2x2 cells so their world dimensions stay unchanged.
# The fore-end transform remains shared by structural voxels and world-space FX.
FORE_END_ANCHOR = -26
FORE_END_X_SCALE = 0.85
FORE_END_ANCHOR_M = FORE_END_ANCHOR * GRID


def map_asset_voxel(name: str, x: int, y: int, z: int):
    if x < FORE_END_ANCHOR:
        x = round(FORE_END_ANCHOR + (x - FORE_END_ANCHOR) * FORE_END_X_SCALE)
    if name in ("Mag", "MagazineDetails", "MagazineMicroDetail"):
        x += 6
        z = round(-8 + (z + 8) * 0.75 + 6)
    elif name in ("PistolGrip", "GripTexture", "GripMicroDetail"):
        x += 8
        z = round(-16 + (z + 16) * 0.75 + 6)
    elif name in ("Optic", "OpticEnergy", "OpticMicroDetail"):
        x += 12
        z = round(22 + (z - 22) * 0.80)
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
        """Add an 18 mm silhouette cuboid as 2x2x2 cells on the 9 mm grid."""
        x0, x1, y0, y1, z0, z1 = (int(v) * 2 for v in (x0, x1, y0, y1, z0, z1))
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1):
                    self.cells.add((x, y, z))

    def fine_box(self, x0, x1, y0, y1, z0, z1):
        """Add a half-open 9 mm detail cuboid in fine-grid coordinates."""
        for x in range(int(x0), int(x1)):
            for y in range(int(y0), int(y1)):
                for z in range(int(z0), int(z1)):
                    self.cells.add((x, y, z))

    def beam(self, a, b, width=1, depth=1):
        """Add a stepped legacy beam on the doubled fine grid."""
        ax, ay, az = (int(v) * 2 for v in a)
        bx, by, bz = (int(v) * 2 for v in b)
        width = int(width) * 2
        depth = int(depth) * 2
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
    p = Vector(map_asset_voxel(name, *(int(v) * 2 for v in pivot))) * GRID
    for cell in sorted(mapped_cells):
        cx, cy, cz = cell
        for direction, corners in FACES:
            neighbor = (cx + direction[0], cy + direction[1], cz + direction[2])
            if neighbor in mapped_cells:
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
        # Keep particle/plasma batches aligned with the same fore-end transform as the voxel shell.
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
    """Reference-led WPN-001 rebuild: connected armour, modular mechanics and energy."""
    parts = {}

    def part(name, material, pivot=(0, 0, 0)):
        vox = Voxels(name)
        parts[name] = (vox, materials[material], pivot)
        return vox

    # Structural datum: long barrel, full handguard, receiver bridge and open stock.
    body = part("Body", "Gunmetal")
    # Hollow stepped muzzle and the long barrel tube. The 2x2 bore stays open.
    body.box(-63, -59, -5, 5, 4, 6)
    body.box(-63, -59, -5, -3, -4, 4)
    body.box(-63, -59, 3, 5, -4, 4)
    body.box(-63, -59, -3, 3, -5, -4)
    body.box(-63, -59, -3, 3, 6, 7)
    body.box(-59, -47, -3, 3, 3, 4)
    body.box(-59, -47, -3, 3, -2, -1)
    body.box(-59, -47, -4, -3, -1, 3)
    body.box(-59, -47, 3, 4, -1, 3)
    # Handguard core and the reinforced connection into the receiver.
    body.box(-50, -13, -7, 7, -6, 6)
    body.box(-48, -15, -8, 8, -7, 7)
    body.box(-17, 20, -7, 7, -7, 7)
    body.box(-14, 19, -8, 8, -9, 9)
    # Lower receiver and magazine well.
    body.box(-12, 17, -6, 6, -13, -7)
    body.box(-10, 15, -7, 7, -10, -5)
    body.box(-7, 7, -8, 8, -12, -8)
    body.box(-5, 6, -7, 7, -15, -11)
    # Buffer bridge and the stock's open triangular structural frame.
    body.box(17, 27, -5, 5, -4, 7)
    body.box(22, 29, -4, 4, 5, 9)
    body.box(25, 56, -4, 4, 7, 9)
    body.beam((25, 0, -5), (50, 0, -14), width=4, depth=4)
    body.beam((48, 0, -13), (53, 0, 8), width=3, depth=3)
    body.beam((25, 0, -4), (32, 0, -10), width=4, depth=4)
    body.box(51, 59, -5, 5, -10, 10)
    body.box(53, 60, -6, 6, -11, 11)
    body.box(29, 34, -3, 3, -8, -5)
    body.box(30, 48, -3, 3, -15, -12)

    # Layered wine-coloured fore-end armour with repeated stepped ribs and inset wells.
    hand = part("HandguardArmour", "Burgundy")
    hand.box(-49, -15, -8, -7, -5, 5)
    hand.box(-49, -15, 7, 8, -5, 5)
    hand.box(-46, -18, -8, 8, 5, 7)
    hand.box(-45, -18, -8, 8, -7, -5)
    for x in (-46, -40, -34, -28, -22):
        hand.box(x, x + 3, -9, -8, -4, 5)
        hand.box(x + 1, x + 4, 8, 9, -4, 5)
        hand.box(x, x + 3, -7, 7, 7, 8)
    # Raised, angular front and rear handguard shoulders.
    hand.box(-50, -45, -9, 9, -6, 7)
    hand.box(-19, -14, -9, 9, -6, 7)
    hand.box(-44, -20, -9, -8, -7, -5)
    hand.box(-44, -20, 8, 9, -7, -5)

    # Receiver side armour: long upper plate, lower cheek, stepped angular borders.
    receiver = part("ReceiverArmour", "Burgundy")
    receiver.box(-15, 17, -9, -8, 1, 7)
    receiver.box(-13, 15, -10, -9, -5, 1)
    receiver.box(-12, 14, 8, 10, 1, 7)
    receiver.box(-11, 13, 9, 10, -5, 1)
    receiver.box(-15, -11, -9, -8, -5, 6)
    receiver.box(13, 18, -9, -8, -5, 6)
    receiver.box(-13, 13, -8, 8, 8, 10)
    receiver.box(-10, 11, -7, 7, -14, -12)
    # Stepped side ribs, fasteners and rear receiver cap.
    for x in (-11, -5, 2, 9, 15):
        receiver.box(x, x + 2, -10, -9, -2, 5)
    receiver.box(17, 22, -8, 8, -4, 7)
    receiver.box(19, 24, -9, -8, -2, 5)

    # Stock surface treatment leaves a clear negative-space triangle through the centre.
    stock = part("StockArmour", "Burgundy")
    stock.box(27, 55, -5, 5, 8, 10)
    stock.box(32, 53, -6, -5, 5, 8)
    stock.box(32, 53, 5, 6, 5, 8)
    stock.box(53, 59, -6, 6, -10, 10)
    stock.box(55, 61, -6, 6, -9, 9)
    stock.box(43, 52, -5, 5, -15, -12)
    stock.box(26, 32, -5, 5, -7, -4)
    # Top cheek rest, stepped butt cap and small upper rear armour plates.
    stock.box(30, 55, -6, 6, 10, 12)
    stock.box(34, 52, -7, 7, 12, 13)
    stock.box(52, 59, -7, 7, 8, 11)
    for x in (31, 39, 47):
        stock.box(x, x + 3, -7, -6, 8, 10)
        stock.box(x, x + 3, 6, 7, 8, 10)

    # Picatinny top spine, individual teeth and under-barrel rail system.
    rails = part("Rails", "BlackSteel")
    rails.box(-51, 27, -3, 3, 7, 9)
    rails.box(-50, 26, -2, 2, 9, 10)
    for x in range(-48, 26, 3):
        rails.box(x, x + 2, -2, 2, 10, 12)
    rails.box(-44, -17, -2, 2, -10, -8)
    for x in range(-41, -17, 4):
        rails.box(x, x + 2, -2, 2, -12, -10)
    rails.box(24, 54, -2, 2, 9, 10)
    for x in range(27, 54, 5):
        rails.box(x, x + 2, -2, 2, 10, 11)

    # Moving side slide remains independent, with an open, recessed ejection port.
    slide = part("Slide", "BlackSteel", pivot=(1, -9, 2))
    slide.box(-7, 14, -11, -9, 3, 7)
    slide.box(-5, 12, -12, -11, 4, 8)
    slide.box(0, 10, -13, -12, 1, 5)
    slide.box(11, 15, -12, -10, 0, 4)
    for x in range(-5, 10, 3):
        slide.box(x, x + 1, -13, -11, -1, 5)
    for x in range(2, 9):
        for z in range(1, 5):
            slide.cells.discard((x, -11, z))
            slide.cells.discard((x, -10, z))

    # Functional trigger pivot.
    trigger = part("Trigger", "BlackSteel", pivot=(6, 0, -9))
    trigger.box(3, 6, -5, 5, -13, -10)
    trigger.box(6, 9, -5, 5, -14, -12)
    trigger.box(9, 12, -5, 5, -13, -10)
    trigger.beam((6, 0, -9), (8, 0, -14), width=2, depth=2)

    # Separate detachable curved magazine with a long stepped floor plate.
    mag = part("Mag", "Burgundy", pivot=(-3, 0, -3))
    mag.box(-10, 4, -4, 4, -7, -4)
    mag.box(-9, 3, -4, 4, -12, -7)
    mag.box(-8, 3, -4, 4, -18, -12)
    mag.box(-7, 2, -4, 4, -24, -18)
    mag.box(-6, 1, -4, 4, -30, -24)
    mag.box(-5, 0, -4, 4, -33, -30)
    mag.box(-10, -8, -5, -4, -30, -8)
    mag.box(2, 4, -5, 5, -29, -9)
    mag.box(-7, 2, -5, 5, -35, -33)
    mag.box(-8, 3, -5, 5, -33, -30)
    for z in range(-29, -9, 4):
        mag.box(-8, -6, -6, -5, z, z + 2)
        mag.box(1, 3, -6, -5, z, z + 2)

    # Magazine channel/window and the distinctive stepped pistol grip.
    mag_detail = part("MagazineDetails", "PlumHighlight")
    # One continuous stepped power conduit instead of stacked glowing blocks.
    mag_detail.box(-5, -4, -6, -5, -29, -13)
    mag_detail.box(-4, -2, -6, -5, -23, -21)
    mag_detail.box(-6, -5, -6, -5, -18, -15)
    grip = part("PistolGrip", "ArmorShadow", pivot=(14, 0, -8))
    grip.beam((13, 0, -8), (20, 0, -25), width=9, depth=8)
    grip.box(13, 21, -5, 5, -27, -23)
    grip.box(13, 20, -5, 5, -23, -19)
    grip.box(12, 19, -6, 6, -19, -13)
    grip.box(11, 16, -7, -6, -13, -7)
    grip_detail = part("GripTexture", "BlackSteel")
    # Non-emissive stepped grip ribs and inset traction pads, matching the dark grip.
    for z in (-24, -21, -18, -15):
        grip_detail.box(16, 20, -7, -6, z, z + 1)
    for x in (15, 18, 20):
        grip_detail.box(x, x + 1, -7, -6, -23, -16)
    grip_detail.box(14, 19, -7, -6, -25, -24)

    # Three thick, stepped energy collars with a dark machined support behind the light.
    coil_base = part("EnergyCoilFrames", "BlackSteel")
    coil_glow = part("EnergyCoils", "EnergyMagenta")
    for x in (-39, -31, -23):
        # Square support frames, with separated luminous voxel segments.
        coil_base.box(x - 1, x + 3, -10, 10, 9, 11)
        coil_base.box(x - 1, x + 3, -10, 10, -11, -9)
        coil_base.box(x - 1, x + 3, -11, -9, -9, 9)
        coil_base.box(x - 1, x + 3, 9, 11, -9, 9)
        xh = x * 2
        for y0, y1 in ((-20, -13), (-9, 9), (13, 20)):
            coil_glow.fine_box(xh, xh + 4, y0, y1, 22, 24)
            coil_glow.fine_box(xh, xh + 4, y0, y1, -24, -22)
        for z0, z1 in ((-16, -8), (-4, 4), (8, 16)):
            coil_glow.fine_box(xh, xh + 4, -24, -22, z0, z1)
            coil_glow.fine_box(xh, xh + 4, 22, 24, z0, z1)
        coil_glow.fine_box(xh, xh + 4, -26, -24, 10, 16)

    # Optic housing and separate luminous lens/core, raised above the receiver.
    optic = part("Optic", "BlackSteel", pivot=(-1, 0, 12))
    optic.box(-9, 7, -6, 6, 11, 16)
    optic.box(-7, 5, -7, 7, 14, 18)
    optic.box(-5, 3, -8, 8, 17, 20)
    optic.box(-8, 6, -7, 7, 20, 21)
    optic.box(-10, -7, -7, 7, 13, 18)
    optic.box(5, 8, -7, 7, 13, 18)
    optic_lens = part("OpticEnergy", "EnergyHotPink")
    optic_lens.box(-2, 1, -8, -7, 15, 18)
    optic_lens.box(-1, 1, -8, -7, 18, 19)
    optic_lens.box(-1, 1, -8, 8, 19, 20)

    # Front and rear iron sights with squared apertures.
    sights = part("Sights", "MachinedSteel")
    sights.box(-49, -46, -3, 3, 11, 17)
    sights.box(-51, -44, -4, 4, 16, 18)
    sights.box(-49, -47, -5, 5, 14, 17)
    sights.box(21, 24, -3, 3, 11, 15)
    sights.box(19, 26, -4, 4, 14, 16)
    sights.box(20, 22, -5, 5, 12, 15)

    # Integrated luminous routes and pixel-glyphs on the near and far armour panels.
    channels = part("EnergyChannels", "EnergyHotPink")
    # A continuous fore-end conduit ties the three power collars into the receiver.
    channels.box(-47, -11, -10, -9, 3, 4)
    for x in (-39, -31, -23):
        channels.box(x, x + 1, -12, -10, 3, 8)
    # Long stepped receiver route, broken into deliberate bright segments.
    channels.box(-12, -8, -10, -9, 4, 5)
    channels.box(-7, 4, -10, -9, 5, 6)
    channels.box(5, 9, -10, -9, 4, 5)
    channels.box(10, 15, -10, -9, 3, 4)
    channels.box(-12, -10, -10, -9, 1, 3)
    channels.box(12, 15, -10, -9, 0, 2)
    # Stock energy conduit and angular end marker.
    channels.box(32, 49, -6, -5, 9, 10)
    channels.box(47, 51, -6, -5, 6, 10)
    channels.box(50, 53, -6, -5, 6, 8)
    channels.box(37, 40, 5, 6, 9, 10)
    # Fore-end thin indicator strips.
    channels.box(-43, -36, -9, -8, -3, -2)
    channels.box(-32, -26, -9, -8, -3, -2)
    channels.box(-22, -17, -9, -8, -3, -2)
    # Pixel rune on receiver and down the magazine.
    for x, z in ((-3, -2), (-1, -2), (1, -2), (-3, -1), (1, -1), (-3, 0), (-1, 0), (1, 0),
                 (-2, 1), (0, 1), (2, 1), (-2, 2), (0, 2)):
        channels.box(x, x + 1, -10, -9, z, z + 1)
    # Magazine power stripe, deliberately continuous with two stepped terminals.
    channels.box(3, 4, -6, -5, -18, -7)
    channels.box(4, 5, -6, -5, -13, -11)
    channels.box(2, 3, -6, -5, -9, -7)

    # Extra mechanical layering: vents, fasteners and machined receiver hardware.
    vents = part("HandguardVents", "BlackSteel")
    for x in (-44, -36, -28, -20):
        vents.box(x, x + 3, -10, -9, -3, 1)
        vents.box(x + 1, x + 4, 9, 10, -3, 1)
    receiver_hardware = part("ReceiverHardware", "MachinedSteel")
    for x, z in ((-10, 5), (-7, -4), (0, -5), (8, -4), (14, 5)):
        receiver_hardware.box(x, x + 1, -11, -10, z, z + 1)
    receiver_hardware.box(6, 10, -12, -11, 0, 2)
    receiver_hardware.box(11, 13, -11, -10, 1, 4)
    stock_hardware = part("StockHardware", "MachinedSteel")
    for x, z in ((31, 9), (39, 9), (47, 9), (55, 7), (55, -8)):
        stock_hardware.box(x, x + 1, -7, -6, z, z + 1)

    # Machined collars, ports, screws and dark lower barrel rails.
    metal_detail = part("BarrelAndReceiverDetails", "MachinedSteel")
    for x in (-56, -52, -14, 18, 24):
        metal_detail.box(x, x + 1, -9, -8, -4, 4)
    metal_detail.box(-48, -43, -4, 4, 4, 5)
    metal_detail.box(-48, -43, -4, 4, -4, -3)
    metal_detail.box(-9, 8, -10, -9, -7, -6)
    metal_detail.box(-8, 7, 9, 10, -7, -6)

    # Muzzle point is a true exportable origin for the host game's firing system.
    muzzle = bpy.data.objects.new("MuzzlePoint", None)
    asset_collection.objects.link(muzzle)
    muzzle.empty_display_type = 'SPHERE'
    muzzle.empty_display_size = 0.035
    muzzle.location = (map_asset_world_x(-63 * 2 * GRID), 0.0, 2 * 2 * GRID)
    muzzle["role"] = "barrel-tip muzzle flash / projectile origin"
    parts["MuzzlePoint"] = (None, None, (0, 0, 0))

    # Render-visible muzzle plasma: one batched beam/core, not dozens of scene objects.
    muzzle_specs = [
        ((-1.155, 0.0, 0.036), (0.135, 0.050, 0.042)),
        ((-1.235, 0.0, 0.036), (0.052, 0.069, 0.054)),
        ((-1.285, 0.0, 0.036), (0.018, 0.036, 0.036)),
    ]
    make_cube_batch("MuzzlePlasma", muzzle_specs, materials["EnergyCore"], asset_collection)

    # A deterministic cluster of bright pink pixel fragments around the muzzle and coils.
    pixels = [
        ((-1.17,-0.11,0.08),(0.022,0.022,0.022)), ((-1.12,-0.16,0.11),(0.018,0.018,0.018)),
        ((-1.03,-0.13,0.19),(0.024,0.024,0.024)), ((-0.99,-0.20,0.10),(0.020,0.020,0.020)),
        ((-0.93,-0.18,0.24),(0.018,0.018,0.018)), ((-0.86,-0.20,0.16),(0.026,0.026,0.026)),
        ((-0.78,-0.19,0.28),(0.014,0.014,0.014)), ((-0.72,-0.21,0.18),(0.020,0.020,0.020)),
        ((-0.66,-0.19,0.32),(0.018,0.018,0.018)), ((-0.58,-0.21,0.22),(0.026,0.026,0.026)),
        ((-0.52,-0.20,0.31),(0.016,0.016,0.016)), ((-0.44,-0.18,0.20),(0.022,0.022,0.022)),
        ((-0.38,-0.19,0.28),(0.015,0.015,0.015)), ((-0.31,-0.16,0.18),(0.020,0.020,0.020)),
        ((-1.20,0.08,0.13),(0.018,0.018,0.018)), ((-1.02,0.12,0.24),(0.020,0.020,0.020)),
        ((-0.83,0.10,0.31),(0.016,0.016,0.016)), ((-0.62,0.11,0.26),(0.020,0.020,0.020)),
        ((-0.47,0.08,0.33),(0.015,0.015,0.015)), ((-0.25,0.10,0.24),(0.018,0.018,0.018)),
    ]
    make_cube_batch("FloatingEnergyPixels", pixels, materials["EnergyHotPink"], asset_collection)

    # Soft magenta glints as small diamond-cut voxel cubes, rotated in the side plane.
    diamonds = [
        ("ForeguardEnergyCrystal", (-0.48, -0.205, 0.060), 0.075),
        ("ReceiverEnergyCrystal", (0.16, -0.205, 0.135), 0.067),
        ("OpticEnergyCrystal", (-0.025, -0.105, 0.385), 0.060),
    ]
    for name, location, size in diamonds:
        location = (map_asset_world_x(location[0]), location[1], location[2])
        size = size * (0.86 if name == "ForeguardEnergyCrystal" else 0.82)
        obj = add_cube(name, location, (size, size, size), materials["EnergyHotPink"], asset_collection)
        obj.rotation_euler[0] = math.radians(45)
        obj["asset_id"] = "WPN-001"
        obj["detail_role"] = "diamond-cut emissive energy insert"

    # Six restrained vertical energy flecks echo the reference image's falling light trails.
    streaks = [
        ((-0.90, 0.10, 0.52), (0.009, 0.009, 0.16)),
        ((-0.64, 0.12, 0.48), (0.008, 0.008, 0.13)),
        ((-0.31, 0.12, 0.49), (0.008, 0.008, 0.15)),
        ((0.15, 0.10, 0.42), (0.008, 0.008, 0.14)),
        ((0.56, 0.11, 0.20), (0.009, 0.009, 0.12)),
    ]
    make_cube_batch("EnergyStreaks", streaks, materials["EnergyPale"], asset_collection)

    # Fine 9 mm stepped detailing layers onto the 18 mm silhouette structures.
    micro_armour = part("MicroArmourTiers", "PlumHighlight")
    for x in range(-44, -16, 4):
        xx = x * 2
        micro_armour.fine_box(xx, xx + 5, -19, -18, -8, -7)
        micro_armour.fine_box(xx, xx + 5, 16, 17, -8, -7)
        micro_armour.fine_box(xx + 1, xx + 4, -19, -18, 8, 9)
        micro_armour.fine_box(xx + 1, xx + 4, 16, 17, 8, 9)
    for x in (-13, -7, 1, 9, 15):
        xx = x * 2
        micro_armour.fine_box(xx, xx + 5, -21, -20, -6, -5)
        micro_armour.fine_box(xx, xx + 5, 18, 19, -6, -5)

    recessed = part("RecessedMechanicalChannels", "BlackSteel")
    for x in range(-42, -17, 6):
        xx = x * 2
        recessed.fine_box(xx, xx + 4, -20, -19, -2, 3)
        recessed.fine_box(xx + 2, xx + 6, 17, 18, -2, 3)
    recessed.fine_box(-10, 18, -22, -21, -1, 5)
    recessed.fine_box(18, 27, -22, -21, -1, 3)
    recessed.fine_box(-18, 22, -20, -19, -17, -16)

    magazine_micro = part("MagazineMicroDetail", "PlumHighlight")
    for z in range(-28, -8, 4):
        zz = z * 2
        magazine_micro.fine_box(-14, -9, -11, -10, zz, zz + 2)
        magazine_micro.fine_box(-14, -9, 10, 11, zz, zz + 2)
    magazine_micro.fine_box(-8, -2, -11, -10, -20, -18)
    magazine_micro.fine_box(-8, -2, 10, 11, -20, -18)

    grip_micro = part("GripMicroDetail", "BlackSteel")
    for z in (-24, -21, -18, -15):
        zz = z * 2
        grip_micro.fine_box(28, 40, -15, -14, zz, zz + 1)
        grip_micro.fine_box(28, 40, 13, 14, zz, zz + 1)
    grip_micro.fine_box(30, 38, -15, -14, -52, -50)
    grip_micro.fine_box(30, 38, 13, 14, -52, -50)

    optic_micro = part("OpticMicroDetail", "MachinedSteel")
    optic_micro.fine_box(-14, -10, -15, -14, 33, 38)
    optic_micro.fine_box(10, 14, -15, -14, 33, 38)
    optic_micro.fine_box(-12, 12, -15, -14, 40, 42)
    optic_micro.fine_box(-12, 12, 13, 14, 40, 42)

    rail_micro = part("RailMicroTeeth", "MachinedSteel")
    for x in range(-48, 26, 2):
        xx = x * 2
        rail_micro.fine_box(xx, xx + 2, -3, 3, 23, 25)
    for x in range(28, 55, 4):
        xx = x * 2
        rail_micro.fine_box(xx, xx + 3, -3, 3, 21, 23)

    for obj in asset_collection.objects:
        obj["asset_id"] = "WPN-001"
        obj["stage"] = "Reference-matched fine-grained voxel art"
    for name, (vox, material, pivot) in parts.items():
        if vox is None:
            continue
        make_voxel_object(name, vox, asset_collection, material, pivot=pivot)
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
        "front_left_three_quarter": ((-2.70, -3.55, 1.20), (0.02, 0.0, -0.05), 3.02, -3.2),
        "side_reference": ((0.0, -4.35, 0.78), (0.0, 0.0, -0.07), 2.48, 0.0),
        "rear_right_three_quarter": ((2.52, -3.48, 1.18), (0.06, 0.0, -0.05), 3.02, -1.6),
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
        "stage": "Stage 4 — fine-grained voxel reconstruction from three-angle reference",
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
        "geometry_method": "fine-grained 9 mm voxel grid with doubled 18 mm structural cells, exposed-face culling, micro-tier armour, recessed channels and segmented square energy collars",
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
        "angle_reference_sha256": "04065b30a40f925318143017b480f014b050d698715e89217ada4b4b22c88c49",
        "angle_reference_dimensions_px": [1536, 864],
        "reference_views": {
            "hero_three_quarter": "direct original hero reference",
            "front_left_three_quarter": "direct three-angle reference",
            "side_reference": "direct three-angle reference",
            "rear_right_three_quarter": "direct three-angle reference",
            "side_inferred": "inferred", "front_inferred": "inferred",
            "rear_inferred": "inferred", "top_inferred": "inferred"
        },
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
