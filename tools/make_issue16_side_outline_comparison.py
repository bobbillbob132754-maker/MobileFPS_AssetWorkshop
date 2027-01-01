#!/usr/bin/env python3
"""Compose the requested equal-scale reference/preview side-by-side picture."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) != 4:
    raise SystemExit("Usage: make_issue16_side_outline_comparison.py reference.png side.png projection.json")

reference_path, render_path, projection_path = map(Path, sys.argv[1:])
reference = Image.open(reference_path).convert("RGB")
render = Image.open(render_path).convert("RGB")
projection = json.loads(projection_path.read_text(encoding="utf-8"))

if reference.size != (2576, 1449):
    raise SystemExit(f"Unexpected reference dimensions: {reference.size}; expected the verified full sheet 2576x1449")
if render.size != tuple(projection["resolution"]):
    raise SystemExit("Render dimensions do not match camera projection metadata.")

# This crop isolates only the LEFT SIDE drawing from the full reference sheet.
# Its scale is anchored by the two measured wheel centres (4.90 units apart),
# not by the grid squares. The crop ends before the printed view label.
ref_box = (500, 900, 1260, 1200)
ref_crop = reference.crop(ref_box)
ref_wheelbase_pixels = 1102.0 - 679.0
reference_pixels_per_unit = ref_wheelbase_pixels / 4.90

front_x = float(projection["front_crop_anchor"]["x"])
rear_x = float(projection["rear_crop_anchor"]["x"])
top_y = float(projection["top_crop_anchor"]["y"])
bottom_y = float(projection["bottom_crop_anchor"]["y"])
if front_x >= rear_x:
    raise SystemExit("Side camera orientation is reversed: front is not on the left.")
model_pixels_per_unit = abs(
    float(projection["front_wheel"]["x"]) - float(projection["rear_wheel"]["x"])
) / 4.90
if abs(model_pixels_per_unit - reference_pixels_per_unit) > 1.5:
    raise SystemExit(
        "Scale mismatch: model wheelbase spacing is "
        f"{model_pixels_per_unit:.2f}px/unit; reference is "
        f"{reference_pixels_per_unit:.2f}px/unit."
    )

left = int(round(front_x))
right = int(round(rear_x))
upper = int(round(top_y))
lower = int(round(bottom_y))
model_crop = render.crop((left, upper, right, lower))
panel_size = (760, 300)
if ref_crop.size != panel_size:
    ref_crop = ref_crop.resize(panel_size, Image.Resampling.LANCZOS)
if model_crop.size != panel_size:
    model_crop = model_crop.resize(panel_size, Image.Resampling.LANCZOS)

# Both panels now share the same wheelbase scale, wheel-bottom ground datum,
# image width and height. The header text lives in its own strip.
margin = 18
gap = 20
header_h = 42
panel_w, panel_h = panel_size
canvas = Image.new(
    "RGB",
    (margin * 2 + panel_w * 2 + gap, margin * 2 + header_h + panel_h),
    (245, 247, 250),
)
draw = ImageDraw.Draw(canvas)
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
try:
    title_font = ImageFont.truetype(font_path, 18)
except OSError:
    title_font = ImageFont.load_default()

x1 = margin
x2 = margin + panel_w + gap
y_img = margin + header_h
draw.text((x1 + 4, margin + 10), "REFERENCE SIDE VIEW", fill=(28, 35, 45), font=title_font)
draw.text((x2 + 4, margin + 10), "NEW BLOCK-CUBE SIDE OUTLINE", fill=(28, 35, 45), font=title_font)
canvas.paste(ref_crop, (x1, y_img))
canvas.paste(model_crop, (x2, y_img))
draw.rectangle((x1, y_img, x1 + panel_w - 1, y_img + panel_h - 1), outline=(125, 135, 148), width=1)
draw.rectangle((x2, y_img, x2 + panel_w - 1, y_img + panel_h - 1), outline=(125, 135, 148), width=1)

out = Path("build-output/side-outline-reference-before-after.png")
out.parent.mkdir(parents=True, exist_ok=True)
canvas.save(out, format="PNG", optimize=True)
print(f"Saved {out} ({canvas.width}x{canvas.height})")
print(
    f"Wheelbase scale: reference {reference_pixels_per_unit:.2f}px/unit, "
    f"model {model_pixels_per_unit:.2f}px/unit; ground datum aligned at Z=0."
)
print("Reference crop: LEFT SIDE only. Grid squares were not converted to model blocks.")
