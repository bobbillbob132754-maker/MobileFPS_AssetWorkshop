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
    "hero_three_quarter": "direct source view",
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


def largest_component(mask: np.ndarray) -> np.ndarray:
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    assert count > 1, "No rifle silhouette was found in the hero render"
    index = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return labels == index


def compare_reference_silhouette(render_path: Path) -> dict:
    """Compare the main rendered body silhouette to the exact reference's binary mask."""
    reference = json.loads(REFERENCE_MASK.read_text(encoding="utf-8"))
    assert reference["reference_sha256"] == "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"
    width, height = int(reference["width"]), int(reference["height"])
    polygon = np.asarray(reference["target_polygon_px"], dtype=np.int32)
    assert polygon.ndim == 2 and polygon.shape[1] == 2 and len(polygon) >= 100
    target_u8 = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(target_u8, [polygon.reshape((-1, 1, 2))], 1)
    target = target_u8.astype(bool)
    render_width, render_height = 1600, 900
    target_image = Image.fromarray((target * 255).astype(np.uint8))
    target_resized = np.asarray(target_image.resize((render_width, render_height), Image.Resampling.NEAREST)) > 0

    rgb = np.asarray(Image.open(render_path).convert("RGB"))
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    maximum = rgb.max(axis=2)
    segmentation = reference["segmentation"]
    mask = (maximum < int(segmentation["max_rgb_below"])) | (
        (hsv[:, :, 1] > int(segmentation["saturation_above"])) &
        (hsv[:, :, 2] < int(segmentation["value_below"]))
    )
    x0, y0, x1, y1 = segmentation["roi"]
    sx, sy = render_width / width, render_height / height
    crop = np.zeros_like(mask, dtype=bool)
    crop[round(y0 * sy):round(y1 * sy), round(x0 * sx):round(x1 * sx)] = True
    rendered_component = largest_component(mask & crop)

    intersection = int(np.logical_and(target_resized, rendered_component).sum())
    union = int(np.logical_or(target_resized, rendered_component).sum())
    iou = intersection / max(union, 1)
    target_area = int(target_resized.sum())
    rendered_area = int(rendered_component.sum())
    ty, tx = np.where(target_resized)
    ry, rx = np.where(rendered_component)
    target_bbox = [int(tx.min()), int(ty.min()), int(tx.max()), int(ty.max())]
    render_bbox = [int(rx.min()), int(ry.min()), int(rx.max()), int(ry.max())]
    tw, th = target_bbox[2] - target_bbox[0] + 1, target_bbox[3] - target_bbox[1] + 1
    rw, rh = render_bbox[2] - render_bbox[0] + 1, render_bbox[3] - render_bbox[1] + 1
    bbox_intersection_w = max(0, min(target_bbox[2], render_bbox[2]) - max(target_bbox[0], render_bbox[0]) + 1)
    bbox_intersection_h = max(0, min(target_bbox[3], render_bbox[3]) - max(target_bbox[1], render_bbox[1]) + 1)
    bbox_intersection = bbox_intersection_w * bbox_intersection_h
    bbox_union = tw * th + rw * rh - bbox_intersection
    bbox_iou = bbox_intersection / max(bbox_union, 1)
    return {
        "method": "largest-component silhouette IoU after matching RGB/HSV segmentation",
        "reference_sha256": reference["reference_sha256"],
        "render": render_path.name,
        "mask_iou": round(iou, 4),
        "bbox_iou": round(bbox_iou, 4),
        "target_bbox_1600x900": target_bbox,
        "render_bbox_1600x900": render_bbox,
        "target_area_px": target_area,
        "render_area_px": rendered_area,
        "width_ratio_render_to_reference": round(rw / max(tw, 1), 4),
        "height_ratio_render_to_reference": round(rh / max(th, 1), 4),
    }


def main() -> None:
    blend = ASSET / "magenta_pulse_assault_rifle.blend"
    glb_path = ASSET / "magenta_pulse_assault_rifle.glb"
    assert blend.is_file() and blend.stat().st_size > 1_000_000
    assert glb_path.is_file() and glb_path.stat().st_size > 500_000
    assert REFERENCE_MASK.is_file(), "Reference silhouette mask is missing"
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    assert audit["asset_id"] == "WPN-001"
    assert audit["stage"].startswith("Stage 2")
    assert audit["reference_sha256"] == "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"
    assert audit["grid_size_m"] > 0
    assert audit["vertices"] >= 30_000, audit["vertices"]
    assert audit["faces"] >= 10_000, audit["faces"]
    assert audit["mesh_objects"] >= 16, audit["mesh_objects"]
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
    assert len(meshes) >= 16, len(meshes)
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
        if view != "hero_three_quarter":
            assert classification == "inferred"
        if view == "hero_three_quarter":
            comparisons.append(compare_reference_silhouette(render))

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
