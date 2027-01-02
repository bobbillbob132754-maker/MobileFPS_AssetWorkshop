import bpy
import os
import traceback
from mathutils import Vector

GLB = "experiment/tripo-knight/knight_warrior.glb"
OUT_DIR = "build-output"
DEC_OUT = os.path.join(OUT_DIR, "tripo_knight_decimated.glb")
os.makedirs(OUT_DIR, exist_ok=True)

if not os.path.isfile(GLB):
    raise RuntimeError(f"GLB not found at {GLB}")

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
print(f"IMPORTED_MESH_COUNT={len(meshes)}")

def tris(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)

for o in meshes:
    print(f"PART={o.name} TRIS={tris(o)} VERTS={len(o.data.vertices)}")

raw_total = sum(tris(o) for o in meshes)
raw_verts = sum(len(o.data.vertices) for o in meshes)
print(f"RAW_TRIANGLE_COUNT={raw_total}")
print(f"RAW_VERTEX_COUNT={raw_verts}")

mins = Vector((1e9, 1e9, 1e9))
maxs = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mins.x = min(mins.x, w.x)
        mins.y = min(mins.y, w.y)
        mins.z = min(mins.z, w.z)
        maxs.x = max(maxs.x, w.x)
        maxs.y = max(maxs.y, w.y)
        maxs.z = max(maxs.z, w.z)

height = maxs.z - mins.z
cx = (mins.x + maxs.x) / 2.0
cy = (mins.y + maxs.y) / 2.0
scale = 2.2 / height if height > 1e-6 else 1.0

norm_root = bpy.data.objects.new("TripoNormalizeRoot", None)
bpy.context.scene.collection.objects.link(norm_root)
for o in meshes:
    mw = o.matrix_world.copy()
    o.parent = norm_root
    o.matrix_parent_inverse = norm_root.matrix_world.inverted()
    o.matrix_world = mw

norm_root.scale = (scale, scale, scale)
norm_root.location = (-cx * scale, -cy * scale, -mins.z * scale)
bpy.context.view_layer.update()

clay = bpy.data.materials.new("TripoClay")
clay.use_nodes = True
b = clay.node_tree.nodes.get("Principled BSDF")
b.inputs["Base Color"].default_value = (0.35, 0.38, 0.42, 1.0)
b.inputs["Metallic"].default_value = 0.25
b.inputs["Roughness"].default_value = 0.55

seen = set()
for o in meshes:
    if o.data.name in seen:
        continue
    seen.add(o.data.name)
    o.data.materials.clear()
    o.data.materials.append(clay)

def look_at(o, t):
    o.rotation_euler = (Vector(t) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()

def setup_render():
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 20
    scn.cycles.use_adaptive_sampling = True
    scn.cycles.adaptive_threshold = 0.03
    try:
        scn.cycles.use_denoising = True
        scn.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scn.cycles.use_denoising = False
    scn.render.resolution_x = 540
    scn.render.resolution_y = 675
    scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = "PNG"
    scn.render.film_transparent = False
    try:
        scn.view_settings.view_transform = "Standard"
        scn.view_settings.exposure = -0.5
    except Exception:
        pass

    w = bpy.data.worlds.get("TripoWorld") or bpy.data.worlds.new("TripoWorld")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.095, 0.105, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    scn.world = w

    bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
    g = bpy.context.object
    g.name = "tripo_ground"
    gm = bpy.data.materials.new("TripoGround")
    gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = (0.09, 0.095, 0.105, 1.0)
    gb.inputs["Roughness"].default_value = 0.95
    g.data.materials.append(gm)

    cd = bpy.data.cameras.new("TripoCamData")
    cd.type = "ORTHO"
    cd.ortho_scale = 3.05
    cam = bpy.data.objects.new("TripoCam", cd)
    scn.collection.objects.link(cam)
    scn.camera = cam

    def area(n, loc, en, sz):
        ld = bpy.data.lights.new(n + "Data", "AREA")
        ld.energy = en
        ld.size = sz
        lo = bpy.data.objects.new(n, ld)
        lo.location = loc
        scn.collection.objects.link(lo)
        look_at(lo, (0, 0, 1.1))

    area("TripoKey", (-3.5, -4.2, 4.5), 700, 4.0)
    area("TripoFill", (4.2, -2.6, 3.0), 300, 4.0)
    area("TripoRim", (0.0, 4.4, 4.0), 520, 3.5)
    area("TripoTop", (0.5, 0.5, 5.5), 360, 5.0)
    area("TripoLow", (-1.2, -3.4, 0.8), 140, 2.5)
    return scn, cam, cd

def render_views(prefix, scn, cam, cd):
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
        scn.render.filepath = os.path.join(OUT_DIR, f"{prefix}_{n}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED={scn.render.filepath}")

try:
    scn, cam, cd = setup_render()
    render_views("raw", scn, cam, cd)
    print("RAW_RENDER_RESULT=OK")
except Exception:
    print("RAW_RENDER_RESULT=FAILED")
    traceback.print_exc()

target = 30000
ratio = min(1.0, target / max(1, raw_total))
print(f"DECIMATE_RATIO={ratio}")

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

for o in meshes:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new("Decimate", "DECIMATE")
    md.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=md.name)

dec_total = sum(tris(o) for o in meshes)
print(f"DECIMATED_TRIANGLE_COUNT={dec_total}")

bpy.ops.object.select_all(action="DESELECT")
norm_root.select_set(True)
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = norm_root
bpy.ops.export_scene.gltf(filepath=DEC_OUT, export_format="GLB", use_selection=True)
print(f"DEC_GLB_PATH={DEC_OUT}")
print(f"DEC_GLB_BYTES={os.path.getsize(DEC_OUT)}")

try:
    render_views("dec", scn, cam, cd)
    print("DEC_RENDER_RESULT=OK")
except Exception:
    print("DEC_RENDER_RESULT=FAILED")
    traceback.print_exc()
