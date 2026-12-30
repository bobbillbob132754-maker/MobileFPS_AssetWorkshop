#!/usr/bin/env python3
"""Read-only orthographic views from Obsidian Circuit voxel-model.json.

Requires Python 3, numpy and Pillow. This script never modifies the source JSON.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BG = (247, 245, 239)


def b36(value: str) -> int:
    return int(value, 36)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("voxel_json", type=Path)
    parser.add_argument("--output", type=Path, default=Path("orthographic-views.png"))
    parser.add_argument("--scale", type=int, default=8)
    args = parser.parse_args()

    data = json.loads(args.voxel_json.read_text(encoding="utf-8"))
    width, height, length = data.get("gridSize", [45, 29, 100])
    unit = args.scale
    part_names = list(data["vox"].keys())
    part_ids = {name: i for i, name in enumerate(part_names)}
    colours = {}
    for name, material in data["materials"].items():
        value = int(material["color"])
        colour = ((value >> 16) & 255, (value >> 8) & 255, value & 255)
        if name == "c":
            colour = (255, 116, 8)
        elif name == "d":
            colour = (255, 190, 28)
        elif name == "e":
            colour = (255, 63, 25)
        colours[name] = colour

    volume = np.full((width, height, length), -1, dtype=np.int16)
    stored_counts = {}
    rendered_counts = {}
    malformed = []
    out_of_bounds = []

    for part, chunks in data["vox"].items():
        tokens = " ".join(chunks).split()
        stored_counts[part] = len(tokens)
        rendered_counts[part] = 0
        for token in tokens:
            if len(token) != 7:
                malformed.append((part, token))
                continue
            try:
                x, y = b36(token[0]), b36(token[1])
                z = int(token[2:4], 10)
                dx, dy, dz = b36(token[4]), b36(token[5]), b36(token[6])
            except ValueError:
                malformed.append((part, token))
                continue
            if (x < 0 or y < 0 or z < 0 or dx < 1 or dy < 1 or dz < 1
                    or x + dx > 23 or y + dy > height or z + dz > length):
                out_of_bounds.append((part, token))
                continue

            volume[x:x + dx, y:y + dy, z:z + dz] = part_ids[part]
            rendered_counts[part] += 1

            # Match the current viewer's existing x-mirror rule exactly.
            mirror_x0 = max(23, 44 - (x + dx - 1))
            mirror_x1 = 45 - x
            if mirror_x1 > mirror_x0:
                volume[mirror_x0:mirror_x1, y:y + dy, z:z + dz] = part_ids[part]
                rendered_counts[part] += 1

    occupied = volume >= 0
    left = np.full((height, length), -1, dtype=np.int16)
    right = np.full((height, length), -1, dtype=np.int16)
    for y in range(height):
        for z in range(length):
            xs = np.flatnonzero(occupied[:, y, z])
            if xs.size:
                left[y, z] = volume[xs[0], y, z]
                right[y, z] = volume[xs[-1], y, z]

    front = np.full((height, width), -1, dtype=np.int16)
    rear = np.full((height, width), -1, dtype=np.int16)
    for y in range(height):
        for x in range(width):
            zs = np.flatnonzero(occupied[x, y, :])
            if zs.size:
                front[y, x] = volume[x, y, zs[-1]]
                rear[y, x] = volume[x, y, zs[0]]

    top = np.full((width, length), -1, dtype=np.int16)
    for x in range(width):
        for z in range(length):
            ys = np.flatnonzero(occupied[x, :, z])
            if ys.size:
                top[x, z] = volume[x, ys[-1], z]

    def project(array: np.ndarray, mode: str) -> Image.Image:
        rows, columns = array.shape
        image = Image.new("RGB", (columns * unit, rows * unit), BG)
        pixels = image.load()
        for row in range(rows):
            for column in range(columns):
                index = int(array[row, column])
                if index < 0:
                    continue
                if mode == "left":
                    px = (columns - 1 - column) * unit
                    py = (rows - 1 - row) * unit
                elif mode in ("right", "front", "rear"):
                    px = column * unit
                    py = (rows - 1 - row) * unit
                else:
                    px = (columns - 1 - column) * unit
                    py = row * unit
                colour = colours[part_names[index]]
                for yy in range(py, py + unit):
                    for xx in range(px, px + unit):
                        pixels[xx, yy] = colour
        return image

    images = {
        "FRONT": project(front, "front"),
        "REAR": project(rear, "rear"),
        "TOP": project(top, "top"),
        "LEFT SIDE": project(left, "left"),
        "RIGHT SIDE": project(right, "right"),
    }

    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
        label_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except OSError:
        title_font = label_font = small_font = ImageFont.load_default()

    sheet = Image.new("RGB", (1840, 860), BG)
    draw = ImageDraw.Draw(sheet)
    draw.text((60, 28), "OBSIDIAN CIRCUIT VOXEL GT — ORTHOGRAPHIC DATA CHECK",
              font=title_font, fill=(35, 39, 45))
    draw.text((60, 70), "Generated directly from voxel-model.json • same scale • no perspective",
              font=small_font, fill=(95, 100, 107))
    for name, x in (("FRONT", 70), ("REAR", 500), ("TOP", 930)):
        image = images[name]
        y = 130
        sheet.paste(image, (x, y))
        bbox = draw.textbbox((0, 0), name, font=label_font)
        draw.text((x + (image.width - (bbox[2] - bbox[0])) / 2,
                   y + image.height + 12), name, font=label_font, fill=(45, 49, 54))
    for name, x in (("LEFT SIDE", 70), ("RIGHT SIDE", 930)):
        image = images[name]
        y = 555
        sheet.paste(image, (x, y))
        bbox = draw.textbbox((0, 0), name, font=label_font)
        draw.text((x + (image.width - (bbox[2] - bbox[0])) / 2,
                   y + image.height + 12), name, font=label_font, fill=(45, 49, 54))

    stored = sum(stored_counts.values())
    rendered = sum(rendered_counts.values())
    draw.text((60, 830),
              f"Stored boxes: {stored:,} • mirrored boxes rendered: {rendered:,} "
              f"• malformed: {len(malformed)} • out of bounds: {len(out_of_bounds)}",
              font=small_font, fill=(95, 100, 107))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)
    print(f"Stored: {stored_counts} (total {stored})")
    print(f"Rendered per part: {rendered_counts} (total {rendered})")
    print(f"Malformed: {len(malformed)}; out of bounds: {len(out_of_bounds)}")
    print(f"Saved: {args.output.resolve()}")


if __name__ == "__main__":
    main()
