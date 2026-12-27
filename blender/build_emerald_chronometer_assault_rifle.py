#!/usr/bin/env python3
"""Build WPN-002 Emerald Chronometer Assault Rifle, emerald chrono-themed detailed geometry.

Source of truth: Blender Python. All structural geometry is grid-aligned, square-faced
voxel construction. No remesh, voxel filters, or post-export geometry edits are used.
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
ASSET_DIR = ROOT / "assets" / "weapons" / "emerald_chronometer_assault_rifle"
PREVIEW_DIR = ROOT / "previews" / "weapons" / "emerald_chronometer_assault_rifle"
BLEND_PATH = ASSET_DIR / "emerald_chronometer_assault_rifle.blend"
GLB_PATH = ASSET_DIR / "emerald_chronometer_assault_rifle.glb"
AUDIT_PATH = PREVIEW_DIR / "emerald_chronometer_assault_rifle_stage1_audit.json"
GRID = 0.009
SOURCE_REFERENCE = "GitHub Issues #11 and #12: ornate emerald clockwork / energy visual direction; WPN-001 rifle geometry baseline"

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
        """Add an 18 mm design-grid cuboid as 8 connected 9 mm cells."""
        self.fine_box(int(x0) * 2, int(x1) * 2,
                      int(y0) * 2, int(y1) * 2,
                      int(z0) * 2, int(z1) * 2)

    def fine_box(self, x0, x1, y0, y1, z0, z1):
        """Add a half-open cuboid directly on the 9 mm detail grid."""
        for x in range(int(x0), int(x1)):
            for y in range(int(y0), int(y1)):
                for z in range(int(z0), int(z1)):
                    self.cells.add((x, y, z))

    def discard_box(self, x0, x1, y0, y1, z0, z1):
        """Remove a half-open cuboid directly on the 9 mm detail grid."""
        for x in range(int(x0), int(x1)):
            for y in range(int(y0), int(y1)):
                for z in range(int(z0), int(z1)):
                    self.cells.discard((x, y, z))

    def beam(self, a, b, width=1, depth=1):
        """Add a stepped beam from 18 mm design-grid points on the 9 mm grid."""
        ax, ay, az = (int(v) * 2 for v in a)
        bx, by, bz = (int(v) * 2 for v in b)
        width *= 2
        depth *= 2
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
    p = Vector(pivot) * (2 * GRID)
    for cell in sorted(vox.cells):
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
        x, y, z = location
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
    obj["asset_id"] = "WPN-002"
    obj["construction"] = "batched pixel-block geometry"
    return obj


def build_weapon(asset_collection, materials):
    """Reference-led WPN-002 rebuild: connected armour, modular mechanics and energy."""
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
    # Hollow handguard spine: four stepped rails around a narrow central backbone.
    # Open side channels expose the segmented energy collars instead of burying them.
    body.box(-50, -13, -4, 4, -3, 3)
    body.box(-48, -15, -8, 8, 3, 5)
    body.box(-48, -15, -8, 8, -5, -3)
    body.box(-48, -15, -8, -6, -3, 3)
    body.box(-48, -15, 6, 8, -3, 3)
    # Receiver is a ribbed cage, not one continuous cuboid: central spine, top/bottom rails,
    # and compact crossmembers leave a readable side window between the armour stations.
    body.box(-17, 20, -5, 5, -3, 3)
    body.box(-15, 18, -7, 7, 5, 7)
    body.box(-15, 17, -7, 7, -7, -5)
    body.box(-17, -12, -7, 7, -5, 5)
    body.box(13, 20, -7, 7, -5, 5)
    body.box(-11, -9, -7, -5, -5, 5)
    body.box(10, 12, -7, -5, -5, 5)
    body.box(-11, -9, 5, 7, -5, 5)
    body.box(10, 12, 5, 7, -5, 5)
    # Lower receiver and magazine well.
    body.box(-12, 17, -6, 6, -13, -7)
    body.box(-10, 15, -7, 7, -10, -5)
    body.box(-10, 4, -8, 8, -12, -8)
    body.box(-8, 3, -7, 7, -15, -11)
    # Buffer bridge and the stock's open triangular structural frame.
    body.box(17, 27, -5, 5, -4, 7)
    body.box(22, 29, -4, 4, 5, 9)
    for x0, x1 in ((25, 34), (35, 44), (45, 53)):
        body.box(x0, x1, -3, 3, 7, 8)
    body.beam((25, 0, -5), (48, 0, -9), width=1, depth=1)
    body.beam((43, 0, -8), (53, 0, 7), width=1, depth=1)
    body.beam((25, 0, -4), (32, 0, -9), width=1, depth=1)
    body.box(53, 58, -2, 2, -6, 6)
    body.box(55, 59, -3, 3, -5, 5)
    body.box(29, 33, -2, 2, -7, -5)
    body.box(31, 47, -2, 2, -10, -8)

    # Layered deep emerald fore-end armour with repeated stepped ribs and inset wells.
    hand = part("HandguardArmour", "EmeraldArmor")
    # Four short armour stations leave deliberate gaps at the three energy collars.
    # Each side is split into upper/lower plates rather than one uninterrupted slab.
    panel_spans = ((-49, -44), (-40, -32), (-28, -20), (-16, -13))
    for x0, x1 in panel_spans:
        hand.box(x0, x1, -8, -7, -5, -2)
        hand.box(x0, x1, -8, -7, 2, 5)
        hand.box(x0, x1, 7, 8, -5, -2)
        hand.box(x0, x1, 7, 8, 2, 5)
        hand.box(x0 + 1, x1 - 1, -9, -8, -4, 4)
        hand.box(x0 + 1, x1 - 1, 8, 9, -4, 4)
    # Top and lower skins follow the same separated panel rhythm.
    for x0, x1 in panel_spans:
        hand.box(x0, x1, -8, 8, 5, 7)
        hand.box(x0, x1, -8, 8, -7, -5)
    for x in (-47, -38, -26, -14):
        hand.box(x, x + 2, -9, -8, -3, 4)
        hand.box(x, x + 2, 8, 9, -3, 4)
    # Raised, angular front and rear handguard shoulders.
    hand.box(-50, -46, -8, 8, -5, 5)
    hand.box(-16, -13, -8, 8, -5, 5)
    for x0, x1 in ((-46, -43), (-34, -31), (-22, -19)):
        hand.box(x0, x1, -9, -8, -7, -6)
        hand.box(x0, x1, 8, 9, -7, -6)

    # Receiver side armour: long upper plate, lower cheek, stepped angular borders.
    receiver = part("ReceiverArmour", "EmeraldArmor")
    for x0, x1, z0, z1 in (
        (-15, -9, 1, 6), (-6, 0, 2, 7), (3, 9, 1, 6), (12, 17, 0, 5)
    ):
        receiver.box(x0, x1, -9, -8, z0, z1)
        receiver.box(x0, x1, 8, 10, z0, z1)
        receiver.box(x0 + 1, x1 - 1, -10, -9, z0 - 1, z1 - 1)
    # Lower cheek is now four short stepped plates, leaving mechanical gaps between them.
    for x0, x1 in ((-13, -8), (-6, 1), (3, 10), (12, 15)):
        receiver.box(x0, x1, -10, -9, -5, -2)
        receiver.box(x0, x1, 9, 10, -5, -2)
    receiver.box(-15, -11, -9, -8, -5, 6)
    receiver.box(13, 18, -9, -8, -5, 6)
    receiver.box(-13, 13, -8, 8, 8, 10)
    receiver.box(-10, 11, -7, 7, -14, -12)
    # Stepped side ribs, fasteners and rear receiver cap.
    for x in (-11, -5, 2, 9, 15):
        receiver.box(x, x + 2, -10, -9, -2, 5)
    receiver.box(17, 22, -8, 8, -4, 7)
    receiver.box(19, 24, -9, -8, -2, 5)

    # Stock surface treatment keeps the triangular lower frame open and the cheek segmented.
    stock = part("StockArmour", "EmeraldArmor")
    for x0, x1 in ((28, 35), (36, 43), (44, 50)):
        stock.box(x0, x1, -4, 4, 8, 9)
        stock.box(x0 + 1, x1 - 1, -5, -4, 6, 8)
        stock.box(x0 + 1, x1 - 1, 4, 5, 6, 8)
    # Three short upper cheek caps give the stock a stepped, non-monolithic top edge.
    for x0, x1 in ((32, 37), (39, 44), (46, 49)):
        stock.box(x0, x1, -4, 4, 9, 10)
        stock.box(x0 + 1, x1 - 1, -5, 5, 10, 11)
    # A narrow stepped butt pad follows the reduced core and keeps its square voxel edge.
    stock.box(53, 58, -2, 2, -6, 6)
    stock.box(55, 59, -3, 3, -5, 5)
    stock.box(44, 51, -3, 3, -8, -7)
    stock.box(27, 32, -3, 3, -7, -5)
    for x in (31, 40, 48):
        stock.box(x, x + 2, -6, -5, 8, 10)
        stock.box(x, x + 2, 5, 6, 8, 10)

    # Picatinny top spine, individual teeth and under-barrel rail system.
    rails = part("Rails", "BlackSteel")
    rails.box(-51, 27, -3, 3, 7, 9)
    rails.box(-50, 26, -2, 2, 9, 10)
    for x in range(-48, 26, 3):
        rails.box(x, x + 2, -2, 2, 10, 12)
    rails.box(-44, -17, -2, 2, -10, -8)
    for x in range(-41, -17, 4):
        rails.box(x, x + 2, -2, 2, -12, -10)
    rails.box(24, 50, -2, 2, 8, 9)
    for x in range(27, 51, 4):
        rails.box(x, x + 2, -2, 2, 9, 10)

    # Moving side slide remains independent, with an open, recessed ejection port.
    slide = part("Slide", "BlackSteel", pivot=(1, -9, 2))
    slide.box(-7, -2, -11, -9, 3, 7)
    slide.box(0, 5, -11, -9, 3, 7)
    slide.box(7, 14, -11, -9, 3, 7)
    slide.box(-5, 1, -12, -11, 4, 8)
    slide.box(4, 12, -12, -11, 4, 8)
    slide.box(0, 10, -13, -12, 1, 5)
    slide.box(11, 15, -12, -10, 0, 4)
    for x in range(-5, 10, 3):
        slide.box(x, x + 1, -13, -11, -1, 5)
    for x in range(2, 9):
        for z in range(1, 5):
            slide.discard_box(x * 2, (x + 1) * 2, -22, -20, z * 2, (z + 1) * 2)
            slide.discard_box(x * 2, (x + 1) * 2, -20, -18, z * 2, (z + 1) * 2)

    # Functional trigger pivot.
    trigger = part("Trigger", "BlackSteel", pivot=(6, 0, -9))
    trigger.box(3, 6, -5, 5, -13, -10)
    trigger.box(6, 9, -5, 5, -14, -12)
    trigger.box(9, 12, -5, 5, -13, -10)
    trigger.beam((6, 0, -9), (8, 0, -14), width=2, depth=2)

    # Separate curved magazine with a narrower shell and a tapered floor plate.
    mag = part("Mag", "EmeraldArmor", pivot=(-3, 0, -3))
    mag.box(-9, 3, -3, 3, -7, -4)
    mag.box(-8, 2, -3, 3, -10, -7)
    mag.box(-7, 2, -3, 3, -15, -10)
    mag.box(-6, 1, -3, 3, -20, -15)
    mag.box(-5, 0, -3, 3, -24, -20)
    mag.box(-4, -1, -3, 3, -27, -24)
    mag.box(-9, -7, -4, -3, -24, -8)
    mag.box(1, 3, -4, 4, -23, -9)
    mag.box(-6, 1, -4, 4, -29, -27)
    mag.box(-7, 2, -4, 4, -27, -24)
    for z in range(-24, -9, 3):
        mag.box(-7, -5, -4, -3, z, z + 2)
        mag.box(0, 2, 3, 4, z, z + 2)

    # Magazine channel/window and narrower stepped pistol grip.
    mag_detail = part("MagazineDetails", "EmeraldEdge")
    mag_detail.box(-4, -2, -4, -3, -24, -11)
    mag_detail.box(-3, 0, -5, -4, -18, -16)
    grip = part("PistolGrip", "ArmorShadow", pivot=(14, 0, -8))
    grip.beam((13, 0, -8), (18, 0, -22), width=5, depth=4)
    grip.box(13, 19, -4, 4, -24, -21)
    grip.box(13, 18, -4, 4, -21, -18)
    grip.box(12, 17, -5, 5, -18, -12)
    grip.box(11, 15, -6, -5, -13, -7)
    grip_detail = part("GripTexture", "EmeraldEdge")
    for z in (-22, -19, -16, -13):
        grip_detail.box(16, 18, -5, -4, z, z + 1)
    for x in (14, 17):
        grip_detail.box(x, x + 1, -5, -4, -23, -17)

    # Three distinct square energy collars match the supplied weapon reference.
    # Each dark structural frame carries separated emerald bars and hot-mint corner nodes.
    coil_base = part("EnergyCoilFrames", "BlackSteel")
    coil_glow = part("EnergyCoils", "EnergyEmerald")
    coil_terminals = part("EnergyCoilTerminals", "EnergyMint")
    for x in (-42, -30, -18):
        xf = x * 2
        coil_base.fine_box(xf - 1, xf + 1, -16, 16, 16, 18)
        coil_base.fine_box(xf - 1, xf + 1, -16, 16, -18, -16)
        coil_base.fine_box(xf - 1, xf + 1, -18, -16, -16, 16)
        coil_base.fine_box(xf - 1, xf + 1, 16, 18, -16, 16)
        # Four broken runs leave dark corner gaps on each square face.
        for ya, yb in ((-13, -6), (6, 13)):
            coil_glow.fine_box(xf, xf + 1, ya, yb, 18, 19)
            coil_glow.fine_box(xf, xf + 1, ya, yb, -19, -18)
        for za, zb in ((-13, -6), (6, 13)):
            coil_glow.fine_box(xf, xf + 1, -19, -18, za, zb)
            coil_glow.fine_box(xf, xf + 1, 18, 19, za, zb)
        for ya, yb in ((-15, -12), (12, 15)):
            coil_terminals.fine_box(xf, xf + 1, ya, yb, 18, 20)
            coil_terminals.fine_box(xf, xf + 1, ya, yb, -20, -18)
        for za, zb in ((-15, -12), (12, 15)):
            coil_terminals.fine_box(xf, xf + 1, -20, -18, za, zb)
            coil_terminals.fine_box(xf, xf + 1, 18, 20, za, zb)

    # Compact stepped optic with a small raised lens, not a tall solid block.
    optic = part("Optic", "BlackSteel", pivot=(-1, 0, 12))
    optic.box(-7, 5, -5, 5, 11, 15)
    optic.box(-6, 4, -6, 6, 14, 17)
    optic.box(-4, 2, -7, 7, 17, 19)
    optic.box(-6, 4, -6, 6, 19, 20)
    optic.box(-8, -6, -6, 6, 13, 17)
    optic.box(4, 6, -6, 6, 13, 17)
    # Carve a real sight window through the stacked housing; the upper frame stays square.
    optic.discard_box(-8, 4, -6, 6, 29, 36)
    optic_lens = part("OpticEnergy", "EnergyMint")
    optic_lens.box(-1, 1, -7, -6, 15, 18)
    optic_lens.box(-1, 1, -7, -6, 18, 19)

    # Front and rear iron sights with squared apertures.
    sights = part("Sights", "MachinedSteel")
    sights.box(-49, -46, -3, 3, 11, 17)
    sights.box(-51, -44, -4, 4, 16, 18)
    sights.box(-49, -47, -5, 5, 14, 17)
    sights.box(21, 24, -3, 3, 11, 15)
    sights.box(19, 26, -4, 4, 14, 16)
    sights.box(20, 22, -5, 5, 12, 15)

    # Integrated luminous routes and pixel-glyphs on the near and far armour panels.
    channels = part("EnergyChannels", "EnergyMint")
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
    for z in (-24, -21, -18, -15, -12):
        channels.box(-5, -4, -6, -5, z, z + 2)
        channels.box(-4, -2, -6, -5, z + 1, z + 2)

    # Machined collars, ports, screws and dark lower barrel rails.
    metal_detail = part("BarrelAndReceiverDetails", "MachinedSteel")
    for x in (-56, -52, -14, 18, 24):
        metal_detail.box(x, x + 1, -9, -8, -4, 4)
    metal_detail.box(-48, -43, -4, 4, 4, 5)
    metal_detail.box(-48, -43, -4, 4, -4, -3)
    metal_detail.box(-9, 8, -10, -9, -7, -6)
    metal_detail.box(-8, 7, 9, 10, -7, -6)

    # Fine-grid layered armour, inset borders, mechanical vents and compact fasteners.
    micro_trim = part("MicroArmourTrim", "EmeraldEdge")
    for x in range(-94, -30, 12):
        micro_trim.fine_box(x, x + 7, -18, -17, -10, -8)
        micro_trim.fine_box(x + 2, x + 8, 17, 18, -10, -8)
        micro_trim.fine_box(x, x + 5, -19, -18, 8, 10)
    micro_vents = part("MicroHandguardVents", "BlackSteel")
    for x in (-88, -76, -64, -52, -40):
        micro_vents.fine_box(x, x + 5, -18, -17, -7, 5)
        micro_vents.fine_box(x + 1, x + 6, 17, 18, -7, 5)
    micro_rail = part("RailFineTeeth", "MachinedSteel")
    for x in range(-98, 54, 8):
        micro_rail.fine_box(x, x + 3, -2, 2, 24, 27)
    micro_receiver = part("ReceiverMicroHardware", "MachinedSteel")
    for x, z in ((-20, 8), (-10, -5), (3, -7), (15, 5), (28, -2)):
        micro_receiver.fine_box(x, x + 3, -21, -19, z, z + 3)
    micro_mag = part("MagazineFineRibs", "BlackSteel")
    for z in range(-48, -14, 6):
        micro_mag.fine_box(-12, -9, -8, -7, z, z + 2)
        micro_mag.fine_box(-1, 2, 7, 8, z, z + 2)
    micro_grip = part("GripFineTexture", "BlackSteel")
    for z in range(-42, -20, 4):
        micro_grip.fine_box(28, 37, -10, -9, z, z + 2)
    micro_stock = part("StockMicroArmour", "EmeraldEdge")
    for x in (58, 72, 86, 100):
        micro_stock.fine_box(x, x + 4, -12, -11, 14, 18)
    micro_optic = part("OpticFineLayers", "MachinedSteel")
    micro_optic.fine_box(-17, -13, -15, 15, 33, 36)
    micro_optic.fine_box(7, 11, -15, 15, 33, 36)

    # Extra side-facing 9 mm panel keys create a fine stepped surface rhythm.
    # These are discrete overlays with small gaps, not smoothing or remeshing.
    micro_panels = part("FineSteppedPanelInlays", "EmeraldEdge")
    for x in (-92, -80, -68, -56, -44, -32):
        micro_panels.fine_box(x, x + 4, -18, -16, 8, 10)
        micro_panels.fine_box(x + 1, x + 3, -18, -16, -10, -8)
    for x, z in ((-24, 10), (-18, 4), (-6, 10), (6, 4), (16, 10)):
        micro_panels.fine_box(x, x + 4, -20, -18, z, z + 2)
    for z in range(-44, -16, 6):
        micro_panels.fine_box(-12, -10, -12, -10, z, z + 3)
        micro_panels.fine_box(0, 2, -12, -10, z + 1, z + 3)
    for x in (58, 70, 82, 94):
        micro_panels.fine_box(x, x + 4, -12, -10, 12, 14)

    fine_channels = part("FineMechanicalChannels", "BlackSteel")
    for x in (-86, -74, -62, -50, -38):
        fine_channels.fine_box(x, x + 5, -18, -17, -2, 0)
    fine_channels.fine_box(-22, 18, -19, -18, 5, 6)
    fine_channels.fine_box(-16, -14, -19, -18, 2, 12)
    fine_channels.fine_box(12, 14, -19, -18, 2, 12)
    fine_channels.fine_box(60, 100, -12, -11, 10, 11)


    # Receiver-mounted chronometer assembly: an exposed brass gear, precision index ring,
    # eight-spoke rotor and mint power core. The mechanism stays inside the rifle's receiver
    # envelope so the object continues to read as a functional firearm.
    chrono_backing = part("ChronoGearBacking", "ArmorShadow")
    chrono_outer = part("ChronoGearOuter", "Brass")
    chrono_teeth = part("ChronoGearTeeth", "BronzeDark")
    chrono_index = part("ChronoIndexMarkers", "BrassBright")
    chrono_rotor = part("ChronoRotor", "BrassBright", pivot=(0, -12, 0))
    chrono_core = part("ChronoCore", "EnergyEmerald")

    def add_ring(vox, radius, y0, y1, samples=72, half_width=1):
        for i in range(samples):
            angle = (2.0 * math.pi * i) / samples
            xf = round(math.cos(angle) * radius * 2)
            zf = round(math.sin(angle) * radius * 2)
            vox.fine_box(xf-half_width, xf+half_width+1, y0, y1,
                         zf-half_width, zf+half_width+1)

    add_ring(chrono_backing, 6.8, -22, -20, samples=72, half_width=2)
    add_ring(chrono_outer, 6.25, -24, -22, samples=72, half_width=1)
    # Twenty-four squared gear teeth are chunky enough to remain legible at game distance.
    for i in range(24):
        angle = (2.0 * math.pi * i) / 24
        xf = round(math.cos(angle) * 7.35 * 2)
        zf = round(math.sin(angle) * 7.35 * 2)
        chrono_teeth.fine_box(xf-2, xf+2, -26, -22, zf-2, zf+2)
    # Twelve index blocks frame the rotor without obscuring it.
    for i in range(12):
        angle = (2.0 * math.pi * i) / 12
        radius = 5.15 if i % 3 else 5.45
        xf = round(math.cos(angle) * radius * 2)
        zf = round(math.sin(angle) * radius * 2)
        chrono_index.fine_box(xf-1, xf+1, -27, -24, zf-1, zf+1)
    for i in range(8):
        angle = (2.0 * math.pi * i) / 8
        ex = round(math.cos(angle) * 4.2)
        ez = round(math.sin(angle) * 4.2)
        chrono_rotor.beam((0, -12, 0), (ex, -12, ez), width=1, depth=1)
    chrono_rotor.box(-1, 2, -13, -12, -1, 2)
    # A smaller inner ring and spoke cut-outs make the central gear feel mechanical.
    add_ring(chrono_rotor, 3.45, -26, -24, samples=48, half_width=1)
    # The core is a stepped octagonal cluster rather than a smooth glowing sphere.
    for x in range(-3, 4):
        for z in range(-3, 4):
            if (x*x + z*z) <= 10:
                chrono_core.fine_box(x*2-1, x*2+1, -29, -26, z*2-1, z*2+1)

    # Four small satellite cogs sit within the dial, each with a toothed brass rim
    # and a dark recessed centre. Their positions follow the receiver-mounted clock face.
    chrono_satellites = part("ChronoSatelliteGears", "Brass")
    satellite_centres = []
    for i in range(4):
        angle = math.radians(45 + i * 90)
        cx = round(math.cos(angle) * 4.55 * 2)
        cz = round(math.sin(angle) * 4.55 * 2)
        satellite_centres.append((cx, cz))
        for j in range(32):
            tooth_angle = (2.0 * math.pi * j) / 32
            tx = cx + round(math.cos(tooth_angle) * 1.25 * 2)
            tz = cz + round(math.sin(tooth_angle) * 1.25 * 2)
            chrono_satellites.fine_box(tx-1, tx+2, -28, -25, tz-1, tz+2)
        for j in range(32):
            tooth_angle = (2.0 * math.pi * j) / 32
            rx = cx + round(math.cos(tooth_angle) * 0.82 * 2)
            rz = cz + round(math.sin(tooth_angle) * 0.82 * 2)
            chrono_satellites.fine_box(rx-1, rx+1, -28, -25, rz-1, rz+1)

    # Two distinct brass hands make the clockwork identity unmistakable without turning
    # the rifle into a clock prop. They sit over the glowing hub and remain independently animated.
    chrono_hands = part("ChronoHands", "BrassBright", pivot=(0, -18, 0))
    # Longer, offset hands make the central chronometer legible through the open ring.
    chrono_hands.beam((0, -18, 0), (0, -18, 5), width=1, depth=1)
    chrono_hands.beam((0, -18, 0), (3, -18, 2), width=1, depth=1)
    chrono_hands.box(-1, 2, -19, -18, -1, 2)

    # Brass retention clips on the three fore-end energy collars.
    collar_accents = part("BrassEnergyCollarClips", "BrassBright")
    for x in (-42, -30, -18):
        xf = x * 2
        for side in (-1, 1):
            for vertical in (-1, 1):
                y0, y1 = sorted((side * 14, side * 17))
                z0, z1 = sorted((vertical * 14, vertical * 17))
                collar_accents.fine_box(xf-1, xf+2, y0, y1, z0, z1)

    # Layered holographic chronometer aperture, sampled from the Issue #11 video.
    # These rings remain mounted to the receiver; they frame the gear train without
    # changing the rifle's length, stock, grip, magazine or firing axis.
    # The clockface rails use a low-energy mint enamel so they read as fine glass-metal
    # instead of one blown-out white disc. Tick marks are a separate, brighter mesh.
    chrono_holo = part("ChronoHoloRing", "EnergyMintSoft", pivot=(0, -18, 0))
    chrono_holo_ticks = part("ChronoHoloTicks", "EnergyMint", pivot=(0, -18, 0))
    chrono_holo_brass = part("ChronoHoloBrassArcs", "BrassBright", pivot=(0, -16, 0))
    chrono_clock_indices = part("ChronoClockIndices", "BrassBright")
    chrono_vortex = part("ChronoVortexArcs", "EnergyEmerald", pivot=(0, -10, 0))
    chrono_vortex_filaments = part("ChronoVortexFilaments", "EnergyPale", pivot=(0, -10, 0))
    chrono_sparks = part("ChronoEnergySparks", "EnergyMint", pivot=(0, -18, 0))

    # Two thin, subdued concentric rails leave the exposed brass gearwork visible.
    add_ring(chrono_holo, 8.25, -35, -34, samples=112, half_width=1)
    add_ring(chrono_holo, 7.55, -34, -33, samples=96, half_width=1)
    add_ring(chrono_holo_brass, 7.05, -32, -31, samples=112, half_width=1)

    # Forty-eight separated tick bars: longer at the quarter hours, shorter between.
    # One-cell marks and wider angular spacing prevent the index scale merging into a disc.
    for i in range(48):
        angle = (2.0 * math.pi * i) / 48
        tick_length = 0.72 if i % 12 == 0 else (0.48 if i % 4 == 0 else 0.24)
        steps = max(1, round(tick_length * 2))
        for j in range(steps):
            radius = 8.58 + j * 0.50
            tx = round(math.cos(angle) * radius * 2)
            tz = round(math.sin(angle) * radius * 2)
            chrono_holo_ticks.fine_box(tx, tx+1, -37, -35, tz, tz+1)

    # Twelve short brass dial indices around the exposed gear train.
    for i in range(12):
        angle = (2.0 * math.pi * i) / 12
        radius = 6.25
        length = 0.72 if i % 3 == 0 else 0.42
        for j in range(max(1, round(length * 2))):
            r = radius + j * 0.36
            ix = round(math.cos(angle) * r * 2)
            iz = round(math.sin(angle) * r * 2)
            chrono_clock_indices.fine_box(ix, ix+1, -29, -27, iz, iz+1)

    # Four separated brass arcs echo the reference's thin floating orbital rails.
    for start_degrees, end_degrees in ((8, 76), (98, 166), (188, 256), (278, 346)):
        for i in range(30):
            angle = math.radians(start_degrees + (end_degrees - start_degrees) * i / 29)
            rx = round(math.cos(angle) * 8.00 * 2)
            rz = round(math.sin(angle) * 8.00 * 2)
            chrono_holo_brass.fine_box(rx-1, rx+1, -33, -32, rz-1, rz+1)

    # A soft geometric vortex sits just behind the brass clock face. Broken annular
    # segments and radial filaments create the rotating aperture impression in 3D.
    # Broken emerald annuli sit just behind the thin index ring and outside the gear face.
    add_ring(chrono_vortex, 9.55, -30, -29, samples=128, half_width=1)
    for start_degrees, end_degrees in ((-18, 92), (112, 214), (238, 342)):
        for i in range(44):
            angle = math.radians(start_degrees + (end_degrees - start_degrees) * i / 43)
            radius = 8.88 + (0.22 * math.sin(i * 0.19))
            vx = round(math.cos(angle) * radius * 2)
            vz = round(math.sin(angle) * radius * 2)
            chrono_vortex.fine_box(vx-1, vx+1, -31, -29, vz-1, vz+1)

    # Uneven radial wisps provide the vortex impression without covering the clock dial.
    for i in range(24):
        angle = (2.0 * math.pi * i) / 24
        r0 = 9.00
        r1 = 9.75 + (0.55 if i % 4 == 0 else (0.20 if i % 2 == 0 else 0.0))
        x0 = round(math.cos(angle) * r0)
        z0 = round(math.sin(angle) * r0)
        x1 = round(math.cos(angle) * r1)
        z1 = round(math.sin(angle) * r1)
        chrono_vortex_filaments.beam((x0, -15, z0), (x1, -15, z1), width=1, depth=1)

    # Discrete floating mint sparks stay close to the aperture so the weapon remains readable.
    for i in range(36):
        angle = (2.0 * math.pi * i) / 36
        radius = 8.75 + (0.38 * (i % 4))
        sx = round(math.cos(angle) * radius * 2)
        sz = round(math.sin(angle) * radius * 2)
        half = 1 if i % 5 else 2
        chrono_sparks.fine_box(sx-half, sx+half+1, -38, -36, sz-half, sz+half+1)

    # Circular mint chronometer hoops are nested inside the three squared handguard
    # housings. The square frames stay structural; the circular energy elements add
    # the orbital language of the reference clip around the barrel.
    circular_hoops = part("CircularChronoHoopFrames", "Brass")
    circular_hoop_glow = part("CircularChronoHoopSegments", "EnergyMint")
    circular_hoop_terminals = part("CircularChronoHoopTerminals", "BrassBright")
    for x in (-42, -30, -18):
        xf = x * 2
        for i in range(72):
            angle = (2.0 * math.pi * i) / 72
            cy = round(math.cos(angle) * 5.45 * 2)
            cz = round(math.sin(angle) * 5.45 * 2)
            circular_hoops.fine_box(xf-1, xf+1, cy-1, cy+1, cz-1, cz+1)
            if i % 3 == 0:
                ey = round(math.cos(angle) * 4.92 * 2)
                ez = round(math.sin(angle) * 4.92 * 2)
                circular_hoop_glow.fine_box(xf-1, xf+1, ey-1, ey+1, ez-1, ez+1)
        for angle in (0, math.pi/2, math.pi, 3*math.pi/2):
            ty = round(math.cos(angle) * 5.45 * 2)
            tz = round(math.sin(angle) * 5.45 * 2)
            circular_hoop_terminals.fine_box(xf-2, xf+2, ty-2, ty+2, tz-2, tz+2)

    # Brass receiver screws and tiny upper-rail highlight teeth.
    brass_hardware = part("BrassReceiverHardware", "Brass")
    for x in (-13, -6, 1, 8, 15, 20):
        brass_hardware.fine_box(x*2, x*2+2, -22, -20, 11, 13)
        brass_hardware.fine_box(x*2, x*2+2, -22, -20, -13, -11)
    rail_inlays = part("GoldRailInlays", "BrassBright")
    for x in range(-46, 24, 6):
        rail_inlays.fine_box(x*2, x*2+2, -6, -4, 20, 22)

    # Muzzle point is a true exportable origin for the host game's firing system.
    muzzle = bpy.data.objects.new("MuzzlePoint", None)
    asset_collection.objects.link(muzzle)
    muzzle.empty_display_type = 'SPHERE'
    muzzle.empty_display_size = 0.035
    muzzle.location = (-126 * GRID, 0.0, 4 * GRID)
    muzzle["role"] = "barrel-tip muzzle flash / projectile origin"
    parts["MuzzlePoint"] = (None, None, (0, 0, 0))

    # Render-visible muzzle plasma: one batched beam/core, not dozens of scene objects.
    muzzle_specs = [
        ((-1.155, 0.0, 0.036), (0.064, 0.032, 0.030)),
        ((-1.215, 0.0, 0.036), (0.032, 0.042, 0.042)),
        ((-1.258, 0.0, 0.036), (0.015, 0.024, 0.024)),
    ]
    make_cube_batch("MuzzlePlasma", muzzle_specs, materials["EnergyCore"], asset_collection)

    # A deterministic cluster of bright mint pixel fragments around the muzzle and coils.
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
    make_cube_batch("FloatingEnergyPixels", pixels, materials["EnergyMint"], asset_collection)

    # Soft emerald glints as small diamond-cut voxel cubes, rotated in the side plane.
    diamonds = [
        ("ForeguardEnergyCrystal", (-0.48, -0.205, 0.060), 0.052),
        ("ReceiverEnergyCrystal", (0.16, -0.205, 0.135), 0.048),
        ("OpticEnergyCrystal", (-0.025, -0.105, 0.385), 0.043),
    ]
    for name, location, size in diamonds:
        obj = add_cube(name, location, (size, size, size), materials["EnergyMint"], asset_collection)
        obj.rotation_euler[0] = math.radians(45)
        obj["asset_id"] = "WPN-002"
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

    for obj in asset_collection.objects:
        obj["asset_id"] = "WPN-002"
        obj["stage"] = "Emerald chrono-themed detailed rifle variant"
    for name, (vox, material, pivot) in parts.items():
        if vox is None:
            continue
        make_voxel_object(name, vox, asset_collection, material, pivot=pivot)
    weapon_objects = {obj.name: obj for obj in asset_collection.objects}
    rotor = weapon_objects.get("ChronoRotor")
    hands = weapon_objects.get("ChronoHands")
    holo_ring = weapon_objects.get("ChronoHoloRing")
    holo_ticks = weapon_objects.get("ChronoHoloTicks")
    vortex_arcs = weapon_objects.get("ChronoVortexArcs")
    vortex_sparks = weapon_objects.get("ChronoEnergySparks")
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 120
    for moving_part, turns, group_name in (
        (rotor, 1.0, "Chronometer Gear Rotor"),
        (hands, 1.0 / 12.0, "Chronometer Clock Hands"),
        (holo_ring, -0.5, "Chronometer Holographic Index Ring"),
        (holo_ticks, -0.5, "Chronometer Segmented Tick Scale"),
        (vortex_arcs, 0.35, "Chronometer Emerald Vortex"),
        (vortex_sparks, -0.75, "Chronometer Energy Sparks"),
    ):
        if moving_part is None:
            continue
        moving_part.rotation_euler[1] = 0.0
        moving_part.keyframe_insert(data_path="rotation_euler", index=1, frame=1, group=group_name)
        moving_part.rotation_euler[1] = math.tau * turns
        moving_part.keyframe_insert(data_path="rotation_euler", index=1, frame=121, group=group_name)
        if moving_part.animation_data and moving_part.animation_data.action:
            for curve in moving_part.animation_data.action.fcurves:
                for point in curve.keyframe_points:
                    point.interpolation = "LINEAR"
    scene.frame_set(1)
    return weapon_objects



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
    area("CoolFill", (1.4, -1.0, 2.6), 180, 3.2, (0.72, 0.92, 1.0), (0, 0, -0.08))
    area("RearRim", (0.6, 2.0, 3.0), 260, 3.0, (0.67, 1.0, 0.86), (0, 0, -0.08))
    area("FrontFill", (-3.0, -0.2, 1.5), 100, 2.0, (1.0, 0.94, 0.90), (-0.1, 0, -0.08))

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = int(os.environ.get("RIFLE_RENDER_SAMPLES", "48"))
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 0.26
    scene.eevee.gtao_factor = 1.25
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = False

    # Restrained compositor glow keeps the 9 mm pixel channels sharp.
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    render_layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 1.40
    glare.size = 6
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

    cameras = {
        "hero_three_quarter": ((-2.0152, -3.9357, 1.6720), (-0.1152, 0.0643, -0.0580), 2.5605, -4.209),
        # Three direct review angles from the user's same-model three-angle sheet.
        "front_left_three_quarter": ((-2.70, -3.55, 1.20), (0.02, 0.0, -0.05), 3.02, -3.2),
        "side_reference": ((0.0, -4.0, 0.80), (0.0, 0.0, -0.08), 2.35, 0.0),
        "rear_right_three_quarter": ((2.52, -3.48, 1.18), (0.06, 0.0, -0.05), 3.02, -1.6),
        # Additional orthographic views remain inferred because they are absent from the reference sheet.
        "front_inferred": ((-4.3, -0.45, 0.72), (-0.05, 0.0, -0.08), 2.15, 0.0),
        "rear_inferred": ((4.3, -0.45, 0.72), (0.05, 0.0, -0.08), 2.15, 0.0),
        "top_inferred": ((0.0, -0.05, 4.5), (0.0, 0.0, -0.08), 2.45, 0.0),
        "side_inferred": ((0.0, 4.0, 0.80), (0.0, 0.0, -0.08), 2.35, 0.0),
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
    asset_collection = bpy.data.collections.new("WPN-002_Emerald_Chronometer_Assault_Rifle")
    stage_collection = bpy.data.collections.new("STUDIO_Warm_Ivory_Reference_Match")
    root.children.link(asset_collection)
    root.children.link(stage_collection)

    materials = {
        "Gunmetal": make_material("Gunmetal", srgb_hex("34343D"), metallic=0.72, roughness=0.34),
        "BlackSteel": make_material("BlackSteel", srgb_hex("1B1B24"), metallic=0.62, roughness=0.30),
        "EmeraldArmor": make_material("Armor_Deep_Emerald", srgb_hex("0D5846"), metallic=0.58, roughness=0.28),
        "ArmorShadow": make_material("Armor_Shadow_GreenBlack", srgb_hex("071C1A"), metallic=0.58, roughness=0.27),
        "EmeraldEdge": make_material("Emerald_Edge_Enamel", srgb_hex("197D63"), metallic=0.64, roughness=0.23),
        "MachinedSteel": make_material("Machined_Brass", srgb_hex("B48643"), metallic=0.86, roughness=0.22),
        "Brass": make_material("Aged_Brass", srgb_hex("A87937"), metallic=0.86, roughness=0.24),
        "BronzeDark": make_material("Dark_Bronze", srgb_hex("56371E"), metallic=0.82, roughness=0.29),
        "BrassBright": make_material("Polished_Brass", srgb_hex("E2BD6B"), metallic=0.88, roughness=0.19),
        "EnergyEmerald": make_material("Energy_Emerald", srgb_hex("15E6A2"), metallic=0.14, roughness=0.20,
                                       emission=srgb_hex("15E6A2"), emission_strength=3.0),
        "EnergyMint": make_material("Energy_Mint", srgb_hex("9BFFE0"), metallic=0.04, roughness=0.18,
                                       emission=srgb_hex("55F5C0"), emission_strength=3.5),
        "EnergyMintSoft": make_material("Energy_Mint_SoftRail", srgb_hex("278F70"), metallic=0.28, roughness=0.26,
                                           emission=srgb_hex("37B98E"), emission_strength=1.15),
        "EnergyCore": make_material("Energy_Core_MintWhite", srgb_hex("E4FFF2"), metallic=0.0, roughness=0.12,
                                    emission=srgb_hex("D8FFF0"), emission_strength=4.0),
        "EnergyPale": make_material("Energy_Pale_MintTrail", srgb_hex("B9F5DC"), metallic=0.0, roughness=0.24,
                                    emission=srgb_hex("70F0C3"), emission_strength=1.25),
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

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.eevee.taa_render_samples = int(os.environ.get("RIFLE_RENDER_SAMPLES", "48"))
    render_views = (
        "hero_three_quarter",
        "front_left_three_quarter",
        "side_reference",
        "rear_right_three_quarter",
        "top_inferred",
    )
    for name in render_views:
        scene.camera = camera_records[name]
        scene.render.filepath = str(PREVIEW_DIR / ("emerald_chronometer_rifle_final_" + name + ".png"))
        bpy.ops.render.render(write_still=True)

    # Export only the reusable weapon collection. Studio and cameras stay editable in .blend.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in asset_collection.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = weapon_objects["Body"]
    bpy.ops.export_scene.gltf(filepath=str(GLB_PATH), export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_materials="EXPORT",
                              export_cameras=False, export_lights=False, export_animations=True)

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
        "asset_id": "WPN-002",
        "asset_name": "Emerald Chronometer Assault Rifle",
        "stage": "Emerald chrono-themed detailed rifle variant",
        "visual_direction_source": SOURCE_REFERENCE,
        "reference_dimensions_px": [1536, 864],
        "reference_landmarks_px": {
            "muzzle_core": [222, 536], "front_sight": [365, 420], "energy_coils": [572, 389],
            "optic_top": [871, 181], "magazine_floorplate": [780, 657], "grip_floor": [1008, 572],
            "stock_butt": [1320, 174]
        },
        "hero_camera": {"location": [-2.0152, -3.9357, 1.6720], "target": [-0.1152, 0.0643, -0.0580],
                        "orthographic_scale": 2.5605, "roll_degrees": -4.209},
        "construction": "9 mm fine-grid stepped voxel occupancy derived from 18 mm design grid; exposed-face culling; logical-part/material batching; hand-authored micro-layers",
        "geometry_method": "fine-grained 9 mm voxel grid with exposed-face culling, layered firearm armour, three square mechanical foreguard housings with inner circular mint hoops, visible brass clock indices and hands, soft concentric emerald-mint rails, separated segmented tick scale, radial emerald vortex filaments and animated energy sparks",
        "design_grid_size_m": 0.018,
        "grid_size_m": GRID,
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
        "emissive_materials": ["Energy_Emerald", "Energy_Mint", "Energy_Core_MintWhite", "Energy_Pale_MintTrail"],
        "geometry_baseline": "WPN-001 Magenta Pulse Assault Rifle; firearm silhouette and functional layout retained",
        "style_reference_issues": [11, 12],
        "reference_views": {
            "hero_three_quarter": "inherited firearm baseline hero composition",
            "front_left_three_quarter": "inferred variant camera based on the WPN-001 firearm baseline",
            "side_reference": "inferred variant camera based on the WPN-001 firearm baseline",
            "rear_right_three_quarter": "inferred variant camera based on the WPN-001 firearm baseline",
            "front_inferred": "inferred orthographic view",
            "rear_inferred": "inferred orthographic view",
            "top_inferred": "inferred orthographic view",
            "side_inferred": "opposite side inferred view"
        },
        "renders": ["emerald_chronometer_rifle_final_" + n + ".png" for n in render_views],
        "blender_version": bpy.app.version_string,
        "glb_bytes": GLB_PATH.stat().st_size,
        "blend_bytes": BLEND_PATH.stat().st_size,
        "glb_sha256": hashlib.sha256(GLB_PATH.read_bytes()).hexdigest(),
        "blend_sha256": hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest(),
    }
    AUDIT_PATH = PREVIEW_DIR / "emerald_chronometer_assault_rifle_final_audit.json"
    AUDIT_PATH.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("WPN001_FINE_VOXEL_BUILD_OK=" + json.dumps({k: audit[k] for k in
          ("vertices", "faces", "mesh_objects", "bounds_m", "materials", "glb_bytes", "blend_bytes")}))


if __name__ == "__main__":
    main()
