#!/usr/bin/env python3
"""Fetch GitHub Issue #6 and split its authoritative four-view reference."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "references" / "issue_6"
ISSUE_IMAGE_URL = "https://github.com/user-attachments/assets/c011492e-8f90-4d2a-8eed-34211fdeaf98"

def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    full_path = OUTPUT / "issue-6-four-view.jpg"
    request = urllib.request.Request(
        ISSUE_IMAGE_URL,
        headers={"User-Agent": "MobileFPS-AssetWorkshop-Issue6-ReferenceBuilder/1.0"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        data = response.read()
    full_path.write_bytes(data)

    with Image.open(full_path) as image:
        image = image.convert("RGB")
        width, height = image.size
        if (width, height) != (1248, 832):
            raise ValueError(f"Unexpected Issue #6 reference dimensions: {width}x{height}; expected 1248x832")
        middle_x, middle_y = width // 2, height // 2
        crops = {
            "issue-6-front.jpg": (0, 0, middle_x, middle_y),
            "issue-6-front_three_quarter.jpg": (middle_x, 0, width, middle_y),
            "issue-6-rear_three_quarter.jpg": (0, middle_y, middle_x, height),
            "issue-6-rear.jpg": (middle_x, middle_y, width, height),
        }
        for filename, bounds in crops.items():
            crop = image.crop(bounds)
            crop.save(OUTPUT / filename, "JPEG", quality=96, optimize=True)

    manifest = {
        "issue": "https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/issues/6",
        "image_url": ISSUE_IMAGE_URL,
        "source_dimensions": [width, height],
        "panels": {
            "front": "issue-6-front.jpg",
            "front_three_quarter": "issue-6-front_three_quarter.jpg",
            "rear_three_quarter": "issue-6-rear_three_quarter.jpg",
            "rear": "issue-6-rear.jpg",
        },
        "tie_breaker": "top-right front-three-quarter view",
        "missing_orthographic_views": ["side", "top"],
        "inference_note": "Side and top must be inferred from the top-right three-quarter panel and vehicle symmetry.",
    }
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    main()
