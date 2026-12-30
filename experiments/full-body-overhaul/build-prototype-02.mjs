import fs from "node:fs";

const inputPath = "web-viewer/voxel-model.json";
const outputPath = "experiments/full-body-overhaul/body-shell-prototype-02.json";
const base = JSON.parse(fs.readFileSync(inputPath, "utf8"));

const stations = [
  { z: 0, w: 15, top: 18 }, { z: 4, w: 18, top: 19 },
  { z: 12, w: 21, top: 21 }, { z: 21.5, w: 22, top: 21.5 },
  { z: 29, w: 21, top: 22 }, { z: 35, w: 18, top: 25 },
  { z: 41, w: 15, top: 28 }, { z: 50, w: 15, top: 28 },
  { z: 59, w: 15, top: 28 }, { z: 65, w: 18, top: 26 },
  { z: 70, w: 21, top: 22 }, { z: 75.5, w: 22, top: 21.5 },
  { z: 84, w: 22, top: 21 }, { z: 92, w: 19.5, top: 20 },
  { z: 97, w: 16.5, top: 17 }, { z: 99, w: 13.5, top: 15 }
];

function valueAt(z, key) {
  let i = 0;
  while (i < stations.length - 2 && z > stations[i + 1].z) i++;
  const a = stations[i], b = stations[i + 1];
  const t = (z - a.z) / (b.z - a.z);
  return a[key] + (b[key] - a[key]) * t;
}
function keyOf(x, y, z) { return x + "," + y + "," + z; }

function expandPart(model, part) {
  const cells = new Set();
  for (const group of model.vox[part] || []) {
    for (const token of group.trim().split(/\s+/).filter(Boolean)) {
      if (token.length !== 7) throw new Error("Invalid source token in part " + part + ": " + token);
      const x = parseInt(token[0], 36), y = parseInt(token[1], 36);
      const z = Number(token.slice(2, 4)), dx = parseInt(token[4], 36);
      const dy = parseInt(token[5], 36), dz = parseInt(token[6], 36);
      for (let xx = x; xx < x + dx; xx++)
        for (let yy = y; yy < y + dy; yy++)
          for (let zz = z; zz < z + dz; zz++) cells.add(keyOf(xx, yy, zz));
    }
  }
  return cells;
}
function components(set, mode) {
  const dirs = [];
  for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) {
    const m = Math.abs(x) + Math.abs(y) + Math.abs(z);
    if ((mode === 6 && m === 1) || (mode === 18 && m <= 2 && m > 0) || (mode === 26 && m > 0))
      dirs.push([x, y, z]);
  }
  const unseen = new Set(set), result = [];
  while (unseen.size) {
    const start = unseen.values().next().value;
    unseen.delete(start);
    const queue = [start];
    let head = 0, min = [999, 999, 999], max = [-999, -999, -999];
    while (head < queue.length) {
      const p = queue[head++].split(",").map(Number);
      for (let i = 0; i < 3; i++) {
        min[i] = Math.min(min[i], p[i]);
        max[i] = Math.max(max[i], p[i]);
      }
      for (const d of dirs) {
        const n = keyOf(p[0] + d[0], p[1] + d[1], p[2] + d[2]);
        if (unseen.delete(n)) queue.push(n);
      }
    }
    result.push({ size: queue.length, min, max });
  }
  return result.sort((a, b) => b.size - a.size);
}
function componentMap(set) {
  const map = new Map();
  let id = 0;
  for (const cell of set) {
    if (map.has(cell)) continue;
    const queue = [cell];
    map.set(cell, id);
    for (let head = 0; head < queue.length; head++) {
      const p = queue[head].split(",").map(Number);
      for (const d of dirs6) {
        const n = keyOf(p[0] + d[0], p[1] + d[1], p[2] + d[2]);
        if (set.has(n) && !map.has(n)) { map.set(n, id); queue.push(n); }
      }
    }
    id++;
  }
  return { map, count: id };
}
function permutations(items) {
  if (items.length <= 1) return [items];
  return items.flatMap((v, i) =>
    permutations(items.filter((_, j) => j !== i)).map(rest => [v, ...rest]));
}
const dirs6 = [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];

const otherCells = new Set();
for (const part of Object.keys(base.vox).filter(k => k !== "a"))
  for (const cell of expandPart(base, part)) otherCells.add(cell);

// Build a filled half-body volume. The centre plane is x=22; mirror behaviour is unchanged.
const solid = new Set();
for (let z = 0; z < 100; z++) {
  const widthAtZ = valueAt(z, "w");
  const top = Math.floor(valueAt(z, "top"));
  const roofWidth = top >= 25 ? 15 : Math.max(11, widthAtZ - 1.4);
  for (let y = 3; y <= top; y++) {
    let width = widthAtZ;
    if (y > 17 && top > 17) {
      const t = Math.min(1, (y - 17) / (top - 17));
      const smooth = t * t * (3 - 2 * t);
      width = widthAtZ + (roofWidth - widthAtZ) * smooth;
    }
    const xMin = Math.max(0, Math.min(22, Math.round(22 - width)));
    for (let x = xMin; x <= 22; x++) {
      let inArchClearance = false;
      for (const centreZ of [21.5, 75.5]) {
        if (x <= xMin + 3 && (z - centreZ) ** 2 + (y - 8) ** 2 < 8.6 ** 2) {
          inArchClearance = true;
          break;
        }
      }
      if (!inArchClearance) solid.add(keyOf(x, y, z));
    }
  }
}

// Extract the exposed boundary and keep the original detail parts clear.
const shell = new Set();
for (const cell of solid) {
  const p = cell.split(",").map(Number);
  const isBoundary = dirs6.some(d => !solid.has(keyOf(p[0] + d[0], p[1] + d[1], p[2] + d[2])));
  if (isBoundary && !otherCells.has(cell)) shell.add(cell);
}

// Join safe diagonal-only contacts with minimal face-neighbour bridge cells.
const initialShellComponents6 = components(shell, 6).length;
const initial = componentMap(shell);
const candidates = [];
for (const cell of [...shell].sort()) {
  const p = cell.split(",").map(Number), a = initial.map.get(cell);
  for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
    const m = Math.abs(dx) + Math.abs(dy) + Math.abs(dz);
    if (m < 2) continue;
    const q = [p[0] + dx, p[1] + dy, p[2] + dz];
    const b = initial.map.get(keyOf(q[0], q[1], q[2]));
    if (b === undefined || b === a) continue;
    if (p[0] > q[0] || (p[0] === q[0] && p[1] > q[1]) ||
        (p[0] === q[0] && p[1] === q[1] && p[2] >= q[2])) continue;
    const axes = [];
    if (dx) axes.push([0, dx]);
    if (dy) axes.push([1, dy]);
    if (dz) axes.push([2, dz]);
    const paths = [];
    for (const order of permutations(axes)) {
      const current = [...p], path = [];
      for (let i = 0; i < order.length - 1; i++) {
        current[order[i][0]] += order[i][1];
        path.push([...current]);
      }
      const safe = path.every(v =>
        v[0] >= 0 && v[0] <= 22 && v[1] >= 0 && v[1] <= 28 &&
        v[2] >= 0 && v[2] <= 99 && !otherCells.has(keyOf(v[0], v[1], v[2])));
      if (safe) paths.push(path);
    }
    if (paths.length) candidates.push({ a, b, paths });
  }
}
candidates.sort((a, b) => a.paths[0].length - b.paths[0].length);
const parent = Array.from({ length: initial.count }, (_, i) => i);
function find(x) { return parent[x] === x ? x : (parent[x] = find(parent[x])); }
function unite(a, b) {
  a = find(a); b = find(b);
  if (a === b) return false;
  parent[b] = a;
  return true;
}
let bridgeCells = 0, bridgeEdges = 0;
for (const candidate of candidates) {
  if (find(candidate.a) === find(candidate.b)) continue;
  const path = candidate.paths.find(p =>
    p.every(v => !otherCells.has(keyOf(v[0], v[1], v[2]))));
  if (!path || !unite(candidate.a, candidate.b)) continue;
  bridgeEdges++;
  for (const v of path) {
    const k = keyOf(v[0], v[1], v[2]);
    if (!shell.has(k)) { shell.add(k); bridgeCells++; }
  }
}

// Remove the one isolated shoulder voxel found by the component report.
shell.delete("2,10,30");

function packCells(set) {
  const remaining = new Set(set), tokens = [];
  const ordered = [...set].map(s => s.split(",").map(Number))
    .sort((a, b) => a[2] - b[2] || a[1] - b[1] || a[0] - b[0]);
  for (const [x, y, z] of ordered) {
    const key = keyOf(x, y, z);
    if (!remaining.has(key)) continue;
    let dx = 1;
    while (dx < 35 && remaining.has(keyOf(x + dx, y, z))) dx++;
    let dy = 1;
    outer: while (dy < 35) {
      for (let xx = 0; xx < dx; xx++)
        if (!remaining.has(keyOf(x + xx, y + dy, z))) break outer;
      dy++;
    }
    let dz = 1;
    outer2: while (dz < 35 && z + dz < 100) {
      for (let xx = 0; xx < dx; xx++) for (let yy = 0; yy < dy; yy++)
        if (!remaining.has(keyOf(x + xx, y + yy, z + dz))) break outer2;
      dz++;
    }
    for (let zz = z; zz < z + dz; zz++)
      for (let yy = y; yy < y + dy; yy++)
        for (let xx = x; xx < x + dx; xx++) remaining.delete(keyOf(xx, yy, zz));
    tokens.push(x.toString(36) + y.toString(36) + String(z).padStart(2, "0") +
      dx.toString(36) + dy.toString(36) + dz.toString(36));
  }
  return tokens;
}

const tokens = packCells(shell);
if (tokens.some(t => t.length !== 7)) throw new Error("Packed tokens are not seven characters.");
const result = JSON.parse(JSON.stringify(base));
result.version = "1.0-full-body-shell-experiment-02";
result.vox.a = [];
for (let i = 0; i < tokens.length; i += 60) result.vox.a.push(tokens.slice(i, i + 60).join(" "));

let malformed = 0, outOfBounds = 0, overlaps = 0;
const rebuiltArmour = expandPart(result, "a");
for (const group of Object.values(result.vox).flat()) {
  for (const token of group.trim().split(/\s+/).filter(Boolean)) {
    if (token.length !== 7) { malformed++; continue; }
    const x = parseInt(token[0], 36), y = parseInt(token[1], 36);
    const z = Number(token.slice(2, 4)), dx = parseInt(token[4], 36);
    const dy = parseInt(token[5], 36), dz = parseInt(token[6], 36);
    if (x < 0 || y < 0 || z < 0 || dx < 1 || dy < 1 || dz < 1 ||
        x + dx > 23 || y + dy > 29 || z + dz > 100) outOfBounds++;
  }
}
for (const cell of rebuiltArmour) if (otherCells.has(cell)) overlaps++;
const shell6 = components(rebuiltArmour, 6);
const shell18 = components(rebuiltArmour, 18);
const shell26 = components(rebuiltArmour, 26);
const otherPartsUnchanged = Object.keys(base.vox).filter(k => k !== "a")
  .every(k => JSON.stringify(base.vox[k]) === JSON.stringify(result.vox[k]));

if (malformed || outOfBounds || overlaps || shell26.length !== 1 ||
    shell18.length !== 1 || shell6.length !== 2 || !otherPartsUnchanged)
  throw new Error("Prototype 02 failed its data or geometry gate.");

fs.writeFileSync(outputPath, JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify({
  outputPath, sourceVersion: base.version, outputVersion: result.version,
  stations, solidCells: solid.size, armourCells: rebuiltArmour.size,
  initialShellComponents6,
  bridgeCells, bridgeEdges, finalShellComponents6: shell6,
  finalShellComponents18: shell18.length, finalShellComponents26: shell26.length,
  armourTokens: tokens.length, malformed, outOfBounds, overlaps, otherPartsUnchanged
}, null, 2));
