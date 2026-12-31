from PIL import Image
from pathlib import Path
src=Image.open("reference/REFERENCE_01_FIVE_VIEW.jpg").convert("RGB")
w,h=src.size
out=Path("web-viewer/captures")
out.mkdir(parents=True,exist_ok=True)
# Tight context crops around the hood scoop in the registered panels.
crops={
 "reference-side.png":(135,585,310,735),
 "reference-front.png":(145,145,365,330),
 "reference-top.png":(960,140,1255,405),
}
for name,box in crops.items():
 x0,y0,x1,y1=box
 box=(max(0,x0),max(0,y0),min(w,x1),min(h,y1))
 src.crop(box).save(out/name,optimize=True)
print({"size":src.size,"crops":crops})
