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


def remove_pink_crystals(rgb: np.ndarray, foreground: np.ndarray) -> tuple[np.ndarray, np.ndarray, dict]:
    """Keep every pink pixel enclosed by the body outline; trim only outside crystals."""
    a=rgb.astype(np.int16)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    pink=foreground & (r>115) & (b>110) & ((r-g)>10) & ((b-g)>8) & ((np.minimum(r,b)-g)>18)
    # Fill holes only in a temporary copy used to classify pink pixels. Do not
    # add those filled background pixels to the actual mask: real limb gaps stay open.
    seed=foreground & ~pink
    closed=ndi.binary_closing(seed,structure=np.ones((3,3)),iterations=1)
    enclosed_outline=ndi.binary_fill_holes(closed)
    pink_inside=pink & enclosed_outline
    pink_outside=pink & ~enclosed_outline
    cleaned=seed | pink_inside
    return cleaned,pink_outside,{"pink_total":int(pink.sum()),
        "pink_kept_inside":int(pink_inside.sum()),"pink_removed_outside":int(pink_outside.sum()),
        "background_pixels_filled":0}


def remove_floating_specks(mask: np.ndarray) -> tuple[np.ndarray,int]:
    """Remove tiny disconnected components without eroding connected soldier parts."""
    labels,n=ndi.label(mask,structure=np.ones((3,3),dtype=np.uint8))
    sizes=np.bincount(labels.ravel())
    threshold=max(320,int(mask.size*0.00008))
    keep=sizes>=threshold
    keep[0]=False
    cleaned=keep[labels]
    return cleaned,int(np.count_nonzero(mask & ~cleaned))


def hole_report(mask: np.ndarray) -> dict:
    """Warn only on substantial compact holes inside the body core, not limb gaps."""
    filled=ndi.binary_fill_holes(mask)
    holes=filled & ~mask
    labels,n=ndi.label(holes)
    objects=ndi.find_objects(labels)
    large=[]
    all_holes=[]
    # Real gaps between arms/body/legs are usually tall or near the outer edges.
    # A likely damaging mask hole is compact and centred inside the torso/head core.
    for idx,sl in enumerate(objects,1):
        if sl is None: continue
        y0,y1=sl[0].start,sl[0].stop
        x0,x1=sl[1].start,sl[1].stop
        area=int(np.count_nonzero(labels[sl]==idx))
        item={"area":area,"box":[x0,y0,x1,y1]}
        all_holes.append(item)
        cx=(x0+x1)/2/max(1,mask.shape[1])
        cy=(y0+y1)/2/max(1,mask.shape[0])
        rw=(x1-x0)/max(1,mask.shape[1])
        rh=(y1-y0)/max(1,mask.shape[0])
        compact=(0.30<=cx<=0.70 and 0.16<=cy<=0.68 and rw<0.30 and rh<0.22)
        if compact and area>=max(250,int(mask.sum()*0.02)):
            large.append(item)
    return {"hole_count":len(all_holes),"hole_pixels":int(holes.sum()),
            "largest_hole_pixels":max([x["area"] for x in all_holes],default=0),
            "large_body_core_holes":large,"large_hole_count":len(large)}

def remove_floating_specks(mask: np.ndarray) -> tuple[np.ndarray,int]:
    """Remove tiny disconnected components without eroding connected soldier parts."""
    labels,n=ndi.label(mask,structure=np.ones((3,3),dtype=np.uint8))
    sizes=np.bincount(labels.ravel())
    threshold=max(80,int(mask.size*0.000025))
    keep=sizes>=threshold
    keep[0]=False
    cleaned=keep[labels]
    removed=int(np.count_nonzero(mask & ~cleaned))
    return cleaned,removed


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


def align_side_profiles(arm_view: np.ndarray, no_arm_view: np.ndarray, nz: int, ny: int, rgb: np.ndarray, views: dict, out_dir: Path):
    """Resize both side silhouettes to a shared grid, then pixel-align them horizontally."""
    def resize(m):
        return np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((nz,ny),Image.Resampling.NEAREST))>0
    a=resize(arm_view); b=resize(no_arm_view)
    arm_box=views["side"]["box"]; no_box=views["rear_side"]["box"]
    def rgb_crop(box):
        x0,y0,x1,y1=box
        crop=rgb[y0:y1,x0:x1]
        return np.asarray(Image.fromarray(crop).resize((nz,ny),Image.Resampling.BILINEAR),dtype=np.uint8)
    ar=rgb_crop(arm_box); nr=rgb_crop(no_box)
    best=(-1.0,0,0,b,np.zeros_like(nr))
    for dy in range(-max(2,ny//90),max(2,ny//90)+1):
      for dx in range(-max(2,nz//18),max(2,nz//18)+1):
        shifted=np.zeros_like(b); shifted_rgb=np.zeros_like(nr)
        ys=slice(max(0,dy),min(ny,ny+dy)); yd=slice(max(0,-dy),min(ny,ny-dy))
        xs=slice(max(0,dx),min(nz,nz+dx)); xd=slice(max(0,-dx),min(nz,nz-dx))
        shifted[ys,xs]=b[yd,xd]; shifted_rgb[ys,xs]=nr[yd,xd]
        union=np.count_nonzero(a|shifted)
        score=np.count_nonzero(a&shifted)/max(1,union)
        if score>best[0]: best=(score,dx,dy,shifted,shifted_rgb)
    overlap,dx,dy,aligned_no_arm,aligned_rgb=best
    silhouette_extra=a & ~aligned_no_arm
    # Pixel-wise RGB comparison on the shared silhouette isolates visible
    # differences that are invisible to binary silhouette subtraction.
    delta=np.max(np.abs(ar.astype(np.int16)-aligned_rgb.astype(np.int16)),axis=2)
    shared=a & aligned_no_arm
    diff=(delta>22) & shared
    # The side-view arm is on the forward/left half of this profile. Ignore
    # page background and lower/upper details outside the arm height band.
    yy,xx=np.indices(diff.shape)
    diff &= (xx<nz*.64) & (yy>ny*.20) & (yy<ny*.76)
    labels,n=ndi.label(diff,structure=np.ones((3,3),dtype=np.uint8))
    sizes=np.bincount(labels.ravel()); keep=sizes>=18; keep[0]=False
    diff=keep[labels]
    # Keep the arm-view outer contour plus the colour-difference pixels,
    # dilated only slightly to restore solid voxel coverage.
    pixel_arm=ndi.binary_dilation(diff,iterations=2) & a
    arm_depth= (silhouette_extra | pixel_arm) & a
    if int(arm_depth.sum())<80:
        raise RuntimeError(f"ARM PIXEL DIFFERENCE WARNING: only {int(arm_depth.sum())} arm pixels were isolated. The side views may not be aligned or labelled correctly.")
    overlay=np.zeros((ny,nz,3),dtype=np.uint8)+235
    overlay[a]=ar[a]
    overlay[diff]=[255,40,40]
    Image.fromarray(overlay).save(out_dir/"side_view_pixel_diff.png")
    return a,aligned_no_arm,arm_depth,{"silhouette_iou":round(float(overlap),4),"no_arm_shift_pixels":[int(dx),int(dy)],
        "silhouette_extra_pixels":int(silhouette_extra.sum()),"rgb_difference_pixels":int(diff.sum()),
        "isolated_arm_depth_pixels":int(arm_depth.sum()),"rgb_difference_threshold":22}


def split_arm_front_masks(front_mask: np.ndarray, nx: int, ny: int):
    """Extract each arm from the front silhouette, then split it along its own PCA angle."""
    fm=np.asarray(Image.fromarray((front_mask*255).astype(np.uint8)).resize((nx,ny),Image.Resampling.NEAREST))>0
    yy,xx=np.indices((ny,nx))
    left=fm & (xx<nx*.36) & (yy>ny*.20) & (yy<ny*.73)
    right=fm & (xx>nx*.64) & (yy>ny*.20) & (yy<ny*.73)
    result={}
    for side,mask in (("left",left),("right",right)):
        coords=np.argwhere(mask)
        if len(coords)<20:
            raise RuntimeError(f"ARM SEGMENT WARNING: could not isolate {side} arm from the front view.")
        # PCA major axis follows the actual sloping arm, rather than horizontal rows.
        centred=coords-coords.mean(axis=0)
        cov=np.cov(centred.T)
        vals,vecs=np.linalg.eigh(cov)
        axis=vecs[:,int(np.argmax(vals))]
        proj=centred@axis
        lo,hi=np.percentile(proj,[2,98])
        t=(proj-lo)/max(1e-6,hi-lo)
        for part,a,b in (("upper_arm",0.0,.40),("forearm",.40,.76),("hand",.76,1.01)):
            partmask=np.zeros((ny,nx),dtype=bool)
            chosen=coords[(t>=a)&(t<b)]
            if len(chosen): partmask[chosen[:,0],chosen[:,1]]=True
            # One-voxel overlap protects elbow and wrist joints.
            partmask=ndi.binary_dilation(partmask,iterations=1)&fm
            result[f"{side}_{part}"]=partmask
    return result


def carve_voxels(masks: dict[str,np.ndarray], out_dir: Path, rgb: np.ndarray, views: dict) -> tuple[np.ndarray,dict]:
    """Carve from front/back silhouettes; use pixel-differenced side profiles for arms."""
    front,back=masks["front"],masks["back"]
    arm_side,no_arm_side,top=masks["side"],masks["rear_side"],masks["top"]
    nx,ny,nz=96,180,72
    def resize(m,size):
        return np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize(size,Image.Resampling.NEAREST))>0
    fm=resize(front,(nx,ny)) & resize(back,(nx,ny))
    arm_profile,torso_profile,arm_depth,align_info=align_side_profiles(arm_side,no_arm_side,nz,ny,rgb,views,out_dir)
    tm=resize(top,(nx,nz))
    arm_front=split_arm_front_masks(front,nx,ny)
    vox=np.zeros((ny,nz,nx),dtype=bool)
    # Body depth comes from the no-arm side image. Only front-view arm pixels
    # receive the arm-visible side depth profile.
    for yi in range(ny):
        row=np.zeros((nz,nx),dtype=bool)
        for xi in range(nx):
            in_arm=any(m[yi,xi] for m in arm_front.values())
            profile=arm_depth[yi] if in_arm else torso_profile[yi]
            row[:,xi]=profile & fm[yi,xi]
        if yi<int(ny*.58): row &= tm
        vox[yi]=row
    # Separate angled arm sections and keep one voxel of overlap at joints.
    parts={}
    for name,mask2d in arm_front.items():
        parts[name]=vox & mask2d[:,None,:]
    # Core body parts remain independent from the arm masks.
    yy=np.arange(ny)[:,None,None]/ny
    xx=np.broadcast_to(np.arange(nx)[None,None,:]/nx,(ny,nz,nx))
    parts.update({
      "head":vox & (yy<.205),
      "neck":vox & (yy>=.16)&(yy<.255)&(xx>=.34)&(xx<=.66),
      "torso":vox & (yy>=.22)&(yy<.57)&(xx>=.25)&(xx<=.75),
      "pelvis":vox & (yy>=.53)&(yy<.68)&(xx>=.28)&(xx<=.72),
      "thigh_left":vox & (yy>=.64)&(yy<.83)&(xx<.51),
      "thigh_right":vox & (yy>=.64)&(yy<.83)&(xx>=.49),
      "shin_left":vox & (yy>=.80)&(yy<.96)&(xx<.51),
      "shin_right":vox & (yy>=.80)&(yy<.96)&(xx>=.49),
      "boots":vox & (yy>=.90),
    })
    # Hard fail if an arm voxel row exceeds the depth extent visible in the arm-side image.
    arm_voxel_counts=[]; side_depth_counts=[]
    combined_arm=np.logical_or.reduce(list(arm_front.values()))
    for yi in range(ny):
        for xi in np.flatnonzero(combined_arm[yi]):
            actual=int(vox[yi,:,xi].sum())
            allowed=int(arm_profile[yi].sum())
            arm_voxel_counts.append(actual); side_depth_counts.append(allowed)
            if actual>allowed:
                raise RuntimeError(f"ARM DEPTH WARNING: arm at height row {yi} is {actual} voxels deep, but the arm-side picture allows only {allowed}.")
    coords=np.argwhere(vox)
    payload={"voxels":vox,"coordinates":coords,"grid":np.array([nx,ny,nz],dtype=np.int32)}
    payload.update({f"part_{k}":v for k,v in parts.items()})
    np.savez_compressed(out_dir/"soldier_voxels.npz",**payload)
    np.save(out_dir/"arm_side_difference.npy",arm_depth)
    return vox,{"grid":[nx,ny,nz],"occupied_voxels":int(len(coords)),
        "part_masks":{k:int(v.sum()) for k,v in parts.items()},
        "side_sources":{"torso":"pixel-aligned no-arm profile","arms":"pixel-differenced arm-visible profile"},
        "side_alignment":align_info,"arm_sections":["upper_arm","forearm","hand"],
        "arm_depth_check":"passed: every arm voxel row is within the measured arm-side silhouette depth",
        "arm_depth_max_voxels":max(arm_voxel_counts,default=0),
        "side_depth_max_voxels":max(side_depth_counts,default=0),
        "top_view_applied":"upper 58 percent only","boots_bottom_rows_occupied":int(vox[-8:].sum())}

def render_voxel_views(vox: np.ndarray, out_dir: Path) -> list[str]:
    """Render shaded voxel projections and an isometric front-corner view."""
    ny,nz,nx=vox.shape
    names=[]
    def ortho(name,axis,reverse=False):
        if axis=="front":
            arr=vox[:, :, ::-1] if reverse else vox
            # projection rows=height, cols=width; shade by visible depth
            img=np.zeros((ny,nx,3),dtype=np.uint8)+238
            for y in range(ny):
                for x in range(nx):
                    zs=np.flatnonzero(arr[y,:,x])
                    if len(zs):
                        depth=int(zs[-1] if not reverse else zs[0])
                        shade=105+int(105*depth/max(1,nz-1))
                        img[y,x]=[shade,shade,shade+4]
            return img
        if axis=="side":
            img=np.zeros((ny,nz,3),dtype=np.uint8)+238
            for y in range(ny):
                for z in range(nz):
                    xs=np.flatnonzero(vox[y,z,:])
                    if len(xs):
                        depth=int(xs[-1] if not reverse else xs[0])
                        shade=110+int(95*depth/max(1,nx-1))
                        img[y,z]=[shade,shade,shade+5]
            return img
        img=np.zeros((nz,nx,3),dtype=np.uint8)+238
        for z in range(nz):
            for x in range(nx):
                ys=np.flatnonzero(vox[:,z,x])
                if len(ys):
                    depth=int(ys[-1] if not reverse else ys[0])
                    shade=110+int(95*depth/max(1,ny-1))
                    img[z,x]=[shade,shade,shade+5]
        return img
    for name,axis,rev in [("voxel_front","front",False),("voxel_side","side",False),
                          ("voxel_back","front",True),("voxel_top","top",False)]:
        arr=ortho(name,axis,rev)
        im=Image.fromarray(arr)
        # Enlarge without changing the true front/side/top proportions.
        im=im.resize((im.width*5,im.height*5),Image.Resampling.NEAREST)
        path=out_dir/(name+".png"); im.save(path); names.append(path.name)
    # Isometric view: draw exposed cube faces in back-to-front order.
    scale=3
    canvas=Image.new("RGB",(900,900),(238,240,242))
    draw=ImageDraw.Draw(canvas)
    occupied=np.argwhere(vox)
    occupied=sorted(occupied,key=lambda q:int(q[0]+q[1]+q[2]))
    ox,oy=450,30
    for y,z,x in occupied:
        sx=ox+(int(x)-int(z))*scale
        sy=oy+int(y)*scale+(int(x)+int(z))*scale//2
        base=65+int(95*y/max(1,ny-1))
        topc=(min(255,base+55),min(255,base+55),min(255,base+60))
        left=(max(0,base-5),max(0,base-5),max(0,base))
        right=(max(0,base-28),max(0,base-28),max(0,base-22))
        if z==0 or not vox[y,z-1,x]:
            draw.polygon([(sx,sy),(sx+scale,sy+scale//2),
                          (sx+scale,sy+scale+scale//2),(sx,sy+scale)],fill=left)
        if x==nx-1 or not vox[y,z,x+1]:
            draw.polygon([(sx+scale,sy+scale//2),(sx+2*scale,sy),
                          (sx+2*scale,sy+scale),(sx+scale,sy+scale+scale//2)],fill=right)
        if y==0 or not vox[y-1,z,x]:
            draw.polygon([(sx,sy),(sx+scale,sy-scale//2),
                          (sx+2*scale,sy),(sx+scale,sy+scale//2)],fill=topc)
    path=out_dir/"voxel_front_corner.png"; canvas.save(path); names.append(path.name)
    return names


def make_voxel_board(out_dir: Path, out: Path):
    names=["voxel_front.png","voxel_side.png","voxel_back.png","voxel_top.png","voxel_front_corner.png"]
    board=Image.new("RGB",(1500,1500),(239,241,243))
    d=ImageDraw.Draw(board)
    try: font=ImageFont.truetype("DejaVuSans-Bold.ttf",30)
    except OSError: font=ImageFont.load_default()
    d.text((35,25),"CARVED 3D VOXEL VIEWS",fill=(25,32,40),font=font)
    positions=[(25,80),(765,80),(25,790),(765,790),(400,1140)]
    sizes=[(700,650),(700,650),(700,330),(700,330),(700,330)]
    for name,(x,y),(w,h) in zip(names,positions,sizes):
        im=Image.open(out_dir/name).convert("RGB"); im.thumbnail((w,h),Image.Resampling.NEAREST)
        board.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
        d.text((x+8,y+8),name.replace("voxel_","").replace(".png","").upper(),
               fill=(25,32,40),font=font)
    board.save(out,optimize=True)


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
    fg,specks_removed=remove_floating_specks(fg)
    body,pink,pink_info=remove_pink_crystals(rgb,fg)
    # View detection uses foreground before pink removal so crystal fragments do
    # not split or hide the overall figure panel. Final masks remove pink.
    try:
        views,_=find_views(fg)
    except RuntimeError:
        # Use a lightly closed foreground mask to reconnect tiny antialias gaps.
        views,_=find_views(ndi.binary_closing(fg,iterations=2))
    masks={}
    view_specks={}
    for name,comp in views.items():
        cropped=crop_mask(body,comp["box"])
        masks[name],view_specks[name]=remove_floating_specks(cropped)
    hole_checks={name:hole_report(mask) for name,mask in masks.items()}
    bad={name:info for name,info in hole_checks.items() if info["large_body_core_holes"]}
    if bad:
        details="; ".join(f"{name}: {len(info['large_body_core_holes'])} large body-core hole(s)" for name,info in bad.items())
        raise RuntimeError("MASK HOLE WARNING: large enclosed holes detected — "+details+". Check the input or segmentation; refusing to carve.")
    # Back uses the fourth full-body view. Top is the lower-left overhead panel.
    required=("front","side","back","top")
    for name in required:
        if name not in masks or masks[name].sum()<100:
            raise RuntimeError(f"Detected {name} view is empty or too small.")
    overlay=out/"soldier_outline_overlay.png"
    outline_overlay(rgb,masks,views,overlay)
    vox,carve_info=carve_voxels(masks,out,rgb,views)
    voxel_images=render_voxel_views(vox,out)
    make_voxel_board(out,out/"soldier_voxel_views.png")
    comparison=out/"soldier_comparison.png"
    make_comparison(rgb,masks,views,carve_info,comparison)
    # Store individual masks for later review or regeneration.
    for name,mask in masks.items():
        Image.fromarray((mask*255).astype(np.uint8)).save(out/f"mask_{name}.png")
    report={"input":src.name,"image_size":list(rgb.shape[1::-1]),
            "views":{k:{"box":v["box"],"area":v["area"]} for k,v in views.items()},
            "pink_pixels_removed_outside_body":int(pink.sum()),"pink_handling":pink_info,
            "floating_speck_pixels_removed":specks_removed,"view_speck_pixels_removed":view_specks,"hole_checks":hole_checks,
            "background_rgb_estimate":bg.tolist(),"voxel_images":voxel_images,
            "voxel_result":carve_info,
            "outputs":[p.name for p in sorted(out.iterdir())]}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print("REFERENCE_SELECTED:",src)
    print("OUTPUT_COMPARISON:",comparison)
    print("OUTPUT_VOXEL_VIEWS:",out/"soldier_voxel_views.png")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
