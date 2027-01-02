from v14_lib import S, SB, SD, C, L, LD, BR
from v14_tools import subd_box, subd_loft, subd_sphere, subd_cyl, subd_cone, subd_plate

for s in (-1, 1):
    x = s * 0.20
    subd_loft("thigh", [(0.68, 0.12, 0.13), (0.80, 0.13, 0.14), (0.94, 0.135, 0.145), (1.02, 0.125, 0.135)], (x, 0.01, 0.0), C, sides=14, sub=1)
    subd_box("thigh_pl", (s * 0.35, 0.01, 0.88), (0.06, 0.245, 0.285), S, bv=0.028, segs=3, sub=1, panel=0.015, recess=0.004)
    subd_box("thigh_pl_f", (x, -0.15, 0.90), (0.205, 0.055, 0.225), S, bv=0.028, segs=3, sub=1)

    subd_sphere("knee", (x, -0.078, 0.66), 0.14, S, sc=(1.0, 0.95, 1.0), sub=1)
    subd_box("knee_pl", (x, -0.175, 0.67), (0.175, 0.072, 0.165), SB, bv=0.028, segs=3, sub=1)
    subd_box("knee_pt", (x, -0.13, 0.78), (0.10, 0.055, 0.10), S, bv=0.015, segs=2, rot=(0, 0.7854, 0), sub=0)

    subd_loft("greave", [(0.30, 0.12, 0.125), (0.40, 0.13, 0.14), (0.52, 0.135, 0.145), (0.60, 0.125, 0.135)], (x, -0.005, 0.0), S, sides=16, sub=2)
    subd_box("shin_rd", (x, -0.14, 0.44), (0.078, 0.052, 0.285), SB, bv=0.018, segs=3, sub=1)
    subd_box("greave_sd", (s * 0.34, -0.005, 0.44), (0.048, 0.185, 0.265), SD, bv=0.016, segs=2, sub=1)

    subd_loft("boot", [(0.03, 0.135, 0.195), (0.10, 0.14, 0.205), (0.18, 0.13, 0.195), (0.26, 0.12, 0.165)], (x, -0.055, 0.0), L, sides=14, sub=1)
    subd_box("sole", (x, -0.06, 0.025), (0.285, 0.41, 0.052), LD, bv=0.018, segs=2, sub=1)
    subd_box("heel", (x, 0.148, 0.09), (0.175, 0.125, 0.105), LD, bv=0.022, segs=3, sub=1)
    subd_box("toe", (x, -0.235, 0.115), (0.265, 0.175, 0.155), S, bv=0.038, segs=4, sub=1, panel=0.015, recess=0.003)
    subd_box("toe_pl", (x, -0.215, 0.198), (0.205, 0.115, 0.048), SB, bv=0.016, segs=3, sub=1)
    subd_box("cuff", (x, 0.0, 0.278), (0.275, 0.285, 0.102), L, bv=0.032, segs=3, sub=1)
    subd_box("cuff_pl", (x, -0.148, 0.288), (0.185, 0.062, 0.102), S, bv=0.02, segs=3, sub=1)
    subd_box("cuff_bk", (s * 0.138, -0.138, 0.288), (0.056, 0.062, 0.078), BR, bv=0.012, segs=2, sub=0)
