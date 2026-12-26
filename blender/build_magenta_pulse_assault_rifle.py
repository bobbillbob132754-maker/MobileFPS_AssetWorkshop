#!/usr/bin/env python3
"""Build WPN-001 Magenta Pulse Assault Rifle, Stage 1 neutral geometry.

Source of truth: Blender Python. All structural geometry is grid-aligned, square-faced
voxel construction. No remesh, voxel filters, or post-export geometry edits are used.
"""
from __future__ import annotations

import bpy
import json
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
    p = Vector(pivot) * GRID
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


def build_weapon(asset_collection, neutral):
    objects = {}

    # Main body: barrel, long fore-end, receiver, upper/lower spine and the stock frame.
    body = Voxels("Body")
    # Long stepped barrel with an open square bore. The bore stays clear through
    # the muzzle device; exposed-face culling also builds its inner walls.
    body.box(-58, -47, -2, 3, 2, 3)       # top barrel wall
    body.box(-58, -47, -2, 3, -1, 0)      # lower barrel wall
    body.box(-58, -47, -2, -1, 0, 2)     # left bore wall
    body.box(-58, -47, 2, 3, 0, 2)       # right bore wall

    # Stepped muzzle brake: square outer frame around a visible 2×2 bore.
    body.box(-61, -57, -4, 5, 2, 5)      # upper crown
    body.box(-61, -57, -4, 5, -3, 0)     # lower crown
    body.box(-61, -57, -4, -1, 0, 2)    # left cheek
    body.box(-61, -57, 2, 5, 0, 2)      # right cheek
    # Recessed side port lips and top/bottom stepped bands.
    body.box(-60, -57, -5, -4, -1, 3)
    body.box(-60, -57, 4, 5, -1, 3)
    body.box(-60, -57, -4, 5, 5, 6)
    body.box(-60, -57, -4, 5, -4, -3)

    # Secondary square collar transitions from the brake to the handguard.
    body.box(-57, -54, -3, 4, 3, 5)
    body.box(-57, -54, -3, 4, -3, -1)
    body.box(-57, -54, -3, -1, -1, 3)
    body.box(-57, -54, 2, 4, -1, 3)

    # Long handguard and full-height upper receiver transition.
    body.box(-49, -10, -6, 6, -5, 6)
    body.box(-47, -12, -7, 7, -6, 7)
    body.box(-45, -14, -8, 8, -7, 7)
    body.box(-17, 20, -6, 6, -5, 7)
    body.box(-14, 22, -7, 7, -6, 8)
    # Lower receiver / trigger housing / buffer bridge.
    body.box(-13, 16, -5, 5, -10, -4)
    body.box(-10, 13, -6, 6, -11, -8)
    body.box(14, 25, -4, 4, -3, 6)
    body.box(20, 27, -4, 4, -4, 5)

    # Handguard layered armour panels, side ribs, vent borders and bottom rail.
    for x0 in range(-45, -15, 6):
        body.box(x0, x0 + 4, -7, -6, -3, 4)
        body.box(x0 + 1, x0 + 5, 6, 7, -3, 4)
    body.box(-44, -17, -8, -7, -6, -4)
    body.box(-44, -17, 7, 8, -6, -4)
    body.box(-43, -19, -2, 2, -9, -7)
    # Side panel recess surrounds; no colour or emissive material is applied at Stage 1.
    body.box(-39, -20, -8, -7, 1, 5)
    body.box(-39, -20, 7, 8, 1, 5)
    body.box(-39, -20, -8, -7, -4, -1)
    body.box(-39, -20, 7, 8, -4, -1)
    # Side bosses / small fastening blocks.
    for x in (-42, -35, -28, -21, -14):
        body.box(x, x + 2, -9, -8, -1, 2)
        body.box(x, x + 2, 8, 9, -1, 2)

    # Recessed ejection-port cut-out on the receiver's near side. The slide
    # geometry is notched to expose the inset chamber and its raised square rim.
    for x in range(1, 9):
        for z in range(1, 5):
            body.cells.discard((x, -8, z))
    body.box(1, 9, -9, -8, 4, 5)
    body.box(1, 9, -9, -8, 0, 1)
    body.box(1, 2, -9, -8, 1, 4)
    body.box(8, 9, -9, -8, 1, 4)
    body.box(3, 7, -7, -6, 2, 3)

    # Stepped upper rail runs almost the full barrel/receiver length.
    body.box(-50, 26, -3, 3, 7, 9)
    body.box(-49, 25, -2, 2, 9, 10)
    for x in range(-47, 25, 3):
        body.box(x, x + 2, -2, 2, 10, 12)
    # Lower accessory rail and short stepped side rails.
    body.box(-42, -17, -2, 2, -11, -9)
    for x in range(-39, -17, 4):
        body.box(x, x + 2, -2, 2, -13, -11)
    body.box(-8, 10, -8, -6, -8, -5)
    body.box(-8, 10, 6, 8, -8, -5)

    # Receiver side cover and raised layered plate work.
    body.box(-10, 17, -8, -7, 1, 5)
    body.box(-8, 16, 7, 8, 1, 5)
    body.box(-9, 13, -9, -8, -4, 0)
    body.box(-9, 13, 8, 9, -4, 0)
    body.box(-11, -8, -9, -8, -3, 4)
    body.box(13, 16, -9, -8, -3, 4)
    # Magazine-well lip is fused into the static body mesh.
    body.box(-11, 5, -7, 7, -7, -3)
    body.box(-10, 4, -8, 8, -9, -6)
    body.box(-9, 3, -8, 8, -3, 0)

    # Open skeletal stock with a slimmer upper spine, triangular cut-out,
    # stepped cheek rest, angled lower return and a compact reinforced buttpad.
    body.box(21, 30, -5, 5, 3, 8)
    body.box(24, 54, -4, 4, 7, 9)
    body.box(25, 54, -4, 4, 6, 7)
    body.beam((24, 0, -5), (49, 0, -9), width=5, depth=3)
    body.beam((44, 0, -8), (52, 0, 7), width=3, depth=3)
    body.beam((25, 0, -4), (31, 0, -10), width=3, depth=3)
    body.box(34, 51, -5, 5, 9, 12)
    body.box(50, 57, -5, 5, -9, 10)
    body.box(52, 58, -6, 6, -10, 11)
    # Keep the inner triangle visibly open; these are only its forward joint and lower rail.
    body.box(27, 30, -4, 4, -6, 7)
    body.box(29, 45, -3, 3, -9, -6)

    objects["Body"] = make_voxel_object("Body", body, asset_collection, neutral)

    # Separate, compact curved box magazine. Its lower edge sits just below
    # the grip so the weapon's overall profile stays close to the reference.
    mag = Voxels("Mag")
    mag.box(-10, 4, -4, 4, -4, -1)
    mag.box(-9, 3, -4, 4, -8, -4)
    mag.box(-8, 3, -4, 4, -13, -8)
    mag.box(-7, 2, -4, 4, -18, -13)
    mag.box(-6, 1, -4, 4, -23, -18)
    mag.box(-5, 0, -4, 4, -26, -23)
    # Reinforced front/back spines and a stepped floorplate.
    mag.box(-10, -8, -5, 5, -24, -6)
    mag.box(2, 4, -5, 5, -23, -7)
    mag.box(-6, 1, -5, 5, -28, -26)
    mag.box(-7, 2, -5, 5, -26, -24)
    # Raised ribs and recessed cartridge-window frame remain distinct at gameplay scale.
    for z in range(-23, -7, 4):
        mag.box(-8, -6, -6, -5, z, z + 2)
        mag.box(1, 3, -6, -5, z, z + 2)
    mag.box(-4, 0, -6, -5, -21, -9)
    mag.box(-3, -1, -7, -6, -19, -11)
    objects["Mag"] = make_voxel_object("Mag", mag, asset_collection, neutral, pivot=(-3, 0, -3))

    # Moving upper slide / bolt cover on the receiver's visible side.
    slide = Voxels("Slide")
    slide.box(-6, 14, -10, -8, 3, 6)
    slide.box(-3, 12, -11, -10, 4, 7)
    slide.box(0, 10, -12, -11, 1, 4)
    slide.box(10, 14, -11, -9, 0, 4)
    # Cocking serrations.
    for x in range(-4, 9, 3):
        slide.box(x, x + 1, -12, -10, -1, 5)
    # Side charging handle projects outward, but remains a crisp block form.
    slide.box(12, 15, -14, -11, 0, 2)
    slide.box(14, 16, -15, -13, -1, 3)
    # Clear the bolt window so the recessed port and chamber remain visible.
    for x in range(2, 9):
        for z in range(1, 5):
            slide.cells.discard((x, -10, z))
            slide.cells.discard((x, -9, z))
    objects["Slide"] = make_voxel_object("Slide", slide, asset_collection, neutral, pivot=(1, -9, 2))

    # Trigger / trigger bow are a separate pivotable mesh.
    trigger = Voxels("Trigger")
    trigger.box(3, 6, -5, 5, -13, -10)
    trigger.box(6, 9, -5, 5, -14, -12)
    trigger.box(9, 12, -5, 5, -13, -10)
    trigger.box(4, 6, -6, -5, -11, -8)
    trigger.box(9, 11, -6, -5, -11, -8)
    trigger.beam((6, 0, -9), (8, 0, -13), width=2, depth=2)
    objects["Trigger"] = make_voxel_object("Trigger", trigger, asset_collection, neutral, pivot=(6, 0, -9))

    # Four segmented collars around the fore-end, built as square rectangular loops.
    coils = Voxels("EnergyCoils")
    for x in (-39, -32, -25, -18):
        # Top/bottom bars and side legs leave a clear central opening around the handguard.
        coils.box(x, x + 2, -8, 8, 8, 10)
        coils.box(x, x + 2, -8, 8, -10, -8)
        coils.box(x, x + 2, -10, -8, -8, 8)
        coils.box(x, x + 2, 8, 10, -8, 8)
        # A small outward-facing terminal on each ring.
        coils.box(x, x + 2, -11, -9, 6, 9)
    objects["EnergyCoils"] = make_voxel_object("EnergyCoils", coils, asset_collection, neutral)

    # Raised optical module: chunky housing, stepped hood, raised optic window (still neutral grey).
    optic = Voxels("Optic")
    optic.box(-8, 6, -5, 5, 12, 17)
    optic.box(-6, 4, -6, 6, 16, 20)
    optic.box(-4, 2, -7, 7, 19, 23)
    optic.box(-7, 5, -6, 6, 22, 24)
    optic.box(-6, 4, -7, 7, 10, 13)
    # Front/rear optic hoods and central raised sight block.
    optic.box(-9, -6, -6, 6, 15, 21)
    optic.box(4, 7, -6, 6, 15, 21)
    optic.box(-2, 1, -8, 8, 23, 25)
    objects["Optic"] = make_voxel_object("Optic", optic, asset_collection, neutral, pivot=(-1, 0, 12))

    # Tall front/rear iron sights, visibly layered with squared apertures.
    sights = Voxels("Sights")
    sights.box(-48, -45, -3, 3, 12, 17)
    sights.box(-50, -43, -4, 4, 16, 18)
    sights.box(-49, -47, -5, 5, 14, 17)
    sights.box(22, 25, -3, 3, 12, 15)
    sights.box(20, 27, -4, 4, 14, 16)
    sights.box(21, 23, -5, 5, 12, 15)
    objects["Sights"] = make_voxel_object("Sights", sights, asset_collection, neutral)

    # Distinct angled pistol grip with stepped backstrap and textured panels.
    grip = Voxels("PistolGrip")
    grip.beam((13, 0, -8), (19, 0, -25), width=8, depth=8)
    grip.box(13, 20, -5, 5, -26, -22)
    grip.box(13, 19, -5, 5, -22, -18)
    grip.box(12, 18, -6, 6, -18, -13)
    for z in (-22, -18, -14):
        grip.box(17, 19, -7, -6, z, z + 2)
    grip.box(11, 15, -7, -6, -12, -7)
    objects["PistolGrip"] = make_voxel_object("PistolGrip", grip, asset_collection, neutral, pivot=(14, 0, -8))

    # Functional muzzle datum used by future flash / projectile systems.
    muzzle = bpy.data.objects.new("MuzzlePoint", None)
    asset_collection.objects.link(muzzle)
    muzzle.empty_display_type = 'SPHERE'
    muzzle.empty_display_size = 0.035
    muzzle.location = (-61 * GRID, 0.0, 1.0 * GRID)
    muzzle["role"] = "barrel-tip muzzle flash / projectile origin"
    objects["MuzzlePoint"] = muzzle

    for obj in objects.values():
        obj["asset_id"] = "WPN-001"
        obj["stage"] = "Stage 1 — neutral-grey geometry"
    return objects


def build_studio(stage_collection, weapon_center, platform_mat, tile_mat, floor_mat):
    # Warm ivory studio with raised square plinth and a subtle tile grid.
    add_cube("StudioFloor", (0, 0, -0.95), (200, 200, 0.12), floor_mat, stage_collection)
    add_cube("TiledPlinthBase", (0, 0, -0.76), (2.65, 1.38, 0.22), platform_mat, stage_collection, bevel=0.012)
    add_cube("TiledPlinthTop", (0, 0, -0.6325), (2.62, 1.35, 0.055), tile_mat, stage_collection, bevel=0.006)
    # Fine engraved tile grid, aligned to the same display surface.
    grid_mat = make_material("TileGridSoftTaupe", (0.55, 0.49, 0.41), metallic=0.0, roughness=0.92)
    tile_x = -1.27
    while tile_x <= 1.27:
        add_cube(f"TileLineX_{int((tile_x+1.27)*1000):04d}", (tile_x, 0, -0.604), (0.003, 1.33, 0.0015), grid_mat, stage_collection)
        tile_x += 0.075
    tile_y = -0.64
    while tile_y <= 0.64:
        add_cube(f"TileLineY_{int((tile_y+0.64)*1000):04d}", (0, tile_y, -0.604), (2.60, 0.003, 0.0015), grid_mat, stage_collection)
        tile_y += 0.075

    # Soft studio lighting; no bloom or energy effects during Stage 1.
    world = bpy.context.scene.world or bpy.data.worlds.new("WarmIvoryStudioWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.68, 0.60, 0.49, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.42

    def area(name, location, power, size, color, target):
        data = bpy.data.lights.new(name, 'AREA')
        data.energy = power
        data.shape = 'DISK'
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        stage_collection.objects.link(obj)
        obj.location = location
        point_camera(obj, target)
        return obj

    area("KeySoftbox", (-1.8, -2.5, 4.0), 380, 4.0, (1.0, 0.88, 0.76), (0, 0, -0.08))
    area("CoolFill", (1.4, -1.0, 2.6), 190, 3.2, (0.78, 0.86, 1.0), (0, 0, -0.08))
    area("RearRim", (0.6, 2.0, 3.0), 260, 3.0, (1.0, 0.92, 0.83), (0, 0, -0.08))
    area("FrontFill", (-3.0, -0.2, 1.5), 90, 2.0, (1.0, 0.96, 0.9), (-0.1, 0, -0.08))

    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = int(os.environ.get("RIFLE_RENDER_SAMPLES", "64"))
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 0.25
    scene.eevee.gtao_factor = 1.25
    scene.eevee.use_soft_shadows = True
    
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.render.film_transparent = False
    scene.camera = None

    cameras = {
        "hero_three_quarter": ((-1.9, -4.0, 1.65), (0.0, 0.0, -0.08), 3.0),
        "side_inferred": ((0.0, -4.0, 0.80), (0.0, 0.0, -0.08), 2.35),
        "front_inferred": ((-4.3, -0.45, 0.72), (-0.05, 0.0, -0.08), 2.15),
        "rear_inferred": ((4.3, -0.45, 0.72), (0.05, 0.0, -0.08), 2.15),
        "top_inferred": ((0.0, -0.05, 4.5), (0.0, 0.0, -0.08), 2.45),
    }
    return cameras


def main():
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != "Collection":
            bpy.data.collections.remove(collection)
    root = bpy.context.scene.collection
    asset_collection = bpy.data.collections.new("WPN-001_Magenta_Pulse_Assault_Rifle")
    stage_collection = bpy.data.collections.new("STAGE_1_Neutral_Grey_Studio")
    root.children.link(asset_collection)
    root.children.link(stage_collection)

    neutral = make_material("Stage1_Neutral_Grey", (0.22, 0.24, 0.27), metallic=0.08, roughness=0.78)
    platform_mat = make_material("WarmIvoryPlinthEdge", (0.68, 0.60, 0.50), metallic=0.02, roughness=0.86)
    tile_mat = make_material("WarmIvoryTiles", (0.80, 0.73, 0.63), metallic=0.0, roughness=0.92)
    floor_mat = make_material("WarmIvoryFloor", (0.74, 0.66, 0.55), metallic=0.0, roughness=0.94)

    weapon_objects = build_weapon(asset_collection, neutral)
    cameras = build_studio(stage_collection, (0, 0, 0), platform_mat, tile_mat, floor_mat)

    scene = bpy.context.scene
    camera_records = {}
    for name, (location, target, ortho) in cameras.items():
        data = bpy.data.cameras.new(f"Camera_{name}")
        data.type = 'ORTHO'
        data.ortho_scale = ortho
        cam = bpy.data.objects.new(f"Camera_{name}", data)
        stage_collection.objects.link(cam)
        cam.location = location
        point_camera(cam, target)
        camera_records[name] = cam

    # Render all five views; only hero_three_quarter has direct image comparison support.
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.eevee.taa_render_samples = int(os.environ.get("RIFLE_RENDER_SAMPLES", "64"))
    for name, cam in camera_records.items():
        scene.camera = cam
        scene.render.filepath = str(PREVIEW_DIR / f"magenta_pulse_rifle_stage1_{name}.png")
        bpy.ops.render.render(write_still=True)

    # Export only the reusable asset collection; stage, camera and lights stay in the .blend.
    bpy.ops.object.select_all(action='DESELECT')
    for obj in asset_collection.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = weapon_objects["Body"]
    bpy.ops.export_scene.gltf(
        filepath=str(GLB_PATH),
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_materials='EXPORT',
        export_cameras=False,
        export_lights=False,
    )

    # Save an editable full studio project with the hero camera active.
    scene.camera = camera_records["hero_three_quarter"]
    bpy.ops.object.select_all(action='DESELECT')
    weapon_objects["Body"].select_set(True)
    bpy.context.view_layer.objects.active = weapon_objects["Body"]
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

    # Geometry audit records construction and inferred camera coverage explicitly.
    all_mesh_objects = [o for o in asset_collection.objects if o.type == 'MESH']
    vertices = sum(len(o.data.vertices) for o in all_mesh_objects)
    faces = sum(len(o.data.polygons) for o in all_mesh_objects)
    world_points = []
    for obj in all_mesh_objects:
        for v in obj.data.vertices:
            world_points.append(obj.matrix_world @ v.co)
    bpy.context.view_layer.update()
    mins = [min(v[i] for v in world_points) for i in range(3)]
    maxs = [max(v[i] for v in world_points) for i in range(3)]
    dims = [maxs[i] - mins[i] for i in range(3)]
    audit = {
        "asset_id": "WPN-001",
        "asset_name": "Magenta Pulse Assault Rifle",
        "stage": "Stage 1 — neutral-grey geometry only",
        "reference_sha256": SOURCE_SHA256,
        "reference_dimensions_px": [1536, 864],
        "reference_views": {"hero_three_quarter": "direct source view", "side/front/rear/top": "inferred from single hero reference"},
        "construction": "grid-aligned square-faced voxel occupancy; exposed-face culling; no remesh, voxel filters or post-export edits",
        "grid_size_m": GRID,
        "mesh_objects": len(all_mesh_objects),
        "mesh_names": [o.name for o in all_mesh_objects],
        "vertices": vertices,
        "faces": faces,
        "bounds_m": {"x": round(dims[0], 4), "y": round(dims[1], 4), "z": round(dims[2], 4)},
        "bounds_min_m": [round(v, 4) for v in mins],
        "bounds_max_m": [round(v, 4) for v in maxs],
        "required_pivots": {name: list(obj.location) for name, obj in weapon_objects.items() if name in ("Body", "Mag", "Slide", "Trigger")},
        "muzzle_point_m": list(weapon_objects["MuzzlePoint"].location),
        "materials": sorted({m.name for o in all_mesh_objects for m in o.data.materials if m}),
        "stage2_materials_and_vfx": "intentionally not applied before Stage 1 geometry approval",
        "renders": [f"magenta_pulse_rifle_stage1_{n}.png" for n in cameras],
        "blender_version": bpy.app.version_string,
        "glb_bytes": GLB_PATH.stat().st_size,
        "blend_bytes": BLEND_PATH.stat().st_size,
        "glb_sha256": hashlib.sha256(GLB_PATH.read_bytes()).hexdigest(),
        "blend_sha256": hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest(),
    }
    AUDIT_PATH.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("WPN001_STAGE1_BUILD_OK=" + json.dumps({k: audit[k] for k in ("vertices", "faces", "bounds_m", "mesh_objects", "glb_bytes", "blend_bytes")}))


if __name__ == "__main__":
    main()
