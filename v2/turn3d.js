import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// Real-photo product turner: every face is a rectified photo of the actual piece.
export function mountBoard(el, spec){
  const W = () => el.clientWidth, H = () => el.clientHeight;
  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true, preserveDrawingBuffer:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(W(), H());
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  el.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(28, W()/H(), 0.1, 100);

  const L = new THREE.TextureLoader();
  const tex = (u, flip) => { const t = L.load(u, () => draw()); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    if (flip) { t.wrapS = THREE.RepeatWrapping; t.repeat.x = -1; } return t; };
  const mat = (u, flip, k=1) => new THREE.MeshLambertMaterial({map: tex(u, flip), color: new THREE.Color(k,k,k)});
  const [x, y, z] = spec.size; // inches: length, thickness, width
  const s = 1 / x;
  const geo = new RoundedBoxGeometry(x*s, y*s, z*s, 4, y*s*0.14);
  const m = [
    mat(spec.end, false, .92), mat(spec.end, true, .92),
    mat(spec.top), mat(spec.bottom || spec.top, true, .8),
    mat(spec.side, false, .95), mat(spec.side, true, .95)];
  const board = new THREE.Mesh(geo, m);
  board.position.y = y*s/2;
  scene.add(board);

  // soft contact shadow, drawn once
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), rg = g.createRadialGradient(128,128,10,128,128,128);
  rg.addColorStop(0,'rgba(40,28,18,.55)'); rg.addColorStop(.55,'rgba(40,28,18,.22)'); rg.addColorStop(1,'rgba(40,28,18,0)');
  g.fillStyle = rg; g.fillRect(0,0,256,256);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.25, z*s*1.35), new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c), transparent:true, depthWrite:false}));
  shadow.rotation.x = -Math.PI/2; shadow.position.y = 0.0005;
  scene.add(shadow);

  scene.add(new THREE.HemisphereLight(0xfff8ee, 0x8a7a6a, 2.2));
  const sun = new THREE.DirectionalLight(0xfff4e6, 0.9); sun.position.set(-1, 3, 2); scene.add(sun);

  let yaw = spec.yaw ?? -0.5, pitch = spec.pitch ?? 0.5, vy = 0, dragging = false, touched = false, last = 0;
  const dist = spec.dist ?? 2.5;
  function draw(){
    cam.aspect = W()/H(); cam.updateProjectionMatrix();
    const d = dist*(0.8+0.55*Math.sin(pitch))/Math.min(1, cam.aspect);
    cam.position.set(Math.sin(yaw)*Math.cos(pitch)*d, Math.sin(pitch)*d + 0.02, Math.cos(yaw)*Math.cos(pitch)*d);
    cam.lookAt(0, 0.02, 0);
    shadow.rotation.z = 0;
    board.rotation.y = 0;
    renderer.render(scene, cam);
  }
  function loop(t){
    const dt = Math.min(50, t - last); last = t;
    if (!dragging){
      if (!touched && !matchMedia('(prefers-reduced-motion: reduce)').matches) yaw += dt*0.00018;
      else { yaw += vy; vy *= 0.92; }
    }
    draw();
    if (el.isConnected) requestAnimationFrame(loop);
  }
  let px, py;
  el.style.touchAction = 'pan-y';
  el.addEventListener('pointerdown', e => { dragging = touched = true; px = e.clientX; py = e.clientY; vy = 0; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => { if (!dragging) return;
    const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY;
    vy = -dx * 0.008; yaw += vy;
    pitch = Math.min(0.95, Math.max(0.18, pitch + dy*0.006)); });
  const up = () => dragging = false;
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  addEventListener('resize', () => { renderer.setSize(W(), H()); draw(); });
  requestAnimationFrame(loop);
  return { set(y, p){ yaw = y; pitch = p; touched = true; vy = 0; draw(); } };
}
