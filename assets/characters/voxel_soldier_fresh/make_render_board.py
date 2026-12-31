#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
folder=Path(sys.argv[1])
names=["voxel_front","voxel_side","voxel_back","voxel_top","voxel_front_corner","voxel_back_corner"]
board=Image.new("RGB",(1800,2200),(238,241,244)); d=ImageDraw.Draw(board)
try: font=ImageFont.truetype("DejaVuSans-Bold.ttf",34)
except OSError: font=ImageFont.load_default()
d.text((40,24),"SOLID VOXEL SURFACE — BLENDER RENDERS",fill=(25,32,40),font=font)
positions=[(35,90),(930,90),(35,790),(930,790),(35,1490),(930,1490)]
for name,(x,y) in zip(names,positions):
    p=folder/(name+".png")
    if not p.exists(): raise SystemExit("Missing Blender render: "+str(p))
    im=Image.open(p).convert("RGB"); im.thumbnail((830,620),Image.Resampling.LANCZOS)
    d.text((x+8,y+4),name.replace("voxel_","").replace("_"," ").upper(),fill=(25,32,40),font=font)
    board.paste(im,(x+(830-im.width)//2,y+55+(620-im.height)//2))
board.save(folder/"soldier_voxel_views.png",optimize=True)
print("SAVED",folder/"soldier_voxel_views.png")
