#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import json

root=Path("build-output")
reference=Image.open("reference-source/reference/car_shape_sheet_fixed (1).png").convert("RGB")
if reference.size!=(2576,1449):
    raise SystemExit("Reference image is not the verified 2576x1449 sheet.")
orientation=json.loads((root/"camera_orientation.json").read_text())
by_name={r["name"]:r for r in orientation}
top=by_name.get("top")
if not top or not top.get("verified_nose_below_wing"):
    raise SystemExit("TOP nose-down orientation check is missing.")
rotation=int(top.get("comparison_rotation_degrees",0))
if rotation not in (0,180):
    raise SystemExit("TOP orientation is not 0 or 180 degrees.")

def font(size,bold=False):
    path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path,size)

def fit(image,size):
    return ImageOps.contain(image.convert("RGB"),size,Image.Resampling.LANCZOS)

ref_crops={
    "side":reference.crop((500,900,1280,1195)),
    "front":reference.crop((55,900,455,1195)),
    "rear":reference.crop((2110,900,2565,1195)),
    "top":reference.crop((870,250,1700,650)).transpose(Image.Transpose.ROTATE_90),
}
views=[
    ("SIDE — SIDE PROFILE + PIXEL COLOURS","LEFT SIDE REFERENCE","side"),
    ("FRONT — FRONT PIXEL COLOURS","FRONT REFERENCE","front"),
    ("REAR — REAR PIXEL COLOURS","REAR REFERENCE","rear"),
    ("TOP — TOP DEPTH + PIXEL COLOURS","TOP REFERENCE — 90 DEG CCW","top"),
]

W=2160
M=60
G=32
pair_w=(W-2*M-G)//2
header_h=112
full_title_h=58
full_w=2040
full_h=round(reference.height*full_w/reference.width)
title_h=56
panel_h=670
row_gap=64
total_h=header_h+full_title_h+full_h+30+4*(title_h+panel_h+row_gap)+(title_h+panel_h+30)+80
canvas=Image.new("RGB",(W,total_h),(245,247,250))
draw=ImageDraw.Draw(canvas)
draw.rectangle((0,0,W,header_h),fill=(22,31,45))
draw.text((M,18),"ISSUE 16 — REFERENCE PIXEL / DEPTH MAP",font=font(38,True),fill=(255,255,255))
draw.text((M,70),"Flat unlit colours • side profile sets height • top view sets changing depth",font=font(21),fill=(225,232,240))
y=header_h
draw.rectangle((M,y,W-M,y+full_title_h),fill=(228,234,242))
draw.text((M+16,y+12),"FULL SHAPE REFERENCE — UNCROPPED",font=font(27,True),fill=(25,36,50))
y+=full_title_h
canvas.paste(reference.resize((full_w,full_h),Image.Resampling.LANCZOS),((W-full_w)//2,y))
y+=full_h+30

def panel(image,box,title):
    x,yy,w,h=box
    d=ImageDraw.Draw(canvas)
    d.rectangle((x,yy,x+w-1,yy+h-1),fill=(255,255,255),outline=(110,123,140),width=2)
    d.rectangle((x,yy,x+w-1,yy+title_h),fill=(215,224,234))
    d.text((x+14,yy+12),title,font=font(21,True),fill=(25,36,50))
    fitted=fit(image,(w-24,h-title_h-20))
    canvas.paste(fitted,(x+(w-fitted.width)//2,yy+title_h+(h-title_h-fitted.height)//2))

def model_image(name):
    image=Image.open(root/f"{name}.png").convert("RGB")
    meta=by_name.get(name)
    if name!="angled" and meta and "content_crop" in meta:
        x0,y0,x1,y1=[int(v) for v in meta["content_crop"]]
        image=image.crop((x0,y0,x1,y1))
    if name=="top" and rotation==180:
        image=image.transpose(Image.Transpose.ROTATE_180)
    return image

for section,ref_title,name in views:
    draw=ImageDraw.Draw(canvas)
    draw.rectangle((M,y,W-M,y+title_h),fill=(228,234,242))
    draw.text((M+16,y+11),section,font=font(24,True),fill=(25,36,50))
    y+=title_h+8
    panel(ref_crops[name],(M,y,pair_w,panel_h),ref_title)
    panel(model_image(name),(M+pair_w+G,y,pair_w,panel_h),"MODEL — REFERENCE PIXEL CUBES")
    y+=panel_h+row_gap

draw=ImageDraw.Draw(canvas)
draw.rectangle((M,y,W-M,y+title_h),fill=(228,234,242))
draw.text((M+16,y+11),"ANGLED VIEW — CONTEXT ONLY; NO MATCHING ANGLED VIEW IN THE SHEET",font=font(23,True),fill=(25,36,50))
y+=title_h+8
panel(reference,(M,y,pair_w,panel_h),"FULL REFERENCE SHEET — NO ANGLED VIEW")
panel(model_image("angled"),(M+pair_w+G,y,pair_w,panel_h),"MODEL — ANGLED, FLAT / UNLIT")
y+=panel_h+18

summary=json.loads((root/"state_summary.json").read_text())
footer=("Grid %.2f • wheel diameter %.2f • wheelbase %.2f • sampled faces %d" % (
    summary.get("grid_edge_units",0.10),
    summary.get("wheel_diameter_units",1.35),
    summary.get("wheelbase_units",4.90),
    sum(summary.get("sampled_voxel_faces_by_view",{}).values())))
draw.text((M,y),footer,font=font(19),fill=(45,58,75))
out=Path("comparisons/issue16-reference-pixel-colour-depth-map-five-view.png")
out.parent.mkdir(parents=True,exist_ok=True)
canvas.save(out,format="PNG",optimize=True)
print("COMPARISON_SAVED",out,canvas.size,out.stat().st_size)
print("STATE_SUMMARY_BYTES",(root/"state_summary.json").stat().st_size)
