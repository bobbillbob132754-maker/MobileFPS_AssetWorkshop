#!/usr/bin/env python3
"""Build WPN-001 Magenta Pulse Assault Rifle, Stage 1 neutral geometry.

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
        x += 5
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
        if original_x < FORE_END_ANCHOR_M:
            sx *= FORE_END_X_SCALE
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
    body.box(-10, 4, -8, 8, -12, -8)
    body.box(-8, 3, -7, 7, -15, -11)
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
        coil_base.box(x - 1, x + 3, -10, 10, 9, 11)
        coil_base.box(x - 1, x + 3, -10, 10, -11, -9)
        coil_base.box(x - 1, x + 3, -11, -9, -9, 9)
        coil_base.box(x - 1, x + 3, 9, 11, -9, 9)
        coil_glow.box(x, x + 2, -10, 10, 11, 12)
        coil_glow.box(x, x + 2, -10, 10, -12, -11)
        coil_glow.box(x, x + 2, -12, -10, -11, 11)
        coil_glow.box(x, x + 2, 10, 12, -11, 11)
        # Hot-pink terminal caps on the visible side of every ring.
        coil_glow.box(x, x + 2, -13, -11, 6, 10)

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
    channels.box(0, 1, -6, -5, -18, -7)
    channels.box(1, 2, -6, -5, -13, -11)
    channels.box(-1, 0, -6, -5, -9, -7)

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
    muzzle.location = (map_asset_world_x(-63 * GRID), 0.0, 2 * GRID)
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

    for obj in asset_collection.objects:
        obj["asset_id"] = "WPN-001"
        obj["stage"] = "Reference-matched final art"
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
        "stage": "Stage 2 — reference-matched materials, energy channels and muzzle effects",
        "reference_sha256": SOURCE_SHA256,
        "reference_dimensions_px": [1536, 864],
        "reference_landmarks_px": {
            "muzzle_core": [222, 536], "front_sight": [365, 420], "energy_coils": [572, 389],
            "optic_top": [871, 181], "magazine_floorplate": [780, 657], "grip_floor": [1008, 572],
            "stock_butt": [1320, 174]
        },
        "hero_camera": {"location": [-1.8284, -4.0244, 1.6720], "target": [0.0716, -0.0244, -0.0580],
                        "orthographic_scale": 2.6931, "roll_degrees": -3.879},
        "construction": "parametric voxel occupancy; uniform grid; exposed-face culling; logical-part material batching",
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
