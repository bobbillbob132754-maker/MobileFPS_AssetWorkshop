import math
import bmesh
from v14_lib import S, SB, SD, C, L, WD, GL, GLC
from v14_tools import subd_box, subd_loft, subd_sphere, subd_cyl, subd_cone, subd_plate, _finish

def shield_mesh(n, loc, m, w=0.37, h=0.94, bulge=0.06, thick=0.06, rot=(0, 0, 0), rows=10, cols=10, sub=1):
    bm = bmesh.new()
    grid = []
    for iz in range(rows + 1):
        t = iz / rows
        if t < 0.10:
            ww = w * (0.08 + 0.22 * (t / 0.10))
        elif t < 0.78:
            ww = w * (0.30 + 0.70 * ((t - 0.10) / 0.68))
        else:
            ww = w * (1.0 - 0.06 * ((t - 0.78) / 0.22))
        z = -h / 2 + h * t
        row = []
        for ix in range(cols + 1):
            fx = (ix / cols) * 2 - 1
            x = fx * ww
            y = -bulge * (1 - fx * fx)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(rows):
        for ix in range(cols):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True, solidify=thick)

for s in (-1, 1):
    subd_sphere("sh_j", (s * 0.355, 0.0, 1.57), 0.17, C, sc=(1.0, 1.05, 0.95), sub=1)
    subd_sphere("pd_shell", (s * 0.45, 0.0, 1.60), 0.21, S, sc=(1.08, 1.02, 0.74), cut_bottom=0.42, solidify=0.028, sub=1)
    subd_box("pd1", (s * 0.445, 0.0, 1.60), (0.36, 0.36, 0.10), S, bv=0.045, segs=4, rot=(0, -s * 0.30, 0), sub=1, panel=0.02, recess=0.004)
    subd_box("pd2", (s * 0.49, 0.0, 1.52), (0.33, 0.33, 0.095), S, bv=0.04, segs=4, rot=(0, -s * 0.44, 0), sub=1, panel=0.018, recess=0.004)
    subd_box("pd3", (s * 0.52, 0.0, 1.44), (0.30, 0.30, 0.085), SD, bv=0.035, segs=3, rot=(0, -s * 0.58, 0), sub=1)
    subd_box("pd_rim", (s * 0.43, 0.0, 1.70), (0.30, 0.15, 0.05), SB, bv=0.02, segs=3, rot=(0, -s * 0.28, 0), sub=1)
    subd_box("pd_em", (s * 0.45, -0.19, 1.62), (0.10, 0.03, 0.10), SD, bv=0.012, segs=2, rot=(0, 0.7854, s * -0.3), sub=0)
    subd_box("pd_em_in", (s * 0.45, -0.208, 1.62), (0.05, 0.02, 0.05), SB, bv=0.008, segs=2, rot=(0, 0.7854, s * -0.3), sub=0)
    subd_sphere("pd_riv1", (s * 0.33, -0.185, 1.60), 0.022, SB, seg=12, rings=8, sub=0)
    subd_sphere("pd_riv2", (s * 0.565, -0.185, 1.60), 0.022, SB, seg=12, rings=8, sub=0)

    ar = (0, -s * 0.15, 0)
    subd_loft("u_arm", [(1.22, 0.085, 0.095), (1.32, 0.092, 0.102), (1.42, 0.098, 0.108), (1.50, 0.09, 0.10)], (s * 0.475, 0.0, 0.0), L, sides=14, rot=ar, sub=1)
    subd_box("u_pl", (s * 0.475, 0.0, 1.40), (0.205, 0.225, 0.19), S, bv=0.04, segs=4, rot=ar, sub=1, panel=0.018, recess=0.004)
    subd_box("u_band", (s * 0.475, 0.0, 1.26), (0.185, 0.205, 0.05), SD, bv=0.018, segs=3, rot=ar, sub=1)

    subd_sphere("elbow", (s * 0.50, 0.0, 1.19), 0.105, C, sc=(1.0, 1.05, 1.0), sub=1)
    subd_box("elbow_cp", (s * 0.545, -0.035, 1.19), (0.10, 0.16, 0.11), SD, bv=0.025, segs=3, rot=ar, sub=1)
    subd_box("elbow_pt", (s * 0.58, -0.01, 1.19), (0.06, 0.10, 0.09), SB, bv=0.014, segs=2, rot=(0, 0.7854, 0), sub=0)

    fr = (0, -s * 0.06, 0)
    subd_loft("forearm", [(0.92, 0.09, 0.10), (1.00, 0.10, 0.11), (1.10, 0.108, 0.118), (1.18, 0.10, 0.11)], (s * 0.515, 0.0, 0.0), S, sides=16, rot=fr, sub=2)
    subd_box("f_cuff", (s * 0.512, 0.0, 1.155), (0.24, 0.26, 0.07), SD, bv=0.02, segs=3, rot=fr, sub=1)
    subd_box("f_cuff_low", (s * 0.515, 0.0, 0.925), (0.235, 0.255, 0.062), SD, bv=0.018, segs=3, rot=fr, sub=1)
    subd_box("f_pl", (s * 0.515, -0.146, 1.04), (0.185, 0.06, 0.215), SB, bv=0.028, segs=4, rot=fr, sub=1, panel=0.015, recess=0.004)
    subd_box("f_pl2", (s * 0.515, 0.146, 1.04), (0.16, 0.055, 0.20), S, bv=0.024, segs=3, rot=fr, sub=1)
    subd_box("f_riv", (s * 0.515, -0.18, 1.13), (0.04, 0.02, 0.04), SD, bv=0.006, segs=2, rot=(0, 0.7854, 0), sub=0)

    subd_box("hand", (s * 0.525, -0.005, 0.84), (0.17, 0.19, 0.17), L, bv=0.035, segs=4, rot=fr, sub=1)
    subd_box("knuckle", (s * 0.612, -0.005, 0.845), (0.052, 0.185, 0.12), S, bv=0.018, segs=3, rot=fr, sub=1)
    subd_box("thumb", (s * 0.448, -0.108, 0.85), (0.068, 0.088, 0.13), L, bv=0.022, segs=3, rot=(0, -s * 0.25, 0), sub=1)
    for i in range(4):
        fy = -0.08 + i * 0.054
        subd_box("finger", (s * 0.525, fy, 0.735), (0.15, 0.044, 0.102), L, bv=0.014, segs=2, rot=fr, sub=0)
        subd_box("fingertip", (s * 0.525, fy, 0.678), (0.13, 0.04, 0.045), S, bv=0.01, segs=2, rot=fr, sub=0)

YZ = 0.3142
SC = (0.67, -0.22, 1.04)
nx = math.sin(YZ)
ny = -math.cos(YZ)

def shp(d, z):
    return (SC[0] + nx * d, SC[1] + ny * d, z)

def shx(u, d, z):
    return (SC[0] + math.cos(YZ) * u + nx * d, SC[1] + math.sin(YZ) * u + ny * d, z)

shield_mesh("sh_rim", SC, SB, w=0.37, h=0.94, bulge=0.062, thick=0.08, rot=(0, 0, YZ), sub=1)
shield_mesh("sh_border", shp(0.035, 1.04), SD, w=0.33, h=0.84, bulge=0.056, thick=0.06, rot=(0, 0, YZ), sub=1)
shield_mesh("sh_wood", shp(0.055, 1.04), WD, w=0.285, h=0.74, bulge=0.05, thick=0.045, rot=(0, 0, YZ), sub=1)

for su in (-1, 1):
    subd_box("sh_plank_sd", shx(su * 0.095, 0.075, 1.04), (0.016, 0.012, 0.32), SD, bv=0, segs=1, rot=(0, 0, YZ), sub=0)

subd_box("sh_band_h", shx(0.0, 0.085, 1.00), (0.52, 0.03, 0.09), SD, bv=0.015, segs=3, rot=(0, 0, YZ), sub=1)
subd_box("sh_band_v", shx(0.0, 0.085, 1.04), (0.09, 0.03, 0.50), SD, bv=0.015, segs=3, rot=(0, 0, YZ), sub=1)
subd_cyl("sh_boss", shx(0.0, 0.115, 1.04), 0.115, 0.06, SB, sides=22, rot=(1.5708, 0, YZ), sub=1)
subd_box("sh_gem", shx(0.0, 0.15, 1.04), (0.10, 0.036, 0.10), GL, bv=0.012, segs=2, rot=(0, 0.7854, YZ), sub=1)
subd_box("sh_gem_c", shx(0.0, 0.172, 1.04), (0.055, 0.026, 0.055), GLC, bv=0.008, segs=2, rot=(0, 0.7854, YZ), sub=0)

for su in (-1, 1):
    subd_box("sh_riv_top", shx(su * 0.20, 0.085, 1.22), (0.032, 0.024, 0.032), SB, bv=0, segs=1, rot=(0, 0, YZ), sub=0)
    subd_box("sh_riv_bot", shx(su * 0.10, 0.085, 0.88), (0.03, 0.022, 0.03), SB, bv=0, segs=1, rot=(0, 0, YZ), sub=0)

subd_box("sh_strap", (0.55, -0.12, 1.01), (0.15, 0.17, 0.20), L, bv=0.025, segs=3, rot=(0, 0, YZ), sub=1)
