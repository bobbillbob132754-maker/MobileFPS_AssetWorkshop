import math
from mathutils import Vector, Matrix
from v11_lib import S, SB, SD, C, TN, L, LD, BR, GL, GLC
from v11_mesh import box, cyl, sph, prism, cape_mesh

cape_mesh("cape_outer", 0.66, 0.90, 1.18, (0, 0.27, 0.32), C, folds=6, amp=0.042, thick=0.022, rot=(0.08, 0, 0))
box("cape_hem", (0, 0.318, 0.335), (0.78, 0.03, 0.036), TN, 0.01, 2, (0.08, 0, 0))

for s in (-1, 1):
    box("cape_clasp", (s * 0.30, -0.145, 1.73), (0.085, 0.11, 0.06), LD, 0.018, 3)
    box("cape_stud", (s * 0.30, -0.205, 1.73), (0.038, 0.022, 0.038), BR, 0.008, 2)

box("pack", (0.02, 0.31, 1.25), (0.38, 0.14, 0.36), L, 0.045, 3)
box("pack_flap", (0.02, 0.365, 1.395), (0.40, 0.05, 0.17), LD, 0.025, 3)
box("pack_bk", (-0.105, 0.392, 1.41), (0.07, 0.028, 0.08), BR, 0.012, 2)
box("pack_bk2", (0.125, 0.392, 1.41), (0.07, 0.028, 0.08), BR, 0.012, 2)
box("pack_sideL", (0.225, 0.31, 1.21), (0.075, 0.11, 0.21), LD, 0.02, 3)
box("pack_sideR", (-0.185, 0.31, 1.21), (0.075, 0.11, 0.21), LD, 0.02, 3)
box("strap1", (-0.095, 0.38, 1.60), (0.20, 0.045, 0.06), LD, 0.015, 3, (0.2, 0.3, 0.3))
box("strap2", (0.135, 0.415, 1.16), (0.20, 0.045, 0.06), LD, 0.015, 3, (0.2, 0.3, 0.3))

T = Vector((-0.22, 0.25, 1.88))
u = Vector((-0.50, -0.185, 1.03)).normalized()
xa = Vector((u.z, 0, -u.x)).normalized()
ya = u.cross(xa).normalized()
sm = Matrix((xa, ya, u)).transposed()
srot = sm.to_euler()
grot = (sm @ Matrix.Rotation(math.radians(45), 3, "Y")).to_euler()

bc = T - u * 0.56
blade_pts = [(-0.11, 0.50), (0.11, 0.50), (0.095, -0.32), (0.0, -0.52), (-0.095, -0.32)]
prism("blade", blade_pts, 0.042, tuple(bc), SB, 0.012, 3, srot)
box("ridge", tuple(bc + ya * 0.026), (0.06, 0.016, 0.90), SD, 0.008, 2, srot)
for f in (-0.28, -0.10, 0.08, 0.26):
    box("rune_h", tuple(bc + u * f + ya * 0.036), (0.085, 0.015, 0.028), GL, 0.006, 2, srot)
    box("rune_v", tuple(bc + u * f + ya * 0.036), (0.028, 0.015, 0.075), GL, 0.006, 2, srot)

box("guard", tuple(T), (0.52, 0.09, 0.11), SD, 0.025, 3, srot)
for sg in (-1, 1):
    box("guard_cap", tuple(T + xa * sg * 0.26), (0.07, 0.105, 0.13), SB, 0.018, 3, srot)
    box("guard_pt", tuple(T + xa * sg * 0.295 - u * 0.03), (0.055, 0.08, 0.09), SB, 0.012, 2, srot)

box("g_gem_b", tuple(T + ya * 0.07), (0.11, 0.055, 0.11), GL, 0.015, 2, grot)
box("g_gem_f", tuple(T - ya * 0.075), (0.11, 0.055, 0.11), GL, 0.015, 2, grot)

cyl("grip", tuple(T + u * 0.19), 0.04, 0.30, L, 16, srot, 0.008, 2)
for gf in (0.08, 0.14, 0.20, 0.26, 0.32):
    cyl("grip_ring", tuple(T + u * gf), 0.045, 0.02, LD, 16, srot, 0.004, 1)

cyl("ferr_lo", tuple(T + u * 0.055), 0.046, 0.048, BR, 16, srot, 0.008, 2)
cyl("ferr_hi", tuple(T + u * 0.33), 0.046, 0.048, BR, 16, srot, 0.008, 2)

pc = T + u * 0.39
box("pommel", tuple(pc), (0.15, 0.16, 0.15), S, 0.032, 3, grot)
box("pom_gem", tuple(pc), (0.08, 0.17, 0.08), GL, 0.012, 2, grot)
box("pom_cap", tuple(pc + u * 0.08), (0.10, 0.11, 0.045), SB, 0.015, 2, grot)
