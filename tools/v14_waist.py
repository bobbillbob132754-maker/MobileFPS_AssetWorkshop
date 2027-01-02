import bmesh
from v14_lib import S, SB, SD, C, TC, TN, L, LD, BR
from v14_tools import subd_box, subd_loft, subd_sphere, subd_cyl, _finish

def plate_poly(n, pts, thick, loc, m, sub=1, smooth=True):
    bm = bmesh.new()
    k = len(pts)
    fv = [bm.verts.new((x, -thick / 2.0, z)) for x, z in pts]
    bv = [bm.verts.new((x, thick / 2.0, z)) for x, z in pts]
    bm.faces.new(tuple(reversed(fv)))
    bm.faces.new(tuple(bv))
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((fv[i], fv[j], bv[j], bv[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, (0, 0, 0), m, sub=sub, smooth=smooth)

subd_loft("pelvis", [(1.00, 0.215, 0.155), (1.08, 0.245, 0.168), (1.16, 0.255, 0.175)], (0, 0.01, 0.0), C, sides=16, sub=1)
subd_loft("belt", [(1.115, 0.258, 0.178), (1.16, 0.272, 0.192), (1.21, 0.254, 0.174)], (0, 0.0, 0.0), L, sides=16, sub=1)

subd_cyl("buckle", (0, -0.212, 1.165), 0.098, 0.06, SB, sides=20, rot=(1.5708, 0, 0), sub=1)
subd_box("buckle_dia", (0, -0.226, 1.165), (0.085, 0.045, 0.085), SD, bv=0.012, segs=2, rot=(0, 0.7854, 0), sub=0)
subd_box("buckle_dia_in", (0, -0.246, 1.165), (0.045, 0.025, 0.045), SB, bv=0.008, segs=2, rot=(0, 0.7854, 0), sub=0)

for s in (-1, 1):
    subd_box("pouch", (s * 0.24, -0.14, 1.05), (0.15, 0.108, 0.175), L, bv=0.028, segs=3, sub=1)
    subd_box("pouch_fl", (s * 0.24, -0.202, 1.10), (0.155, 0.03, 0.08), LD, bv=0.015, segs=2, sub=0)
    subd_box("pouch_bk", (s * 0.24, -0.22, 1.095), (0.038, 0.02, 0.038), BR, bv=0.008, segs=2, sub=0)
    plate_poly("tasset_f", [(s * 0.10, 0.12), (s * 0.285, 0.07), (s * 0.275, -0.135), (s * 0.19, -0.205), (s * 0.09, -0.175)], 0.06, (0, -0.17, 0.955), S, sub=1)
    subd_box("tasset_s", (s * 0.32, -0.02, 0.95), (0.06, 0.24, 0.24), S, bv=0.03, segs=3, sub=1)
    subd_box("tasset_low", (s * 0.235, -0.175, 0.84), (0.135, 0.052, 0.105), S, bv=0.02, segs=3, rot=(0, s * 0.2, 0), sub=1)
    subd_box("tasset_rim", (s * 0.19, -0.208, 0.85), (0.16, 0.025, 0.04), SB, bv=0.01, segs=2, sub=0)

tab_pts = [(-0.19, 0.26), (0.19, 0.26), (0.19, -0.12), (0.11, -0.28), (0.0, -0.36), (-0.11, -0.28), (-0.19, -0.12)]
trim_pts = [(-0.205, 0.26), (0.205, 0.26), (0.208, -0.13), (0.117, -0.30), (0.0, -0.39), (-0.117, -0.30), (-0.208, -0.13)]
plate_poly("tab_trim", trim_pts, 0.042, (0, -0.19, 0.87), TN, sub=1)
plate_poly("tabard", tab_pts, 0.055, (0, -0.205, 0.87), TC, sub=1)
subd_box("tab_fold", (0, -0.238, 0.85), (0.022, 0.025, 0.50), SD, bv=0.005, segs=2, sub=0)
subd_box("tab_slitL", (0.10, -0.226, 0.68), (0.014, 0.018, 0.26), SD, bv=0, segs=1, sub=0)
subd_box("tab_slitR", (-0.10, -0.226, 0.68), (0.014, 0.018, 0.26), SD, bv=0, segs=1, sub=0)
subd_box("tab_top", (0, -0.215, 1.12), (0.26, 0.05, 0.055), TN, bv=0.012, segs=2, sub=0)
