#!/usr/bin/env python3
"""Issue 16 top/front/side alpha silhouette comparison (Pillow + NumPy only)."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CANVAS = 512
PADDING = 24


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--reference-sheet", required=True)
    p.add_argument("--layout", required=True)
    p.add_argument("--render-dir", required=True)
    p.add_argument("--overlay", default="comparison_overlay.png")
    p.add_argument("--summary", default="state_summary.json")
    p.add_argument("--min-iou", type=float, default=0.70)
    p.add_argument("--max-aspect-error", type=float, default=18.0)
    p.add_argument("--flip-margin", type=float, default=0.025)
    return p.parse_args()


def tight(mask):
    ys, xs = np.where(mask)
    if len(xs) < 20:
        raise ValueError("Silhouette has too few foreground pixels; check reference crop or render alpha.")
    return mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def reference_mask(sheet, spec):
    x0, y0, x1, y1 = spec["bbox_norm"]
    w, h = sheet.size
    crop = sheet.crop((round(x0*w), round(y0*h), round(x1*w), round(y1*h))).convert("RGB")
    rgb = np.asarray(crop, dtype=np.uint8)
    lum = rgb[:,:,0].astype(np.float32)*0.2126 + rgb[:,:,1].astype(np.float32)*0.7152 + rgb[:,:,2].astype(np.float32)*0.0722
    sat = rgb.max(axis=2).astype(np.int16) - rgb.min(axis=2).astype(np.int16)
    mask = (lum < float(spec.get("dark_threshold", 210))) | (
        (sat >= int(spec.get("colour_delta", 38))) & (lum < 245)
    )
    return tight(mask)


def rendered_mask(path):
    with Image.open(path) as image:
        rgba = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    return tight(rgba[:,:,3] >= 8)


def normalized(mask):
    h, w = mask.shape
    usable = CANVAS - 2*PADDING
    scale = min(usable/float(w), usable/float(h))
    nw = max(1, int(round(w*scale)))
    nh = max(1, int(round(h*scale)))
    resized = Image.fromarray(mask.astype(np.uint8)*255).resize(
        (nw, nh), Image.Resampling.NEAREST
    )
    result = np.zeros((CANVAS,CANVAS), dtype=bool)
    x, y = (CANVAS-nw)//2, (CANVAS-nh)//2
    result[y:y+nh,x:x+nw] = np.asarray(resized) > 0
    return result


def iou(a,b):
    union = np.logical_or(a,b).sum()
    return 1.0 if union == 0 else float(np.logical_and(a,b).sum())/float(union)


def compare(name, ref, model, spec, args):
    if int(spec.get("model_rotate_ccw", 0)):
        model = np.rot90(model, int(spec["model_rotate_ccw"])//90)
    ref_ar = ref.shape[1]/float(ref.shape[0])
    model_ar = model.shape[1]/float(model.shape[0])
    aspect = abs(model_ar-ref_ar)/max(ref_ar,1e-9)*100.0
    ref_n, model_n = normalized(ref), normalized(model)
    score = iou(ref_n, model_n)
    flipped_score = iou(ref_n, np.rot90(model_n,2))
    flip = flipped_score > score + args.flip_margin
    passed = score >= args.min_iou and aspect <= args.max_aspect_error and not flip
    match = ref_n & model_n
    missing = ref_n & ~model_n
    excess = model_n & ~ref_n
    overlay = np.zeros((CANVAS,CANVAS,3),dtype=np.uint8)
    overlay[match] = (255,255,255)
    overlay[missing] = (0,220,70)
    overlay[excess] = (240,35,35)
    return {"view":name,"iou":round(score,4),"aspect_error_pct":round(aspect,2),
            "iou_rot180":round(flipped_score,4),"flip":bool(flip),"pass":bool(passed),
            "overlay":overlay}


def main():
    args = parse_args()
    layout = json.loads(Path(args.layout).read_text(encoding="utf-8"))
    with Image.open(args.reference_sheet) as image:
        sheet = image.convert("RGB")
    results = []
    for view in ("top","front","side"):
        spec = layout["views"][view]
        ref = reference_mask(sheet,spec)
        model = rendered_mask(Path(args.render_dir)/(view+".png"))
        results.append(compare(view,ref,model,spec,args))

    output = Image.new("RGB",(CANVAS*3,CANVAS+78),(22,25,30))
    draw = ImageDraw.Draw(output)
    draw.text((10,8),"ISSUE 16 SILHOUETTE CHECK | WHITE MATCH | GREEN MISSING | RED EXCESS",fill="white")
    for i,row in enumerate(results):
        x=i*CANVAS
        output.paste(Image.fromarray(row["overlay"],mode="RGB"),(x,78))
        draw.text((x+12,49),"{} IoU {:.3f} Aspect {:.1f}% Flip {}".format(
            row["view"].upper(),row["iou"],row["aspect_error_pct"],
            "YES" if row["flip"] else "no"),fill="white")
    Path(args.overlay).parent.mkdir(parents=True,exist_ok=True)
    output.save(args.overlay,format="PNG",optimize=True)

    passed = all(row["pass"] for row in results)
    lines = [
        "| View | Tight-bbox IoU | Aspect error | IoU rot180 | Flip | Result |",
        "|---|---:|---:|---:|---|---|",
    ]
    for row in results:
        lines.append("| {view} | {iou:.3f} | {aspect_error_pct:.1f}% | {iou_rot180:.3f} | {flip} | {result} |".format(
            view=row["view"],iou=row["iou"],aspect_error_pct=row["aspect_error_pct"],
            iou_rot180=row["iou_rot180"],flip="YES" if row["flip"] else "no",
            result="PASS" if row["pass"] else "FAIL"))
    table="\n".join(lines)
    print(table)
    summary_file=os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file,"a",encoding="utf-8") as stream:
            stream.write("\n## Issue 16 silhouette validation\n\n"+table+"\n\n")
            stream.write("Overlay: white = match, green = missing, red = excess.\n")

    state_path=Path(args.summary)
    state=json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {"schema":1}
    state["silhouette"]={"pass":bool(passed),"views":[
        {key:row[key] for key in ("view","iou","aspect_error_pct","iou_rot180","flip","pass")}
        for row in results]}
    state["status"]="PASS" if state.get("checksum","PASS")=="PASS" and passed else "FAIL"
    encoded=json.dumps(state,sort_keys=True,separators=(",",":"))
    if len(encoded.encode("utf-8"))>=1024:
        raise RuntimeError("Updated state_summary.json exceeds 1 KB.")
    state_path.parent.mkdir(parents=True,exist_ok=True)
    state_path.write_text(encoded+"\n",encoding="utf-8")
    print("state_summary.json:")
    print(encoded)
    print("state_summary_bytes={}".format(len(encoded.encode("utf-8"))))
    print("COMPARISON_OVERLAY={}".format(args.overlay))
    if not passed:
        raise SystemExit("One or more Issue 16 silhouette checks failed.")


if __name__=="__main__":
    main()
