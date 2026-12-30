#!/usr/bin/env python3
"""No-edit reference silhouette and voxel-conflict diagnostic for the body-shape experiment.

Requires numpy and opencv-python-headless. It reads the checkpoint model and the
approved five-view image; it never edits the model or creates a candidate.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "web-viewer" / "voxel-model.json"
REFERENCE_PATH = ROOT / "reference" / "REFERENCE_01_FIVE_VIEW.jpg"
OUT = ROOT / "experiments" / "body-shape-mask-carve"
GRID = (45, 29, 100)
REF_SHAS = {
    "REFERENCE_01_FIVE_VIEW.jpg": "c17391523f9ec96fb59563d09eb35fe7c1fc3c3c",
    "REFERENCE_02_FRONT_THREE_QUARTER.jpg": "df89451812c4cd5be7cbe72edba5921a4b6b098d",
    "REFERENCE_03_REAR_THREE_QUARTER.jpg": "7f733a2053369bc3f68199dc77a9b341c3ad3d6f",
}

# Crops exclude titles and the floor-line rows but retain the complete silhouette.
CROPS = {
    "front": (95, 245, 790, 705),
    "rear":  (800, 245, 1510, 705),
    "top":   (1530, 205, 2625, 780),
    "left":  (60, 935, 1340, 1295),
    "right": (1340, 935, 2680, 1295),
}


def decode_token(t: str):
    if len(t) != 7:
        raise ValueError("token length is not seven")
    x, y = int(t[0], 36), int(t[1], 36)
    z = int(t[2:4], 10)
    dx, dy, dz = (int(t[i], 36) for i in (4, 5, 6))
    if dx < 1 or dy < 1 or dz < 1:
        raise ValueError("non-positive cuboid dimension")
    return x, y, z, dx, dy, dz


def expand_model(data):
    W, H, L = data.get("gridSize", GRID)
    if (W, H, L) != GRID:
        raise ValueError(f"unexpected grid size: {(W,H,L)}")
    cells_by_part = defaultdict(set)
    errors = []
    token_counts = {}
    for part, groups in data["vox"].items():
        tokens = [t for group in groups for t in group.split()]
        token_counts[part] = len(tokens)
        for t in tokens:
            try:
                x, y, z, dx, dy, dz = decode_token(t)
                if x + dx > 23 or y + dy > H or z + dz > L:
                    raise ValueError("outside half-grid")
                placements = [(x, y, z, dx, dy, dz)]
                # Exact mirror logic copied from web-viewer/index.html.
                mx0 = max(23, 44 - (x + dx - 1))
                mx1 = 45 - x
                if mx1 > mx0:
                    placements.append((mx0, y, z, mx1 - mx0, dy, dz))
                for px, py, pz, sx, sy, sz in placements:
                    for xx in range(px, px + sx):
                        for yy in range(py, py + sy):
                            for zz in range(pz, pz + sz):
                                cells_by_part[part].add((xx, yy, zz))
            except Exception as exc:
                errors.append({"part": part, "token": t, "error": str(exc)})
    return cells_by_part, token_counts, errors


def extract_mask(image, name):
    x1, y1, x2, y2 = CROPS[name]
    crop = image[y1:y2, x1:x2]
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    raw = (gray < 238).astype(np.uint8) * 255
    raw = cv2.morphologyEx(raw, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    contours, _ = cv2.findContours(raw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    good = [c for c in contours if cv2.contourArea(c) > 500]
    mask = np.zeros(gray.shape, np.uint8)
    if good:
        cv2.drawContours(mask, good[:1], -1, 255, thickness=cv2.FILLED)
    # Distance is 0 inside and grows outward. It lets us separate clear violations
    # from tiny raster/calibration-boundary disagreements.
    outside_distance = cv2.distanceTransform((mask == 0).astype(np.uint8), cv2.DIST_L2, 3)
    ys, xs = np.where(mask > 0)
    bbox = [
        int(xs.min() + x1), int(ys.min() + y1),
        int(xs.max() + x1), int(ys.max() + y1)
    ] if len(xs) else None
    return {
        "name": name, "crop": (x1, y1, x2, y2), "mask": mask,
        "outsideDistance": outside_distance,
        "bbox": bbox,
        "maskPixels": int((mask > 0).sum()),
        "largestContourArea": round(float(cv2.contourArea(good[0])), 1) if good else 0,
        "componentCountOver500px": len(good),
    }


def orange_wheel_centres(image, name):
    x1, y1, x2, y2 = CROPS[name]
    crop = image[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    orange = cv2.inRange(hsv, np.array([5, 90, 100], np.uint8),
                         np.array([35, 255, 255], np.uint8))
    orange = cv2.morphologyEx(orange, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(orange, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    result = []
    for contour in contours:
        area = cv2.contourArea(contour)
        x, y, w, h = cv2.boundingRect(contour)
        perimeter = cv2.arcLength(contour, True)
        circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter else 0
        aspect = w / h if h else 0
        if area > 8000 and 0.75 < aspect < 1.25 and circularity > 0.65:
            result.append({
                "x": round(x + w / 2 + x1, 2),
                "y": round(y + h / 2 + y1, 2),
                "bbox": [int(w), int(h)],
                "area": round(float(area), 1),
                "circularity": round(float(circularity), 3),
            })
    return sorted(result, key=lambda p: p["x"])


def build_transforms(masks, wheel_centres):
    # Side-view z scales are measured directly from the known 54-block wheelbase.
    left = wheel_centres["left"]
    right = wheel_centres["right"]
    if len(left) != 2 or len(right) != 2:
        raise RuntimeError("Could not isolate exactly two orange wheel-ring centres on each side view")
    rear_z, front_z = 21.5, 75.5
    left_scale = (left[1]["x"] - left[0]["x"]) / (front_z - rear_z)
    right_scale = (right[1]["x"] - right[0]["x"]) / (front_z - rear_z)
    # Left side: front (high z) is left; right side: front (high z) is right.
    transforms = {
        "front": {
            "u": "x", "v": "y",
            "px": "127 + (x + 0.5) * 13.6889",
            "py": "704 - (y + 0.5) * 13.5172",
            "scaleX": 616 / 45, "scaleY": 392 / 29,
            "calibration": "estimated from segmented silhouette bounding box and 45x29 grid",
        },
        "rear": {
            "u": "x", "v": "y",
            "px": "848 + (x + 0.5) * 13.8444",
            "py": "704 - (y + 0.5) * 13.4828",
            "scaleX": 623 / 45, "scaleY": 391 / 29,
            "calibration": "estimated from segmented silhouette bounding box and 45x29 grid",
        },
        "top": {
            "u": "z", "v": "x",
            "px": "2591 - ((z + 0.5) - 3.5) * (1021 / 94)",
            "py": "224 + (x + 0.5) * 11.5333",
            "scaleZ": 1021 / 94, "scaleX": 519 / 45,
            "calibration": "estimated from the measured 94-block body envelope (z≈3.5..97.5) and segmented top-view silhouette bounds; not a camera fit",
        },
        "left": {
            "u": "z", "v": "y",
            "px": f"{left[0]['x']} + (75.5 - (z + 0.5)) * {left_scale}",
            "py": "1294 - (y + 0.5) * 10.9655",
            "scaleZ": left_scale, "scaleY": 318 / 29,
            "calibration": "longitudinal scale measured from orange wheel centres; vertical scale estimated from silhouette height",
        },
        "right": {
            "u": "z", "v": "y",
            "px": f"{right[1]['x']} + ((z + 0.5) - 75.5) * {right_scale}",
            "py": "1294 - (y + 0.5) * 10.9655",
            "scaleZ": right_scale, "scaleY": 318 / 29,
            "calibration": "longitudinal scale measured from orange wheel centres; vertical scale estimated from silhouette height",
        },
    }
    # Derive target end stations from each side-panel silhouette endpoint.
    side_limits = {}
    for side_name, side_crop, side_wheel_x, side_scale, front_is_right in (
        ("left", CROPS["left"], left[0]["x"], left_scale, False),
        ("right", CROPS["right"], right[1]["x"], right_scale, True),
    ):
        x_min, _, x_max, _ = masks[side_name]["bbox"]
        if front_is_right:
            z_front_end = 75.5 + (x_max - side_wheel_x) / side_scale
            z_rear_end = 75.5 + (x_min - side_wheel_x) / side_scale
        else:
            z_front_end = 75.5 - (x_min - side_wheel_x) / side_scale
            z_rear_end = 75.5 - (x_max - side_wheel_x) / side_scale
        side_limits[side_name] = {
            "frontEndZ": round(z_front_end, 2),
            "rearEndZ": round(z_rear_end, 2),
            "bodyLengthBlocks": round(z_front_end - z_rear_end, 2),
        }
    transforms["anchors"] = {
        "rearWheelZ": rear_z, "frontWheelZ": front_z, "wheelbaseBlocks": 54,
        "leftWheelCentres": left, "rightWheelCentres": right,
        "leftPixelsPerBlock": left_scale, "rightPixelsPerBlock": right_scale,
        "sideViewDerivedBodyLimits": side_limits,
        "topViewBodyExtentAssumption": "z≈3.5..97.5 derived from both side-view silhouette bounds; longitudinal top scale uses 94 blocks",
    }
    return transforms


def pixel_for(view, cell, transform):
    x, y, z = cell
    if view == "front":
        return 127 + (x + 0.5) * (616 / 45), 704 - (y + 0.5) * (392 / 29)
    if view == "rear":
        return 848 + (x + 0.5) * (623 / 45), 704 - (y + 0.5) * (391 / 29)
    if view == "top":
        return 2591 - ((z + 0.5) - 3) * (1021 / 94), 224 + (x + 0.5) * (519 / 45)
    if view == "left":
        a = transform["anchors"]
        return (a["leftWheelCentres"][0]["x"] +
                (75.5 - (z + 0.5)) * a["leftPixelsPerBlock"],
                1294 - (y + 0.5) * (318 / 29))
    if view == "right":
        a = transform["anchors"]
        return (a["rightWheelCentres"][1]["x"] +
                ((z + 0.5) - 75.5) * a["rightPixelsPerBlock"],
                1294 - (y + 0.5) * (318 / 29))
    raise KeyError(view)


def render_projected_mask(view, projected, panel, transforms):
    x1, y1, x2, y2 = panel["crop"]
    image = np.zeros((y2 - y1, x2 - x1), dtype=np.uint8)
    anchors = transforms["anchors"]
    scales = {
        "front": (616 / 45, 392 / 29),
        "rear": (623 / 45, 391 / 29),
        "top": (1021 / 94, 519 / 45),
        "left": (anchors["leftPixelsPerBlock"], 318 / 29),
        "right": (anchors["rightPixelsPerBlock"], 318 / 29),
    }
    cell_w, cell_h = scales[view]
    for point in projected:
        if view in ("front", "rear"):
            representative = (point[0], point[1], 0)
        elif view == "top":
            representative = (point[0], 0, point[1])
        else:
            representative = (0, point[1], point[0])
        px, py = pixel_for(view, representative, transforms)
        xa = max(0, int(np.floor(px - cell_w / 2)) - x1)
        xb = min(image.shape[1] - 1, int(np.ceil(px + cell_w / 2)) - x1)
        ya = max(0, int(np.floor(py - cell_h / 2)) - y1)
        yb = min(image.shape[0] - 1, int(np.ceil(py + cell_h / 2)) - y1)
        if xb >= xa and yb >= ya:
            cv2.rectangle(image, (xa, ya), (xb, yb), 255, thickness=cv2.FILLED)
    return image


def projection_masks(occupied):
    output = {v: set() for v in ("front", "rear", "top", "left", "right")}
    for x, y, z in occupied:
        output["front"].add((x, y))
        output["rear"].add((x, y))
        output["top"].add((x, z))
        output["left"].add((z, y))
        output["right"].add((z, y))
    return output


def sample_distance(panel, px, py):
    x1, y1, x2, y2 = panel["crop"]
    ix, iy = int(round(px)) - x1, int(round(py)) - y1
    dist = panel["outsideDistance"]
    if ix < 0 or iy < 0 or ix >= dist.shape[1] or iy >= dist.shape[0]:
        return 999.0
    return float(dist[iy, ix])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
    image = cv2.imread(str(REFERENCE_PATH))
    if image is None:
        raise RuntimeError("Could not read approved five-view reference")
    height, width = image.shape[:2]
    if (width, height) != (2688, 1512):
        raise RuntimeError(f"Reference dimensions changed: {(width,height)}")

    panels = {v: extract_mask(image, v) for v in ("front", "rear", "top", "left", "right")}
    wheel_centres = {v: orange_wheel_centres(image, v) for v in ("left", "right")}
    transforms = build_transforms(panels, wheel_centres)
    parts, token_counts, errors = expand_model(data)
    unique_cells = set().union(*parts.values())
    owner_count = defaultdict(int)
    for part_cells in parts.values():
        for cell in part_cells:
            owner_count[cell] += 1
    overlap_cells = sum(1 for n in owner_count.values() if n > 1)

    # Non-armour materials are protected. Report their disagreements, never auto-delete them.
    report = {
        "status": "NO-EDIT DIAGNOSTIC ONLY",
        "referenceFile": "reference/REFERENCE_01_FIVE_VIEW.jpg",
        "referenceSha": REF_SHAS["REFERENCE_01_FIVE_VIEW.jpg"],
        "imageSize": [width, height],
        "modelVersion": data.get("version"),
        "modelGrid": data.get("gridSize"),
        "voxelSize": data.get("voxelSize"),
        "storedTokenCounts": token_counts,
        "tokenErrors": errors,
        "fullModelUniqueCells": len(unique_cells),
        "overlapCellsBetweenParts": overlap_cells,
        "fullModelCellsByPart": {k: len(v) for k, v in parts.items()},
        "segmentation": {
            "method": "grayscale < 238, 7x7 morphological close, largest external contour over 500 pixels filled",
            "warning": "This is an initial automated mask, not a hand-verified or pixel-perfect segmentation.",
        },
        "panelMasks": {
            v: {
                "crop": list(panels[v]["crop"]),
                "bbox": panels[v]["bbox"],
                "maskPixels": panels[v]["maskPixels"],
                "largestContourArea": panels[v]["largestContourArea"],
                "componentCountOver500px": panels[v]["componentCountOver500px"],
            } for v in panels
        },
        "calibration": transforms,
        "outsideMaskByPartAndView": {},
        "thresholdsPixels": [0.5, 2.0, 5.0],
        "limits": [
            "Longitudinal side-view scales are measured from orange wheel centres and the fixed 54-block wheelbase.",
            "Front, rear, top and vertical side-view scales remain estimated from silhouette bounds and grid dimensions.",
            "The masks are silhouette constraints; they cannot identify hidden concave surfaces or depth by themselves.",
            "Any non-armour disagreement is reported as a protected-detail conflict and is not an instruction to delete or move that material.",
            "This is a no-edit diagnostic. No candidate geometry is created."
        ],
    }

    for part, cells in parts.items():
        report["outsideMaskByPartAndView"][part] = {}
        for view in ("front", "rear", "top", "left", "right"):
            counts = {str(t): 0 for t in report["thresholdsPixels"]}
            max_distance = 0.0
            outside5 = []
            projected = defaultdict(list)
            for cell in sorted(cells):
                x, y, z = cell
                if view in ("front", "rear"):
                    projected[(x, y)].append(cell)
                elif view == "top":
                    projected[(x, z)].append(cell)
                else:
                    projected[(z, y)].append(cell)
            projected_counts = {str(t): 0 for t in report["thresholdsPixels"]}
            for point, source_cells in projected.items():
                representative = source_cells[0]
                px, py = pixel_for(view, representative, transforms)
                dist = sample_distance(panels[view], px, py)
                max_distance = max(max_distance, dist)
                for threshold in report["thresholdsPixels"]:
                    if dist > threshold:
                        counts[str(threshold)] += len(source_cells)
                        projected_counts[str(threshold)] += 1
                if dist > 5.0:
                    outside5.append({
                        "projectedPoint": list(point),
                        "representativeVoxel": list(representative),
                        "voxelsAtProjectedPoint": len(source_cells),
                        "pixel": [round(px, 1), round(py, 1)],
                        "distanceOutsidePixels": round(dist, 1),
                    })
            bounds = None
            if outside5:
                points = [v["representativeVoxel"] for v in outside5]
                bounds = [[min(p[i] for p in points) for i in range(3)],
                          [max(p[i] for p in points) for i in range(3)]]
            report["outsideMaskByPartAndView"][part][view] = {
                "totalCells": len(cells),
                "uniqueProjectedPixels": len(projected),
                "outsideCells": counts,
                "outsideProjectedPixels": projected_counts,
                "maxOutsideDistancePixels": round(max_distance, 2),
                "outside5pxGridBounds": bounds,
                "outside5pxExamples": outside5[:20],
            }

    # Compare unique full-car silhouette masks against the five reference masks.
    all_occupied = set().union(*parts.values())
    projected = projection_masks(all_occupied)
    report["silhouetteComparison"] = {}
    for view in ("front", "rear", "top", "left", "right"):
        model_mask = render_projected_mask(view, projected[view], panels[view], transforms) > 0
        reference_mask = panels[view]["mask"] > 0
        intersection = int(np.logical_and(model_mask, reference_mask).sum())
        union = int(np.logical_or(model_mask, reference_mask).sum())
        model_pixels = int(model_mask.sum())
        reference_pixels = int(reference_mask.sum())
        report["silhouetteComparison"][view] = {
            "modelProjectedPixels": model_pixels,
            "referenceMaskPixels": reference_pixels,
            "intersectionPixels": intersection,
            "unionPixels": union,
            "intersectionOverUnion": round(intersection / union, 4) if union else 1.0,
            "modelPrecision": round(intersection / model_pixels, 4) if model_pixels else 1.0,
            "referenceRecall": round(intersection / reference_pixels, 4) if reference_pixels else 1.0,
            "calibration": "Longitudinal side transforms are wheelbase-anchored; other panel scales are estimated. This score is diagnostic, not a calibrated quality grade.",
        }
    report["protectedMaterialParts"] = [k for k in parts if k != "a"]
    report["protectedDetailConflicts"] = {
        p: report["outsideMaskByPartAndView"][p]
        for p in parts if p != "a"
    }

    # Save binary masks for reproducibility and a small panel sheet for human inspection.
    for view, panel in panels.items():
        cv2.imwrite(str(OUT / f"mask-{view}.png"), panel["mask"])
    contact = np.full((600, 1600), 18, dtype=np.uint8)
    placements = {
        "front": (20, 30, 330, 260), "rear": (350, 30, 660, 260),
        "top": (680, 30, 900, 260), "left": (20, 320, 770, 590),
        "right": (800, 320, 1550, 590),
    }
    for view, panel in panels.items():
        x1, y1, x2, y2 = placements[view]
        mask = panel["mask"]
        resized = cv2.resize(mask, (x2-x1, y2-y1), interpolation=cv2.INTER_NEAREST)
        contact[y1:y2, x1:x2] = resized
    cv2.imwrite(str(OUT / "reference-mask-contact-sheet.png"), contact)

    (OUT / "mask-calibration.json").write_text(json.dumps(transforms, indent=2) + "\n")
    (OUT / "mask-analysis-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({
        "status": report["status"],
        "imageSize": report["imageSize"],
        "wheelCentres": wheel_centres,
        "longitudinalScales": {
            "left": transforms["anchors"]["leftPixelsPerBlock"],
            "right": transforms["anchors"]["rightPixelsPerBlock"],
        },
        "panelBboxes": {v: panels[v]["bbox"] for v in panels},
        "tokenErrors": len(errors),
        "storedTokens": sum(token_counts.values()),
        "reports": [
            str(OUT / "mask-calibration.json"),
            str(OUT / "mask-analysis-report.json"),
            str(OUT / "reference-mask-contact-sheet.png"),
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
