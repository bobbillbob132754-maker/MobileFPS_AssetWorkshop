import math
from pathlib import Path

import bpy
import bmesh

# ---------------------------------------------------------
# 1. Scene reset & configuration
# ---------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

VOXEL_SIZE = 0.045
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_ROOT / "godot" / "assets" / "voxel_police_car.glb"

MATERIALS = {
    "black_body":  {"color": (0.06, 0.065, 0.075, 1.0), "metallic": 0.45, "roughness": 0.38, "emission": None, "emit_strength": 0.0},
    "gunmetal":    {"color": (0.14, 0.145, 0.16, 1.0), "metallic": 0.72, "roughness": 0.42, "emission": None, "emit_strength": 0.0},
    "white_panel": {"color": (0.86, 0.85, 0.84, 1.0), "metallic": 0.15, "roughness": 0.36, "emission": None, "emit_strength": 0.0},
    "tire_rubber": {"color": (0.025, 0.025, 0.03, 1.0), "metallic": 0.05, "roughness": 0.88, "emission": None, "emit_strength": 0.0},
    "interior":    {"color": (0.10, 0.10, 0.12, 1.0), "metallic": 0.05, "roughness": 0.82, "emission": None, "emit_strength": 0.0},
    "glass":       {"color": (0.12, 0.16, 0.22, 0.42), "metallic": 0.10, "roughness": 0.06, "emission": None, "emit_strength": 0.0},
    "neon_blue":   {"color": (0.12, 0.58, 1.0, 1.0), "metallic": 0.0, "roughness": 0.15, "emission": (0.15, 0.62, 1.0, 1.0), "emit_strength": 5.5},
    "neon_cyan":   {"color": (0.58, 0.88, 1.0, 1.0), "metallic": 0.0, "roughness": 0.12, "emission": (0.65, 0.92, 1.0, 1.0), "emit_strength": 6.5},
    "neon_red":    {"color": (1.0, 0.14, 0.14, 1.0), "metallic": 0.0, "roughness": 0.15, "emission": (1.0, 0.16, 0.16, 1.0), "emit_strength": 5.5},
}


def make_materials():
    mat_map = {}
    for name, cfg in MATERIALS.items():
        mat = bpy.data.materials.new(name=name)
        mat.diffuse_color = cfg["color"]
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = cfg["color"]
        bsdf.inputs["Metallic"].default_value = cfg["metallic"]
        bsdf.inputs["Roughness"].default_value = cfg["roughness"]
        if cfg["emission"] is not None:
            emission_socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
            if emission_socket is not None:
                emission_socket.default_value = cfg["emission"]
            strength_socket = bsdf.inputs.get("Emission Strength")
            if strength_socket is not None:
                strength_socket.default_value = cfg["emit_strength"]
        if name == "glass":
            bsdf.inputs["Alpha"].default_value = cfg["color"][3]
            # Blender 4.x uses surface_render_method; glTF export still writes alpha.
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "DITHERED"
            elif hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"
        mat_map[name] = mat
    return mat_map


# ---------------------------------------------------------
# 2. Voxel grid builder — police interceptor
# ---------------------------------------------------------
voxels = {}


def set_vox(x, y, z, mat_name):
    voxels[(x, y, z)] = mat_name


def del_vox(x, y, z):
    voxels.pop((x, y, z), None)


def fill_box(x0, x1, y0, y1, z0, z1, mat_name):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                set_vox(x, y, z, mat_name)


def add_wheel(cx, cy, cz):
    sign = -1 if cy < 0 else 1
    for dx in range(-7, 8):
        for dz in range(-7, 8):
            dist = math.sqrt(dx * dx + dz * dz)
            if dist <= 7.2:
                del_vox(cx + dx, cy - sign, cz + dz)
                if dist >= 4.9:
                    set_vox(cx + dx, cy, cz + dz, "tire_rubber")
                elif dist >= 3.4:
                    set_vox(cx + dx, cy, cz + dz, "neon_blue")
                elif dist >= 2.1:
                    set_vox(cx + dx, cy, cz + dz, "gunmetal")
                else:
                    set_vox(cx + dx, cy, cz + dz, "neon_cyan")


def build_police_car_voxels():
    voxels.clear()

    # X: -50 front to +50 rear. Y: -20 left to +19 right. Z: ground to roof.
    for x in range(-47, 48):
        for y in range(-18, 19):
            for z in range(4, 13):
                set_vox(x, y, z, "black_body")
        set_vox(x, -18, 3, "gunmetal")
        set_vox(x, 18, 3, "gunmetal")

    for x in range(-14, 17):
        for z in range(5, 13):
            set_vox(x, -18, z, "white_panel")
            set_vox(x, 18, z, "white_panel")

    for x in range(-47, -15):
        for y in range(-17, 18):
            set_vox(x, y, 13, "black_body")
    fill_box(-50, -47, -19, 19, 2, 3, "gunmetal")

    for x in range(18, 48):
        for y in range(-17, 18):
            set_vox(x, y, 13, "black_body")
    for x in range(22, 36, 3):
        for y in range(-10, 11):
            set_vox(x, y, 14, "gunmetal")

    fill_box(-36, -24, -7, 7, 14, 15, "black_body")
    fill_box(-34, -26, -5, 5, 16, 16, "gunmetal")
    for x in (-33, -30, -27):
        set_vox(x, 6, 15, "neon_red")
        set_vox(x, -6, 15, "neon_red")

    fill_box(-14, -10, -14, 14, 13, 16, "interior")
    fill_box(-5, 1, -12, -3, 13, 18, "interior")
    fill_box(-5, 1, 3, 12, 13, 18, "interior")
    fill_box(6, 12, -13, 13, 13, 18, "interior")

    fill_box(-10, 14, -15, 15, 24, 25, "white_panel")
    for x in range(-10, 15):
        set_vox(x, -15, 25, "black_body")
        set_vox(x, 15, 25, "black_body")

    for step in range(12):
        wx = -19 + step
        wz = 13 + step
        for y in range(-15, 16):
            set_vox(wx, y, wz, "black_body" if abs(y) >= 14 else "glass")

    for step in range(10):
        rx = 14 + step
        rz = 24 - step
        for y in range(-15, 16):
            if abs(y) >= 14:
                set_vox(rx, y, rz, "black_body")
            elif step % 2 == 0:
                set_vox(rx, y, rz, "gunmetal")
            else:
                set_vox(rx, y, rz, "glass")

    for x in range(-9, 14):
        for z in range(14, 24):
            if x < 6:
                mat = "gunmetal" if z % 2 == 0 else "glass"
            else:
                mat = "black_body" if (x + z) % 2 == 0 else "gunmetal"
            set_vox(x, -16, z, mat)
            set_vox(x, 16, z, mat)

    fill_box(-4, 0, -13, 13, 26, 26, "gunmetal")
    fill_box(-3, -1, -12, -2, 27, 28, "neon_blue")
    fill_box(-3, -1, -1, 1, 27, 28, "white_panel")
    fill_box(-3, -1, 2, 12, 27, 28, "neon_red")

    fill_box(-50, -48, -11, -10, 4, 11, "gunmetal")
    fill_box(-50, -48, 10, 11, 4, 11, "gunmetal")
    fill_box(-50, -48, -11, 11, 10, 11, "gunmetal")
    fill_box(-50, -48, -11, 11, 5, 6, "gunmetal")
    for y in (-7, -6, -5):
        set_vox(-48, y, 8, "neon_blue")
        set_vox(-48, y, 9, "neon_blue")
    for y in (5, 6, 7):
        set_vox(-48, y, 8, "neon_red")
        set_vox(-48, y, 9, "neon_red")

    for y in (-16, -15, -14, -12, 12, 14, 15, 16):
        for z in (8, 9, 10):
            set_vox(-48, y, z, "neon_cyan" if abs(y) in (15, 12) else "neon_blue")
    for y in (-15, 15):
        set_vox(-48, y, 4, "neon_cyan")
        set_vox(-48, y, 5, "neon_blue")

    fill_box(-19, -17, -19, -17, 15, 17, "black_body")
    set_vox(-19, -18, 16, "neon_cyan")
    fill_box(-19, -17, 17, 19, 15, 17, "black_body")
    set_vox(-19, 18, 16, "neon_cyan")
    fill_box(-12, -10, -20, -18, 14, 15, "black_body")
    set_vox(-12, -19, 14, "neon_blue")
    fill_box(-12, -10, 18, 20, 14, 15, "black_body")
    set_vox(-12, 19, 14, "neon_blue")
    for x in range(-20, 20):
        set_vox(x, -19, 3, "gunmetal")
        set_vox(x, 19, 3, "gunmetal")
    set_vox(20, -19, 4, "neon_red")
    set_vox(20, 19, 4, "neon_red")

    fill_box(36, 39, -12, -10, 14, 21, "gunmetal")
    fill_box(36, 39, 10, 12, 14, 21, "gunmetal")
    fill_box(35, 42, -20, 20, 22, 23, "black_body")
    fill_box(34, 43, -21, -20, 20, 25, "gunmetal")
    fill_box(34, 43, 20, 21, 20, 25, "gunmetal")
    for y in (-16, -8):
        set_vox(38, y, 23, "neon_blue")
    for y in (8, 16):
        set_vox(38, y, 23, "neon_red")

    for x in range(-44, -20):
        if x % 4 != 0:
            set_vox(x, -11, 13, "neon_blue")
            set_vox(x, 11, 13, "neon_red")
        if x in (-42, -37, -30, -24):
            set_vox(x, -10, 13, "neon_cyan")
            set_vox(x, 10, 13, "neon_red")
    for x in range(-8, 13):
        if x % 3 != 0:
            set_vox(x, -8, 25, "neon_blue")
            set_vox(x, 8, 25, "neon_red")
    for y_side in (-18, 18):
        for x in range(-12, 14):
            if x % 4 != 0:
                set_vox(x, y_side, 8, "neon_blue")
            if x in (-8, 0, 8):
                set_vox(x, y_side, 7, "neon_cyan")
        for x in range(22, 44):
            if x % 3 != 0:
                set_vox(x, y_side, 10, "neon_red")
    for y_side in (-17, 17):
        fill_box(24, 29, y_side, y_side, 13, 15, "neon_blue")
    for y in (-16, -15, -14, 14, 15, 16):
        set_vox(47, y, 9, "neon_red")
        set_vox(47, y, 10, "neon_red")

    for wheel_x in (-32, 28):
        for wheel_y in (-18, 18):
            add_wheel(wheel_x, wheel_y, 5)


# ---------------------------------------------------------
# 3. Face-culled mesh, bevel and GLB export
# ---------------------------------------------------------
DIRS = [
    ((1, 0, 0),  [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
    ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
    ((0, 1, 0),  [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]),
    ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
    ((0, 0, 1),  [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
    ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)]),
]


def build_and_export(mat_map):
    build_police_car_voxels()
    bm = bmesh.new()
    mat_names = list(mat_map.keys())
    mat_index = {name: index for index, name in enumerate(mat_names)}

    for (x, y, z), mat_name in voxels.items():
        material_slot = mat_index[mat_name]
        for (dx, dy, dz), corners in DIRS:
            neighbor = (x + dx, y + dy, z + dz)
            if neighbor in voxels:
                if mat_name == "glass" or voxels[neighbor] != "glass":
                    continue
            verts = [
                bm.verts.new(((x + cx) * VOXEL_SIZE, (y + cy) * VOXEL_SIZE, (z + cz) * VOXEL_SIZE))
                for (cx, cy, cz) in corners
            ]
            face = bm.faces.new(verts)
            face.material_index = material_slot

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    mesh = bpy.data.meshes.new("VoxelPoliceCarMesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    obj = bpy.data.objects.new("VoxelPoliceCar", mesh)
    scene.collection.objects.link(obj)
    for name in mat_names:
        obj.data.materials.append(mat_map[name])

    bevel = obj.modifiers.new(name="CrispVoxelEdgeBevel", type="BEVEL")
    bevel.width = VOXEL_SIZE * 0.08
    bevel.segments = 1
    bevel.limit_method = "ANGLE"

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bevel.name)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUTPUT_PATH),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
    )
    print(f"Exported Godot-ready GLB: {OUTPUT_PATH}")
    print(f"Voxel count: {len(voxels):,}; mesh faces: {len(obj.data.polygons):,}")


if __name__ == "__main__":
    build_and_export(make_materials())
