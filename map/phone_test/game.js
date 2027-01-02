import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const $ = (id) => document.getElementById(id);
const canvas = $('view');
const fpsEl = $('fps'), fpsStateEl = $('fpsState'), fpsLowEl = $('fpsLow');
const triEl = $('triangles'), callsEl = $('calls'), chunkEl = $('chunks');
const statusEl = $('status'), loadingEl = $('loading'), errorEl = $('error');
const movePad = $('movePad'), stick = $('stick'), lookZone = $('lookZone');

let CHUNK_SIZE = 48, LOAD_RADIUS = 1;
const CHUNK_FILES = new Map();
const SPAWN = new THREE.Vector3(-5.7, 0, -18);

function showError(message) {
  errorEl.textContent = message;
  errorEl.style.display = 'block';
  loadingEl.style.display = 'none';
  statusEl.textContent = 'Test could not start';
}

async function fetchGzipArrayBuffer(url) {
  const response = await fetch(url, { cache: 'no-store' });
  if (!response.ok) throw new Error('Could not load ' + url + ' (' + response.status + ')');
  const compressed = await response.arrayBuffer();
  if (!('DecompressionStream' in window)) throw new Error('This phone browser cannot open the compressed model files. Please try Chrome on Android.');
  const stream = new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
  return await new Response(stream).arrayBuffer();
}

function makeToonGradient() {
  const data = new Uint8Array([
    92,92,92,255, 148,148,148,255, 205,205,205,255, 255,255,255,255
  ]);
  const texture = new THREE.DataTexture(data, 4, 1, THREE.RGBAFormat);
  texture.magFilter = THREE.NearestFilter;
  texture.minFilter = THREE.NearestFilter;
  texture.generateMipmaps = false;
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xbad2d2);
scene.fog = new THREE.Fog(0xbad2d2, 48, 135);
const camera = new THREE.PerspectiveCamera(58, innerWidth / innerHeight, 0.08, 180);
const renderer = new THREE.WebGLRenderer({
  canvas, antialias: true, alpha: false, powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.25));
renderer.setSize(innerWidth, innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = false;
renderer.info.autoReset = true;

const toonGradient = makeToonGradient();
scene.add(new THREE.HemisphereLight(0xe4eee9, 0x555b4c, 1.75));
const keyLight = new THREE.DirectionalLight(0xfff4df, 2.25);
keyLight.position.set(-28, 36, -18);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xc5d9e4, 0.55);
fillLight.position.set(22, 16, 18);
scene.add(fillLight);

const worldFloor = new THREE.Mesh(
  new THREE.PlaneGeometry(512, 512),
  new THREE.MeshToonMaterial({ color: 0x667c56, gradientMap: toonGradient })
);
worldFloor.rotation.x = -Math.PI / 2;
worldFloor.position.y = -0.32;
scene.add(worldFloor);

const chunkRoot = new THREE.Group();
chunkRoot.name = 'loaded_chunks';
scene.add(chunkRoot);
const loadedChunks = new Map();
const loader = new GLTFLoader();
const outlineMaterial = new THREE.LineBasicMaterial({
  color: 0x1b2423, transparent: true, opacity: 0.74, depthTest: true, depthWrite: false
});

function attachChunkOutlines(root) {
  const positions = [];
  root.updateMatrixWorld(true);
  root.traverse((object) => {
    if (!object.isMesh || !object.geometry) return;
    const edgeGeometry = new THREE.EdgesGeometry(object.geometry, 28);
    const edgePositions = edgeGeometry.attributes.position;
    const world = object.matrixWorld;
    for (let i = 0; i < edgePositions.count; i++) {
      const v = new THREE.Vector3().fromBufferAttribute(edgePositions, i).applyMatrix4(world);
      positions.push(v.x, v.y + 0.003, v.z);
    }
    edgeGeometry.dispose();
  });
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  const lines = new THREE.LineSegments(geometry, outlineMaterial);
  lines.name = 'chunk_ink_outlines';
  lines.renderOrder = 3;
  root.add(lines);
}

async function addChunk(key, url, x, z) {
  if (loadedChunks.has(key)) return;
  const bytes = await fetchGzipArrayBuffer(url);
  const gltf = await new Promise((resolve, reject) => {
    loader.parse(bytes, new URL('.', location.href).href, resolve, reject);
  });
  const root = gltf.scene;
  root.position.set(x * CHUNK_SIZE, 0, z * CHUNK_SIZE);
  root.traverse((object) => {
    if (!object.isMesh) return;
    object.frustumCulled = true;
    const hasColors = !!object.geometry.attributes.color;
    const sourceColor = object.material?.color ? object.material.color.clone() : new THREE.Color(0x858c88);
    object.material = new THREE.MeshToonMaterial({
      color: hasColors ? 0xffffff : sourceColor,
      vertexColors: hasColors,
      gradientMap: toonGradient,
      side: THREE.DoubleSide,
      flatShading: true
    });
  });
  attachChunkOutlines(root);
  chunkRoot.add(root);
  loadedChunks.set(key, root);
  chunkEl.textContent = String(loadedChunks.size);
}

async function updateChunkRing() {
  const cx = Math.floor((playerRoot.position.x + CHUNK_SIZE / 2) / CHUNK_SIZE);
  const cz = Math.floor((playerRoot.position.z + CHUNK_SIZE / 2) / CHUNK_SIZE);
  const needed = new Set();
  for (let z = cz - LOAD_RADIUS; z <= cz + LOAD_RADIUS; z++) {
    for (let x = cx - LOAD_RADIUS; x <= cx + LOAD_RADIUS; x++) {
      const key = x + ',' + z;
      if (!CHUNK_FILES.has(key)) continue;
      needed.add(key);
      if (!loadedChunks.has(key)) await addChunk(key, CHUNK_FILES.get(key), x, z);
    }
  }
  for (const [key, root] of loadedChunks) {
    if (needed.has(key)) continue;
    chunkRoot.remove(root);
    root.traverse((object) => {
      if (object.geometry) object.geometry.dispose();
      if (object.material && object.material !== outlineMaterial) {
        const mats = Array.isArray(object.material) ? object.material : [object.material];
        for (const mat of mats) mat.dispose();
      }
    });
    loadedChunks.delete(key);
  }
  chunkEl.textContent = String(loadedChunks.size);
}

const playerRoot = new THREE.Group();
playerRoot.position.copy(SPAWN);
scene.add(playerRoot);
let mixer = null, walkAction = null;
let walkIsActive = false;
let moving = false;

function styleKnight(root) {
  root.traverse((object) => {
    if (!object.isMesh) return;
    object.frustumCulled = true;
    const sourceColor = object.material && object.material.color
      ? object.material.color.clone() : new THREE.Color(0xb6bcc0);
    object.material = new THREE.MeshToonMaterial({
      color: sourceColor,
      gradientMap: toonGradient,
      flatShading: true,
      side: THREE.DoubleSide
    });
  });
}

const input = { x: 0, y: 0, keys: new Set() };
let cameraYaw = 0.20, cameraPitch = 0.12;
let lastLook = null, movePointer = null;

function setStick(dx, dy) {
  const radius = 48;
  const length = Math.hypot(dx, dy) || 1;
  const scale = Math.min(1, radius / length);
  const x = dx * scale, y = dy * scale;
  stick.style.transform = 'translate(' + x + 'px, ' + y + 'px)';
  input.x = x / radius;
  input.y = -y / radius;
}
function resetStick() {
  stick.style.transform = 'translate(0px, 0px)';
  input.x = 0;
  input.y = 0;
}
movePad.addEventListener('pointerdown', (event) => {
  movePointer = event.pointerId;
  movePad.setPointerCapture(event.pointerId);
  const rect = movePad.getBoundingClientRect();
  setStick(event.clientX - (rect.left + rect.width / 2), event.clientY - (rect.top + rect.height / 2));
});
movePad.addEventListener('pointermove', (event) => {
  if (event.pointerId !== movePointer) return;
  const rect = movePad.getBoundingClientRect();
  setStick(event.clientX - (rect.left + rect.width / 2), event.clientY - (rect.top + rect.height / 2));
});
function endMove(event) {
  if (event.pointerId === movePointer) {
    movePointer = null;
    resetStick();
  }
}
movePad.addEventListener('pointerup', endMove);
movePad.addEventListener('pointercancel', endMove);
lookZone.addEventListener('pointerdown', (event) => {
  lastLook = { id: event.pointerId, x: event.clientX, y: event.clientY };
  lookZone.setPointerCapture(event.pointerId);
});
lookZone.addEventListener('pointermove', (event) => {
  if (!lastLook || event.pointerId !== lastLook.id) return;
  const dx = event.clientX - lastLook.x, dy = event.clientY - lastLook.y;
  lastLook.x = event.clientX;
  lastLook.y = event.clientY;
  cameraYaw -= dx * 0.0042;
  cameraPitch = THREE.MathUtils.clamp(cameraPitch + dy * 0.0025, -0.08, 0.48);
});
function endLook(event) {
  if (lastLook && event.pointerId === lastLook.id) lastLook = null;
}
lookZone.addEventListener('pointerup', endLook);
lookZone.addEventListener('pointercancel', endLook);
window.addEventListener('keydown', (e) => input.keys.add(e.key.toLowerCase()));
window.addEventListener('keyup', (e) => input.keys.delete(e.key.toLowerCase()));

const clock = new THREE.Clock();
let frames = 0, fpsStart = performance.now(), latestFps = 0;
const fpsSamples = [];
let fpsWindowReady = false, chunkCheckAt = 0;
const fwd = new THREE.Vector3();
const move = new THREE.Vector3();
const cameraOffset = new THREE.Vector3();
const targetOffset = new THREE.Vector3();
const camDesired = new THREE.Vector3();
const lookTarget = new THREE.Vector3();

function updateMovement(dt) {
  let forward = input.y, strafe = input.x;
  if (input.keys.has('w') || input.keys.has('arrowup')) forward = Math.max(forward, 1);
  if (input.keys.has('s') || input.keys.has('arrowdown')) forward = Math.min(forward, -1);
  if (input.keys.has('a') || input.keys.has('arrowleft')) strafe = Math.min(strafe, -1);
  if (input.keys.has('d') || input.keys.has('arrowright')) strafe = Math.max(strafe, 1);
  const mag = Math.hypot(forward, strafe);
  moving = mag > 0.12;
  if (moving) {
    const dirX = Math.sin(cameraYaw), dirZ = Math.cos(cameraYaw);
    const sideX = Math.cos(cameraYaw), sideZ = -Math.sin(cameraYaw);
    move.set(dirX * forward + sideX * strafe, 0, dirZ * forward + sideZ * strafe).normalize();
    playerRoot.position.addScaledVector(move, 3.2 * dt);
    playerRoot.position.x = THREE.MathUtils.clamp(playerRoot.position.x, -22.5, 22.5);
    playerRoot.position.z = THREE.MathUtils.clamp(playerRoot.position.z, -22.5, 22.5);
    playerRoot.rotation.y = Math.atan2(move.x, move.z);
  }
  if (walkAction) {
    if (moving && !walkIsActive) {
      walkAction.enabled = true;
      walkAction.paused = false;
      walkAction.reset().fadeIn(0.16).play();
      walkIsActive = true;
    } else if (!moving && walkIsActive) {
      walkAction.fadeOut(0.16);
      walkIsActive = false;
    }
  }
}

function updateCamera(dt) {
  const sy = Math.sin(cameraYaw), cz = Math.cos(cameraYaw);
  fwd.set(sy, 0, cz).normalize();
  cameraOffset.set(0, 2.1 + cameraPitch, 0).addScaledVector(fwd, -4.1);
  targetOffset.set(0, 1.1, 0).addScaledVector(fwd, 5.4);
  camDesired.copy(playerRoot.position).add(cameraOffset);
  camera.position.lerp(camDesired, 1 - Math.exp(-8 * dt));
  lookTarget.copy(playerRoot.position).add(targetOffset);
  camera.lookAt(lookTarget);
}

function updateHud(now) {
  frames++;
  const elapsed = now - fpsStart;
  if (elapsed >= 650) {
    latestFps = Math.round(frames * 1000 / elapsed);
    fpsEl.textContent = String(latestFps);
    fpsStateEl.textContent = latestFps >= 30 ? '· target met' : '· below 30';
    fpsStateEl.style.color = latestFps >= 30 ? '#b8e2be' : '#ffbc8a';
    fpsSamples.push({ time: now, fps: latestFps });
    while (fpsSamples.length && now - fpsSamples[0].time > 30000) fpsSamples.shift();
    fpsWindowReady = fpsSamples.length >= 40 && now - fpsSamples[0].time >= 29000;
    fpsLowEl.textContent = fpsWindowReady
      ? String(Math.min.apply(null, fpsSamples.map((sample) => sample.fps)))
      : 'warming up';
    frames = 0;
    fpsStart = now;
  }
  triEl.textContent = renderer.info.render.triangles.toLocaleString();
  callsEl.textContent = String(renderer.info.render.calls);
  if (fpsWindowReady && latestFps >= 30) statusEl.textContent = '30-second sample ready — target currently met';
  else if (latestFps >= 30) statusEl.textContent = 'Running at or above the 30 FPS target';
  else if (latestFps > 0) statusEl.textContent = 'Below target — keep this test area unchanged';
}

function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  updateMovement(dt);
  if (mixer) mixer.update(dt);
  updateCamera(dt);
  if (now > chunkCheckAt) {
    chunkCheckAt = now + 500;
    updateChunkRing().catch(showError);
  }
  renderer.render(scene, camera);
  updateHud(now);
}

window.addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.25));
  renderer.setSize(innerWidth, innerHeight, false);
});

async function start() {
  try {
    const manifestResponse = await fetch('./manifest.json', { cache: 'no-store' });
    if (!manifestResponse.ok) throw new Error('Could not read the chunk manifest (' + manifestResponse.status + ')');
    const manifest = await manifestResponse.json();
    CHUNK_SIZE = manifest.chunkSizeUnits;
    LOAD_RADIUS = manifest.loadRadiusChunks;
    SPAWN.fromArray(manifest.player.spawn);
    for (const item of manifest.chunks) CHUNK_FILES.set(item.id, './' + item.file);
    const first = manifest.chunks.find((item) => item.id === '0,0');
    if (!first) throw new Error('The first chunk (0,0) is missing from the manifest');
    await addChunk(first.id, CHUNK_FILES.get(first.id), 0, 0);
    const playerBytes = await fetchGzipArrayBuffer('./' + manifest.player.file);
    const knight = await new Promise((resolve, reject) => {
      loader.parse(playerBytes, new URL('.', location.href).href, resolve, reject);
    });
    const playerModel = knight.scene;
    styleKnight(playerModel);
    playerRoot.add(playerModel);
    mixer = new THREE.AnimationMixer(playerModel);
    const walkClip = knight.animations.find((clip) => clip.name.toLowerCase() === 'walk') || knight.animations[0];
    if (walkClip) {
      walkAction = mixer.clipAction(walkClip);
      walkAction.setLoop(THREE.LoopRepeat, Infinity);
      // Keep the knight in its bind/idle pose until the user moves.
      walkAction.play();
      walkAction.paused = true;
      walkAction.enabled = false;
      walkIsActive = false;
    }
    statusEl.textContent = 'Walk: ' + (walkClip ? walkClip.name : 'not found') + ' · ' + CHUNK_SIZE + '×' + CHUNK_SIZE + ' unit tile';
    loadingEl.style.display = 'none';
    updateCamera(1 / 60);
    requestAnimationFrame(animate);
  } catch (error) {
    console.error(error);
    showError((error.message || error) + '. Check that mobile data/Wi-Fi is on and reopen the link.');
  }
}
start();