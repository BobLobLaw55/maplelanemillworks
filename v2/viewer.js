import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const SPECIES = ['walnut','cherry','curlymaple','hickory','sapele','maple'];
const loader = new THREE.TextureLoader();
const texCache = {};
function tex(path){
  if(!texCache[path]){
    const t = loader.load(path); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.anisotropy = 8;
    texCache[path] = t;
  }
  return texCache[path];
}

// Wood material: grain follows the mesh's local X axis.
// Faces use Jacob's real board photos; ends use end-grain; every part gets its own patch of grain.
function wood(species, seed){
  const rnd = mulberry(seed);
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.62, clearcoat: 0.18, clearcoatRoughness: 0.55, color: 0xffffff });
  const u = {
    faceMap: { value: tex(`assets/tex/${species}.jpg`) },
    endMap: { value: tex(`assets/tex/${species}_end.jpg`) },
    faceSize: { value: new THREE.Vector2(17, 8.5) },
    endSize: { value: 3.2 },
    offA: { value: new THREE.Vector2(rnd(), rnd()) },
    offB: { value: new THREE.Vector2(rnd(), rnd()) },
    tint: { value: new THREE.Vector3(1 + (rnd()-.5)*0.06, 1 + (rnd()-.5)*0.05, 1 + (rnd()-.5)*0.05) }
  };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOP; varying vec3 vON;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP = position; vON = normal;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vOP; varying vec3 vON;
        uniform sampler2D faceMap; uniform sampler2D endMap; uniform vec2 faceSize; uniform float endSize;
        uniform vec2 offA; uniform vec2 offB; uniform vec3 tint;`)
      .replace('#include <map_fragment>', `
        vec3 n = normalize(vON); vec3 w = pow(abs(n), vec3(6.0)); w /= (w.x + w.y + w.z);
        vec2 uvTop = vec2(vOP.x, vOP.z) / faceSize + (n.y >= 0.0 ? offA : offB);
        vec4 cTop = texture2D(faceMap, uvTop);
        vec2 uvSide = vec2(vOP.x / faceSize.x, vOP.y / faceSize.y * 1.6) + offA.yx + vec2(0.37, 0.21) * sign(n.z);
        vec4 cSide = texture2D(faceMap, uvSide);
        vec4 cEnd = texture2D(endMap, vec2(vOP.z, vOP.y) / endSize + offB);
        vec4 c = cTop * w.y + cSide * w.z + cEnd * w.x;
        diffuseColor.rgb *= c.rgb * tint;`);
  };
  m.customProgramCacheKey = () => 'wood3';
  return m;
}
function mulberry(a){ return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

const metalBlack = new THREE.MeshStandardMaterial({ color: 0x141414, roughness: 0.42, metalness: 0.75 });
const metalBrass = new THREE.MeshStandardMaterial({ color: 0xb48a4a, roughness: 0.35, metalness: 0.9 });

// part: a board whose grain runs along its length
function part(g, sp, seed, len, h, d, x, y, z, rot){
  const r = Math.min(0.09, h * 0.12, d * 0.12);
  const m = new THREE.Mesh(new RoundedBoxGeometry(len, h, d, 3, r), wood(sp, seed));
  m.position.set(x, y, z); if(rot) m.rotation.set(rot[0], rot[1], rot[2]);
  m.castShadow = m.receiveShadow = true; g.add(m); return m;
}
function cyl(g, mat, r, len, x, y, z, rx, rz){
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 28), mat);
  m.position.set(x, y, z); m.rotation.set(rx || 0, 0, rz || 0); m.castShadow = true; g.add(m); return m;
}
function barPull(g, mat, x, y, z, along){ // bar pull mounted on a horizontal surface, bar runs along Z
  for(const s of [-1, 1]) cyl(g, mat, 0.17, 1.1, x, y + 0.55, z + s * 2.4);
  cyl(g, mat, 0.21, 6.4, x, y + 1.1, z, Math.PI / 2, 0);
}

export const PRODUCTS = {
  board: { name: 'Charcuterie Board', wall: false, sizes: [['12 × 16', 16, 12, '$80'], ['16 × 20', 20, 16, '$105']],
    woods: ['walnut','cherry','curlymaple','hickory','sapele','maple'],
    build(g, sp, L, W){
      const T = 0.75; part(g, sp, 11, L, T, W, 0, T / 2, 0);
      for(const s of [-1, 1]) barPull(g, metalBlack, s * (L / 2 - 1.5), T, 0);
    } },
  tray: { name: 'Serving Tray', wall: false, sizes: [['12 × 16', 16, 12, '$85'], ['16 × 20', 20, 16, '$110']],
    woods: ['walnut','cherry','curlymaple','hickory','sapele','maple'],
    build(g, sp, L, W){
      const F = 0.5, H = 1.9, T = 0.55;
      part(g, sp, 21, L - 0.1, F, W - 0.1, 0, F / 2, 0);
      part(g, sp, 22, L, H, T, 0, H / 2, W / 2 - T / 2);
      part(g, sp, 23, L, H, T, 0, H / 2, -W / 2 + T / 2);
      part(g, sp, 24, W - 2 * T, H, T, L / 2 - T / 2, H / 2, 0, [0, Math.PI / 2, 0]);
      part(g, sp, 25, W - 2 * T, H, T, -L / 2 + T / 2, H / 2, 0, [0, Math.PI / 2, 0]);
      const mat = sp === 'walnut' ? metalBlack : metalBrass;
      for(const s of [-1, 1]){
        for(const z of [-2.2, 2.2]) cyl(g, mat, 0.15, 0.9, s * (L / 2 + 0.45), H * 0.62, z, 0, Math.PI / 2);
        cyl(g, mat, 0.19, 5.6, s * (L / 2 + 0.9), H * 0.62, 0, Math.PI / 2, 0);
      }
    } },
  peg: { name: 'Hanging Peg Shelf', wall: true, sizes: [['24 in', 24, 0, '$60'], ['36 in', 36, 0, '$80']],
    woods: ['walnut','cherry','curlymaple','hickory','sapele','maple'],
    build(g, sp, L){
      const D = 5.5, top = 6.2;
      part(g, sp, 31, L, 1.25, D, 0, top, 0);
      for(const s of [-1, 1]) part(g, sp, 32 + s, 4.6, 0.875, D, s * (L / 2 - 0.44), top - 0.62 - 2.3, 0, [0, 0, Math.PI / 2]);
      part(g, sp, 35, L - 1.75, 2.6, 0.75, 0, 1.55, -D / 2 + 0.375);
      const n = Math.round(L / 4); const step = (L - 4) / (n - 1);
      for(let i = 0; i < n; i++){
        const x = -L / 2 + 2 + i * step;
        part(g, sp, 40 + i, 3.4, 0.75, 0.75, x, 1.85, -D / 2 + 0.75 + 1.6, [0, Math.PI / 2, 0.12]);
      }
    } },
  towel: { name: 'Towel Bar', wall: true, sizes: [['24 in', 24, 0, '$55'], ['36 in', 36, 0, '$70']],
    woods: ['walnut','cherry','curlymaple','hickory','sapele','maple'],
    build(g, sp, L){
      const D = 4.75, H = 2.3, T = 0.75, y = 4;
      part(g, sp, 51, L, H, T, 0, y, -D / 2 + T / 2);
      part(g, sp, 52, L, H, T, 0, y, D / 2 - T / 2);
      for(const s of [-1, 1]) part(g, sp, 53 + s, D - 2 * T, H, T, s * (L / 2 - T / 2), y, 0, [0, Math.PI / 2, 0]);
    } }
};
export const PRICES = {
  board: { walnut: [80,105], cherry: [60,70], curlymaple: [65,80], hickory: [55,65], sapele: [65,80], maple: [45,55] },
  tray: { walnut: [85,110], cherry: [60,70], curlymaple: [65,80], hickory: [55,65], sapele: [70,85], maple: [65,75] },
  peg: { walnut: [60,80], cherry: [32.5,40], curlymaple: [42.5,55], hickory: [30,37.5], sapele: [42.5,55], maple: [27.5,35] },
  towel: { walnut: [55,70], cherry: [32.5,40], curlymaple: [37.5,50], hickory: [27.5,35], sapele: [37.5,50], maple: [27.5,35] }
};
export const WOOD_NAMES = { walnut: 'Black walnut', cherry: 'Cherry', curlymaple: 'Curly maple', hickory: 'Rustic hickory', sapele: 'Ribbon sapele', maple: 'Rustic maple' };

export function mountViewer(canvas){
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.82;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#e7e3db');
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.38;
  const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 400);
  const controls = new OrbitControls(cam, canvas); controls.enableDamping = true; controls.enablePan = false;
  controls.autoRotateSpeed = 0.8;
  const key = new THREE.DirectionalLight('#ffe3c4', 1.55); key.position.set(-14, 16, 12); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 9; key.shadow.blurSamples = 20; key.shadow.bias = -0.0004;
  Object.assign(key.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 80 }); scene.add(key);
  const rim = new THREE.DirectionalLight('#d6dde6', 0.35); rim.position.set(16, 8, -14); scene.add(rim);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.22 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(400, 200), new THREE.MeshStandardMaterial({ color: '#e1dcd2', roughness: 0.95 }));
  wall.receiveShadow = true; wall.position.y = 0; scene.add(wall);
  const g = new THREE.Group(); scene.add(g);
  let cur = {};
  function show(id, sp, si){
    const P = PRODUCTS[id]; const sz = P.sizes[si || 0];
    g.traverse(o => { if(o.isMesh){ o.geometry.dispose(); } }); g.clear();
    P.build(g, sp, sz[1], sz[2]);
    if(P.wall){
      const D = id === 'peg' ? 5.5 : 4.75;
      wall.visible = true; floor.visible = false; wall.position.set(0, 0, -D / 2 - 0.01);
      g.position.set(0, -3.5, 0);
      key.position.set(-12, 18, 16);
      cam.position.set(sz[1] * 0.55, sz[1] * 0.42, sz[1] * 1.75); controls.target.set(0, 0.5, 0);
      controls.minAzimuthAngle = -1.05; controls.maxAzimuthAngle = 1.05; controls.minPolarAngle = 0.5; controls.maxPolarAngle = 2.0;
      controls.minDistance = sz[1] * 1.0; controls.maxDistance = sz[1] * 2.6; controls.autoRotate = false;
    } else {
      wall.visible = false; floor.visible = true; g.position.set(0, 0, 0);
      key.position.set(-14, 16, 12);
      const L = sz[1]; cam.position.set(L * 1.35, L * 1.05, L * 1.6); controls.target.set(0, 0.6, 0);
      controls.minAzimuthAngle = -Infinity; controls.maxAzimuthAngle = Infinity; controls.minPolarAngle = 0.15; controls.maxPolarAngle = Math.PI * 0.47;
      controls.minDistance = L * 1.6; controls.maxDistance = L * 3.4; controls.autoRotate = !cur.touched;
    }
    const k = cam.aspect < 1.25 ? (P.wall ? 1.4 : 1.22) : 1; cam.position.sub(controls.target).multiplyScalar(k).add(controls.target);
    controls.update(); cur = { ...cur, id, sp, si };
  }
  controls.addEventListener('start', () => { controls.autoRotate = false; cur.touched = true; });
  function size(){ const w = canvas.clientWidth, h = canvas.clientHeight; if(!w || !h) return; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  new ResizeObserver(size).observe(canvas); size();
  let visible = true; new IntersectionObserver(e => visible = e[0].isIntersecting).observe(canvas);
  renderer.setAnimationLoop(() => { if(!visible) return; controls.update(); renderer.render(scene, cam); });
  return { show };
}
