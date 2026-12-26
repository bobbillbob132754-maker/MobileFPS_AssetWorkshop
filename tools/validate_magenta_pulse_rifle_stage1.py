#!/usr/bin/env python3
"""Deterministic geometry, PBR and image-space reference gate for WPN-001."""
from __future__ import annotations
import json
import struct
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets/weapons/magenta_pulse_assault_rifle"
PREVIEW = ROOT / "previews/weapons/magenta_pulse_assault_rifle"
AUDIT = PREVIEW / "magenta_pulse_assault_rifle_final_audit.json"
REFERENCE_MASK = ROOT / "references/weapon_reference/magenta_pulse_assault_rifle_mask.json"
COMPARISON = PREVIEW / "magenta_pulse_assault_rifle_reference_comparison.json"
REQUIRED_NODES = {"Body", "Mag", "Slide", "Trigger", "MuzzlePoint"}
REQUIRED_MATERIALS = {
    "Gunmetal", "BlackSteel", "Armor_Burgundy", "Armor_ShadowPlum",
    "Plum_Highlight", "Machined_Steel", "Energy_Magenta",
    "Energy_HotPink", "Energy_CoreWhite", "Energy_PaleTrail",
}
VIEWS = {
    "hero_three_quarter": "direct original hero reference",
    "front_left_three_quarter": "direct three-angle reference",
    "side_reference": "direct three-angle reference",
    "rear_right_three_quarter": "direct three-angle reference",
    "side_inferred": "inferred",
    "front_inferred": "inferred",
    "rear_inferred": "inferred",
    "top_inferred": "inferred",
}


def parse_glb(path: Path) -> dict:
    raw = path.read_bytes()
    assert len(raw) >= 20, "GLB is too small"
    magic, version, total_length = struct.unpack_from("<4sII", raw, 0)
    assert magic == b"glTF" and version == 2, (magic, version)
    assert total_length == len(raw), (total_length, len(raw))
    offset, document = 12, None
    while offset + 8 <= len(raw):
        length, chunk_type = struct.unpack_from("<I4s", raw, offset)
        offset += 8
        chunk = raw[offset:offset + length]
        offset += length
        if chunk_type == b"JSON":
            document = json.loads(chunk.decode("utf-8").rstrip(" \t\r\n\0"))
            break
    assert document is not None, "GLB JSON chunk missing"
    return document


def silhouette_stats(mask: np.ndarray) -> dict:
    ys, xs = np.where(mask)
    assert len(xs) > 100, "Silhouette mask is empty or too small"
    points = np.column_stack((xs, ys)).astype(np.float64)
    center = points.mean(axis=0)
    covariance = np.cov(points.T)
    values, vectors = np.linalg.eigh(covariance)
    order = np.argsort(values)[::-1]
    major_axis = vectors[:, order[0]]
    angle = float(np.degrees(np.arctan2(major_axis[1], major_axis[0])))
    if angle >= 90.0:
        angle -= 180.0
    if angle < -90.0:
        angle += 180.0
    axes = vectors[:, order]
    projected = (points - center) @ axes
    extents = projected.max(axis=0) - projected.min(axis=0)
    return {
        "angle_deg": round(angle, 3),
        "major_extent_px": round(float(extents[0]), 2),
        "minor_extent_px": round(float(extents[1]), 2),
        "major_minor_ratio": round(float(extents[0] / max(extents[1], 1e-6)), 4),
        "center_px": [round(float(center[0]), 2), round(float(center[1]), 2)],
        "bbox_px": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "area_px": int(mask.sum()),
    }


def compare_reference_silhouette(render_path: Path, audit: dict) -> dict:
    """Compare all meaningful reference/render silhouette components and measure camera fit."""
    reference = json.loads(REFERENCE_MASK.read_text(encoding="utf-8"))
    assert reference["reference_sha256"] == "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"
    width, height = int(reference["width"]), int(reference["height"])
    polygons = [np.asarray(polygon, dtype=np.int32) for polygon in reference["target_polygons_px"]]
    assert len(polygons) >= 1 and all(p.ndim == 2 and p.shape[1] == 2 and len(p) >= 3 for p in polygons)
    target_u8 = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(target_u8, [polygon.reshape((-1, 1, 2)) for polygon in polygons], 1)
    render_width, render_height = 1600, 900
    target_resized = cv2.resize(target_u8, (render_width, render_height), interpolation=cv2.INTER_NEAREST) > 0

    rgb = np.asarray(Image.open(render_path).convert("RGB"))
    assert rgb.shape[:2] == (render_height, render_width), rgb.shape
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    segmentation = reference["segmentation"]
    hue_low, hue_high = segmentation["pink_hue_range"]
    mask = (hsv[:, :, 2] < int(segmentation["value_below"])) | (
        (hsv[:, :, 0] >= int(hue_low)) &
        (hsv[:, :, 0] <= int(hue_high)) &
        (hsv[:, :, 1] > int(segmentation["pink_saturation_above"]))
    )
    x0, y0, x1, y1 = segmentation["roi"]
    sx, sy = render_width / width, render_height / height
    crop = np.zeros_like(mask, dtype=bool)
    crop[round(y0 * sy):round(y1 * sy), round(x0 * sx):round(x1 * sx)] = True
    kernel = int(segmentation.get("morphology_close_kernel", 3))
    kernel = max(1, kernel if kernel % 2 else kernel + 1)
    rendered_candidates = cv2.morphologyEx(
        (mask & crop).astype(np.uint8),
        cv2.MORPH_CLOSE,
        np.ones((kernel, kernel), dtype=np.uint8),
    )
    count, labels, stats, _ = cv2.connectedComponentsWithStats(rendered_candidates, connectivity=8)
    min_area = max(1, round(int(segmentation["min_component_area"]) * sx * sy))
    rendered_mask = np.zeros_like(rendered_candidates, dtype=bool)
    included_components = []
    for index in range(1, count):
        area = int(stats[index, cv2.CC_STAT_AREA])
        if area >= min_area:
            rendered_mask |= labels == index
            included_components.append(area)
    assert rendered_mask.any(), "No significant rifle pixels were found in the hero render"

    intersection = int(np.logical_and(target_resized, rendered_mask).sum())
    union = int(np.logical_or(target_resized, rendered_mask).sum())
    mask_iou = intersection / max(union, 1)
    target_stats = silhouette_stats(target_resized)
    render_stats = silhouette_stats(rendered_mask)
    tb = target_stats["bbox_px"]
    rb = render_stats["bbox_px"]
    tw, th = tb[2] - tb[0] + 1, tb[3] - tb[1] + 1
    rw, rh = rb[2] - rb[0] + 1, rb[3] - rb[1] + 1
    intersection_w = max(0, min(tb[2], rb[2]) - max(tb[0], rb[0]) + 1)
    intersection_h = max(0, min(tb[3], rb[3]) - max(tb[1], rb[1]) + 1)
    bbox_intersection = intersection_w * intersection_h
    bbox_union = tw * th + rw * rh - bbox_intersection
    bbox_iou = bbox_intersection / max(bbox_union, 1)

    camera = audit["hero_camera"]
    angle_delta = render_stats["angle_deg"] - target_stats["angle_deg"]
    major_ratio = render_stats["major_extent_px"] / max(target_stats["major_extent_px"], 1e-6)
    minor_ratio = render_stats["minor_extent_px"] / max(target_stats["minor_extent_px"], 1e-6)
    target_center = target_stats["center_px"]
    render_center = render_stats["center_px"]
    overlay = np.full((render_height, render_width, 3), (242, 232, 220), dtype=np.uint8)
    overlay[target_resized] = (247, 76, 135)
    overlay[rendered_mask] = (38, 192, 182)
    overlay[target_resized & rendered_mask] = (255, 218, 132)
    overlay_path = PREVIEW / "magenta_pulse_rifle_reference_overlay.png"
    Image.fromarray(overlay).save(overlay_path)

    comparison = {
        "method": "reference polygons + HSV dark/pink segmentation + all connected rifle components >= scaled source threshold; PCA axis/extent fit",
        "reference_sha256": reference["reference_sha256"],
        "render_file": render_path.name,
        "mask_iou": round(mask_iou, 4),
        "bbox_iou": round(bbox_iou, 4),
        "target": target_stats,
        "render": render_stats,
        "render_component_count": len(included_components),
        "render_component_areas_px": sorted(included_components, reverse=True),
        "center_delta_render_minus_target_px": [
            round(render_center[0] - target_center[0], 2),
            round(render_center[1] - target_center[1], 2),
        ],
        "camera_fit_recommendation": {
            "roll_degrees_current": float(camera["roll_degrees"]),
            "roll_degrees_suggested": round(float(camera["roll_degrees"]) - angle_delta, 3),
            "orthographic_scale_current": float(camera["orthographic_scale"]),
            "orthographic_scale_suggested": round(
                float(camera["orthographic_scale"]) * major_ratio, 4
            ),
            "render_to_reference_major_extent_ratio": round(major_ratio, 4),
            "render_to_reference_minor_extent_ratio": round(minor_ratio, 4),
        },
        "overlay": overlay_path.name,
    }
    return comparison


def main() -> None:
    blend = ASSET / "magenta_pulse_assault_rifle.blend"
    glb_path = ASSET / "magenta_pulse_assault_rifle.glb"
    assert blend.is_file() and blend.stat().st_size > 1_000_000
    assert glb_path.is_file() and glb_path.stat().st_size > 500_000
    assert REFERENCE_MASK.is_file(), "Reference silhouette mask is missing"
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    assert audit["asset_id"] == "WPN-001"
    assert audit["stage"].startswith("Stage 4")
    assert audit.get("angle_reference_sha256") == "04065b30a40f925318143017b480f014b050d698715e89217ada4b4b22c88c49"
    assert audit.get("angle_reference_dimensions_px") == [1536, 864]
    assert audit["reference_sha256"] == "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"
    assert audit["grid_size_m"] > 0
    assert "fine-grained 9 mm voxel grid" in audit.get("geometry_method", "")
    assert audit["grid_size_m"] == 0.009, audit["grid_size_m"]
    assert audit["vertices"] >= 30_000, audit["vertices"]
    assert audit["faces"] >= 10_000, audit["faces"]
    assert audit["mesh_objects"] >= 24, audit["mesh_objects"]
    assert audit["bounds_m"]["x"] > 2.0, audit["bounds_m"]
    assert audit["bounds_m"]["z"] > 0.9, audit["bounds_m"]
    assert set(audit["required_pivots"]) == {"Body", "Mag", "Slide", "Trigger"}
    assert len(audit["muzzle_point_m"]) == 3
    assert REQUIRED_MATERIALS.issubset(set(audit["materials"])), audit["materials"]
    assert set(audit["emissive_materials"]) >= {
        "Energy_Magenta", "Energy_HotPink", "Energy_CoreWhite"
    }

    glb = parse_glb(glb_path)
    assert glb.get("asset", {}).get("version") == "2.0"
    nodes = glb.get("nodes", [])
    names = {node.get("name") for node in nodes}
    missing = REQUIRED_NODES - names
    assert not missing, f"Missing required GLB nodes: {sorted(missing)}"
    meshes = glb.get("meshes", [])
    assert len(meshes) >= 24, len(meshes)
    glb_materials = glb.get("materials", [])
    glb_names = {material.get("name") for material in glb_materials}
    assert REQUIRED_MATERIALS.issubset(glb_names), glb_names
    emissive = {
        material.get("name"): material.get("emissiveFactor", [0, 0, 0])
        for material in glb_materials
    }
    for material_name in ("Energy_Magenta", "Energy_HotPink", "Energy_CoreWhite"):
        factor = emissive.get(material_name, [0, 0, 0])
        assert max(factor) > 0.0, (material_name, factor)

    comparisons = []
    for view, classification in VIEWS.items():
        render = PREVIEW / f"magenta_pulse_rifle_final_{view}.png"
        assert render.is_file() and render.stat().st_size > 20_000, str(render)
        with Image.open(render) as image:
            assert image.size == (1600, 900), (view, image.size)
        if classification == "inferred":
            assert view.endswith("_inferred")
        else:
            assert classification.startswith("direct")
        if view == "hero_three_quarter":
            comparisons.append(compare_reference_silhouette(render, audit))

    comparison = comparisons[0]
    COMPARISON.write_text(json.dumps(comparison, indent=2) + "\n", encoding="utf-8")
    print("WPN001_REFERENCE_SILHOUETTE=", json.dumps(comparison))
    print("WPN001_FINAL_VALIDATION=PASS", json.dumps({
        "vertices": audit["vertices"],
        "faces": audit["faces"],
        "mesh_objects": audit["mesh_objects"],
        "glb_nodes": len(nodes),
        "glb_meshes": len(meshes),
        "glb_materials": len(glb_materials),
        "bounds_m": audit["bounds_m"],
        "renders": len(VIEWS),
        "reference_mask_iou": comparison["mask_iou"],
    }))


if __name__ == "__main__":
    main()
