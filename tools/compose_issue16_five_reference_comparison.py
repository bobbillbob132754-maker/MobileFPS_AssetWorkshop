#!/usr/bin/env python3
"""Compose all five uploaded Issue 16 shape references beside matching model views."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path("build-output")
REFS = {
    "LEFT SIDE": ("car_left.png", "side"),
    "RIGHT SIDE": ("car_right.png", "opposite-side"),
    "FRONT": ("car_front.png", "front"),
    "REAR": ("car_rear.png", "rear"),
    "TOP": ("car_top.png", "top"),
}
OUT = Path("comparisons/issue16-five-view-shape-reference-comparison.png")
orientation = json.loads((ROOT / "camera_orientation.json").read_text())
by_name = {row["name"]: row for row in orientation}
top_meta = by_name.get("top")
if not top_meta or not top_meta.get("verified_nose_below_wing"):
    raise SystemExit("TOP model orientation check did not pass.")

def font(size, bold=False):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)

def fit(image, size):
    return ImageOps.contain(image.convert("RGB"), size, Image.Resampling.LANCZOS)

def model_view(name):
    image = Image.open(ROOT / (name + ".png")).convert("RGB")
    if image.size != (1280, 922):
        raise SystemExit(f"{name}: expected 1280x922, got {image.size}")
    meta = by_name.get(name)
    if not meta or "content_crop" not in meta:
        raise SystemExit(f"{name}: missing camera crop metadata")
    x0, y0, x1, y1 = [int(v) for v in meta["content_crop"]]
    image = image.crop((x0, y0, x1, y1))
    if name == "top":
        # Reference top is rotated 90° CCW; model stays native unless its
        # recorded camera test requires a 180° comparison correction.
        if int(top_meta.get("comparison_rotation_degrees", 0)) == 180:
            image = image.transpose(Image.Transpose.ROTATE_180)
    return image

W = 2160
M = 56
G = 32
PAIR_W = (W - 2 * M - G) // 2
HEADER = 116
TITLE_H = 52
PANEL_H = 560
ROW_GAP = 34
FOOTER = 105
TOTAL_H = HEADER + 5 * (TITLE_H + PANEL_H + ROW_GAP) + FOOTER
canvas = Image.new("RGB", (W, TOTAL_H), (246, 248, 251))
draw = ImageDraw.Draw(canvas)
draw.rectangle((0, 0, W, HEADER), fill=(22, 31, 45))
draw.text((M, 18), "ISSUE 16 — FIVE-VIEW SHAPE COMPARISON", font=font(38, True), fill=(255, 255, 255))
draw.text((M, 72), "Uploaded views used for shape only • roof antennas and blue hexagons omitted • no colour sampling", font=font(21), fill=(225, 232, 240))

def panel(image, x, y, title):
    draw.rectangle((x, y, x + PAIR_W - 1, y + PANEL_H - 1), fill=(255, 255, 255), outline=(112, 125, 142), width=2)
    draw.rectangle((x, y, x + PAIR_W - 1, y + 46), fill=(220, 228, 237))
    draw.text((x + 14, y + 10), title, font=font(21, True), fill=(25, 36, 50))
    fitted = fit(image, (PAIR_W - 24, PANEL_H - 64))
    canvas.paste(fitted, (x + (PAIR_W - fitted.width) // 2, y + 50 + (PANEL_H - 58 - fitted.height) // 2))

y = HEADER
for label, (ref_name, model_name) in REFS.items():
    draw.rectangle((M, y, W - M, y + TITLE_H), fill=(230, 235, 242))
    draw.text((M + 14, y + 10), label, font=font(26, True), fill=(24, 35, 49))
    y += TITLE_H + 8
    ref = Image.open(ref_name).convert("RGB")
    if label == "TOP":
        ref = ref.transpose(Image.Transpose.ROTATE_90)
    panel(ref, M, y, "USER REFERENCE — " + ref_name)
    panel(model_view(model_name), M + PAIR_W + G, y, "VOXEL MODEL — " + model_name.upper())
    y += PANEL_H + ROW_GAP

summary = json.loads((ROOT / "state_summary.json").read_text())
overall = summary.get("overall", {})
draw = ImageDraw.Draw(canvas)
draw.text((M, y - 2), (
    f"Grid {summary.get('grid_edge_units', 0):.2f} • wheel Ø {summary.get('wheel_diameter_units', 0):.2f} • "
    f"wheelbase {summary.get('wheelbase_units', 0):.2f} • "
    f"length {overall.get('length_y', 0):.2f} • width {overall.get('width_x', 0):.2f} • "
    f"height {overall.get('height_z', 0):.2f}"
), font=font(20), fill=(45, 58, 75))
OUT.parent.mkdir(parents=True, exist_ok=True)
canvas.save(OUT, format="PNG", optimize=True)
print(f"COMPARISON_SAVED={OUT} SIZE={canvas.width}x{canvas.height} BYTES={OUT.stat().st_size}")
print("Five reference/model pairs saved. TOP reference rotated 90 degrees CCW; model TOP orientation checked.")
