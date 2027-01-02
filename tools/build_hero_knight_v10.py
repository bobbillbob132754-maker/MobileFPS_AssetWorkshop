import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from mathutils import Vector

from v10_lib import OUT, COL, col, mat, mv
import v10_legs
import v10_waist
import v10_torso
import v10_helmet
import v10_arms
import v10_gear

bpy.ops.object.select_all(action="DESELECT")
for o in col.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = next(iter(col.objects), None)
bpy.ops.object.convert(target="MESH")
bpy.ops.object.select_all(action="DESELECT")
for o in col.objects:
    o.select_set(True)

tris = 0
mc = 0
for o in col.objects:
    if o.type == "MESH":
        mc += 1
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)

print(f"OBJECT_COUNT={mc}")
print(f"FINAL_TRIANGLE_COUNT={tris}")

bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True)
if not os.path.isfile(OUT) or os.path.getsize(OUT) == 0:
    raise RuntimeError("GLB missing")
print(f"GLB_PATH={OUT}")
print(f"GLB_BYTES={os.path.getsize(OUT)}")


def look_at(o, t):
    o.rotation_euler = (Vector(t) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()


def render():
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 32
    scn.cycles.use_adaptive_sampling = True
    scn.cycles.adaptive_threshold = 0.025
    scn.cycles.use_denoising = False
    scn.render.resolution_x = 600
    scn.render.resolution_y = 750
    scn.render.image_settings.file_format = "PNG"

    w = bpy.data.worlds.get("V10World") or bpy.data.worlds.new("V10World")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.095, 0.105, 1)
        bg.inputs["Strength"].default_value = 1.0
    scn.world = w

    bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
    g = bpy.context.object
    g.data.materials.append(mat("V10 ground", (0.09, 0.095, 0.105), 0.0, 0.95))

    cd = bpy.data.cameras.new("CamD")
    cd.type = "ORTHO"
    cd.ortho_scale = 3.05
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

    area("K", (-3.5, -4.2, 4.5), 750, 4.0)
    area("F", (4.2, -2.6, 3.0), 320, 4.0)
    area("R", (0.0, 4.4, 4.0), 550, 3.5)
    area("T", (0.5, 0.5, 5.5), 380, 5.0)
    area("L", (-1.2, -3.4, 0.8), 140, 2.5)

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
        scn.render.filepath = f"build-output/preview_{n}.png"
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED={scn.render.filepath}")


try:
    render()
    print("RENDER_RESULT=OK")
except Exception:
    print("RENDER_RESULT=FAILED")
    traceback.print_exc()
