#!/usr/bin/env python3
"""Compare two Obsidian Circuit voxel models without modifying either input.

Checks tokens, viewer mirroring, occupied-cell overlap, per-material exposed faces,
3D added/removed cells, and five orthographic projection differences.

Optional reference overlays need Pillow and a user-supplied panel calibration JSON.
The script does not make a 3D preview or calibrate perspective cameras.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

DIRECTIONS = {
    "top": (0, 1, 0),
    "bottom": (0, -1, 0),
    "front": (0, 0, 1),
    "rear": (0, 0, -1),
    "right": (1, 0, 0),
    "left": (-1, 0, 0),
}
VIEWS = ("front", "rear", "top", "left", "right")


def cell_key(x: int, y: int, z: int) -> tuple[int, int, int]:
    return x, y, z


def parse_token(token: str) -> tuple[int, int, int, int, int, int]:
    if len(token) != 7:
        raise ValueError("token must contain exactly seven characters")
    if not token[0].isalnum() or not token[1].isalnum():
        raise ValueError("x and y must be base-36 characters")
    if not token[2:4].isdigit():
        raise ValueError("z must contain two decimal digits")
    if not all(ch.isalnum() for ch in token[4:7]):
        raise ValueError("dx, dy and dz must be base-36 characters")
    x, y = int(token[0], 36), int(token[1], 36)
    z = int(token[2:4], 10)
    dx, dy, dz = (int(token[i], 36) for i in (4, 5, 6))
    if min(dx, dy, dz) < 1:
        raise ValueError("cuboid dimensions must be positive")
    return x, y, z, dx, dy, dz


def expand_model(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    grid = data.get("gridSize", [45, 29, 100])
    if not isinstance(grid, list) or len(grid) != 3:
        raise ValueError(f"{path}: gridSize must contain width, height and length")
    width, height, length = (int(v) for v in grid)
    if (width, height, length) != (45, 29, 100):
        raise ValueError(f"{path}: expected 45 x 29 x 100 grid, got {grid}")

    per_part: dict[str, set[tuple[int, int, int]]] = {}
    token_counts: dict[str, int] = {}
    rendered_box_counts: dict[str, int] = {}
    errors: list[str] = []
    duplicate_cells: Counter[str] = Counter()

    for part, groups in data.get("vox", {}).items():
        cells: set[tuple[int, int, int]] = set()
        tokens = [t for group in groups for t in str(group).split()]
        token_counts[part] = len(tokens)
        rendered_box_counts[part] = 0
        for token in tokens:
            try:
                x, y, z, dx, dy, dz = parse_token(token)
            except (ValueError, TypeError) as exc:
                errors.append(f"{part}:{token}: {exc}")
                continue
            if (x < 0 or y < 0 or z < 0 or x + dx > 23 or
                    y + dy > height or z + dz > length):
                errors.append(f"{part}:{token}: outside the half-model grid")
                continue

            rendered_box_counts[part] += 1
            placements = [(x, y, z, dx, dy, dz)]
            # Copy the viewer's exact mirror formula; do not replace with x -> 44-x.
            mirror_x0 = max(23, 44 - (x + dx - 1))
            mirror_x1 = 45 - x
            if mirror_x1 > mirror_x0:
                placements.append((mirror_x0, y, z, mirror_x1 - mirror_x0, dy, dz))
                rendered_box_counts[part] += 1

            for px, py, pz, sx, sy, sz in placements:
                for xx in range(px, px + sx):
                    for yy in range(py, py + sy):
                        for zz in range(pz, pz + sz):
                            key = cell_key(xx, yy, zz)
                            if key in cells:
                                duplicate_cells[part] += 1
                            cells.add(key)
        per_part[part] = cells

    owners: dict[tuple[int, int, int], set[str]] = defaultdict(set)
    for part, cells in per_part.items():
        for cell in cells:
            owners[cell].add(part)
    overlaps = [
        {"cell": list(cell), "parts": sorted(parts)}
        for cell, parts in owners.items() if len(parts) > 1
    ]
    occupied = set(owners)

    exposed: dict[str, Counter[str]] = {
        part: Counter() for part in per_part
    }
    for part, cells in per_part.items():
        for x, y, z in cells:
            for direction, (dx, dy, dz) in DIRECTIONS.items():
                neighbour = (x + dx, y + dy, z + dz)
                if neighbour not in occupied:
                    exposed[part][direction] += 1

    return {
        "path": str(path),
        "version": data.get("version"),
        "voxelSize": data.get("voxelSize"),
        "gridSize": grid,
        "tokenCounts": token_counts,
        "renderedBoxCounts": rendered_box_counts,
        "totalTokens": sum(token_counts.values()),
        "totalRenderedBoxes": sum(rendered_box_counts.values()),
        "partCells": per_part,
        "occupiedCells": occupied,
        "exposedFaces": {k: dict(v) for k, v in exposed.items()},
        "malformedOrOutOfBounds": errors,
        "duplicateCellsWithinPart": dict(duplicate_cells),
        "overlaps": overlaps,
    }


def project(occupied: set[tuple[int, int, int]]) -> dict[str, set[tuple[int, int]]]:
    """Return visible occupancy masks in the viewer's x/y/z convention."""
    by_xy: dict[tuple[int, int], list[int]] = defaultdict(list)
    by_xz: dict[tuple[int, int], list[int]] = defaultdict(list)
    by_yz: dict[tuple[int, int], list[int]] = defaultdict(list)
    for x, y, z in occupied:
        by_xy[(x, y)].append(z)
        by_xz[(x, z)].append(y)
        by_yz[(y, z)].append(x)

    front = set(by_xy)
    rear = set(by_xy)
    top = set(by_xz)
    left = set(by_yz)
    right = set(by_yz)
    return {
        "front": front,
        "rear": rear,
        "top": top,
        "left": left,
        "right": right,
    }


def compare(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    if baseline["gridSize"] != candidate["gridSize"]:
        raise ValueError("Baseline and candidate grid sizes differ")
    if baseline["voxelSize"] != candidate["voxelSize"]:
        raise ValueError("Baseline and candidate voxel sizes differ")

    base_cells = baseline["occupiedCells"]
    cand_cells = candidate["occupiedCells"]
    added = cand_cells - base_cells
    removed = base_cells - cand_cells
    union = base_cells | cand_cells
    intersection = base_cells & cand_cells

    base_projection = project(base_cells)
    cand_projection = project(cand_cells)
    projection_delta = {}
    for view in VIEWS:
        projection_delta[view] = {
            "baselineCells": len(base_projection[view]),
            "candidateCells": len(cand_projection[view]),
            "candidateOnly": len(cand_projection[view] - base_projection[view]),
            "baselineOnly": len(base_projection[view] - cand_projection[view]),
        }

    all_parts = sorted(set(baseline["tokenCounts"]) | set(candidate["tokenCounts"]))
    part_changes = {}
    exposure_changes = {}
    for part in all_parts:
        before = baseline["exposedFaces"].get(part, {})
        after = candidate["exposedFaces"].get(part, {})
        directions = sorted(set(before) | set(after))
        exposure_changes[part] = {
            d: {"baseline": before.get(d, 0), "candidate": after.get(d, 0),
                "change": after.get(d, 0) - before.get(d, 0)}
            for d in directions
        }
        part_changes[part] = {
            "baselineTokens": baseline["tokenCounts"].get(part, 0),
            "candidateTokens": candidate["tokenCounts"].get(part, 0),
            "baselineRenderedBoxes": baseline["renderedBoxCounts"].get(part, 0),
            "candidateRenderedBoxes": candidate["renderedBoxCounts"].get(part, 0),
            "baselineCells": len(baseline["partCells"].get(part, set())),
            "candidateCells": len(candidate["partCells"].get(part, set())),
        }

    return {
        "baseline": {k: baseline[k] for k in (
            "path", "version", "totalTokens", "totalRenderedBoxes",
            "malformedOrOutOfBounds", "duplicateCellsWithinPart", "overlaps")},
        "candidate": {k: candidate[k] for k in (
            "path", "version", "totalTokens", "totalRenderedBoxes",
            "malformedOrOutOfBounds", "duplicateCellsWithinPart", "overlaps")},
        "occupancy": {
            "baselineCells": len(base_cells),
            "candidateCells": len(cand_cells),
            "commonCells": len(intersection),
            "candidateOnlyCellsAdded": len(added),
            "baselineOnlyCellsRemoved": len(removed),
            "intersectionOverUnion": len(intersection) / len(union) if union else 1.0,
        },
        "projectionDifferences": projection_delta,
        "partTokenAndCellCounts": part_changes,
        "exposedFaceChanges": exposure_changes,
        "differenceMapConvention": {
            "red": "candidate-only cells (extra geometry)",
            "blue": "baseline-only cells (geometry missing from candidate)",
        },
        "limits": [
            "Five orthographic projection masks do not provide perspective-camera calibration.",
            "Exposed-face counts are occlusion diagnostics, not visual-quality scores.",
            "A matching 3D occupancy grid does not prove that materials or lighting look correct.",
            "Interactive viewer, orbit/zoom, console and real-phone checks remain separate.",
        ],
    }


def render_reference_images(
    reference_path: Path, layout_path: Path, prefix: Path,
    base_projection: dict[str, set[tuple[int, int]]],
    cand_projection: dict[str, set[tuple[int, int]]],
) -> list[str]:
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise RuntimeError("Reference overlays require Pillow: python -m pip install Pillow") from exc

    layout = json.loads(layout_path.read_text(encoding="utf-8"))
    reference = Image.open(reference_path).convert("RGBA")
    expected_size = layout.get("imageSize")
    if expected_size and list(reference.size) != list(expected_size):
        raise ValueError(f"Reference image size {reference.size} does not match layout {expected_size}")
    panels = layout.get("panels", {})
    if any(view not in panels for view in VIEWS):
        raise ValueError("Panel layout must define front, rear, top, left and right")

    def pixel(panel: dict[str, Any], u: int, v: int) -> tuple[float, float, float]:
        uu = panel["uMax"] - u if panel.get("uReverse", False) else u
        vv = panel["vMax"] - v if panel.get("vReverse", False) else v
        scale = float(panel["scale"])
        return (float(panel["originX"]) + uu * scale,
                float(panel["originY"]) + vv * scale, scale)

    def draw_overlay(mask: dict[str, set[tuple[int, int]]], path: Path) -> None:
        layer = Image.new("RGBA", reference.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer, "RGBA")
        for view in VIEWS:
            panel = panels[view]
            for u, v in mask[view]:
                x, y, scale = pixel(panel, u, v)
                draw.rectangle(
                    (x, y, x + scale, y + scale),
                    fill=(0, 225, 255, 100), outline=(0, 255, 255, 190), width=1)
        Image.alpha_composite(reference, layer).convert("RGB").save(path)

    base_path = prefix.with_name(prefix.name + "-baseline-overlay.png")
    cand_path = prefix.with_name(prefix.name + "-candidate-overlay.png")
    diff_path = prefix.with_name(prefix.name + "-difference.png")
    draw_overlay(base_projection, base_path)
    draw_overlay(cand_projection, cand_path)

    layer = Image.new("RGBA", reference.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer, "RGBA")
    for view in VIEWS:
        panel = panels[view]
        for u, v in cand_projection[view] - base_projection[view]:
            x, y, scale = pixel(panel, u, v)
            draw.rectangle((x, y, x + scale, y + scale), fill=(255, 35, 35, 180))
        for u, v in base_projection[view] - cand_projection[view]:
            x, y, scale = pixel(panel, u, v)
            draw.rectangle((x, y, x + scale, y + scale), fill=(0, 85, 255, 180))
    Image.alpha_composite(reference, layer).convert("RGB").save(diff_path)
    return [str(base_path), str(cand_path), str(diff_path)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--report", type=Path, default=Path("voxel-regression-report.json"))
    parser.add_argument("--reference-image", type=Path)
    parser.add_argument("--panel-layout", type=Path,
                        help="JSON with per-panel origins/scales; use measured or explicitly estimated values")
    parser.add_argument("--image-prefix", type=Path, default=Path("voxel-regression"))
    args = parser.parse_args()

    if bool(args.reference_image) != bool(args.panel_layout):
        parser.error("--reference-image and --panel-layout must be supplied together")

    baseline = expand_model(args.baseline)
    candidate = expand_model(args.candidate)
    result = compare(baseline, candidate)

    if args.reference_image:
        result["generatedImages"] = render_reference_images(
            args.reference_image, args.panel_layout, args.image_prefix,
            project(baseline["occupiedCells"]), project(candidate["occupiedCells"]))
        layout_data = json.loads(args.panel_layout.read_text(encoding="utf-8"))
        result["referenceAlignment"] = {
            "calibrationStatus": layout_data.get("calibrationStatus", "Not stated; treat alignment as unverified."),
            "perPanelCalibration": True,
        }

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": str(args.report),
        "baselineTokens": baseline["totalTokens"],
        "candidateTokens": candidate["totalTokens"],
        "baselineMirroredBoxes": baseline["totalRenderedBoxes"],
        "candidateMirroredBoxes": candidate["totalRenderedBoxes"],
        "baselineInvalidTokens": len(baseline["malformedOrOutOfBounds"]),
        "candidateInvalidTokens": len(candidate["malformedOrOutOfBounds"]),
        "baselineOverlapCells": len(baseline["overlaps"]),
        "candidateOverlapCells": len(candidate["overlaps"]),
        "addedCells": result["occupancy"]["candidateOnlyCellsAdded"],
        "removedCells": result["occupancy"]["baselineOnlyCellsRemoved"],
        "projectionDifferences": result["projectionDifferences"],
        "generatedImages": result.get("generatedImages", []),
    }, indent=2))


if __name__ == "__main__":
    main()
