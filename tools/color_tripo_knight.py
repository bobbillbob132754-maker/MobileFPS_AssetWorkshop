import bpy
import os
import math
import traceback
from mathutils import Vector, Matrix

GLB = "knight warrior 3d model.glb"
OUT = "build-output"
DEC_GLB = os.path.join(OUT, "tripo_knight_v18_color.glb")
os.makedirs(OUT, exist_ok=True)
if not os.path.isfile(GLB):
    raise RuntimeError("GLB missing")

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
print(f"PARTS={len(meshes)}")

mins = Vector((1e9, 1e9, 1e9))
maxs = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])
height = maxs.z - mins.z
scale = 2.2 / height if height > 1e-6 else 1.0
cx = (mins.x + maxs.x) / 2.0
cy = (mins.y + maxs.y) / 2.0

X_m = Matrix.Scale(scale, 4) @ Matrix.Translation(Vector((-cx, -cy, -mins.z)))
for o in meshes:
    o.matrix_world = X_m @ o.matrix_world
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def mat_pbr(name, base, metallic, rough_lo, rough_hi, bump=0.15, noise_scale=8.0,
            noise_detail=6.0, emission=0.0, coat=0.0, use_noise=True, wear=None):
    x = bpy.data.materials.new(name)
    x.use_nodes = True
    nodes = x.node_tree.nodes
    links = x.node_tree.links
    b = nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*base, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = (rough_lo + rough_hi) / 2.0
    if "Coat Weight" in b.inputs and coat > 0:
        b.inputs["Coat Weight"].default_value = coat
        if "Coat Roughness" in b.inputs:
            b.inputs["Coat Roughness"].default_value = 0.08
    if emission > 0:
        b.inputs["Emission Color"].default_value = (*base, 1.0)
        b.inputs["Emission Strength"].default_value = emission
    if wear is not None:
        lw = nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.22
        mx = nodes.new("ShaderNodeMixRGB")
        mx.inputs["Color1"].default_value = (*base, 1.0)
        mx.inputs["Color2"].default_value = (*wear, 1.0)
        links.new(lw.outputs["Facing"], mx.inputs["Fac"])
        links.new(mx.outputs["Color"], b.inputs["Base Color"])
    if use_noise:
        tc = nodes.new("ShaderNodeTexCoord")
        ns = nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = noise_detail
        ns.inputs["Roughness"].default_value = 0.6
        links.new(tc.outputs["Object"], ns.inputs["Vector"])
        rp = nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.30
        rp.color_ramp.elements[1].position = 0.72
        rp.color_ramp.elements[0].color = (rough_lo,) * 3 + (1.0,)
        rp.color_ramp.elements[1].color = (rough_hi,) * 3 + (1.0,)
        links.new(ns.outputs["Fac"], rp.inputs["Fac"])
        links.new(rp.outputs["Color"], b.inputs["Roughness"])
        if bump > 0:
            bp = nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.004
            links.new(ns.outputs["Fac"], bp.inputs["Height"])
            links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return x

S  = mat_pbr("V16 steel",       (0.13, 0.155, 0.19),  0.90, 0.30, 0.55, bump=0.12, noise_scale=10.0, wear=(0.34, 0.38, 0.44))
SB = mat_pbr("V16 bright",      (0.28, 0.32, 0.37),   0.92, 0.20, 0.42, bump=0.08, noise_scale=14.0, coat=0.35, wear=(0.55, 0.60, 0.66))
SD = mat_pbr("V16 dark",        (0.028, 0.036, 0.05), 0.75, 0.40, 0.62, bump=0.10, noise_scale=10.0)
C  = mat_pbr("V16 cloth",       (0.035, 0.038, 0.046), 0.0, 0.86, 0.97, bump=0.20, noise_scale=22.0)
TC = mat_pbr("V16 tabard",      (0.065, 0.070, 0.080), 0.0, 0.86, 0.96, bump=0.18, noise_scale=24.0)
TN = mat_pbr("V16 tan",         (0.19, 0.13, 0.06),    0.0, 0.80, 0.94, bump=0.16, noise_scale=26.0)
L  = mat_pbr("V16 leather",     (0.085, 0.042, 0.018), 0.0, 0.65, 0.86, bump=0.22, noise_scale=18.0)
LD = mat_pbr("V16 leather dark",(0.03, 0.015, 0.007),  0.0, 0.72, 0.90, bump=0.18, noise_scale=18.0)
BR = mat_pbr("V16 brass",       (0.44, 0.31, 0.095),   0.90, 0.26, 0.48, bump=0.08, noise_scale=14.0, wear=(0.65, 0.50, 0.20))
WD = mat_pbr("V16 wood",        (0.055, 0.028, 0.012), 0.0, 0.70, 0.92, bump=0.25, noise_scale=8.0, noise_detail=8.0)
BK = mat_pbr("V16 black",       (0.003, 0.005, 0.008), 0.2, 0.42, 0.55, bump=0.06, noise_scale=18.0)
GL = mat_pbr("V16 glow",        (0.0, 0.42, 1.0),      0.0, 0.20, 0.30, use_noise=False, emission=4.5)
GLC= mat_pbr("V16 glow core",   (0.35, 0.80, 1.0),     0.0, 0.15, 0.25, use_noise=False, emission=8.0)

ALL = [S, SB, SD, C, TC, TN, L, LD, BR, WD, BK, GL, GLC]
NAME_TO_IDX = {m.name: i for i, m in enumerate(ALL)}

def assign_name(x, y, z, nx, ny, nz):
    # Base / plinth
    if z < 0.10:
        return "V16 dark"

    # Back cape (MUST run before z < 0.72 so lower flared hem stays cloth)
    cape_w = 0.46 - 0.12 * max(0.0, (z - 0.48) / 0.86)
    if y > 0.10 and 0.36 < z < 1.34 and abs(x) < cape_w and ny > -0.15:
        return "V16 cloth"

    # Boots / ankles
    if z < 0.28:
        return "V16 steel" if (y < -0.15 and z > 0.13) else "V16 leather"

    # Front tabard & waist belt (continuous banner + clean round buckle)
    if 0.48 < z < 1.13 and y < -0.02 and ny < 0.15:
        if 0.96 < z < 1.12 and abs(x) < 0.28:
            bd = math.sqrt(x * x + (z - 1.04) ** 2)
            if bd < 0.085 and y < -0.12:
                return "V16 bright"
            return "V16 leather"
        if abs(x) < 0.19 and z <= 0.96:
            return "V16 tan" if (abs(x) > 0.135 and z > 0.62) else "V16 tabard"

    # Greaves / legs
    if z < 0.72:
        if abs(x) > 0.16:
            return "V16 leather" if z < 0.38 else "V16 steel"
        return "V16 cloth"

    # Sword on back (shifted past helmet x < -0.31 so helmet back stays steel)
    if y > 0.12 and 1.28 < z < 1.72 and -0.40 < x < -0.08:
        return "V16 bright"
    if y > 0.12 and 1.72 <= z < 2.02 and -0.52 < x < -0.31:
        return "V16 leather"
    if y > 0.12 and z >= 2.02 and -0.60 < x < -0.34:
        return "V16 bright"

    # Shield on left side (x > 0.52 keeps upper arm steel; ny < -0.10 keeps wood back clean)
    if x > 0.52 and 0.62 < z < 1.48 and y < 0.20:
        d = math.sqrt((x - 0.62) ** 2 + (z - 1.02) ** 2)
        if d < 0.13 and ny < -0.10:
            return "V16 bright"
        return "V16 wood"

    # Forearms / gloves & steel upper arms
    if abs(x) > 0.32 and 0.72 < z < 1.00:
        return "V16 leather"
    if abs(x) > 0.24 and 1.00 <= z < 1.82:
        return "V16 steel"

    # Torso / chest plate
    if abs(x) < 0.34 and 1.13 < z < 1.76:
        return "V16 steel"

    # Helmet & raised eye cavity
    if z >= 1.76 and abs(x) < 0.32:
        if y < -0.12 and ny < -0.15 and 1.88 < z < 1.96 and abs(x) < 0.14:
            return "V16 black"
        return "V16 steel"

    return "V16 steel"

for o in meshes:
    o.data.calc_loop_triangles()
raw_total = sum(len(o.data.loop_triangles) for o in meshes)
print(f"RAW_TRIS={raw_total}")
target = 45000
ratio = min(1.0, target / max(1, raw_total))
for o in meshes:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new("Dec", "DECIMATE")
    md.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=md.name)
    try:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception:
        pass
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in o.data.polygons:
        p.use_smooth = True
dec_total = 0
for o in meshes:
    o.data.calc_loop_triangles()
    dec_total += len(o.data.loop_triangles)
print(f"DEC_TRIS={dec_total}")

for idx_m, o in enumerate(meshes):
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            bmin[i] = min(bmin[i], w[i])
            bmax[i] = max(bmax[i], w[i])
    print(f"PART_{idx_m}={o.name} MIN=({bmin.x:.3f},{bmin.y:.3f},{bmin.z:.3f}) MAX=({bmax.x:.3f},{bmax.y:.3f},{bmax.z:.3f})")
    o.data.materials.clear()
    for m in ALL:
        o.data.materials.append(m)
    mw = o.matrix_world
    rot_m = mw.to_3x3()
    for p in o.data.polygons:
        wc = mw @ p.center
        wn = (rot_m @ p.normal).normalized()
        p.material_index = NAME_TO_IDX[assign_name(wc.x, wc.y, wc.z, wn.x, wn.y, wn.z)]

def add_glow_inserts():
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    def ray_front(x, z, fallback_y, label):
        hit, loc, norm, idx, obj, mat = bpy.context.scene.ray_cast(
            depsgraph, Vector((x, -2.5, z)), Vector((0.0, 1.0, 0.0))
        )
        if hit:
            print(f"RAY_{label}=({loc.x:.4f},{loc.y:.4f},{loc.z:.4f}) N=({norm.x:.3f},{norm.y:.3f},{norm.z:.3f})")
            return loc
        print(f"RAY_{label}=MISS fallback_y={fallback_y}")
        return Vector((x, fallback_y, z))

    inserts = []

    # 1. Chest core (tall crystal oval snapped onto hex chest bezel)
    core_loc = ray_front(0.0, 1.46, -0.32, "CORE")
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, radius=0.050,
        location=(0.0, core_loc.y - 0.008, 1.46)
    )
    core = bpy.context.object
    core.name = "v18_glow_chest_core"
    core.scale = (0.95, 0.35, 1.15)
    core.data.materials.append(GLC)
    for p in core.data.polygons:
        p.use_smooth = True
    inserts.append(core)

    # 2. Shield boss (pulled slightly proud so surrounding mesh doesn't clip)
    boss_loc = ray_front(0.62, 1.02, -0.14, "BOSS")
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, radius=0.056,
        location=(0.62, boss_loc.y - 0.018, 1.02)
    )
    boss = bpy.context.object
    boss.name = "v18_glow_shield_boss"
    boss.scale = (1.0, 0.36, 1.0)
    boss.data.materials.append(GL)
    for p in boss.data.polygons:
        p.use_smooth = True
    inserts.append(boss)

    # 3. Twin slanted glowing eyes inside sculpted helmet eye cavities
    for side, sgn in (("L", -1.0), ("R", 1.0)):
        eloc = ray_front(sgn * 0.075, 1.915, -0.22, f"EYE_{side}")
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(sgn * 0.075, eloc.y - 0.012, 1.915)
        )
        eye = bpy.context.object
        eye.name = f"v18_glow_eye_{side}"
        eye.scale = (0.078, 0.024, 0.022)
        eye.rotation_euler = (0.0, sgn * -0.18, 0.0)
        eye.data.materials.append(GLC)
        inserts.append(eye)

    for o in inserts:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return inserts

glow_inserts = add_glow_inserts()

bpy.ops.object.select_all(action="DESELECT")
for o in meshes + glow_inserts:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.export_scene.gltf(filepath=DEC_GLB, export_format="GLB", use_selection=True)
print(f"DEC_GLB_PATH={DEC_GLB}")
print(f"DEC_GLB_BYTES={os.path.getsize(DEC_GLB)}")

def look_at(o, t):
    o.rotation_euler = (Vector(t) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()

def render():
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 32
    scn.cycles.use_adaptive_sampling = True
    scn.cycles.adaptive_threshold = 0.025
    try:
        scn.cycles.use_denoising = True
        scn.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scn.cycles.use_denoising = False
    scn.render.resolution_x = 720
    scn.render.resolution_y = 900
    scn.render.image_settings.file_format = "PNG"
    try:
        scn.view_settings.view_transform = "Standard"
        scn.view_settings.exposure = -0.4
    except Exception:
        pass
    w = bpy.data.worlds.get("V16World") or bpy.data.worlds.new("V16World")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.095, 0.105, 1)
        bg.inputs["Strength"].default_value = 1.0
    scn.world = w
    bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
    g = bpy.context.object
    g.name = "v16_ground"
    gm = mat_pbr("V16 ground", (0.09, 0.095, 0.105), 0.0, 0.9, 0.95, use_noise=False)
    g.data.materials.append(gm)
    cd = bpy.data.cameras.new("V16CamD")
    cd.type = "ORTHO"
    cd.ortho_scale = 3.05
    cam = bpy.data.objects.new("V16Cam", cd)
    scn.collection.objects.link(cam)
    scn.camera = cam
    def area(n, loc, en, sz, color=(1, 1, 1)):
        ld = bpy.data.lights.new(n + "D", "AREA")
        ld.energy = en
        ld.size = sz
        ld.color = color
        lo = bpy.data.objects.new(n, ld)
        lo.location = loc
        scn.collection.objects.link(lo)
        look_at(lo, (0, 0, 1.1))
    area("K", (-3.5, -4.2, 4.5), 900, 4.0, (1.0, 0.96, 0.90))
    area("F", (4.2, -2.6, 3.0), 320, 4.0, (0.90, 0.95, 1.0))
    area("R", (0.0, 4.4, 4.0), 600, 3.5, (0.95, 0.98, 1.0))
    area("T", (0.5, 0.5, 5.5), 400, 5.0, (1, 1, 1))
    area("L", (-1.2, -3.4, 0.8), 180, 2.5, (0.85, 0.90, 1.0))

    scn.use_nodes = True
    tree = scn.node_tree
    for n in list(tree.nodes):
        tree.nodes.remove(n)
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 1.0
    glare.size = 7
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], comp.inputs["Image"])

    views = [
        ("front", (0, -6, 2.0), (0.05, 0, 1.06), 3.05),
        ("back", (0, 6, 2.0), (0.05, 0, 1.06), 3.05),
        ("side", (-6, 0, 2.0), (0, 0, 1.06), 3.05),
        ("threeq", (-3.9, -4.9, 2.45), (0.06, 0, 1.05), 3.05),
        ("closeup", (-1.8, -3.0, 2.05), (0, 0, 1.78), 1.35),
    ]
    for n, loc, tgt, osc in views:
        cam.location = loc
        cd.ortho_scale = osc
        look_at(cam, tgt)
        scn.render.filepath = os.path.join(OUT, f"color_{n}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED={scn.render.filepath}")

try:
    render()
    print("RENDER_RESULT=OK")
except Exception:
    print("RENDER_RESULT=FAILED")
    traceback.print_exc()
