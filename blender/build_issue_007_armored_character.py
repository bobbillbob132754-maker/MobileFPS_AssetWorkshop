#!/usr/bin/env python3
"""Build the Issue #7 armored crystal character from the v3 traced maps.

Every traced map cell becomes one voxel cell. Front/side/back maps define
silhouette, depth and visible surface colours; no rifle example geometry is used.
Run: blender --background --python blender/build_issue_007_armored_character.py
"""
from __future__ import annotations
import bpy
import math
import re
from pathlib import Path
from collections import defaultdict
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets/characters/issue_007_armored_character"
MAP_DIR = ROOT / "checks/trace_views"
PITCH = 0.0215
COLOURS = 8

def parse_map(path: Path):
    text = path.read_text(encoding="utf-8").splitlines()
    palette = {}
    rows = []
    for line in text:
        if line.startswith("# Colours:"):
            for key, value in re.findall(r"([A-Z])=#([0-9a-fA-F]{6})", line):
                palette[key] = value.lower()
        elif line and not line.startswith("#"):
            rows.append(line.strip())
    if not rows or not palette:
        raise RuntimeError(f"Map missing rows/palette: {path}")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise RuntimeError(f"Non-rectangular map: {path}")
    unknown = set("".join(rows)) - set(palette) - {"."}
    if unknown:
        raise RuntimeError(f"Map has colours without palette entries {unknown}: {path}")
    return rows, palette

def srgb_to_linear(v):
    v = v / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def hex_rgba(value, alpha=1.0):
    return tuple(srgb_to_linear(int(value[i:i+2], 16)) for i in (0, 2, 4)) + (alpha,)

def make_material(name, colour, metallic=0.2, roughness=0.42, emission=0.0,
                  transmission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = hex_rgba(colour)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(colour)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = hex_rgba(colour)
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = hex_rgba(colour)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat

def is_pink(rgb):
    r, g, b = rgb
    return r > 120 and b > 90 and (r - g) > 18 and (b - g) > 10

def is_green(rgb):
    r, g, b = rgb
    return g > 145 and g > r * 1.12 and g > b * 1.03

def choose_part(x, row, width, code, front_palette):
    centre = (width - 1) / 2
    offset = x - centre
    rgb = tuple(int(front_palette[code][i:i+2], 16) for i in (0, 2, 4))
    side = "L" if offset >= 0 else "R"
    if is_pink(rgb):
        outer = abs(offset)
        if 14 <= row <= 25 and outer >= 10:
            return f"Crystal_Shoulder_{side}"
        if 32 <= row <= 48 and outer >= 22:
            return f"Crystal_Forearm_{side}"
        if 70 <= row <= 88 and outer >= 9:
            return f"Crystal_Shin_{side}"
        if row <= 14:
            return "Helmet_Visor"
        if 15 <= row <= 36:
            return "Chest_Emitter"
        return f"Energy_Accent_{side}"
    if is_green(rgb) and row <= 14:
        return "Helmet_Status_Lights"
    if row <= 14:
        return "Head"
    if row <= 43:
        if abs(offset) >= 12:
            band = "Upper" if row <= 28 else ("Forearm" if row <= 39 else "Hand")
            return f"Arm_{side}_{band}"
        return "Torso"
    if row <= 55:
        return "Pelvis"
    if row <= 68:
        return f"Leg_{side}_Thigh"
    if row <= 77:
        return f"Leg_{side}_Knee"
    if row <= 89:
        return f"Leg_{side}_Shin"
    return f"Leg_{side}_Boot"

def cube_face_corners(x, y, z, pitch, face):
    h = pitch * 0.5
    # Outward winding for each of the six cube faces.
    corners = {
        "-x": [(-h,-h,-h),(-h,-h,h),(-h,h,h),(-h,h,-h)],
        "+x": [(h,-h,-h),(h,h,-h),(h,h,h),(h,-h,h)],
        "-y": [(-h,-h,-h),(h,-h,-h),(h,-h,h),(-h,-h,h)],
        "+y": [(-h,h,-h),(-h,h,h),(h,h,h),(h,h,-h)],
        "-z": [(-h,-h,-h),(-h,h,-h),(h,h,-h),(h,-h,-h)],
        "+z": [(-h,-h,h),(h,-h,h),(h,h,h),(-h,h,h)],
    }
    return [(x+dx, y+dy, z+dz) for dx,dy,dz in corners[face]]

def build_voxel_mesh(front, side, back, front_palette, side_palette, back_palette):
    height, width = len(front), len(front[0])
    if len(side) != height or len(back) != height or len(back[0]) != width:
        raise RuntimeError(
            f"Map dimensions disagree: front={width}x{height}, "
            f"side={len(side[0])}x{len(side)}, back={len(back[0])}x{len(back)}"
        )
    depth_width = len(side[0])
    depth_ranges = []
    for row in side:
        filled = [i for i, ch in enumerate(row) if ch != "."]
        if not filled:
            depth_ranges.append(None)
        else:
            depth_ranges.append((min(filled), max(filled)))
    voxels = {}
    for r, row in enumerate(front):
        bounds = depth_ranges[r]
        if bounds is None:
            continue
        d0, d1 = bounds
        for x, code in enumerate(row):
            if code == ".":
                continue
            for z in range(d0, d1 + 1):
                voxels[(x, r, z)] = code
    if not voxels:
        raise RuntimeError("Front/side maps produced no voxels")

    palettes = {
        "F": front_palette,
        "S": side_palette,
        "B": back_palette,
    }
    materials = {}
    for face_kind, palette in palettes.items():
        for code, colour in palette.items():
            rgb = tuple(int(colour[i:i+2], 16) for i in (0, 2, 4))
            if is_pink(rgb) or is_green(rgb):
                mat = make_material(
                    f"{face_kind}_{code}_Emissive", colour,
                    metallic=0.08, roughness=0.28, emission=1.6 if is_pink(rgb) else 1.0
                )
            else:
                mat = make_material(
                    f"{face_kind}_{code}_Armor", colour,
                    metallic=0.42, roughness=0.38
                )
            materials[(face_kind, code)] = mat

    material_keys = list(materials.keys())
    material_index = {key: i for i, key in enumerate(material_keys)}
    grouped = defaultdict(lambda: {"verts": [], "faces": [], "mats": [], "vmap": {}})
    face_neighbours = {
        "-x": (-1, 0, 0), "+x": (1, 0, 0),
        "-y": (0, 1, 0), "+y": (0, -1, 0),
        "-z": (0, 0, -1), "+z": (0, 0, 1),
    }
    face_material_kind = {
        "-x": "S", "+x": "S", "-y": "F", "+y": "F",
        "-z": "F", "+z": "B",
    }
    depth_centre = (depth_width - 1) / 2
    width_centre = (width - 1) / 2
    for (x, r, z), front_code in voxels.items():
        y = (height - 1 - r)
        px = (x - width_centre) * PITCH
        py = y * PITCH
        pz = (z - depth_centre) * PITCH
        part = choose_part(x, r, width, front_code, front_palette)
        group = grouped[part]
        for face, delta in face_neighbours.items():
            neighbour = (x + delta[0], r + delta[1], z + delta[2])
            if neighbour in voxels:
                continue
            kind = face_material_kind[face]
            if face in ("-x", "+x"):
                colour_code = side[r][z] if z < depth_width else "."
                if colour_code == ".":
                    kind, colour_code = "F", front_code
            elif face == "+z":
                colour_code = back[r][x] if back[r][x] != "." else front_code
            else:
                colour_code = front_code
            if (kind, colour_code) not in material_index:
                kind, colour_code = "F", front_code
            mat_id = material_index[(kind, colour_code)]
            corners = cube_face_corners(px, py, pz, PITCH, face)
            indices = []
            for co in corners:
                key = tuple(round(v, 6) for v in co)
                if key not in group["vmap"]:
                    group["vmap"][key] = len(group["verts"])
                    group["verts"].append(key)
                indices.append(group["vmap"][key])
            group["faces"].append(indices)
            group["mats"].append(mat_id)

    all_objects = []
    for part, data in grouped.items():
        mesh = bpy.data.meshes.new(f"{part}_Mesh")
        mesh.from_pydata(data["verts"], [], data["faces"])
        mesh.materials.clear()
        for key in material_keys:
            mesh.materials.append(materials[key])
        mesh.update()
        obj = bpy.data.objects.new(part, mesh)
        bpy.context.collection.objects.link(obj)
        for poly, mat_id in zip(mesh.polygons, data["mats"]):
            poly.material_index = mat_id
        obj["asset_part"] = part
        obj["voxel_source"] = "v3 traced maps"
        all_objects.append(obj)
    return all_objects, voxels, depth_ranges, materials

def make_crystal(name, location, height, radius, lean=0.0, materials=None):
    # Hexagonal, stepped quartz shard with a pointed tip and three facet tones.
    sides = 6
    verts = []
    for y, rad, dx in [(0.0, radius*0.74, 0.0),
                       (height*0.30, radius, lean*0.25),
                       (height*0.76, radius*0.48, lean*0.72)]:
        for i in range(sides):
            a = (2*math.pi*i/sides) + math.pi/6
            verts.append((dx + math.cos(a)*rad, y, math.sin(a)*rad))
    tip_index = len(verts)
    verts.append((lean, height, 0.0))
    faces = []
    for ring in range(2):
        for i in range(sides):
            a = ring*sides+i
            b = ring*sides+(i+1)%sides
            c = (ring+1)*sides+(i+1)%sides
            d = (ring+1)*sides+i
            faces.append((a,b,c,d))
    for i in range(sides):
        faces.append((2*sides+i, 2*sides+(i+1)%sides, tip_index))
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.clear()
    for mat in materials:
        mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    for i, poly in enumerate(mesh.polygons):
        poly.material_index = (i % len(materials))
    obj["asset_part"] = "Crystal"
    obj["voxel_source"] = "3D crystal detail supplementing traced body maps"
    return obj

def create_crystals(voxels, side, width, height):
    pink = make_material("Crystal_Pink_Core", "f08bdc", metallic=0.12, roughness=0.2,
                         emission=0.55, transmission=0.16)
    light = make_material("Crystal_Light_Facet", "ffd0f5", metallic=0.06, roughness=0.16,
                          emission=0.35, transmission=0.20)
    deep = make_material("Crystal_Magenta_Facet", "c63bb7", metallic=0.18, roughness=0.24,
                         emission=0.7, transmission=0.08)
    mats = [pink, light, deep]
    depth_width = len(side[0])
    depth_front = min((i for i,ch in enumerate(side[18]) if ch != "."), default=0)
    depth_back = max((i for i,ch in enumerate(side[18]) if ch != "."), default=depth_width-1)
    z_front = (depth_front - (depth_width-1)/2) * PITCH - 0.028
    z_back = (depth_back - (depth_width-1)/2) * PITCH + 0.028
    def wy(row): return (height - 1 - row) * PITCH
    created = []
    clusters = [
        ("Crystal_Shoulder_R", -0.54, 17, z_front, [(0.00,0.19,0.040),(0.08,0.15,0.034),(-0.08,0.13,0.032)]),
        ("Crystal_Shoulder_L",  0.54, 17, z_front, [(0.00,0.19,0.040),(-0.08,0.15,0.034),(0.08,0.13,0.032)]),
        ("Crystal_Forearm_R", -0.64, 39, z_front, [(0.00,0.15,0.034),(-0.07,0.11,0.029),(0.07,0.10,0.028)]),
        ("Crystal_Forearm_L",  0.64, 39, z_front, [(0.00,0.15,0.034),(0.07,0.11,0.029),(-0.07,0.10,0.028)]),
        ("Crystal_Shin_R", -0.39, 80, z_front, [(0.00,0.16,0.034),(-0.06,0.11,0.028),(0.06,0.09,0.025)]),
        ("Crystal_Shin_L",  0.39, 80, z_front, [(0.00,0.16,0.034),(0.06,0.11,0.028),(-0.06,0.09,0.025)]),
        ("Crystal_Backpack_R", -0.15, 17, z_back, [(0.00,0.19,0.039),(-0.08,0.14,0.030)]),
        ("Crystal_Backpack_L",  0.15, 17, z_back, [(0.00,0.19,0.039),(0.08,0.14,0.030)]),
    ]
    for name, x, row, z, shards in clusters:
        base_y = wy(row)
        for i, (dx, h, rad) in enumerate(shards):
            obj = make_crystal(f"{name}_{i+1}", (x+dx, base_y, z), h, rad,
                               lean=(0.012 if i % 2 == 0 else -0.009), materials=mats)
            created.append(obj)
    return created

def make_floor_and_lights():
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, -PITCH*0.75, 0))
    floor = bpy.context.object
    floor.name = "Studio_Floor"
    floor_mat = make_material("Warm_Studio_Backdrop", "e8e1d4", metallic=0.0, roughness=0.82)
    floor.data.materials.append(floor_mat)
    def area(name, loc, power, size, color):
        data=bpy.data.lights.new(name, "AREA")
        data.energy=power; data.shape="DISK"; data.size=size; data.color=color
        obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj)
        obj.location=loc
        obj.rotation_euler=(Vector((0,0,0))-obj.location).to_track_quat("-Z","Y").to_euler()
    area("Key_Softbox", (-3.5,4.5,-4.0), 650, 4.5, (1.0,0.82,0.90))
    area("Front_Fill", (3.0,2.6,-4.0), 420, 3.5, (0.75,0.84,1.0))
    area("Back_Rim", (1.0,3.8,3.2), 850, 3.0, (1.0,0.48,0.82))
    area("Top_Softbox", (-1.0,5.0,0.0), 500, 3.0, (1.0,0.92,0.78))
    world=bpy.data.worlds.new("Warm_Studio_World") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world=world; world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=hex_rgba("e8e1d4")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.7

def render_views():
    scene=bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x=1024; scene.render.resolution_y=1024; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    scene.render.image_settings.color_mode="RGBA"
    scene.view_settings.view_transform="Standard"
    scene.view_settings.look="Medium High Contrast"
    scene.view_settings.exposure=0
    scene.view_settings.gamma=1
    scene.render.resolution_percentage=100
    scene.camera.data.type="ORTHO"; scene.camera.data.ortho_scale=2.45
    target=Vector((0,0.99,0))
    views={
        "front": (Vector((0,1.02,-4.2)), 2.35),
        "left_side": (Vector((-4.2,1.02,0)), 2.35),
        "back": (Vector((0,1.02,4.2)), 2.35),
        "three_quarter": (Vector((3.3,2.05,-3.7)), 2.65),
    }
    out=ASSET/"renders"; out.mkdir(parents=True, exist_ok=True)
    for name,(pos,scale) in views.items():
        scene.camera.location=pos
        scene.camera.rotation_euler=(target-pos).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.ortho_scale=scale
        scene.render.filepath=str(out/f"{name}.png")
        bpy.ops.render.render(write_still=True)

def main():
    ASSET.mkdir(parents=True, exist_ok=True)
    # Reset Blender scene.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)
    front, fp = parse_map(MAP_DIR/"front_map.txt")
    side, sp = parse_map(MAP_DIR/"left_side_map.txt")
    back, bp = parse_map(MAP_DIR/"back_map.txt")
    removed, _ = parse_map(MAP_DIR/"left_side_arm_removed_map.txt")
    if len(removed) != len(front):
        raise RuntimeError("Arm-removed view height does not match front view")
    print(f"MAPS front={len(front[0])}x{len(front)} side={len(side[0])}x{len(side)} back={len(back[0])}x{len(back)} arm_removed={len(removed[0])}x{len(removed)}")
    parts, voxels, ranges, mats = build_voxel_mesh(front, side, back, fp, sp, bp)
    crystals = create_crystals(voxels, side, len(front[0]), len(front))
    all_geo = parts + crystals
    print(f"VOXELS={len(voxels)} PART_MESHES={len(parts)} CRYSTALS={len(crystals)}")
    # Named top-level collection for model-only GLB export.
    character_collection=bpy.data.collections.new("Armored_Crystal_Character")
    bpy.context.scene.collection.children.link(character_collection)
    for obj in all_geo:
        for col in list(obj.users_collection):
            col.objects.unlink(obj)
        character_collection.objects.link(obj)
    # Camera and studio presentation are deliberately outside the model collection.
    camera_data=bpy.data.cameras.new("Showcase_Camera")
    camera=bpy.data.objects.new("Showcase_Camera",camera_data)
    bpy.context.scene.collection.objects.link(camera)
    bpy.context.scene.camera=camera
    make_floor_and_lights()
    render_views()
    blend_path=ASSET/"armored_crystal_character.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    glb_path=ASSET/"armored_crystal_character.glb"
    bpy.ops.object.select_all(action="DESELECT")
    for obj in all_geo:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0] if parts else crystals[0]
    bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB",
                              use_selection=True, export_apply=True,
                              export_yup=True, export_materials="EXPORT")
    print(f"BLEND={blend_path} {blend_path.stat().st_size}")
    print(f"GLB={glb_path} {glb_path.stat().st_size}")
    print("BLENDER_BUILD=PASS")

if __name__ == "__main__":
    main()
