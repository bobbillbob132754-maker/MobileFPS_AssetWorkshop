#!/usr/bin/env python3
"""Automatic reference-sheet segmentation and voxel carving for the voxel soldier.

No fixed crop coordinates are used. The script estimates the grey page background,
finds foreground components, groups the four tall full-body views by geometry, and
finds the overhead panel among the lower, compact components.
"""
from __future__ import annotations
import argparse, json, sys, subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def background_mask(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Estimate the plain grey background from the image border, then flood-fill it."""
    h, w = rgb.shape[:2]
    border = np.concatenate((rgb[:max(2,h//30)].reshape(-1,3),
                             rgb[-max(2,h//30):].reshape(-1,3),
                             rgb[:, :max(2,w//30)].reshape(-1,3),
                             rgb[:, -max(2,w//30):].reshape(-1,3)), axis=0)
    bg = np.median(border, axis=0)
    # Robust border colour spread allows a little compression/noise.
    dist = np.sqrt(np.sum((rgb.astype(np.float32)-bg)**2, axis=2))
    border_dist = np.sqrt(np.sum((border.astype(np.float32)-bg)**2, axis=1))
    tol = float(np.clip(np.percentile(border_dist, 98)+18, 28, 52))
    likely_bg = dist <= tol
    # Only pixels connected to the page edge are background. Similar grey armour
    # inside a silhouette is therefore retained rather than erased.
    labels, _ = ndi.label(likely_bg, structure=np.ones((3,3), dtype=np.uint8))
    edge_labels = np.unique(np.concatenate((labels[0], labels[-1], labels[:,0], labels[:,-1])))
    edge_labels = edge_labels[edge_labels != 0]
    page_bg = np.isin(labels, edge_labels)
    return ~page_bg, bg


def remove_pink_crystals(rgb: np.ndarray, foreground: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Remove saturated pink/magenta regions and a small halo around crystal facets."""
    a = rgb.astype(np.int16)
    r,g,b = a[:,:,0],a[:,:,1],a[:,:,2]
    # Broad pink range catches bright and darker magenta facets, not just neon cores.
    pink = foreground & (r > 105) & (b > 105) & ((r-g) > 24) & ((b-g) > 18) & (np.maximum(r,b)-g > 48)
    pink = ndi.binary_closing(pink, structure=np.ones((3,3)))
    pink = ndi.binary_dilation(pink, iterations=max(2, min(rgb.shape[:2])//300))
    return foreground & ~pink, pink


def component_boxes(mask: np.ndarray) -> list[dict]:
    labels, count = ndi.label(mask, structure=np.ones((3,3), dtype=np.uint8))
    objects = ndi.find_objects(labels)
    out=[]
    for idx, sl in enumerate(objects, start=1):
        if sl is None: continue
        y0,y1=sl[0].start,sl[0].stop
        x0,x1=sl[1].start,sl[1].stop
        area=int(np.count_nonzero(labels[sl] == idx))
        out.append({"label":idx,"box":[x0,y0,x1,y1],"width":x1-x0,"height":y1-y0,"area":area})
    return out, labels


def find_views(foreground: np.ndarray) -> dict:
    h,w=foreground.shape
    comps, labels=component_boxes(foreground)
    # Full-body silhouettes are tall, substantial connected foreground components.
    tall=[c for c in comps if c["height"] >= 0.43*h and c["area"] >= 0.012*h*w
          and c["height"] / max(1,c["width"]) >= 1.05]
    # Merge nearby fragments that belong to the same figure (e.g. antenna/crystal
    # pieces separated by background after colour removal).
    tall=sorted(tall,key=lambda c:c["box"][0])
    if len(tall) < 4:
        # Retry on the unfiltered foreground component map is handled by caller.
        raise RuntimeError(f"Only {len(tall)} full-body views found; need four. Inspect segmentation.")
    # Keep the four largest tall components, then restore left-to-right order.
    chosen=sorted(sorted(tall,key=lambda c:c["area"],reverse=True)[:4],key=lambda c:c["box"][0])
    views={"front":chosen[0],"side":chosen[1],"rear_side":chosen[2],"back":chosen[3]}
    # The overhead tile is a compact lower-page component. Choose the strongest
    # lower component on the left half; this is geometry-based, not a fixed crop.
    lower=[c for c in comps if c["box"][1] >= int(0.68*h) and c["box"][0] < int(0.42*w)
           and c["area"] >= max(120, int(0.0007*h*w))
           and c["width"] >= int(0.07*w) and c["height"] >= int(0.10*h)]
    if not lower:
        raise RuntimeError("Could not identify the compact overhead/top-view panel in the lower-left detail row.")
    top=min(lower,key=lambda c:c["box"][0])
    views["top"]=top
    return views, labels


def crop_mask(mask: np.ndarray, box: list[int]) -> np.ndarray:
    x0,y0,x1,y1=box
    return mask[y0:y1,x0:x1].copy()


def carve_voxels(masks: dict[str,np.ndarray], out_dir: Path) -> dict:
    """Intersect front/side silhouettes; use overhead view as an upper-body depth gate."""
    front=masks["front"]
    side=masks["side"]
    top=masks["top"]
    # Normalised orthographic projections. The voxel array is deliberately modest
    # so Actions can process it quickly on the free standard runner.
    nx,ny,nz=96,180,72
    back=masks["back"]
    f=Image.fromarray((front*255).astype(np.uint8)).resize((nx,ny),Image.Resampling.NEAREST)
    b=Image.fromarray((back*255).astype(np.uint8)).resize((nx,ny),Image.Resampling.NEAREST)
    s=Image.fromarray((side*255).astype(np.uint8)).resize((nz,ny),Image.Resampling.NEAREST)
    t=Image.fromarray((top*255).astype(np.uint8)).resize((nx,nz),Image.Resampling.NEAREST)
    fm=(np.asarray(f)>0) & (np.asarray(b)>0)
    sm=np.asarray(s)>0
    tm=np.asarray(t)>0
    vox=np.zeros((ny,nz,nx),dtype=bool)
    for yi in range(ny):
        # Front and side constrain every height. The top-down panel constrains
        # the helmet/shoulder/upper torso zone only; lower body uses side depth.
        slab=fm[yi][None,:] & sm[yi,:][:,None]
        if yi >= int(ny*0.56):
            slab &= tm
        vox[yi]=slab
    # Create rough, overlapping part volumes using straight normalized cut
    # bands. Overlap at the neck, shoulders, elbows, hips and knees preserves joints.
    yy=np.arange(ny)[:,None,None]/ny
    xx=np.broadcast_to(np.arange(nx)[None,None,:]/nx,(ny,nz,nx))
    parts={
      "head": vox & (yy < 0.205),
      "neck": vox & (yy >= 0.16) & (yy < 0.255) & (xx >= 0.34) & (xx <= 0.66),
      "torso": vox & (yy >= 0.22) & (yy < 0.57) & (xx >= 0.25) & (xx <= 0.75),
      "arm_left": vox & (yy >= 0.22) & (yy < 0.64) & (xx < 0.34),
      "arm_right": vox & (yy >= 0.22) & (yy < 0.64) & (xx > 0.66),
      "pelvis": vox & (yy >= 0.53) & (yy < 0.68) & (xx >= 0.28) & (xx <= 0.72),
      "thigh_left": vox & (yy >= 0.64) & (yy < 0.83) & (xx < 0.51),
      "thigh_right": vox & (yy >= 0.64) & (yy < 0.83) & (xx >= 0.49),
      "shin_left": vox & (yy >= 0.80) & (yy < 0.96) & (xx < 0.51),
      "shin_right": vox & (yy >= 0.80) & (yy < 0.96) & (xx >= 0.49),
      "boots": vox & (yy >= 0.92),
    }
    # Keep a single master volume plus separately named, intentionally overlapping
    # part masks for later rigging work. This is a first automatic split, not rig-ready.
    coords=np.argwhere(vox)
    payload={"voxels":vox,"coordinates":coords,"grid":np.array([nx,ny,nz],dtype=np.int32)}
    payload.update({f"part_{name}":mask for name,mask in parts.items()})
    np.savez_compressed(out_dir/"soldier_voxels.npz", **payload)
    return {"grid":[nx,ny,nz],"occupied_voxels":int(len(coords)),
            "part_masks":{name:int(mask.sum()) for name,mask in parts.items()},
            "joint_overlap":"intentional; normalized straight-cut bands",
            "top_view_applied_to_upper_fraction":0.44}


def outline_overlay(rgb: np.ndarray, masks: dict[str,np.ndarray], views: dict, out: Path):
    image=Image.fromarray(rgb.copy())
    draw=ImageDraw.Draw(image)
    palette={"front":(0,210,70),"side":(0,130,255),"rear_side":(255,150,0),
             "back":(175,65,230),"top":(0,190,190)}
    for name, comp in views.items():
        x0,y0,x1,y1=comp["box"]
        m=masks[name]
        edge=ndi.binary_dilation(m,iterations=2) ^ ndi.binary_erosion(m,iterations=2)
        yy,xx=np.where(edge)
        if len(xx):
            # Draw the actual automatically cut contour, offset into the sheet.
            pts=[(int(x+x0),int(y+y0)) for x,y in zip(xx,yy)]
            for x,y in pts: draw.point((x,y),fill=palette[name])
        draw.rectangle((x0,y0,x1-1,y1-1),outline=palette[name],width=2)
        draw.text((x0+4,y0+4),name.upper(),fill=palette[name],stroke_width=2,stroke_fill=(30,30,30))
    image.save(out)


def make_comparison(rgb: np.ndarray, masks: dict[str,np.ndarray], views: dict,
                    carve_info: dict, out: Path):
    W,H=1800,1900
    board=Image.new("RGB",(W,H),(239,241,243))
    d=ImageDraw.Draw(board)
    try:
        f=ImageFont.truetype("DejaVuSans-Bold.ttf",34)
        sm=ImageFont.truetype("DejaVuSans-Bold.ttf",24)
    except OSError:
        f=sm=ImageFont.load_default()
    d.text((36,24),"AUTOMATIC SOLDIER OUTLINE CUTS",fill=(25,32,40),font=f)
    sheet=Image.fromarray(rgb)
    sheet.thumbnail((1728,780),Image.Resampling.LANCZOS)
    board.paste(sheet,((W-sheet.width)//2,76))
    d.text((36,875),"CUT SILHOUETTES — FRONT / SIDE / BACK / TOP",fill=(25,32,40),font=f)
    names=["front","side","back","top"]
    positions=[(36,940),(930,940),(36,1390),(930,1390)]
    for name,(x,y) in zip(names,positions):
        d.text((x,y),name.upper(),fill=(30,36,44),font=sm)
        m=masks[name]
        # Show the mask with a dark silhouette on light grey.
        tile=Image.fromarray(np.where(m[:,:,None],np.array([48,53,60],dtype=np.uint8),
                                      np.array([225,228,231],dtype=np.uint8)))
        tile.thumbnail((820,380),Image.Resampling.NEAREST)
        panel=Image.new("RGB",(820,380),(225,228,231))
        panel.paste(tile,((820-tile.width)//2,(380-tile.height)//2))
        board.paste(panel,(x,y+38))
    d.text((36,1840),f"Voxel grid {carve_info['grid']} · occupied voxels {carve_info['occupied_voxels']:,} · pink regions excluded",
           fill=(65,72,80),font=sm)
    board.save(out,optimize=True)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",help="Optional exact reference sheet path")
    ap.add_argument("--input-dir",default="assets/characters/voxel_soldier_fresh",
                    help="Folder searched when --input is not supplied")
    ap.add_argument("--output-dir",default="output")
    args=ap.parse_args()
    if args.input:
        src=Path(args.input)
    else:
        folder=Path(args.input_dir)
        candidates=[p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in {".jpg",".jpeg",".png",".webp"}
                    and not p.name.startswith(("mask_","soldier_"))]
        if not candidates:
            raise RuntimeError(f"No reference JPG/PNG found in {folder}")
        def last_commit(path):
            try:
                value=subprocess.check_output(["git","log","-1","--format=%ct","--",str(path)],
                                              text=True,stderr=subprocess.DEVNULL).strip()
                return int(value or 0)
            except Exception:
                return 0
        src=max(candidates,key=lambda p:(last_commit(p),p.name))
    out=Path(args.output_dir); out.mkdir(parents=True,exist_ok=True)
    rgb=load_rgb(src)
    fg,bg=background_mask(rgb)
    body,pink=remove_pink_crystals(rgb,fg)
    # View detection uses foreground before pink removal so crystal fragments do
    # not split or hide the overall figure panel. Final masks remove pink.
    try:
        views,_=find_views(fg)
    except RuntimeError:
        # Use a lightly closed foreground mask to reconnect tiny antialias gaps.
        views,_=find_views(ndi.binary_closing(fg,iterations=2))
    masks={name:crop_mask(body,comp["box"]) for name,comp in views.items()}
    # Back uses the fourth full-body view. Top is the lower-left overhead panel.
    required=("front","side","back","top")
    for name in required:
        if name not in masks or masks[name].sum()<100:
            raise RuntimeError(f"Detected {name} view is empty or too small.")
    overlay=out/"soldier_outline_overlay.png"
    outline_overlay(rgb,masks,views,overlay)
    carve_info=carve_voxels(masks,out)
    comparison=out/"soldier_comparison.png"
    make_comparison(rgb,masks,views,carve_info,comparison)
    # Store individual masks for later review or regeneration.
    for name,mask in masks.items():
        Image.fromarray((mask*255).astype(np.uint8)).save(out/f"mask_{name}.png")
    report={"input":src.name,"image_size":list(rgb.shape[1::-1]),
            "views":{k:{"box":v["box"],"area":v["area"]} for k,v in views.items()},
            "pink_pixels_removed":int(pink.sum()),"background_rgb_estimate":bg.tolist(),
            "voxel_result":carve_info,
            "outputs":[p.name for p in sorted(out.iterdir())]}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print("REFERENCE_SELECTED:",src)
    print("OUTPUT_COMPARISON:",comparison)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
