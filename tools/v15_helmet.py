import math
from v15_lib import S, SB, SD, C, L, BR, BK, GL, GLC
from v15_tools import crisp, crisp_prism, soft_loft, dome_shell, smooth_cyl, sphere

smooth_cyl("neck", (0, 0.01, 1.81), 0.115, 0.16, C, sides=20, rot=(0, 0, 0), sub=1)

soft_loft("helm_dome", [
    (1.88, 0.175, 0.185),
    (1.95, 0.205, 0.215),
    (2.03, 0.215, 0.225),
    (2.10, 0.20, 0.21),
    (2.16, 0.155, 0.165),
    (2.195, 0.085, 0.095),
], (0, 0.02, 0.0), S, sides=24, rot=(0, 0, 0), sub=2)

crest_pts = [(-0.24, 0.01), (-0.12, 0.11), (0.0, 0.145), (0.12, 0.11), (0.24, 0.01), (0.22, -0.04), (-0.22, -0.04)]
crisp_prism("helm_crest", crest_pts, 0.075, (0, 0.02, 2.085), SB, bv=0.022, segs=4, rot=(0, 0, 1.5708))
crisp("crest_dia", (0, -0.195, 2.115), (0.07, 0.03, 0.07), SB, bv=0.012, segs=3, rot=(0, 0.7854, 0))

face_pts = [(-0.15, 2.05), (0.15, 2.05), (0.16, 1.93), (0.12, 1.83), (0.0, 1.795), (-0.12, 1.83), (-0.16, 1.93)]
crisp_prism("helm_face", face_pts, 0.11, (0, -0.18, 0.0), S, bv=0.03, segs=4)

brow_pts = [(-0.185, 2.10), (0.0, 2.135), (0.185, 2.10), (0.172, 2.035), (0.0, 2.065), (-0.172, 2.035)]
crisp_prism("helm_brow", brow_pts, 0.09, (0, -0.215, 0.0), SB, bv=0.022, segs=4)
crisp("brow_dia", (0, -0.262, 2.085), (0.06, 0.03, 0.06), SB, bv=0.012, segs=2, rot=(0, 0.7854, 0))
crisp("helm_nasal", (0, -0.255, 2.02), (0.04, 0.055, 0.14), S, bv=0.014, segs=3)

crisp("visor_h", (0, -0.24, 1.99), (0.235, 0.048, 0.05), BK, bv=0.008, segs=2)
crisp("visor_v", (0, -0.244, 1.92), (0.04, 0.042, 0.115), BK, bv=0.008, segs=2)

for s in (-1, 1):
    crisp("eye_glow", (s * 0.067, -0.266, 1.995), (0.07, 0.022, 0.026), GLC, bv=0.006, segs=2, rot=(0, -s * 0.26, 0))
    crisp("eye_core", (s * 0.067, -0.281, 1.995), (0.04, 0.014, 0.015), GL, bv=0.004, segs=1, rot=(0, -s * 0.26, 0))

crisp("helm_chin", (0, -0.195, 1.81), (0.22, 0.09, 0.105), S, bv=0.03, segs=3)
crisp("chin_slit", (0, -0.243, 1.825), (0.105, 0.02, 0.018), BK, bv=0, segs=1)

for s in (-1, 1):
    crisp("cheek", (s * 0.155, -0.13, 1.88), (0.09, 0.19, 0.21), S, bv=0.035, segs=4, rot=(0, s * 0.05, s * 0.09))
    crisp("cheek_low", (s * 0.125, -0.175, 1.81), (0.08, 0.09, 0.09), S, bv=0.025, segs=3, rot=(0, s * 0.2, 0))
    smooth_cyl("ear_disc", (s * 0.225, 0.0, 1.965), 0.09, 0.07, SD, sides=22, rot=(0, 1.5708, 0), sub=1)
    smooth_cyl("ear_in", (s * 0.262, 0.0, 1.965), 0.05, 0.03, SB, sides=18, rot=(0, 1.5708, 0), sub=1)
    smooth_cyl("ear_bolt", (s * 0.282, 0.0, 1.965), 0.022, 0.022, BR, sides=14, rot=(0, 1.5708, 0), sub=0)

crisp("helm_back", (0, 0.195, 1.87), (0.30, 0.10, 0.20), SD, bv=0.03, segs=3)
crisp("helm_back_low", (0, 0.215, 1.785), (0.27, 0.09, 0.11), SD, bv=0.025, segs=3, rot=(-0.35, 0, 0))
crisp("neck_pl", (0, -0.14, 1.795), (0.29, 0.075, 0.10), SD, bv=0.022, segs=3)
