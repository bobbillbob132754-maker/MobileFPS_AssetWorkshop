#!/usr/bin/env python3
"""Deterministic file, hierarchy and geometry gate for WPN-001 Stage 1."""
from __future__ import annotations
import json
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets/weapons/magenta_pulse_assault_rifle"
PREVIEW = ROOT / "previews/weapons/magenta_pulse_assault_rifle"
AUDIT = PREVIEW / "magenta_pulse_assault_rifle_stage1_audit.json"
REQUIRED_NODES = {"Body", "Mag", "Slide", "Trigger", "MuzzlePoint"}
VIEWS = {
    "hero_three_quarter": "direct source view",
    "side_inferred": "inferred",
    "front_inferred": "inferred",
    "rear_inferred": "inferred",
    "top_inferred": "inferred",
}


def parse_glb(path: Path) -> dict:
    raw = path.read_bytes()
    if len(raw) < 20:
        raise AssertionError("GLB is too small")
    magic, version, total_length = struct.unpack_from("<4sII", raw, 0)
    assert magic == b"glTF", magic
    assert version == 2, version
    assert total_length == len(raw), (total_length, len(raw))
    offset = 12
    json_doc = None
    while offset + 8 <= len(raw):
        length, chunk_type = struct.unpack_from("<I4s", raw, offset)
        offset += 8
        chunk = raw[offset:offset + length]
        offset += length
        if chunk_type == b"JSON":
            json_doc = json.loads(chunk.decode("utf-8").rstrip(" \t\r\n\0"))
            break
    assert json_doc is not None, "GLB JSON chunk missing"
    return json_doc


def main() -> None:
    assert ASSET.joinpath("magenta_pulse_assault_rifle.blend").is_file()
    assert ASSET.joinpath("magenta_pulse_assault_rifle.glb").is_file()
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    assert audit["asset_id"] == "WPN-001"
    assert audit["stage"].startswith("Stage 1")
    assert audit["reference_sha256"] == "c123249281c835a19119dd399fe3700287b913b3d4ae1f21fea0945331900afe"
    assert audit["grid_size_m"] > 0
    assert audit["vertices"] >= 5000, audit["vertices"]
    assert audit["faces"] >= 3000, audit["faces"]
    assert audit["mesh_objects"] >= 8, audit["mesh_objects"]
    assert audit["bounds_m"]["x"] > 1.7
    assert audit["bounds_m"]["z"] > 0.65
    assert set(audit["required_pivots"]) == {"Body", "Mag", "Slide", "Trigger"}
    assert len(audit["muzzle_point_m"]) == 3
    assert len(audit["materials"]) == 1, audit["materials"]

    glb = parse_glb(ASSET / "magenta_pulse_assault_rifle.glb")
    assert glb.get("asset", {}).get("version") == "2.0"
    nodes = glb.get("nodes", [])
    names = {node.get("name") for node in nodes}
    missing = REQUIRED_NODES - names
    assert not missing, f"Missing required GLB nodes: {sorted(missing)}; got {sorted(n for n in names if n)}"
    meshes = glb.get("meshes", [])
    assert len(meshes) >= 8, len(meshes)
    assert len(glb.get("materials", [])) == 1, glb.get("materials")

    for view, classification in VIEWS.items():
        path = PREVIEW / f"magenta_pulse_rifle_stage1_{view}.png"
        assert path.is_file() and path.stat().st_size > 20_000, str(path)
        with Image.open(path) as image:
            assert image.size == (1600, 900), (view, image.size)
        if view != "hero_three_quarter":
            assert classification == "inferred"
    print("WPN001_STAGE1_VALIDATION=PASS", json.dumps({
        "vertices": audit["vertices"],
        "faces": audit["faces"],
        "mesh_objects": audit["mesh_objects"],
        "glb_nodes": len(nodes),
        "glb_meshes": len(meshes),
        "bounds_m": audit["bounds_m"],
        "renders": len(VIEWS),
    }))


if __name__ == "__main__":
    main()
