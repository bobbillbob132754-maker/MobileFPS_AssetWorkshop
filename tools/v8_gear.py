import math
from mathutils import Vector, Matrix
import bpy
from v8_lib import S, SB, SD, C, TN, L, LD, BR, GL, mv
from v8_mesh import box, cyl, sph, prism

def cape_mesh(n, w_top, w_bot, h, loc, m, folds=5, amp=0.03, thick=0.022, rot=(0, 0, 0)):
    nx, nz = folds * 4, 12
    verts = []
    for iz in range(nz + 1):
        fz = iz / nz
        z = h * fz
        w = w_bot + (w_top - w_bot) * fz
        for ix in range(nx + 1):
            fx = ix / nx
            x = (fx - 0.5) * w
            fold = math.sin(fx * math.pi * folds) * amp * (1.0 - 0.3 * fz)
            y = 0.035 * math.sin(fz * math.pi) - 0.05 * fz + fold
            verts.append((x, y, z))
    faces = []
    for iz in range(nz):
        for ix in range(nx):
            a = iz * (nx + 1) + ix
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(n)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    bpy.context.scene.collection.objects.link(o)
    mv(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    sol = o.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 0
    sub = o.modifiers.new("Sub", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    return o

cape_mesh("cape_outer", 0.64, 0.84, 1.02, (0, 0.265, 0.48), C, folds=5, amp=0.034, thick=0.022, rot=(0.10, 0, 0))
cape_mesh("cape_inner", 0.52, 0.68, 0.86, (0, 0.25, 0.56), TN, folds=5, amp=0.018, thick=0.014, rot=(0.10, 0, 0))
box("cape_hem", (0, 0.335, 0.49), (0.82, 0.05, 0.055), TN, 0.015, 2, (0.10, 0, 0))
for s in (-1, 1):
    box("cape_clasp", (s * 0.305, -0.14, 1.73), (0.085, 0.11, 0.06), LD, 0.018, 3)
    box("cape_stud", (s * 0.305, -0.20, 1.73), (0.038, 0.022, 0.038), BR, 0.008, 2)

box("pack", (0.02, 0.305, 1.24), (0.34, 0.125, 0.32), L, 0.04, 3)
box("pack_flap", (0.02, 0.355, 1.365), (0.36, 0.045, 0.155), LD, 0.025, 3)
box("pack_bk", (-0.095, 0.38, 1.38), (0.065, 0.025, 0.075), BR, 0.012, 2)
box("pack_bk2", (0.115, 0.38, 1.38), (0.065, 0.025, 0.075), BR, 0.012, 2)
box("pack_sideL", (0.21, 0.305, 1.20), (0.07, 0.10, 0.19), LD, 0.02, 3)
box("pack_sideR", (-0.17, 0.305, 1.20), (0.07, 0.10, 0.19), LD, 0.02, 3)
box("strap1", (-0.085, 0.37, 1.58), (0.19, 0.045, 0.06), LD, 0.015, 3, (0.2, 0.3, 0.3))
box("strap2", (0.125, 0.405, 1.15), (0.19, 0.045, 0.06), LD, 0.015, 3, (0.2, 0.3, 0.3))

T = Vector((-0.21, 0.24, 1.84))
u = Vector((-0.50, -0.185, 1.03)).normalized()
xa = Vector((u.z, 0, -u.x)).normalized()
ya = u.cross(xa).normalized()
sm = Matrix((xa, ya, u)).transposed()
srot = sm.to_euler()
grot = (sm @ Matrix.Rotation(math.radians(45), 3, "Y")).to_euler()
bc = T - u * 0.52
blade_pts = [(-0.095, 0.46), (0.095, 0.46), (0.085, -0.30), (0.0, -0.48), (-0.085, -0.30)]
prism("blade", blade_pts, 0.038, tuple(bc), SB, 0.012, 3, srot)
box("ridge", tuple(bc + ya * 0.024), (0.055, 0.016, 0.84), SD, 0.008, 2, srot)
for f in (-0.26, -0.09, 0.08, 0.25):
    box("rune_h", tuple(bc + u * f + ya * 0.034), (0.08, 0.015, 0.026), GL, 0.006, 2, srot)
    box("rune_v", tuple(bc + u * f + ya * 0.034), (0.026, 0.015, 0.07), GL, 0.006, 2, srot)
box("guard", tuple(T), (0.46, 0.085, 0.105), SD, 0.025, 3, srot)
for sg in (-1, 1):
    box("guard_cap", tuple(T + xa * sg * 0.23), (0.065, 0.10, 0.125), SB, 0.018, 3, srot)
    box("guard_pt", tuple(T + xa * sg * 0.26 - u * 0.03), (0.05, 0.075, 0.085), SB, 0.012, 2, srot)
box("g_gem_b", tuple(T + ya * 0.065), (0.105, 0.055, 0.105), GL, 0.015, 2, grot)
box("g_gem_f", tuple(T - ya * 0.07), (0.105, 0.055, 0.105), GL, 0.015, 2, grot)
cyl("grip", tuple(T + u * 0.18), 0.038, 0.28, L, 16, srot, 0.008, 2)
for gf in (0.08, 0.13, 0.18, 0.23, 0.28):
    cyl("grip_ring", tuple(T + u * gf), 0.043, 0.018, LD, 16, srot, 0.004, 1)
cyl("ferr_lo", tuple(T + u * 0.05), 0.044, 0.045, BR, 16, srot, 0.008, 2)
cyl("ferr_hi", tuple(T + u * 0.31), 0.044, 0.045, BR, 16, srot, 0.008, 2)
pc = T + u * 0.365
box("pommel", tuple(pc), (0.14, 0.15, 0.14), S, 0.03, 3, grot)
box("pom_gem", tuple(pc), (0.075, 0.16, 0.075), GL, 0.012, 2, grot)
