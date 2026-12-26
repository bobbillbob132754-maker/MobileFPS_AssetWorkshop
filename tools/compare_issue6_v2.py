#!/usr/bin/env python3
"""Create fixed-view side-by-side and outline comparisons for the Issue #6 car."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
REF_DIR = ROOT / "references" / "issue_6"
PREVIEW_DIR = ROOT / "previews" / "emerald_circuit_supercar_v2"
OUTPUT_DIR = PREVIEW_DIR / "comparisons"
CURRENT_CAR_REF = REF_DIR / "current_car_dark_neon_reference.jpg"

VIEW_REFERENCE = {
    "front": ("issue-6-front.jpg", "Direct comparison: Issue #6 front view"),
    "front_three_quarter": ("issue-6-front_three_quarter.jpg", "Primary comparison: Issue #6 top-right view"),
    "rear_three_quarter": ("issue-6-rear_three_quarter.jpg", "Direct comparison: Issue #6 rear three-quarter view"),
    "rear": ("issue-6-rear.jpg", "Direct comparison: Issue #6 rear view"),
    "side": ("issue-6-front_three_quarter.jpg", "INFERRED SIDE — Issue #6 has no true side view"),
    "top": ("issue-6-front_three_quarter.jpg", "INFERRED TOP — Issue #6 has no true top view"),
}

def load_font(size: int = 21):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()

def fit_panel(path: Path, size: tuple[int, int]) -> Image.Image:
    """Letterbox to the fixed review canvas without cropping reference details."""
    with Image.open(path) as source:
        fitted = ImageOps.contain(source.convert("RGB"), size, method=Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, (28, 32, 40))
    left = (size[0] - fitted.width) // 2
    top = (size[1] - fitted.height) // 2
    canvas.paste(fitted, (left, top))
    return canvas

def edge_map(image: Image.Image) -> Image.Image:
    gray = image.convert("L").filter(ImageFilter.FIND_EDGES)
    return gray.point(lambda value: 255 if value > 38 else 0).convert("L")

def make_comparison(view: str, title: str, reference_path: Path, render_path: Path) -> tuple[Path, Path]:
    width, height = 1280, 720
    reference = fit_panel(reference_path, (width, height))
    render = fit_panel(render_path, (width, height))

    side_by_side = Image.new("RGB", (width * 2, height + 74), (28, 32, 40))
    draw = ImageDraw.Draw(side_by_side)
    draw.text((24, 18), "ISSUE #6 REFERENCE", font=load_font(24), fill=(235, 238, 244))
    draw.text((width + 24, 18), "V2 PLAIN BLOCK SHAPE", font=load_font(24), fill=(235, 238, 244))
    side_by_side.paste(reference, (0, 74))
    side_by_side.paste(render, (width, 74))
    side_path = OUTPUT_DIR / f"{view}_side_by_side.png"
    side_by_side.save(side_path)

    # Reference edges are cyan; model edges are magenta. The grey underlay
    # preserves the underlying proportions instead of hiding the silhouette.
    reference_edges = edge_map(reference)
    render_edges = edge_map(render)
    overlay = Image.new("RGB", (width, height), (35, 39, 48))
    overlay = Image.blend(reference, render, 0.35)
    pixels = overlay.load()
    ref_px = reference_edges.load()
    render_px = render_edges.load()
    for y in range(height):
        for x in range(width):
            if ref_px[x, y] > 0 and render_px[x, y] > 0:
                pixels[x, y] = (248, 240, 250)
            elif ref_px[x, y] > 0:
                pixels[x, y] = (45, 220, 255)
            elif render_px[x, y] > 0:
                pixels[x, y] = (255, 50, 210)
    overlay_canvas = Image.new("RGB", (width, height + 66), (28, 32, 40))
    overlay_canvas.paste(overlay, (0, 66))
    ImageDraw.Draw(overlay_canvas).text((20, 15), title + "  |  CYAN = REFERENCE OUTLINE  •  MAGENTA = V2 OUTLINE", font=load_font(18), fill=(245, 245, 248))
    overlay_path = OUTPUT_DIR / f"{view}_outline_overlay.png"
    overlay_canvas.save(overlay_path)
    return side_path, overlay_path

def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((REF_DIR / "manifest.json").read_text(encoding="utf-8"))
    results = []
    for view, (reference_name, title) in VIEW_REFERENCE.items():
        render_path = PREVIEW_DIR / f"v2_{view}.png"
        reference_path = REF_DIR / reference_name
        if not render_path.is_file():
            raise FileNotFoundError(render_path)
        side_path, overlay_path = make_comparison(view, title, reference_path, render_path)
        results.append({
            "view": view,
            "reference": str(reference_path.relative_to(ROOT)),
            "render": str(render_path.relative_to(ROOT)),
            "side_by_side": str(side_path.relative_to(ROOT)),
            "outline_overlay": str(overlay_path.relative_to(ROOT)),
            "direct_reference_view": view not in ("side", "top"),
        })

    current_render = PREVIEW_DIR / "v2_front_three_quarter.png"
    current_comparison = OUTPUT_DIR / "current_car_comparison.png"
    current_ref = fit_panel(CURRENT_CAR_REF, (1280, 720))
    current_v2 = fit_panel(current_render, (1280, 720))
    canvas = Image.new("RGB", (2560, 794), (28, 32, 40))
    draw = ImageDraw.Draw(canvas)
    draw.text((24, 18), "USER-SUPPLIED CURRENT DARK-NEON CAR", font=load_font(24), fill=(238, 238, 244))
    draw.text((1304, 18), "ISSUE #6 V2 — PLAIN BLOCK STAGE", font=load_font(24), fill=(238, 238, 244))
    canvas.paste(current_ref, (0, 74))
    canvas.paste(current_v2, (1280, 74))
    canvas.save(current_comparison)

    audit = {
        "issue6_manifest": manifest,
        "comparisons": results,
        "current_car_reference": str(CURRENT_CAR_REF.relative_to(ROOT)),
        "current_car_side_by_side": str(current_comparison.relative_to(ROOT)),
        "important": "Side and top are inferred views, not direct orthographic matches. The top-right Issue #6 panel is the tie-breaker.",
    }
    (OUTPUT_DIR / "comparison_manifest.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps(audit, indent=2))

if __name__ == "__main__":
    main()
