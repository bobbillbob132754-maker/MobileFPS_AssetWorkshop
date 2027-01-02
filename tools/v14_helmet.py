import math
from v14_lib import S, SB, SD, C, L, BR, BK, GL, GLC
from v14_tools import subd_box, subd_loft, subd_sphere, subd_cyl, subd_cone, subd_plate

subd_cyl("neck", (0, 0.01, 1.81), 0.115, 0.16, C, sides=20, rot=(0, 0, 0), sub=1)

subd_loft("helm_dome", [
    (1.88, 0.175, 0.185),
    (1.95, 0.205, 0.215),
    (2.03, 0.215, 0.225),
    (2.10, 0.20, 0.21),
    (2.16, 0.155, 0.165),
    (2.195, 0.085, 0.095),
], (0, 0.02, 0.0), S, sides=20, rot=(0, 0, 0), sub=2)

subd_box("helm_crest", (0, 0.03, 2.15), (0.07, 0.38, 0.07), SB, bv=0.028, segs=3, rot=(0.16, 0, 0), sub=1)
subd_box("crest_front", (0, -0.135, 2.10), (0.068, 0.20, 0.065), SB, bv=0.024, segs=3, rot=(0.55, 0, 0), sub=1)
subd_box("crest_ornament", (0, -0.228, 2.085), (0.068, 0.042, 0.068), SB, bv=0.016, segs=2, rot=(0, 0.7854, 0), sub=1)
for s in (-1, 1):
    subd_box("crest_side", (s * 0.055, 0.02, 2.135), (0.045, 0.28, 0.055), SB, bv=0.018, segs=2, rot=(0.12, 0, 0), sub=1)

subd_box("helm_face", (0, -0.185, 1.925), (0.285, 0.11, 0.245), S, bv=0.045, segs=3, rot=(0, 0, 0), sub=1)

subd_box("helm_brow", (0, -0.222, 2.052), (0.34, 0.095, 0.085), SB, bv=0.035, segs=3, rot=(0, 0, 0), sub=1)
for s in (-1, 1):
    subd_box("brow_wing", (s * 0.14, -0.212, 2.028), (0.12, 0.08, 0.065), SB, bv=0.025, segs=2, rot=(0, s * 0.22, 0), sub=1)
    subd_box("brow_riv", (s * 0.115, -0.265, 2.04), (0.026, 0.022, 0.026), SD, bv=0.008, segs=2, rot=(0, 0.7854, 0), sub=0)
subd_box("helm_nasal", (0, -0.258, 1.995), (0.042, 0.055, 0.155), S, bv=0.015, segs=3, rot=(0, 0, 0), sub=1)

subd_box("visor_h", (0, -0.245, 1.985), (0.235, 0.04, 0.055), BK, bv=0.008, segs=2, rot=(0, 0, 0), sub=0)
subd_box("visor_v", (0, -0.25, 1.915), (0.042, 0.04, 0.115), BK, bv=0.008, segs=2, rot=(0, 0, 0), sub=0)

for s in (-1, 1):
    subd_box("eye_glow", (s * 0.068, -0.268, 1.992), (0.072, 0.022, 0.026), GLC, bv=0.006, segs=2, rot=(0, -s * 0.22, 0), sub=0)
    subd_box("eye_core", (s * 0.068, -0.278, 1.992), (0.042, 0.016, 0.016), GL, bv=0.004, segs=1, rot=(0, -s * 0.22, 0), sub=0)

subd_box("helm_chin", (0, -0.195, 1.81), (0.22, 0.09, 0.105), S, bv=0.03, segs=3, rot=(0, 0, 0), sub=1)
subd_box("chin_slit", (0, -0.243, 1.825), (0.105, 0.02, 0.018), BK, bv=0, segs=1, rot=(0, 0, 0), sub=0)
for s in (-1, 1):
    subd_box("cheek", (s * 0.155, -0.13, 1.88), (0.09, 0.19, 0.21), S, bv=0.035, segs=3, rot=(0, s * 0.05, s * 0.09), sub=1)
    subd_box("cheek_low", (s * 0.125, -0.175, 1.81), (0.08, 0.09, 0.09), S, bv=0.025, segs=3, rot=(0, s * 0.2, 0), sub=1)
    subd_cyl("ear_disc", (s * 0.225, 0.0, 1.965), 0.09, 0.07, SD, sides=22, rot=(0, 1.5708, 0), sub=1)
    subd_cyl("ear_in", (s * 0.262, 0.0, 1.965), 0.05, 0.03, SB, sides=18, rot=(0, 1.5708, 0), sub=1)
    subd_cyl("ear_bolt", (s * 0.282, 0.0, 1.965), 0.022, 0.022, BR, sides=14, rot=(0, 1.5708, 0), sub=0)

subd_box("helm_back", (0, 0.195, 1.87), (0.30, 0.10, 0.20), SD, bv=0.03, segs=3, rot=(0, 0, 0), sub=1)
subd_box("helm_back_low", (0, 0.215, 1.785), (0.27, 0.09, 0.11), SD, bv=0.025, segs=3, rot=(-0.35, 0, 0), sub=1)
subd_box("neck_pl", (0, -0.14, 1.795), (0.29, 0.075, 0.10), SD, bv=0.022, segs=3, rot=(0, 0, 0), sub=1)
