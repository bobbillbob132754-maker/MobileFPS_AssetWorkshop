import math
from mathutils import Vector, Matrix
from v5_lib import S, SB, SD, C, TN, L, LD, BR, GL
from v5_helpers import box, cyl, sph, cape_mesh, prism

# Wavy cloth cape + tan lining + shoulder clasps
cape_mesh("cape_outer", 0.62, 0.78, 0.98, (0, 0.265, 0.52), C, folds=5, amp=0.032, thick=0.022, rot=(0.10, 0, 0))
cape_mesh("cape_inner", 0.54, 0.70, 0.86, (0, 0.235, 0.56), TN, folds=5, amp=0.025, thick=0.018, rot=(0.09, 0, 0))
box("cape_trim", (0, 0.335, 0.505), (0.78, 0.04, 0.065), TN, 0.015, 3, (0.10, 0, 0))
for s in (-1, 1):
    box("cape_clasp", (s * 0.305, -0.14, 1.73), (0.085, 0.11, 0.06), LD, 0.018, 3)
    box("cape_stud", (s * 0.305, -0.20, 1.73), (0.038, 0.022, 0.038), BR, 0.008, 2)

# Back satchel / pack with flap and straps
box("pack", (0.02, 0.30, 1.24), (0.32, 0.12, 0.30), L, 0.04, 3)
box("pack_flap", (0.02, 0.345, 1.36), (0.34, 0.045, 0.15), LD, 0.025, 3)
box("pack_bk", (-0.09, 0.37, 1.375), (0.065, 0.025, 0.075), BR, 0.012, 2)
box("pack_bk2", (0.11, 0.37, 1.375), (0.065, 0.025, 0.075), BR, 0.012, 2)
box("pack_sideL", (0.20, 0.30, 1.20), (0.07, 0.10, 0.18), LD, 0.02, 3)
box("pack_sideR", (-0.16, 0.30, 1.20), (0.07, 0.10, 0.18), LD, 0.02, 3)
box("strap1", (-0.085, 0.365, 1.58), (0.19, 0.045, 0.06), LD, 0.015, 3, (0.2, 0.3, 0.3))
box("strap2", (0.125, 0.40, 1.15), (0.19, 0.045, 0.06), LD, 0.015, 3, (0.2, 0.3, 0.3))

# Detailed back sword with broad blade, runes, guard gems, ribbed grip, pommel
T = Vector((-0.21, 0.24, 1.84))
u = Vector((-0.50, -0.185, 1.03)).normalized()
xa = Vector((u.z, 0, -u.x)).normalized()
ya = u.cross(xa).normalized()
sm = Matrix((xa, ya, u)).transposed()
srot = sm.to_euler()
grot = (sm @ Matrix.Rotation(math.radians(45), 3, "Y")).to_euler()
trot = (sm @ Matrix.Rotation(math.pi, 3, "Y")).to_euler()
bc = T - u * 0.52
blade_pts = [(-0.085, 0.44), (0.085, 0.44), (0.075, -0.30), (0.0, -0.46), (-0.075, -0.30)]
prism("blade", blade_pts, 0.035, tuple(bc), SB, 0.012, 3, srot)
box("ridge", tuple(bc + ya * 0.022), (0.05, 0.015, 0.82), SD, 0.008, 2, srot)
for f in (-0.25, -0.09, 0.07, 0.23):
    box("rune_h", tuple(bc + u * f + ya * 0.032), (0.075, 0.015, 0.025), GL, 0.006, 2, srot)
    box("rune_v", tuple(bc + u * f + ya * 0.032), (0.025, 0.015, 0.065), GL, 0.006, 2, srot)
box("guard", tuple(T), (0.44, 0.08, 0.10), SD, 0.025, 3, srot)
for sg in (-1, 1):
    box("guard_cap", tuple(T + xa * sg * 0.22), (0.06, 0.095, 0.12), SB, 0.018, 3, srot)
    box("guard_pt", tuple(T + xa * sg * 0.25 - u * 0.03), (0.05, 0.07, 0.08), SB, 0.012, 2, srot)
box("g_gem_b", tuple(T + ya * 0.06), (0.10, 0.055, 0.10), GL, 0.015, 2, grot)
box("g_gem_f", tuple(T - ya * 0.065), (0.10, 0.055, 0.10), GL, 0.015, 2, grot)
cyl("grip", tuple(T + u * 0.18), 0.036, 0.28, L, 16, srot, 0.008, 2)
for gf in (0.08, 0.13, 0.18, 0.23, 0.28):
    cyl("grip_ring", tuple(T + u * gf), 0.041, 0.018, LD, 16, srot, 0.004, 1)
cyl("ferr_lo", tuple(T + u * 0.05), 0.042, 0.045, BR, 16, srot, 0.008, 2)
cyl("ferr_hi", tuple(T + u * 0.31), 0.042, 0.045, BR, 16, srot, 0.008, 2)
pc = T + u * 0.36
sph("pommel", tuple(pc), 0.075, S, 16, 12, (0.9, 1.0, 0.9), grot)
box("pom_gem", tuple(pc), (0.06, 0.11, 0.06), GL, 0.012, 2, grot)