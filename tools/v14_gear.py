import bpy
import bmesh
import math
from mathutils import Vector, Matrix
from v14_lib import S, SB, SD, C, TN, L, LD, BR, GL, GLC
from v14_tools import subd_box, subd_cyl, subd_sphere, _finish

def cape_mesh(n, w_top, w_bot, h, loc, m, folds=6, amp=0.042, thick=0.022, rot=(0, 0, 0), rows=12, cols=24, sub=1):
    bm = bmesh.new()
    grid = []
    for iz in range(rows + 1):
        fz = iz / rows
        z = h * fz
        w = w_bot + (w_top - w_bot) * fz
        row = []
        for ix in range(cols + 1):
            fx = ix / cols
            x = (fx - 0.5) * w
            fold = math.sin(fx * math.pi * folds) * amp * (1.0 - 0.25 * fz)
            y = 0.04 * math.sin(fz * math.pi) - 0.05 * fz + fold
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(rows):
        for ix in range(cols):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True, solidify=thick)

def blade_mesh(n, pts, thick, loc, m, rot=(0, 0, 0), bv=0.012, sub=1):
    bm = bmesh.new()
    k = len(pts)
    fv = [bm.verts.new((x, -thick / 2.0, z)) for x, z in pts]
    bv_ = [bm.verts.new((x, thick / 2.0, z)) for x, z in pts]
    bm.faces.new(tuple(reversed(fv)))
    bm.faces.new(tuple(bv_))
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((fv[i], fv[j], bv_[j], bv_[i]))
    if bv > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bv, offset_type="OFFSET", segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

cape_mesh("cape_outer", 0.66, 0.90, 1.18, (0, 0.27, 0.32), C, folds=6, amp=0.042, thick=0.022, rot=(0.08, 0, 0), sub=1)
subd_box("cape_hem", (0, 0.318, 0.335), (0.78, 0.03, 0.036), TN, bv=0.012, segs=2, rot=(0.08, 0, 0), sub=1)

for s in (-1, 1):
    subd_box("cape_clasp", (s * 0.30, -0.145, 1.73), (0.085, 0.11, 0.06), LD, bv=0.02, segs=3, sub=1)
    subd_sphere("cape_stud", (s * 0.30, -0.205, 1.73), 0.02, BR, seg=12, rings=8, sub=0)

subd_box("pack", (0.02, 0.31, 1.25), (0.38, 0.14, 0.36), L, bv=0.045, segs=4, sub=1)
subd_box("pack_flap", (0.02, 0.365, 1.395), (0.40, 0.05, 0.17), LD, bv=0.025, segs=3, sub=1)
subd_box("pack_bk", (-0.105, 0.392, 1.41), (0.07, 0.028, 0.08), BR, bv=0.012, segs=2, sub=0)
subd_box("pack_bk2", (0.125, 0.392, 1.41), (0.07, 0.028, 0.08), BR, bv=0.012, segs=2, sub=0)
subd_box("pack_sideL", (0.225, 0.31, 1.21), (0.075, 0.11, 0.21), LD, bv=0.022, segs=3, sub=1)
subd_box("pack_sideR", (-0.185, 0.31, 1.21), (0.075, 0.11, 0.21), LD, bv=0.022, segs=3, sub=1)
subd_box("strap1", (-0.095, 0.38, 1.60), (0.20, 0.045, 0.06), LD, bv=0.015, segs=2, rot=(0.2, 0.3, 0.3), sub=1)
subd_box("strap2", (0.135, 0.415, 1.16), (0.20, 0.045, 0.06), LD, bv=0.015, segs=2, rot=(0.2, 0.3, 0.3), sub=1)

T = Vector((-0.21, 0.25, 1.87))
u = Vector((-0.50, -0.185, 1.03)).normalized()
xa = Vector((u.z, 0, -u.x)).normalized()
ya = u.cross(xa).normalized()
sm = Matrix((xa, ya, u)).transposed()
srot = sm.to_euler()
grot = (sm @ Matrix.Rotation(math.radians(45), 3, "Y")).to_euler()

bc = T - u * 0.54
blade_pts = [(-0.105, 0.48), (0.105, 0.48), (0.09, -0.32), (0.0, -0.50), (-0.09, -0.32)]
blade_mesh("blade", blade_pts, 0.04, tuple(bc), SB, rot=srot, bv=0.012, sub=1)
subd_box("ridge", tuple(bc + ya * 0.025), (0.06, 0.016, 0.88), SD, bv=0.008, segs=2, rot=srot, sub=1)
for f in (-0.27, -0.10, 0.08, 0.25):
    subd_box("rune_h", tuple(bc + u * f + ya * 0.036), (0.085, 0.015, 0.028), GL, bv=0.006, segs=2, rot=srot, sub=0)
    subd_box("rune_v", tuple(bc + u * f + ya * 0.036), (0.028, 0.015, 0.075), GL, bv=0.006, segs=2, rot=srot, sub=0)

subd_box("guard", tuple(T), (0.50, 0.09, 0.11), SD, bv=0.025, segs=3, rot=srot, sub=1)
for sg in (-1, 1):
    subd_box("guard_cap", tuple(T + xa * sg * 0.25), (0.07, 0.105, 0.13), SB, bv=0.018, segs=3, rot=srot, sub=1)
    subd_box("guard_pt", tuple(T + xa * sg * 0.285 - u * 0.03), (0.055, 0.08, 0.09), SB, bv=0.012, segs=2, rot=srot, sub=0)

subd_box("g_gem_b", tuple(T + ya * 0.07), (0.11, 0.055, 0.11), GL, bv=0.015, segs=2, rot=grot, sub=1)
subd_box("g_gem_f", tuple(T - ya * 0.075), (0.11, 0.055, 0.11), GL, bv=0.015, segs=2, rot=grot, sub=1)

subd_cyl("grip", tuple(T + u * 0.19), 0.04, 0.30, L, sides=16, rot=srot, sub=1)
for gf in (0.08, 0.14, 0.20, 0.26, 0.32):
    subd_cyl("grip_ring", tuple(T + u * gf), 0.045, 0.02, LD, sides=16, rot=srot, sub=0)

subd_cyl("ferr_lo", tuple(T + u * 0.055), 0.046, 0.048, BR, sides=16, rot=srot, sub=0)
subd_cyl("ferr_hi", tuple(T + u * 0.33), 0.046, 0.048, BR, sides=16, rot=srot, sub=0)

pc = T + u * 0.39
subd_box("pommel", tuple(pc), (0.15, 0.16, 0.15), S, bv=0.032, segs=3, rot=grot, sub=1)
subd_box("pom_gem", tuple(pc), (0.08, 0.17, 0.08), GL, bv=0.012, segs=2, rot=grot, sub=0)
subd_box("pom_cap", tuple(pc + u * 0.08), (0.10, 0.11, 0.045), SB, bv=0.015, segs=2, rot=grot, sub=1)
