import bpy, math, os, traceback
from mathutils import Vector, Matrix

OUT = "build-output/hero_knight_v2.glb"
COL = "08_characters_hero_knight_v2"
os.makedirs("build-output", exist_ok=True)
for n in ("Cube", "Camera", "Light"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
col = bpy.data.collections.get(COL) or bpy.data.collections.new(COL)
if bpy.context.scene.collection.children.get(COL) is None:
    bpy.context.scene.collection.children.link(col)

def mat(name, c, m=0.0, r=0.6, e=0.0):
    x = bpy.data.materials.get(name)
    if x: return x
    x = bpy.data.materials.new(name)
    x.use_nodes = True
    b = x.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Metallic"].default_value = m
    b.inputs["Roughness"].default_value = r
    if e:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = e
    return x

S = mat("V2 steel", (0.18, 0.20, 0.23), 0.85, 0.42)
SB = mat("V2 bright", (0.38, 0.41, 0.45), 0.9, 0.30)
SD = mat("V2 dark", (0.06, 0.07, 0.08), 0.8, 0.50)
C = mat("V2 cloth", (0.04, 0.042, 0.048), 0.0, 0.95)
CG = mat("V2 cloth grey", (0.10, 0.105, 0.115), 0.0, 0.90)
L = mat("V2 leather", (0.18, 0.095, 0.045), 0.0, 0.80)
LD = mat("V2 leather dark", (0.075, 0.04, 0.02), 0.0, 0.85)
TN = mat("V2 tan", (0.30, 0.21, 0.11), 0.0, 0.85)
BR = mat("V2 brass", (0.45, 0.32, 0.10), 0.85, 0.35)
WD = mat("V2 wood", (0.20, 0.11, 0.055), 0.0, 0.85)
BK = mat("V2 black", (0.008, 0.010, 0.014), 0.2, 0.45)
GL = mat("V2 glow", (0.04, 0.42, 1.0), 0.0, 0.20, 4.0)

def mv(o):
    for u in list(o.users_collection): u.objects.unlink(o)
    col.objects.link(o)

def box(n, loc, sz, m, bv=0.025, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = n
    o.dimensions = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mv(o)
    o.data.materials.append(m)
    if bv:
        md = o.modifiers.new("B", "BEVEL")
        md.width = bv
        md.segments = 1
        md.use_clamp_overlap = True
        o.modifiers.new("W", "WEIGHTED_NORMAL")
    o.rotation_euler = rot
    return o

def cyl(n, loc, rad, dep, m, v=10, rot=(0, 0, 0), bv=0.015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=rad, depth=dep, location=loc)
    o = bpy.context.object
    o.name = n
    mv(o)
    o.data.materials.append(m)
    if bv:
        md = o.modifiers.new("B", "BEVEL")
        md.width = bv
        md.segments = 1
        md.use_clamp_overlap = True
        o.modifiers.new("W", "WEIGHTED_NORMAL")
    o.rotation_euler = rot
    return o

def cone(n, loc, r1, dep, m, v=4, rot=(0, 0, 0), sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=0, depth=dep, location=loc)
    o = bpy.context.object
    o.name = n
    mv(o)
    o.data.materials.append(m)
    o.scale = sc
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    return o

# Legs and boots
for s in (-1, 1):
    x = s * 0.185
    box("thigh", (x, 0.02, 0.87), (0.24, 0.26, 0.36), C, 0.03)
    box("knee", (x, -0.085, 0.68), (0.23, 0.19, 0.19), S, 0.035)
    box("kneecap", (x, -0.185, 0.69), (0.15, 0.055, 0.14), SB, 0.02)
    box("greave", (x, -0.01, 0.45), (0.22, 0.22, 0.34), S, 0.04)
    box("shin_ridge", (x, -0.125, 0.45), (0.065, 0.04, 0.28), SB, 0.012)
    box("boot", (x, -0.06, 0.14), (0.25, 0.35, 0.18), L, 0.03)
    box("sole", (x, -0.06, 0.03), (0.26, 0.37, 0.06), LD, 0.015)
    box("toe_cap", (x, -0.21, 0.125), (0.25, 0.14, 0.15), S, 0.03)
    box("cuff", (x, 0.0, 0.28), (0.26, 0.26, 0.11), L, 0.025)
    box("ankle_pl", (x, -0.135, 0.29), (0.15, 0.055, 0.10), S, 0.02)

# Pelvis, belt, tabard
box("pelvis", (0, 0.01, 1.08), (0.48, 0.30, 0.19), C, 0.03)
box("belt", (0, 0.0, 1.16), (0.53, 0.36, 0.09), L, 0.02)
box("buckle", (0, -0.185, 1.16), (0.12, 0.055, 0.12), SB, 0.02)
box("buckle_in", (0, -0.215, 1.16), (0.05, 0.02, 0.05), SD, 0.008)
for s in (-1, 1):
    box("pouch", (s * 0.22, -0.14, 1.06), (0.12, 0.085, 0.14), L, 0.02)
    box("tasset_f", (s * 0.18, -0.165, 0.96), (0.16, 0.055, 0.20), S, 0.03)
    box("tasset_s", (s * 0.285, -0.02, 0.96), (0.055, 0.22, 0.20), S, 0.03)
box("tabard", (0, -0.18, 0.86), (0.34, 0.045, 0.48), CG, 0.02)
box("tab_pt", (0, -0.18, 0.59), (0.18, 0.045, 0.14), CG, 0.02, rot=(0, math.radians(45), 0))
box("tab_trim", (0, -0.185, 0.64), (0.35, 0.05, 0.05), TN, 0.012)

# Torso and big glowing core
box("abd", (0, 0.01, 1.25), (0.44, 0.29, 0.20), C, 0.03)
box("ab1", (0, -0.005, 1.23), (0.46, 0.31, 0.09), S, 0.025)
box("ab2", (0, -0.005, 1.32), (0.48, 0.32, 0.09), S, 0.025)
box("chest", (0, 0.0, 1.51), (0.58, 0.36, 0.36), S, 0.055)
box("collar", (0, 0.02, 1.72), (0.34, 0.30, 0.10), SD, 0.03)
box("pec_L", (0.16, -0.195, 1.56), (0.21, 0.06, 0.17), S, 0.03)
box("pec_R", (-0.16, -0.195, 1.56), (0.21, 0.06, 0.17), S, 0.03)
box("core_fr", (0, -0.24, 1.50), (0.16, 0.045, 0.16), SD, 0.02, rot=(0, math.radians(45), 0))
box("core_gl", (0, -0.265, 1.50), (0.11, 0.05, 0.11), GL, 0.012, rot=(0, math.radians(45), 0))

# Angular helmet and narrow blue eyes
box("neck", (0, 0.01, 1.74), (0.18, 0.18, 0.12), C, 0.02)
box("helm", (0, 0.015, 1.92), (0.34, 0.34, 0.28), S, 0.06)
box("helm_top", (0, 0.02, 2.065), (0.24, 0.26, 0.08), S, 0.04)
box("face", (0, -0.155, 1.86), (0.27, 0.08, 0.24), S, 0.03)
box("brow", (0, -0.165, 1.99), (0.31, 0.09, 0.07), SB, 0.02)
box("chin", (0, -0.18, 1.76), (0.20, 0.065, 0.10), S, 0.025)
box("crest", (0, 0.03, 2.11), (0.065, 0.33, 0.09), SB, 0.02)
box("visor", (0, -0.20, 1.91), (0.23, 0.04, 0.06), BK, 0.01)
for s in (-1, 1):
    box("cheek", (s * 0.145, -0.12, 1.82), (0.07, 0.14, 0.17), S, 0.025)
    cyl("ear", (s * 0.205, 0.0, 1.90), 0.065, 0.05, SD, 10, rot=(0, math.pi / 2, 0), bv=0.012)
    box("eye", (s * 0.062, -0.222, 1.912), (0.07, 0.02, 0.026), GL, 0.008, rot=(0, -s * 0.22, 0))

# Angular layered pauldrons and arms
for s in (-1, 1):
    box("sh_j", (s * 0.37, 0.0, 1.61), (0.20, 0.23, 0.20), C, 0.03)
    box("pd1", (s * 0.45, 0.0, 1.70), (0.31, 0.31, 0.11), S, 0.035, rot=(0, -s * 0.22, 0))
    box("pd2", (s * 0.49, 0.0, 1.61), (0.29, 0.29, 0.10), S, 0.035, rot=(0, -s * 0.34, 0))
    box("pd3", (s * 0.52, 0.0, 1.53), (0.26, 0.27, 0.08), SD, 0.03, rot=(0, -s * 0.46, 0))
    box("pd_rim", (s * 0.44, 0.0, 1.77), (0.27, 0.12, 0.05), SB, 0.018, rot=(0, -s * 0.20, 0))
    ar = (0, -s * 0.14, 0)
    box("u_arm", (s * 0.48, 0.0, 1.41), (0.17, 0.19, 0.30), L, 0.03, rot=ar)
    box("u_pl", (s * 0.48, 0.0, 1.45), (0.19, 0.21, 0.18), S, 0.035, rot=ar)
    box("elbow", (s * 0.505, 0.0, 1.245), (0.16, 0.18, 0.14), C, 0.03, rot=ar)
    fr = (0, -s * 0.05, 0)
    box("forearm", (s * 0.52, 0.0, 1.10), (0.21, 0.23, 0.28), S, 0.04, rot=fr)
    box("f_cuff", (s * 0.515, 0.0, 1.215), (0.225, 0.245, 0.06), SD, 0.02, rot=fr)
    box("f_pl", (s * 0.52, -0.13, 1.095), (0.17, 0.055, 0.21), SB, 0.025, rot=fr)
    box("hand", (s * 0.53, -0.005, 0.89), (0.16, 0.18, 0.18), L, 0.03, rot=fr)
    box("thumb", (s * 0.47, -0.09, 0.90), (0.065, 0.08, 0.12), L, 0.02)
    box("knuckle", (s * 0.605, -0.005, 0.885), (0.045, 0.17, 0.13), S, 0.015, rot=fr)

# Kite shield (left arm)
sc = Vector((0.66, -0.20, 1.00))
sn = Vector((math.sin(math.radians(18)), -math.cos(math.radians(18)), 0))
sr = (math.radians(90), 0, math.radians(18))
def sp(d): return tuple(sc + sn * d)
box("sh_back", sp(0.0), (0.56, 0.06, 0.28), SD, 0.02, rot=sr)
box("sh_mid", tuple(sc + Vector((0, 0, -0.20)) + sn * 0.005), (0.44, 0.065, 0.24), S, 0.02, rot=sr)
cone("sh_pt", tuple(sc + Vector((0, 0, -0.47))), 0.24, 0.28, S, 4, rot=(math.radians(90), 0, math.radians(18)), sc=(1.0, 0.14, 1.0))
box("sh_wood", sp(0.04), (0.46, 0.04, 0.25), WD, 0.015, rot=sr)
box("sh_hband", sp(0.065), (0.46, 0.025, 0.075), SD, 0.012, rot=sr)
box("sh_vband", sp(0.065), (0.075, 0.025, 0.46), SD, 0.012, rot=sr)
cyl("sh_boss", sp(0.075), 0.095, 0.05, SB, 10, rot=sr, bv=0.012)
box("sh_gem", sp(0.095), (0.095, 0.035, 0.095), GL, 0.012, rot=(0, math.radians(45), math.radians(18)))
box("sh_strap", (0.56, -0.11, 1.05), (0.14, 0.16, 0.19), L, 0.02, rot=(0, 0, math.radians(18)))

# Cape: dark outer, tan inner edge only, no sticking out
box("cape_in", (0, 0.195, 1.32), (0.56, 0.024, 0.52), TN, 0.012, rot=(0.06, 0, 0))
box("cape_up", (0, 0.222, 1.32), (0.58, 0.032, 0.54), C, 0.02, rot=(0.06, 0, 0))
box("cape_in2", (0, 0.25, 0.84), (0.66, 0.024, 0.66), TN, 0.012, rot=(0.10, 0, 0))
box("cape_lo", (0, 0.277, 0.84), (0.68, 0.032, 0.68), C, 0.02, rot=(0.10, 0, 0))
box("satchel", (0.02, 0.29, 1.23), (0.30, 0.10, 0.28), L, 0.03)
box("sat_flap", (0.02, 0.325, 1.345), (0.32, 0.035, 0.14), LD, 0.018)
box("sat_buck", (-0.085, 0.345, 1.36), (0.06, 0.018, 0.07), BR, 0.01)

# Back sword with brown scabbard and runes
T = Vector((-0.20, 0.235, 1.83))
u = Vector((-0.50, -0.185, 1.03)).normalized()
xa = Vector((u.z, 0, -u.x)).normalized()
ya = u.cross(xa).normalized()
sm = Matrix((xa, ya, u)).transposed()
srot = sm.to_euler()
grot = (sm @ Matrix.Rotation(math.radians(45), 3, "Y")).to_euler()
trot = (sm @ Matrix.Rotation(math.pi, 3, "Y")).to_euler()
bc = T - u * 0.49
box("scab", tuple(bc - u * 0.08 - ya * 0.025), (0.155, 0.055, 0.78), LD, 0.02, rot=srot)
box("blade", tuple(bc), (0.14, 0.032, 0.94), SB, 0.014, rot=srot)
box("ridge", tuple(bc + ya * 0.02), (0.045, 0.012, 0.80), S, 0.008, rot=srot)
for f in (-0.24, -0.08, 0.08, 0.24):
    box("rune", tuple(bc + u * f + ya * 0.028), (0.045, 0.014, 0.065), GL, 0.008, rot=srot)
cone("tip", tuple(bc - u * 0.56), 0.11, 0.22, SB, 4, rot=trot, sc=(0.64, 0.16, 1.0))
box("guard", tuple(T), (0.34, 0.065, 0.08), SD, 0.02, rot=srot)
box("g_gem_b", tuple(T + ya * 0.05), (0.09, 0.05, 0.09), GL, 0.014, rot=grot)
box("g_gem_f", tuple(T - ya * 0.055), (0.09, 0.05, 0.09), GL, 0.014, rot=grot)
cyl("grip", tuple(T + u * 0.17), 0.034, 0.26, L, 10, rot=srot, bv=0.008)
cyl("ferr1", tuple(T + u * 0.05), 0.040, 0.04, BR, 10, rot=srot, bv=0.006)
cyl("ferr2", tuple(T + u * 0.30), 0.040, 0.04, BR, 10, rot=srot, bv=0.006)
pc = T + u * 0.345
box("pommel", tuple(pc), (0.10, 0.085, 0.10), S, 0.02, rot=grot)
box("pom_gem", tuple(pc), (0.055, 0.105, 0.055), GL, 0.01, rot=grot)
box("strap1", (-0.079, 0.29, 1.58), (0.19, 0.14, 0.055), LD, 0.015, rot=srot)
box("strap2", (0.13, 0.37, 1.15), (0.19, 0.14, 0.055), LD, 0.015, rot=srot)

# Apply, count, export
bpy.ops.object.select_all(action="DESELECT")
for o in col.objects: o.select_set(True)
bpy.context.view_layer.objects.active = next(iter(col.objects), None)
bpy.ops.object.convert(target="MESH")
bpy.ops.object.select_all(action="DESELECT")
for o in col.objects: o.select_set(True)
tris = 0
mc = 0
for o in col.objects:
    if o.type == "MESH":
        mc += 1
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
print(f"OBJECT_COUNT={mc}")
print(f"FINAL_TRIANGLE_COUNT={tris}")
if tris >= 8000: raise RuntimeError(f"Triangle budget exceeded: {tris}")
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True)
if not os.path.isfile(OUT) or os.path.getsize(OUT) == 0: raise RuntimeError("GLB missing")
print(f"GLB_PATH={OUT}")
print(f"GLB_BYTES={os.path.getsize(OUT)}")

def look_at(o, t):
    o.rotation_euler = (Vector(t) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()

def render():
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 64
    scn.cycles.use_denoising = False
    scn.render.resolution_x = 720
    scn.render.resolution_y = 900
    scn.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.get("V2World") or bpy.data.worlds.new("V2World")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.03, 0.035, 0.042, 1)
        bg.inputs["Strength"].default_value = 1.0
    scn.world = w
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    g = bpy.context.object
    g.data.materials.append(mat("V2 ground", (0.10, 0.11, 0.12), 0.0, 0.95))
    cd = bpy.data.cameras.new("CamD")
    cd.type = "ORTHO"
    cd.ortho_scale = 2.75
    cam = bpy.data.objects.new("Cam", cd)
    scn.collection.objects.link(cam)
    scn.camera = cam
    def area(n, loc, en, sz):
        ld = bpy.data.lights.new(n + "D", "AREA")
        ld.energy = en
        ld.size = sz
        lo = bpy.data.objects.new(n, ld)
        lo.location = loc
        scn.collection.objects.link(lo)
        look_at(lo, (0, 0, 1.1))
    area("K", (-3.5, -4.0, 4.2), 650, 3.5)
    area("F", (4.0, -2.5, 2.8), 260, 3.5)
    area("R", (0.0, 4.2, 3.8), 480, 3.0)
    area("T", (0.5, 0.5, 5.2), 320, 4.5)
    area("L", (-1.2, -3.2, 0.7), 120, 2.5)
    views = [
        ("front", (0, -6, 1.55), (0.05, 0, 1.04)),
        ("back", (0, 6, 1.55), (0.05, 0, 1.04)),
        ("side", (-6, 0, 1.55), (0, 0, 1.04)),
        ("threeq", (-3.6, -4.6, 2.1), (0.06, 0, 1.03)),
    ]
    for n, loc, tgt in views:
        cam.location = loc
        look_at(cam, tgt)
        scn.render.filepath = f"build-output/preview_{n}.png"
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED={scn.render.filepath}")

try:
    render()
    print("RENDER_RESULT=OK")
except Exception:
    print("RENDER_RESULT=FAILED")
    traceback.print_exc()
