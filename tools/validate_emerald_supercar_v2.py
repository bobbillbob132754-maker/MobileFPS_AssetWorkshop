#!/usr/bin/env python3
"""Strict Stage-1 GLB and reference-output audit for the Issue #6 V2 build."""
from __future__ import annotations

import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLB = ROOT / "assets/vehicles/emerald_circuit_supercar_v2/emerald_circuit_supercar_v2_model.glb"
BLEND = ROOT / "assets/vehicles/emerald_circuit_supercar_v2/emerald_circuit_supercar_v2.blend"
BUILDER = ROOT / "blender/build_emerald_supercar_v2.py"
AUDIT_PATH = ROOT / "previews/emerald_circuit_supercar_v2/emerald_circuit_supercar_v2_audit.json"
PREVIEW_DIR = ROOT / "previews/emerald_circuit_supercar_v2"
REFERENCE_DIR = ROOT / "references/issue_6"

EXPECTED_PIVOTS = {
    "FrontLeft_WheelPivot",
    "FrontRight_WheelPivot",
    "RearLeft_WheelPivot",
    "RearRight_WheelPivot",
}
EXPECTED_VIEWS = {
    "front", "side", "rear", "top", "front_three_quarter", "rear_three_quarter"
}


def read_glb(path: Path) -> dict:
    data = path.read_bytes()
    assert len(data) > 100_000, f"GLB unexpectedly small: {len(data)} bytes"
    magic, version, declared_length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF", f"Invalid GLB magic: {magic!r}"
    assert version == 2, f"Expected glTF binary v2, got {version}"
    assert declared_length == len(data), "GLB declared length does not match file size"
    json_length, chunk_type = struct.unpack_from("<I4s", data, 12)
    assert chunk_type == b"JSON", "First GLB chunk is not JSON"
    return json.loads(data[20:20 + json_length].decode("utf-8").rstrip(" \t\r\n\0"))


def main() -> None:
    assert GLB.is_file() and BLEND.is_file(), "V2 GLB or editable .blend is missing"
    assert BUILDER.is_file(), "Authoritative Blender Python builder is missing"
    source = BUILDER.read_text(encoding="utf-8")
    assert "GRID_SIZE = 0.10" in source, "One-grid cube size setting missing"
    exposed_face_test = re.search(
        r"if\s+\(ix\s*\+\s*nx,\s*iy\s*\+\s*ny,\s*iz\s*\+\s*nz\)\s+in\s+cells\s*:\s*\n\s*continue",
        source,
    )
    assert "FACES" in source and exposed_face_test, "Exposed-face neighbour culling is missing"
    assert "RemeshModifier" not in source, "V2 source must not use remesh modifiers"
    assert "bpy.ops.object.modifier_add" not in source, "V2 source must not stack geometry modifiers"
    assert "build_emerald_supercar.py" not in source, "V2 must not import the previous supercar builder"
    assert "build_voxel_police_car.py" not in source, "V2 must not reuse police-car builder code"
    assert re.search(r"for\s+side\s+in\s+\(\s*-1(?:\.0)?\s*,\s*1(?:\.0)?\s*\)", source), "Explicit left/right mirrored construction missing"

    document = read_glb(GLB)
    meshes = document.get("meshes", [])
    materials = document.get("materials", [])
    nodes = document.get("nodes", [])
    names = {node.get("name", "") for node in nodes}
    assert len(meshes) == 5, f"Expected one static body batch and four wheel batches, found {len(meshes)}"
    assert len(materials) == 1, f"Stage 1 must use one neutral material, got {len(materials)}"
    assert EXPECTED_PIVOTS.issubset(names), f"Missing wheel pivots: {EXPECTED_PIVOTS - names}"
    assert sum(name.endswith("WheelPivot") for name in names) == 4, "GLB must export exactly four wheel pivots"
    assert "V2_VehicleRoot" in names and "V2_Grid_Body" in names, f"Missing V2 root/body nodes: {names}"
    assert not any("Light" in name or "Spark" in name or "Particle" in name or "Hologram" in name for name in names), "Stage 1 must not contain lights or effects"

    material = materials[0]
    assert material.get("name") == "V2_Plain_Block_Neutral_Grey", material
    pbr = material.get("pbrMetallicRoughness", {})
    color = pbr.get("baseColorFactor", [])
    assert len(color) == 4 and abs(color[0] - color[1]) < 0.02 and abs(color[1] - color[2]) < 0.02, f"Material is not neutral grey: {color}"
    assert not material.get("emissiveFactor") or max(material["emissiveFactor"]) == 0.0, f"Stage 1 has emission: {material.get('emissiveFactor')}"
    assert not document.get("textures"), "Stage 1 must not contain colour/effect textures"
    assert not document.get("images"), "Stage 1 must not contain image textures"

    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    assert audit["grid_size_m"] == 0.10
    assert audit["hidden_body_faces_emitted"] == 0
    assert audit["remesh_or_voxel_filter_modifiers"] == 0
    assert audit["static_material_batches"] == 1
    assert audit["all_car_parts_neutral_grey"] is True
    assert set(audit["wheel_pivots"]) == EXPECTED_PIVOTS
    assert len(audit["fixed_views"]) == len(EXPECTED_VIEWS)
    assert set(audit["fixed_views"]) == EXPECTED_VIEWS
    assert audit["body_occupied_cells"] > 1000 and audit["body_exposed_faces"] > 5000
    width, height, length = audit["dimensions_xyz_m"]
    assert 3.2 < width < 3.6, f"Unexpected V2 width: {width}"
    assert 2.0 < height < 2.5, f"Unexpected V2 height: {height}"
    assert 6.1 < length < 6.6, f"Unexpected V2 length: {length}"

    for view in EXPECTED_VIEWS:
        render = PREVIEW_DIR / f"v2_{view}.png"
        assert render.is_file() and render.stat().st_size > 25_000, f"Missing or small render: {render}"
    comparison_manifest = PREVIEW_DIR / "comparisons/comparison_manifest.json"
    assert comparison_manifest.is_file(), "Reference comparison manifest missing"
    comparison = json.loads(comparison_manifest.read_text(encoding="utf-8"))
    assert len(comparison["comparisons"]) == 6
    assert comparison["comparisons"] and comparison["current_car_reference"], "Reference comparison evidence incomplete"
    assert (REFERENCE_DIR / "current_car_dark_neon_reference.jpg").is_file(), "User-supplied current-car reference was not saved"

    for name in ("issue-6-four-view.jpg", "issue-6-front.jpg", "issue-6-front_three_quarter.jpg",
                 "issue-6-rear_three_quarter.jpg", "issue-6-rear.jpg", "manifest.json"):
        assert (REFERENCE_DIR / name).is_file(), f"Saved Issue #6 reference file missing: {name}"

    print(f"V2 GLB OK: {len(meshes)} material-batched meshes, {len(materials)} neutral material, {len(nodes)} nodes, {GLB.stat().st_size:,} bytes")
    print(f"V2 geometry OK: {audit['body_occupied_cells']:,} body cells, {audit['body_exposed_faces']:,} exposed faces, bounds={audit['dimensions_xyz_m']}")
    print("V2 pivots OK:", ", ".join(sorted(EXPECTED_PIVOTS)))
    print("Reference and comparison package OK: four saved Issue #6 panels, six fixed views, six outline overlays and current-car comparison.")


if __name__ == "__main__":
    main()
