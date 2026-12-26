#!/usr/bin/env python3
"""Deterministic structural, material and render gate for the WPN-001 reference rebuild."""
from __future__ import annotations
import json
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets/weapons/magenta_pulse_assault_rifle"
PREVIEW = ROOT / "previews/weapons/magenta_pulse_assault_rifle"
AUDIT = PREVIEW / "magenta_pulse_assault_rifle_final_audit.json"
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


def main() -> None:
    blend = ASSET / "magenta_pulse_assault_rifle.blend"
    glb_path = ASSET / "magenta_pulse_assault_rifle.glb"
    assert blend.is_file() and blend.stat().st_size > 1_000_000
    assert glb_path.is_file() and glb_path.stat().st_size > 500_000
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

    for view, classification in VIEWS.items():
        render = PREVIEW / f"magenta_pulse_rifle_final_{view}.png"
        assert render.is_file() and render.stat().st_size > 20_000, str(render)
        with Image.open(render) as image:
            assert image.size == (1600, 900), (view, image.size)
        if view != "hero_three_quarter":
            assert classification == "inferred"
    print("WPN001_FINAL_VALIDATION=PASS", json.dumps({
        "vertices": audit["vertices"],
        "faces": audit["faces"],
        "mesh_objects": audit["mesh_objects"],
        "glb_nodes": len(nodes),
        "glb_meshes": len(meshes),
        "glb_materials": len(glb_materials),
        "bounds_m": audit["bounds_m"],
        "renders": len(VIEWS),
    }))


if __name__ == "__main__":
    main()
