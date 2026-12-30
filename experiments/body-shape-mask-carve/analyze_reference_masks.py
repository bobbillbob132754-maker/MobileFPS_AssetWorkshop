#!/usr/bin/env python3
"""Read-only material-aware roof/shoulder silhouette audit for Obsidian Circuit Voxel GT."""
from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path
import cv2
import numpy as np

GRID=(45,29,100)
COLORS={
 "a":(210,95,30),"b":(235,235,235),"c":(0,125,255),"d":(40,220,255),
 "e":(60,60,235),"f":(80,135,190),"g":(170,170,170),"h":(35,35,35),
 "i":(255,180,70),"j":(190,100,190)
}

def blob_sha(path):
    b=path.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()

def expand(data):
    if tuple(data.get("gridSize",[]))!=GRID: raise ValueError("Unexpected model grid")
    parts={}; counts={}; errors=[]
    for part,groups in data["vox"].items():
        tokens=" ".join(groups).split(); counts[part]=len(tokens); cells=set()
        for t in tokens:
            try:
                if len(t)!=7: raise ValueError("token length must be 7")
                x,y=int(t[0],36),int(t[1],36); z=int(t[2:4],10)
                dx,dy,dz=(int(t[i],36) for i in (4,5,6))
                if min(dx,dy,dz)<1 or x+dx>23 or y+dy>29 or z+dz>100:
                    raise ValueError("invalid bounds or size")
                places=[(x,dx)]
                mx0=max(23,44-(x+dx-1)); mx1=45-x
                if mx1>mx0: places.append((mx0,mx1-mx0))
                for x0,sx in places:
                    for xx in range(x0,x0+sx):
                        for yy in range(y,y+dy):
                            for zz in range(z,z+dz): cells.add((xx,yy,zz))
            except Exception as exc: errors.append({"part":part,"token":t,"error":str(exc)})
        parts[part]=cells
    return parts,counts,errors

def mask_panel(img,crop):
    x1,y1,x2,y2=crop; view=img[y1:y2,x1:x2]
    gray=cv2.cvtColor(view,cv2.COLOR_BGR2GRAY)
    raw=cv2.morphologyEx((gray<225).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    cs,_=cv2.findContours(raw,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    good=[c for c in cs if cv2.contourArea(c)>500]
    mask=np.zeros(gray.shape,np.uint8)
    if good: cv2.drawContours(mask,[max(good,key=cv2.contourArea)],-1,255,cv2.FILLED)
    ys,xs=np.where(mask>0)
    box=[int(xs.min()+x1),int(ys.min()+y1),int(xs.max()+x1),int(ys.max()+y1)] if len(xs) else None
    return {"crop":crop,"image":view,"mask":mask,"bbox":box,
            "largestContourArea":round(float(cv2.contourArea(max(good,key=cv2.contourArea))),1) if good else 0}

def wheels(img,crop):
    x1,y1,x2,y2=crop
    hsv=cv2.cvtColor(img[y1:y2,x1:x2],cv2.COLOR_BGR2HSV)
    m=cv2.inRange(hsv,np.array([5,90,100],np.uint8),np.array([35,255,255],np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    out=[]
    for c in cs:
        a=cv2.contourArea(c); x,y,w,h=cv2.boundingRect(c); p=cv2.arcLength(c,True)
        circ=4*np.pi*a/(p*p) if p else 0
        if a>8000 and .75<w/h<1.25 and circ>.65:
            out.append({"x":round(x+w/2+x1,2),"y":round(y+h/2+y1,2)})
    return sorted(out,key=lambda v:v["x"])

def projections(parts,view):
    if view=="top": return {p:{(x,z) for x,y,z in c} for p,c in parts.items()}
    return {p:{(z,y) for x,y,z in c} for p,c in parts.items()}

def render_overlay(panel,proj,view,cal,alpha=.32):
    x1,y1,_,_=panel["crop"]; base=panel["image"].copy(); paint=np.zeros_like(base)
    if view=="top":
        sx,sy=cal["top"]["scaleZ"],cal["top"]["scaleX"]
        def xy(u,v):
            x,z=u,v
            return (cal["top"]["xFront"]+(cal["top"]["zFront"]-(z+.5))*sx-x1,
                    cal["top"]["yLeft"]+(x+.5)*sy-panel["crop"][1],sx,sy)
    else:
        sx,sy=cal[view]["scaleZ"],cal["side"]["scaleY"]
        def xy(u,v):
            z,y=u,v
            px=(cal[view]["xFront"]+(cal[view]["zFront"]-(z+.5))*sx) if view=="left" else (cal[view]["xFront"]+((z+.5)-cal[view]["zFront"])*sx)
            py=cal["side"]["yTop"]+(28-(y+.5))*sy
            return px-x1,py-panel["crop"][1],sx,sy
    for part in ["a","h","f","g","i","j","b","c","d","e"]:
        if part not in proj: continue
        for u,v in proj[part]:
            px,py,w,h=xy(u,v)
            xa=max(0,round(px-w/2)); xb=min(paint.shape[1]-1,round(px+w/2))
            ya=max(0,round(py-h/2)); yb=min(paint.shape[0]-1,round(py+h/2))
            if xb>=xa and yb>=ya: cv2.rectangle(paint,(xa,ya),(xb,yb),COLORS[part],-1)
    blended=cv2.addWeighted(base,1-alpha,paint,alpha,0)
    cs,_=cv2.findContours(panel["mask"],cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(blended,cs,-1,(60,230,80),2)
    modelmask=np.zeros(panel["mask"].shape,np.uint8)
    for cells in proj.values():
        for u,v in cells:
            px,py,w,h=xy(u,v)
            xa=max(0,round(px-w/2)); xb=min(modelmask.shape[1]-1,round(px+w/2))
            ya=max(0,round(py-h/2)); yb=min(modelmask.shape[0]-1,round(py+h/2))
            if xb>=xa and yb>=ya: cv2.rectangle(modelmask,(xa,ya),(xb,yb),255,-1)
    cs,_=cv2.findContours(modelmask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(blended,cs,-1,(220,40,220),2)
    return blended,modelmask

def diff_image(panel,modelmask,tol=2):
    ref=panel["mask"]>0; model=modelmask>0; k=np.ones((2*tol+1,2*tol+1),np.uint8)
    extra=model & ~(cv2.dilate(ref.astype(np.uint8),k)>0)
    missing=ref & ~(cv2.dilate(model.astype(np.uint8),k)>0)
    base=panel["image"].copy(); top=base.copy()
    top[extra]=(0,0,255); top[missing]=(255,0,0)
    return cv2.addWeighted(base,.62,top,.38,0),int(extra.sum()),int(missing.sum())

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--model",type=Path,required=True); ap.add_argument("--reference",type=Path,required=True)
    ap.add_argument("--output-dir",type=Path,required=True); args=ap.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    model=json.loads(args.model.read_text()); img=cv2.imread(str(args.reference))
    if img is None: raise RuntimeError("Reference image not readable")
    h,w=img.shape[:2]
    if (w,h)!=(2688,1512): raise RuntimeError(f"Wrong reference size: {(w,h)}")
    boxes={"top":(1530,205,2625,780),"left":(60,935,1295,1318),"right":(1395,935,2680,1318)}
    panels={v:mask_panel(img,c) for v,c in boxes.items()}
    wl=wheels(img,(60,935,1340,1325)); wr=wheels(img,(1340,935,2680,1325))
    if len(wl)!=2 or len(wr)!=2: raise RuntimeError("Could not identify two wheel centres on both sides")
    lscale=(wl[1]["x"]-wl[0]["x"])/54; rscale=(wr[1]["x"]-wr[0]["x"])/54
    lb,rb,tb=panels["left"]["bbox"],panels["right"]["bbox"],panels["top"]["bbox"]
    ytop=(lb[1]+rb[1])/2; ybottom=(lb[3]+rb[3])/2; yscale=(ybottom-ytop)/28
    zfl=75.5-(lb[0]-wl[0]["x"])/lscale; zrl=75.5-(lb[2]-wl[0]["x"])/lscale
    zfr=75.5+(rb[2]-wr[1]["x"])/rscale; zrr=75.5+(rb[0]-wr[1]["x"])/rscale
    zfront=(zfl+zfr)/2; zrear=(zrl+zrr)/2
    cal={"top":{"xFront":tb[0],"yLeft":tb[1],"zFront":zfront,"scaleZ":(tb[2]-tb[0])/(zfront-zrear),"scaleX":(tb[3]-tb[1])/45},
         "side":{"yTop":ytop,"yBottom":ybottom,"scaleY":yscale},
         "left":{"xFront":wl[0]["x"],"zFront":75.5,"scaleZ":lscale},
         "right":{"xFront":wr[1]["x"],"zFront":75.5,"scaleZ":rscale},
         "anchors":{"wheelbase":54,"rearWheelZ":21.5,"frontWheelZ":75.5,"wheelCentresLeft":wl,"wheelCentresRight":wr,
                    "frontZLeft":zfl,"frontZRight":zfr,"rearZLeft":zrl,"rearZRight":zrr,"bodyLength":zfront-zrear,
                    "note":"Side longitudinal scales are wheelbase-measured. Top longitudinal scale uses mean side endpoints. Top width and side vertical scales are envelope fits, not independent rulers."}}
    parts,counts,errors=expand(model)
    if errors: raise RuntimeError(json.dumps(errors[:5]))
    full=set().union(*parts.values()); diagnostics={}; material={}
    for view,panel in panels.items():
        proj=projections(parts,view); overlay,mm=render_overlay(panel,proj,view,cal)
        diff,extra,missing=diff_image(panel,mm)
        cv2.imwrite(str(args.output_dir/f"material-overlay-{view}.png"),overlay)
        cv2.imwrite(str(args.output_dir/f"difference-{view}.png"),diff)
        diagnostics[view]={"referencePixels":int((panel["mask"]>0).sum()),"modelPixels":int((mm>0).sum()),
                          "extraBeyond2px":extra,"referenceMissingBeyond2px":missing}
        material[view]={p:len(c) for p,c in proj.items()}
    # Profile data for roof and front shoulder (z increases toward the front).
    roof={}
    for view in ("left","right"):
        x1,y1,_,_=panels[view]["crop"]; mask=panels[view]["mask"]; rows=[]
        for z in range(25,86,2):
            s=cal[view]["scaleZ"]
            px=cal[view]["xFront"]+((cal[view]["zFront"]-(z+.5))*s if view=="left" else ((z+.5)-cal[view]["zFront"])*s)
            ix=round(px-x1); half=max(3,round(s*.45)); tops=[]
            for col in range(max(0,ix-half),min(mask.shape[1],ix+half+1)):
                ys=np.where(mask[:,col]>0)[0]
                if len(ys): tops.append(float(ys.min()+y1))
            refpx=float(np.median(tops)) if tops else None
            refy=(cal["side"]["yBottom"]-refpx)/yscale if refpx is not None else None
            yy=[y for x,y,zz in full if zz==z]; aa=[y for x,y,zz in parts["a"] if zz==z]
            rows.append({"z":z,"referenceUpperEdge":round(refy,2) if refy is not None else None,
                         "modelAllUpperEdge":max(yy)+1 if yy else None,"modelArmourUpperEdge":max(aa)+1 if aa else None})
        roof[view]=rows
    width_profile=[]
    for z in range(5,99,2):
        px=cal["top"]["xFront"]+(cal["top"]["zFront"]-(z+.5))*cal["top"]["scaleZ"]
        ix=round(px-boxes["top"][0]); half=max(3,round(cal["top"]["scaleZ"]*.45)); spans=[]
        mask=panels["top"]["mask"]; y0=boxes["top"][1]
        for col in range(max(0,ix-half),min(mask.shape[1],ix+half+1)):
            ys=np.where(mask[:,col]>0)[0]
            if len(ys): spans.append((ys.min()+y0,ys.max()+y0))
        refw=(np.median([v[1] for v in spans])-np.median([v[0] for v in spans]))/cal["top"]["scaleX"] if spans else None
        xx=[x for x,y,zz in full if zz==z]; aa=[x for x,y,zz in parts["a"] if zz==z]
        width_profile.append({"z":z,"referenceWidth":round(refw,2) if refw is not None else None,
                              "modelAllWidth":max(xx)-min(xx)+1 if xx else None,
                              "modelArmourWidth":max(aa)-min(aa)+1 if aa else None})
    report={"status":"NO-GEOMETRY-EDIT DIAGNOSTIC","modelVersion":model.get("version"),
            "reference":{"gitBlobSha":blob_sha(args.reference),"size":[w,h],"threshold":225,"morphology":"7x7 close"},
            "model":{"storedTokenCounts":counts,"storedTotal":sum(counts.values()),"uniqueFullCells":len(full),"tokenErrors":len(errors)},
            "panelBounds":{k:v["bbox"] for k,v in panels.items()},"calibration":cal,
            "materialProjectedCells":material,"silhouetteDiagnostics":diagnostics,
            "roofProfile":roof,"topWidthProfile":width_profile,
            "limits":["Reference masks are automated outer silhouettes, not hand tracing.",
                      "Front/rear orthographic and perspective camera calibration are not included.",
                      "The side top contour can include roof-mounted accessories; material overlays must guide attribution.",
                      "Non-armour materials remain protected. No geometry is added, removed or moved."]}
    (args.output_dir/"mask-calibration.json").write_text(json.dumps(cal,indent=2)+"\n")
    (args.output_dir/"mask-analysis-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":report["status"],"referenceSha":report["reference"]["gitBlobSha"],
                      "tokens":counts,"fullCells":len(full),"panelBounds":report["panelBounds"],
                      "scales":{"left":lscale,"right":rscale,"topZ":cal["top"]["scaleZ"],
                                "topX":cal["top"]["scaleX"],"sideY":yscale},
                      "outputs":[p.name for p in sorted(args.output_dir.glob("*"))]},indent=2))

if __name__=="__main__": main()
