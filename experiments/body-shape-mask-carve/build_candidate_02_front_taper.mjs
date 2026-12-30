#!/usr/bin/env node
/**
 * Rebuild Candidate 02 from the isolated Candidate 01 file.
 * Only armour (part "a") is narrowed in the front-end z slices.
 * All non-armour part groups and material definitions are preserved exactly.
 *
 * Usage:
 *   node build_candidate_02_front_taper.mjs [input.json] [output.json]
 */
import { readFileSync, writeFileSync } from "node:fs";

const inputPath = process.argv[2] ?? "experiments/body-shape-mask-carve/candidate-01-end-trim.json";
const outputPath = process.argv[3] ?? "experiments/body-shape-mask-carve/candidate-02-front-taper.json";
const cuts = new Map([[93, 5], [94, 7], [95, 9], [96, 12], [97, 12]]);
const digits = "0123456789abcdefghijklmnopqrstuvwxyz";

function base36(value) {
  if (!Number.isInteger(value) || value < 0 || value >= 36) {
    throw new Error(\`Invalid base-36 value: \${value}\`);
  }
  return digits[value];
}

function decode(token) {
  if (!/^[0-9a-z]{2}[0-9]{2}[0-9a-z]{3}$/.test(token)) {
    throw new Error(\`Malformed voxel token: \${token}\`);
  }
  return {
    x: parseInt(token[0], 36),
    y: parseInt(token[1], 36),
    z: parseInt(token.slice(2, 4), 10),
    dx: parseInt(token[4], 36),
    dy: parseInt(token[5], 36),
    dz: parseInt(token[6], 36),
  };
}

function encode({ x, y, z, dx, dy, dz }) {
  if (z < 0 || z > 99 || dx < 1 || dy < 1 || dz < 1 || z + dz > 100) {
    throw new Error(\`Invalid voxel cuboid: \${JSON.stringify({ x, y, z, dx, dy, dz })}\`);
  }
  return \`\${base36(x)}\${base36(y)}\${String(z).padStart(2, "0")}\${base36(dx)}\${base36(dy)}\${base36(dz)}\`;
}

function trimToken(token) {
  const { x, y, z, dx, dy, dz } = decode(token);
  const slices = [];

  for (let currentZ = z; currentZ < z + dz; currentZ += 1) {
    const keepFrom = cuts.get(currentZ);
    const nextX = keepFrom === undefined ? x : Math.max(x, keepFrom);
    const nextDx = Math.max(0, x + dx - nextX);
    if (nextDx > 0) slices.push({ z: currentZ, x: nextX, dx: nextDx });
  }

  if (
    slices.length === dz &&
    slices.every((slice, index) =>
      slice.z === z + index && slice.x === x && slice.dx === dx
    )
  ) {
    return [token];
  }

  const runs = [];
  for (const slice of slices) {
    const last = runs[runs.length - 1];
    if (last && last.x === slice.x && last.dx === slice.dx && last.z + last.dz === slice.z) {
      last.dz += 1;
    } else {
      runs.push({ x: slice.x, y, z: slice.z, dx: slice.dx, dy, dz: 1 });
    }
  }
  return runs.map(encode);
}

const model = JSON.parse(readFileSync(inputPath, "utf8"));
if (model.gridSize?.join("x") !== "45x29x100") {
  throw new Error("Unexpected model grid; expected 45x29x100.");
}
if (!Array.isArray(model.vox?.a)) throw new Error('Missing armour part "a".');

const originalNonArmour = Object.fromEntries(
  Object.entries(model.vox).filter(([part]) => part !== "a")
);
model.vox.a = model.vox.a
  .map((group) => group.trim().split(/\s+/).filter(Boolean).flatMap(trimToken).join(" "))
  .filter(Boolean);
model.version = "1.0-body-shape-mask-carve-candidate-02-front-taper";

for (const [part, groups] of Object.entries(originalNonArmour)) {
  if (JSON.stringify(model.vox[part]) !== JSON.stringify(groups)) {
    throw new Error(\`Protected material part \${part} changed unexpectedly.\`);
  }
}

writeFileSync(outputPath, JSON.stringify(model, null, 2) + "\n");
console.log(JSON.stringify({
  status: "Candidate 02 rebuilt",
  outputPath,
  armourTokenCount: model.vox.a.reduce((n, group) => n + group.split(/\s+/).filter(Boolean).length, 0),
  protectedMaterialsPreserved: true,
  cutsByZ: Object.fromEntries(cuts),
}, null, 2));
