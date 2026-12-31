from PIL import Image
from pathlib import Path
src=Image.open("reference/REFERENCE_01_FIVE_VIEW.jpg").convert("RGB")
w,h=src.size
out=Path("web-viewer/captures")
out.mkdir(parents=True,exist_ok=True)
# Crops were measured on the displayed 1648x928 reference sheet.
# Convert those display coordinates to the file's actual 2688x1512 pixels.
sx,sy=w/1648,h/928
crops={
 "reference-side.png":(135,585,310,710),
 "reference-front.png":(175,175,340,335),
 "reference-top.png":(970,175,1170,365),
}
for name,box in crops.items():
 x0,y0,x1,y1=box
 native=tuple(round(v*scale) for v,scale in zip(box,(sx,sy,sx,sy)))
 native=(max(0,native[0]),max(0,native[1]),min(w,native[2]),min(h,native[3]))
 src.crop(native).save(out/name,optimize=True)
 print(name,native)
print("reference dimensions",src.size)
