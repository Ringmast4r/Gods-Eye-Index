// The README's moving picture: an eye whose iris is the Earth, wearing the Ringmast4r top hat, with four screens beside it.
// Each screen shows one dashboard of the index as it really looked (docs/media/screen-*.webp, taken by capture_screens.py).
// The hat is the one from the Ringmast4r profile page (same proportions, measured from the brand photo of the hat).
// The continents are dots baked from Natural Earth's public-domain land outline (land.json, made by bake_land.py).
// The lit cities and the lines between them are decoration: they are not data from any of the four dashboards.
//
// Everything repeats after exactly one loop, so the last frame meets the first: the Earth turns once, the hat turns once the
// other way, every satellite comes round to where it began and every light on a line reaches the place of the one ahead of it.
//
// The canvas is TRANSPARENT; render_hero.py adds the ground, the reflection, the glow and the type.
// window.renderFrame(phase, layer): 'solid' = eye, Earth, hat and screens; 'mirror' = the same, upside down under the floor;
// 'fx' = the halo of the Earth, rings on the floor and sparks (hidden where something solid is in front of them).

import * as THREE from 'three';

const q = new URLSearchParams(location.search);
const W = +(q.get('w') || 1200), H = +(q.get('h') || 630);
const TAU = Math.PI * 2, ACCENT = 0x22C55E, DEEP = 0x176B3A;
const FLOOR = -1.22;
const CY = -0.12;                                               // the middle of the eye and of the Earth
const EYE_A = 1.74, EYE_H = 0.98, EARTH = 0.70;                 // half the eye's width, half its height, the Earth's radius
const canvas = document.getElementById('hero');
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: false });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);
renderer.autoClear = false;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(24, W / H, 0.1, 100);
camera.position.set(0, 1.95, 9.9);
camera.lookAt(0, -0.13, 0);
camera.updateMatrixWorld();
const world = new THREE.Group(); scene.add(world);            // everything solid; mirrored for the reflection

// ---------- light: a dark room, a warm box above, green strips left and right, a cold light from behind ----------
function stageEnv() {
  const env = new THREE.Scene();
  env.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16),
    new THREE.MeshBasicMaterial({ color: new THREE.Color(0.011, 0.016, 0.013), side: THREE.BackSide })));
  const card = (w, h, x, y, z, rgb, k) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(...rgb).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m);
  };
  card(7, 7, 0, 11, 1, [1, 0.96, 0.90], 3.4);
  card(9, 2.2, 0, 3.2, 12, [1, 0.94, 0.86], 2.0);
  card(3, 6, -8, 2, 7, [0.94, 1, 0.96], 1.9);
  card(1.4, 12, 9, 1, 2, [0.14, 0.86, 0.42], 4.2);
  card(1.4, 12, -9, 1, -2, [0.10, 0.74, 0.36], 3.4);
  card(4, 8, 3, 3, -10, [0.78, 1, 0.86], 2.0);
  card(20, 6, 0, -9, 0, [0.012, 0.08, 0.04], 1);
  const pm = new THREE.PMREMGenerator(renderer);
  const tex = pm.fromScene(env, 0.02).texture;
  pm.dispose();
  return tex;
}
scene.environment = stageEnv();
const key = new THREE.SpotLight(0xfff1dc, 80, 30, 0.5, 0.6, 1.2); key.position.set(0.5, 9, 3.5); key.target.position.set(0, 0, 0);
const rimG = new THREE.DirectionalLight(0x3fd487, 1.8); rimG.position.set(5, 2, -4);
const rimW = new THREE.DirectionalLight(0xe3ffee, 1.4); rimW.position.set(-4, 4, -5);
scene.add(key, key.target, rimG, rimW);

const M = o => new THREE.MeshPhysicalMaterial(o);
const gold = M({ color: 0xd9a64e, metalness: 1, roughness: 0.28, envMapIntensity: 1.25 });
const glow = (c, k = 1) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) }); m.toneMapped = false; return m; };
const faint = (c, k, opacity) => { const m = glow(c, k); m.transparent = true; m.opacity = opacity; m.depthWrite = false; return m; };
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const ghosts = [];                                              // see-through things: they hide nothing behind them

// ---------- the hat (from the Ringmast4r profile page; crown base radius 1, brim at y = 0) ----------
const HAT_SCALE = 0.46;
const CH = 1.62, TOP = 1.245, BRIM = 1.5;
const rc = y => 1 + (TOP - 1) * Math.pow(Math.max(0, y) / CH, 1.35);
const tip = new THREE.Group(); tip.rotation.set(0.05, 0, -0.10); world.add(tip);
const spin = new THREE.Group(); tip.add(spin);
const hat = new THREE.Group(); hat.scale.setScalar(HAT_SCALE); spin.add(hat);
const feltTop = M({ color: 0x070709, roughness: 0.85, sheen: 0.5, sheenColor: 0x24222a, sheenRoughness: 0.6, envMapIntensity: 0.6, side: THREE.DoubleSide });
const felt = M({ color: 0x0b0b0e, roughness: 0.78, sheen: 1, sheenColor: 0x4a4650, sheenRoughness: 0.45, envMapIntensity: 0.9, side: THREE.DoubleSide });
const satin = M({ color: 0xa00c14, roughness: 0.32, sheen: 0.5, sheenColor: 0xd83a3a, sheenRoughness: 0.35, clearcoat: 0.2, clearcoatRoughness: 0.3,
  anisotropy: 0.75, anisotropyRotation: Math.PI / 2, envMapIntensity: 0.75 });
const goldCord = M({ color: 0xc89a4c, metalness: 0.85, roughness: 0.45, envMapIntensity: 1.1 });
const socket = M({ color: 0x050403, roughness: 0.6 });

function crown() {
  const pts = [];
  for (let i = 0; i <= 60; i++) { const y = -0.02 + (CH - 0.05 + 0.02) * i / 60; pts.push(new THREE.Vector2(rc(y), y)); }
  const f = 0.05, cx = rc(CH) - f, cy = CH - f;
  for (let i = 1; i <= 10; i++) { const a = i / 10 * Math.PI / 2; pts.push(new THREE.Vector2(cx + f * Math.cos(a), cy + f * Math.sin(a))); }
  const lid = [new THREE.Vector2(cx, CH)];
  for (let i = 1; i <= 12; i++) { const r = cx * (1 - i / 12); lid.push(new THREE.Vector2(r, CH + 0.012 * Math.sin(i / 12 * Math.PI / 2))); }
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.LatheGeometry(pts, 192), felt), new THREE.Mesh(new THREE.LatheGeometry(lid, 192), feltTop));
  return g;
}
const brimTop = r => 0.16 * Math.pow((r - 0.96) / (BRIM - 0.96), 2.6);
function brim() {
  const pts = [];
  for (let i = 0; i <= 40; i++) { const r = 0.96 + (BRIM - 0.96) * i / 40; pts.push(new THREE.Vector2(r, brimTop(r))); }
  const lip = 0.024, ly = brimTop(BRIM) - lip;
  for (let i = 1; i < 12; i++) { const a = Math.PI / 2 - i / 12 * Math.PI; pts.push(new THREE.Vector2(BRIM + lip * Math.cos(a), ly + lip * Math.sin(a))); }
  for (let i = 0; i <= 40; i++) { const r = BRIM - (BRIM - 0.96) * i / 40; pts.push(new THREE.Vector2(r, brimTop(r) - 2 * lip)); }
  pts.push(pts[0].clone());
  return new THREE.Mesh(new THREE.LatheGeometry(pts, 192), felt);
}
const PHI = 60 * Math.PI / 180;
function bandShape(y0, y1) {
  const rr = rc((y0 + y1) / 2), Sx = PHI * rr, rcorner = Math.min(0.11, (y1 - y0) / 2);
  const clip = s => {
    const e = Math.abs(s) - (Sx - rcorner);
    if (e <= 0) return [y0, y1];
    const dy = rcorner - Math.sqrt(Math.max(0, rcorner * rcorner - e * e));
    return [y0 + dy, y1 - dy];
  };
  return { rr, Sx, rcorner, clip };
}
function band(y0, y1) {
  const { rr, Sx, clip } = bandShape(y0, y1);
  const NU = 160, NV = 20, P = [], UV = [], I = [];
  for (let i = 0; i <= NU; i++) {
    const s = -Sx + 2 * Sx * i / NU, phi = s / rr;
    const [a, b] = clip(s * 0.999);
    const end = Math.min(1, (Sx - Math.abs(s)) / 0.12);
    for (let j = 0; j <= NV; j++) {
      const v = j / NV, y = a + (b - a) * v;
      const r = rc(y) + 0.008 + 0.022 * Math.sin(Math.PI * v) * Math.sqrt(end);
      P.push(r * Math.sin(phi), y, r * Math.cos(phi)); UV.push(i / NU, v);
    }
  }
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const a = i * (NV + 1) + j, b = a + NV + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2));
  g.setIndex(I); g.computeVertexNormals();
  return new THREE.Mesh(g, satin);
}
function rope(y0, y1) {
  const { rr, Sx, rcorner } = bandShape(y0, y1);
  const pad = 0.02, outline = [];
  const X = Sx + pad, Y0 = y0 - pad, Y1 = y1 + pad, R = rcorner + pad;
  const seg = (ax, ay, bx, by, n) => { for (let i = 0; i < n; i++) outline.push([ax + (bx - ax) * i / n, ay + (by - ay) * i / n]); };
  const arc = (cx, cy, a0, n) => { for (let i = 0; i < n; i++) { const a = a0 + i / n * Math.PI / 2; outline.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]); } };
  seg(-X + R, Y0, X - R, Y0, 300); arc(X - R, Y0 + R, -Math.PI / 2, 30);
  seg(X, Y0 + R, X, Y1 - R, 30); arc(X - R, Y1 - R, 0, 30);
  seg(X - R, Y1, -X + R, Y1, 300); arc(-X + R, Y1 - R, Math.PI / 2, 30);
  seg(-X, Y1 - R, -X, Y0 + R, 30); arc(-X + R, Y0 + R, Math.PI, 30);
  const rho = 0.013, lift = 0.02;
  const pos = outline.map(([s, y]) => { const phi = s / rr, r = rc(y) + lift; return V(r * Math.sin(phi), y, r * Math.cos(phi)); });
  const n = pos.length, group = new THREE.Group();
  let len = 0; for (let i = 0; i < n; i++) len += pos[i].distanceTo(pos[(i + 1) % n]);
  const twists = Math.round(len / 0.055);
  for (let k = 0; k < 3; k++) {
    const pts = [];
    for (let i = 0; i < n; i++) {
      const p = pos[i], t = pos[(i + 1) % n].clone().sub(pos[(i - 1 + n) % n]).normalize();
      const out = V(p.x, 0, p.z).normalize();
      const nrm = out.clone().sub(t.clone().multiplyScalar(out.dot(t))).normalize();
      const bin = V().crossVectors(t, nrm);
      const th = i / n * twists * TAU + k * TAU / 3;
      pts.push(p.clone().addScaledVector(nrm, rho * Math.cos(th)).addScaledVector(bin, rho * Math.sin(th)));
    }
    group.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), Math.round(n * 1.6), rho * 0.95, 6, true), gold));
  }
  return group;
}
function skull() {
  const g = new THREE.Group();
  const add = (geo, mat, x, y, z, sx = 1, sy = 1, sz = 1) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.scale.set(sx, sy, sz); g.add(m); };
  const ball = new THREE.SphereGeometry(1, 24, 16), box = new THREE.BoxGeometry(1, 1, 1);
  add(ball, gold, 0, 0.012, 0, 0.05, 0.054, 0.028);
  add(ball, gold, -0.024, -0.012, 0.01, 0.02, 0.018, 0.018); add(ball, gold, 0.024, -0.012, 0.01, 0.02, 0.018, 0.018);
  add(box, gold, 0, -0.034, 0.006, 0.034, 0.02, 0.022);
  add(ball, socket, -0.019, 0.002, 0.024, 0.017, 0.019, 0.01); add(ball, socket, 0.019, 0.002, 0.024, 0.017, 0.019, 0.01);
  add(ball, socket, 0, -0.018, 0.026, 0.007, 0.01, 0.006);
  add(box, socket, 0, -0.033, 0.0175, 0.03, 0.0028, 0.002);
  for (let i = -2; i <= 2; i++) add(box, socket, i * 0.0066, -0.033, 0.0175, 0.0016, 0.015, 0.002);
  return g;
}
function fringe() {
  const rng = mulberry32(5), P = [], N = [], I = [];
  for (let k = 0; k < 300; k++) {
    const phi = rng() * TAU, r = 0.99 + rng() * 0.02, L = 0.2 + rng() * 0.34, dphi = (rng() - 0.5) * 0.6, pts = [];
    for (let i = 0; i <= 6; i++) {
      const t = i / 6, rr = r + L * t, ph = phi + dphi * t * t + (rng() - 0.5) * 0.03;
      pts.push(V(rr * Math.sin(ph), brimTop(Math.min(rr, BRIM)) + 0.012 + 0.03 * Math.sin(t * Math.PI) * rng() + (i === 0 ? 0.03 : 0), rr * Math.cos(ph)));
    }
    const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.0055 + rng() * 0.003, 5, false);
    const base = P.length / 3;
    P.push(...geo.attributes.position.array); N.push(...geo.attributes.normal.array);
    for (const x of geo.index.array) I.push(base + x);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setIndex(I);
  return new THREE.Mesh(g, goldCord);
}
function buildHat() {
  hat.add(crown(), brim());
  for (const [y0, y1] of [[1.14, 1.4], [0.7, 0.96], [0.26, 0.52]]) {
    hat.add(band(y0, y1), rope(y0, y1));
    const { rr, Sx } = bandShape(y0, y1), ym = (y0 + y1) / 2;
    for (const side of [-1, 1]) {
      const phi = side * (Sx - 0.15) / rr, r = rc(ym) + 0.055;
      const s = skull(); s.position.set(r * Math.sin(phi), ym, r * Math.cos(phi)); s.rotation.y = phi * 0.35; s.scale.setScalar(2.0);
      hat.add(s);
    }
  }
  hat.add(fringe());
}


// ---------- the eye: two lids of gold with a line of light inside them, and marks like those of a gun sight ----------
function buildEye() {
  const r = (EYE_A * EYE_A + EYE_H * EYE_H) / (2 * EYE_H), most = Math.asin(EYE_A / r);
  const lid = (up, k, n = 72) => {                              // k shrinks the lid toward the middle of the eye
    const pts = [];
    for (let i = 0; i <= n; i++) { const a = (i / n * 2 - 1) * most; pts.push(V(r * Math.sin(a) * k, CY + up * (EYE_H - r + r * Math.cos(a)) * k, 0)); }
    return new THREE.CatmullRomCurve3(pts);
  };
  for (const up of [1, -1]) {
    world.add(new THREE.Mesh(new THREE.TubeGeometry(lid(up, 1), 180, 0.024, 12, false), gold));
    world.add(new THREE.Mesh(new THREE.TubeGeometry(lid(up, 0.93), 180, 0.0065, 8, false), glow(ACCENT, 1.25)));
    for (let i = -9; i <= 9; i++) {                             // the marks; none where the hat sits,
      if (Math.abs(i) < (up === 1 ? 4 : 3)) continue;                // nor where the name stands, under the eye
      const a = i / 10 * most, long = i % 3 === 0, len = long ? 0.11 : 0.055;
      const out = V(Math.sin(a), up * Math.cos(a), 0), at = V(r * Math.sin(a), CY + up * (EYE_H - r + r * Math.cos(a)), 0);
      const mark = new THREE.Mesh(new THREE.CylinderGeometry(0.0045, 0.0045, len, 6), long ? glow(0xffffff, 1.0) : glow(ACCENT, 1.0));
      mark.position.copy(at).addScaledVector(out, 0.07 + len / 2); mark.quaternion.setFromUnitVectors(V(0, 1, 0), out); world.add(mark);
    }
  }
  for (const side of [-1, 1]) { const end = new THREE.Mesh(new THREE.SphereGeometry(0.046, 24, 16), gold); end.position.set(side * EYE_A, CY, 0); world.add(end); }
}

// ---------- the Earth: a dark ball, the land as dots, a grid, lit cities with lines between them, two satellites ----------
const lean = new THREE.Group(); lean.position.set(0, CY, 0); lean.rotation.set(0.16, 0, 0.20); world.add(lean);
const earth = new THREE.Group(); lean.add(earth);
const onEarth = (lat, lon, k = 1) => { const a = lat * Math.PI / 180, b = lon * Math.PI / 180; return V(Math.cos(a) * Math.sin(b), Math.sin(a), Math.cos(a) * Math.cos(b)).multiplyScalar(EARTH * k); };
const CITIES = { london: [51.5, -0.1], newyork: [40.7, -74.0], losangeles: [34.0, -118.2], saopaulo: [-23.5, -46.6], lagos: [6.5, 3.4], cairo: [30.0, 31.2],
  moscow: [55.8, 37.6], dubai: [25.2, 55.3], delhi: [28.6, 77.2], singapore: [1.35, 103.8], beijing: [39.9, 116.4], tokyo: [35.7, 139.7], sydney: [-33.9, 151.2],
  johannesburg: [-26.2, 28.0], mexico: [19.4, -99.1], anchorage: [61.2, -149.9] };
const LINES = [['newyork', 'london'], ['london', 'dubai'], ['dubai', 'singapore'], ['singapore', 'tokyo'], ['tokyo', 'anchorage'], ['anchorage', 'losangeles'], ['losangeles', 'newyork'],
  ['saopaulo', 'lagos'], ['cairo', 'moscow'], ['delhi', 'beijing'], ['sydney', 'singapore'], ['johannesburg', 'dubai'], ['mexico', 'saopaulo'], ['london', 'lagos']];
const lights = [];                                              // the lights that run along the lines
function buildEarth(land) {
  earth.add(new THREE.Mesh(new THREE.SphereGeometry(EARTH, 96, 64),
    M({ color: 0x03100a, roughness: 0.36, metalness: 0.35, clearcoat: 0.7, clearcoatRoughness: 0.25, envMapIntensity: 1.15 })));
  const n = land.length / 2, dots = new THREE.InstancedMesh(new THREE.CircleGeometry(0.0098, 10), glow(0xffffff), n), o = new THREE.Object3D(), rng = mulberry32(7);
  const green = new THREE.Color(ACCENT), pale = new THREE.Color(0xd9ffe6), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const p = onEarth(land[2 * i] / 10, land[2 * i + 1] / 10, 1.004);
    o.position.copy(p); o.lookAt(p.clone().multiplyScalar(2)); o.updateMatrix(); dots.setMatrixAt(i, o.matrix);
    const t = rng(); dots.setColorAt(i, c.copy(green).multiplyScalar(0.62 + 0.5 * rng()).lerp(pale, t > 0.9 ? 0.75 : 0));
  }
  dots.frustumCulled = false; earth.add(dots);
  const grid = faint(ACCENT, 0.9, 0.30);
  for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(EARTH * 1.006, 0.0022, 6, 160), grid); m.rotation.y = i * Math.PI / 6; earth.add(m); ghosts.push(m); }
  for (const lat of [-60, -30, 0, 30, 60]) {
    const a = lat * Math.PI / 180, m = new THREE.Mesh(new THREE.TorusGeometry(EARTH * 1.006 * Math.cos(a), 0.0022, 6, 160), grid);
    m.rotation.x = Math.PI / 2; m.position.y = EARTH * 1.006 * Math.sin(a); earth.add(m); ghosts.push(m);
  }
  for (const [lat, lon] of Object.values(CITIES)) {
    const p = onEarth(lat, lon), up = p.clone().normalize(), tall = 0.05 + 0.07 * rng();
    const dot = new THREE.Mesh(new THREE.SphereGeometry(0.0155, 12, 8), glow(0xf4fff8, 1.25)); dot.position.copy(p).addScaledVector(up, 0.006); earth.add(dot);
    const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.0032, 0.0032, tall, 6), glow(0xf2c36b, 1.1));
    pin.position.copy(p).addScaledVector(up, tall / 2); pin.quaternion.setFromUnitVectors(V(0, 1, 0), up); earth.add(pin);
  }
  const wire = faint(ACCENT, 1.25, 0.62);
  LINES.forEach(([from, to], k) => {
    const a = onEarth(...CITIES[from]).normalize(), b = onEarth(...CITIES[to]).normalize(), angle = a.angleTo(b), pts = [];
    for (let i = 0; i <= 40; i++) {
      const t = i / 40, s = Math.sin(angle);
      pts.push(a.clone().multiplyScalar(Math.sin((1 - t) * angle) / s).addScaledVector(b, Math.sin(t * angle) / s).multiplyScalar(EARTH * (1.008 + 0.30 * angle / Math.PI * Math.sin(Math.PI * t))));
    }
    const curve = new THREE.CatmullRomCurve3(pts), line = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, 0.0036, 6, false), wire);
    earth.add(line); ghosts.push(line);
    const light = new THREE.Mesh(new THREE.SphereGeometry(0.013, 10, 8), glow(0xffffff, 1.4)); earth.add(light);
    lights.push({ curve, light, off: (k * 0.37) % 1, turns: 1 + k % 2 });
  });
}
const SATS = [];
function buildSatellites() {
  // radius, how the path is tipped, turns in one loop, where it starts
  for (const [R, rx, rz, turns, start] of [[0.845, 1.12, 0.28, 2, 0.1], [0.915, -0.62, -0.50, -1, 0.55]]) {
    const path = new THREE.Group(); path.position.set(0, CY, 0); path.rotation.set(rx, 0, rz); world.add(path);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.0024, 6, 220), faint(0xffffff, 0.9, 0.26)); ring.rotation.x = Math.PI / 2; path.add(ring); ghosts.push(ring);
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.026, 0.026), gold);
    const wings = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.003, 0.15), M({ color: 0x0f3f2a, metalness: 0.6, roughness: 0.25, emissive: ACCENT, emissiveIntensity: 0.55 }));
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.011, 10, 8), glow(0xf4fff8, 1.4)); lamp.position.y = 0.022;
    const sat = new THREE.Group(); sat.add(body, wings, lamp); path.add(sat);
    const tail = new THREE.InstancedMesh(new THREE.SphereGeometry(0.0075, 8, 6), glow(ACCENT, 1.2), 14); tail.frustumCulled = false; path.add(tail);
    SATS.push({ R, turns, start, sat, tail });
  }
}
const place = new THREE.Matrix4(), size = V();
function setSatellites(p) {
  for (const s of SATS) {
    const a = (s.start + s.turns * p) * TAU;
    s.sat.position.set(s.R * Math.cos(a), 0, s.R * Math.sin(a)); s.sat.rotation.y = -a;
    for (let i = 0; i < 14; i++) {
      const b = a - Math.sign(s.turns) * (i + 1) * 0.035, k = 1 - i / 14;
      s.tail.setMatrixAt(i, place.makeScale(k, k, k).setPosition(s.R * Math.cos(b), 0, s.R * Math.sin(b)));
    }
    s.tail.instanceMatrix.needsUpdate = true;
  }
}

// ---------- the four screens: a dark slab, a rim of light, the real picture, and its name under it ----------
// Order as in the README: by stars, then the one without a repository.
const SHOTS = [['world-monitor', 'World Monitor', 'open source', -1, 1], ['gods-eye-view', "God's Eye View", 'open source', 1, 1],
  ['osiris', 'OSIRIS', 'open source', -1, -1], ['warwatch', 'WarWatch', 'closed source', 1, -1]];
const SW = 1.36, SPIC = 0.85, SCAP = 0.13, SH = SPIC + SCAP;
const screens = [];
const picture = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('missing ' + src + ': run capture_screens.py first')); i.src = src; });
async function buildScreens() {
  const slab = M({ color: 0x0b1210, metalness: 0.9, roughness: 0.32, envMapIntensity: 1.3 });
  let no = 0;
  for (const [key, name, kind, side, row] of SHOTS) {
    const img = await picture(`./media/screen-${key}.webp`);
    const c = document.createElement('canvas'), PW = 1360, PH = 850, CAP = 130; c.width = PW; c.height = PH + CAP;
    const x = c.getContext('2d');
    x.fillStyle = '#040807'; x.fillRect(0, 0, c.width, c.height);
    const k = Math.max(PW / img.width, PH / img.height), w = img.width * k, h = img.height * k;
    x.drawImage(img, (PW - w) / 2, 0, w, h);                      // the top of the page, never its middle: that is where the name of the product is
    x.fillStyle = '#06100b'; x.fillRect(0, PH, PW, CAP);
    x.fillStyle = '#22C55E'; x.fillRect(0, PH, PW, 4);
    x.textBaseline = 'middle';
    x.font = '500 54px "DM Mono"'; x.fillStyle = '#4ade80'; x.fillText(String(++no).padStart(2, '0'), 36, PH + CAP / 2 + 4);
    x.fillStyle = '#ffffff'; x.fillText(name.toUpperCase(), 136, PH + CAP / 2 + 4);
    x.font = '500 34px "DM Mono"'; x.fillStyle = kind === 'open source' ? '#9be8b8' : '#f2c36b'; x.textAlign = 'right'; x.fillText(kind.toUpperCase(), PW - 36, PH + CAP / 2 + 5); x.textAlign = 'left';
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = renderer.capabilities.getMaxAnisotropy(); tex.generateMipmaps = true;
    const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.BoxGeometry(SW + 0.05, SH + 0.05, 0.036), slab));
    const face = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(0.93, 0.93, 0.93) })); face.material.toneMapped = false; face.position.z = 0.0195; g.add(face);
    const rim = glow(ACCENT, 1.15);
    for (const [w2, h2, px, py] of [[SW + 0.064, 0.009, 0, SH / 2 + 0.028], [SW + 0.064, 0.009, 0, -SH / 2 - 0.028], [0.009, SH + 0.064, SW / 2 + 0.028, 0], [0.009, SH + 0.064, -SW / 2 - 0.028, 0]]) {
      const bar = new THREE.Mesh(new THREE.BoxGeometry(w2, h2, 0.012), rim); bar.position.set(px, py, 0.014); g.add(bar);
    }
    const home = V(side * 2.86, CY + row * 0.53, 0.05), turn = -side * 0.40;
    g.position.copy(home); g.rotation.set(-row * 0.03, turn, 0); world.add(g);
    screens.push({ g, home, turn, k: screens.length });
  }
}

// ---------- fx: the halo of the Earth, rings on the floor, sparks rising from it ----------
const fx = new THREE.Group(); scene.add(fx);
function halo() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), r = g.createRadialGradient(256, 256, 0, 256, 256, 256);
  r.addColorStop(0, 'rgba(34,197,94,0)'); r.addColorStop(0.70, 'rgba(34,197,94,0)'); r.addColorStop(0.765, 'rgba(120,255,170,.85)'); r.addColorStop(0.83, 'rgba(34,197,94,.30)'); r.addColorStop(1, 'rgba(34,197,94,0)');
  g.fillStyle = r; g.fillRect(0, 0, 512, 512);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, toneMapped: false }));
  s.position.set(0, CY, 0); s.scale.setScalar(EARTH * 2 / 0.765 * 1.004); fx.add(s);
}
const ringMat = (c, o) => { const m = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, side: THREE.DoubleSide }); m.toneMapped = false; return m; };
const flat = (r0, r1, mat, y) => { const m = new THREE.Mesh(new THREE.RingGeometry(r0, r1, 200), mat); m.rotation.x = -Math.PI / 2; m.position.y = FLOOR + y; fx.add(m); return m; };
flat(3.46, 3.505, ringMat(ACCENT, 0.85), 0.002); flat(3.64, 3.653, ringMat(0xffffff, 0.22), 0.002);
const rings = [0, 1 / 3, 2 / 3].map(off => ({ m: flat(0.986, 1, ringMat(ACCENT, 0), 0.003), off }));
function sprite() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.30, 'rgba(255,255,255,.85)'); r.addColorStop(0.6, 'rgba(255,255,255,.20)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
}
const SPARKS = 260, hot = new THREE.Color(0xeafff2), mid = new THREE.Color(ACCENT), cold = new THREE.Color(DEEP).multiplyScalar(0.6), tint = new THREE.Color();
const sparkGeo = new THREE.BufferGeometry();
sparkGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SPARKS * 3), 3)); sparkGeo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(SPARKS * 4), 4));
const sparks = new THREE.Points(sparkGeo, new THREE.PointsMaterial({ size: 0.15, map: sprite(), transparent: true, depthWrite: false, toneMapped: false, vertexColors: true }));   // three.js counts point sizes as if the lens were 90 degrees wide
sparks.frustumCulled = false; fx.add(sparks);
const rnd = mulberry32(41), seeds = Array.from({ length: SPARKS }, () => [rnd(), rnd(), rnd(), rnd(), rnd()]);
function setSparks(p) {
  const v = V();
  seeds.forEach((s, i) => {                                      // born and gone within the loop, once or twice
    const t = (p * (1 + Math.floor(s[4] * 2)) + s[0]) % 1, a = s[1] * TAU, r = 1.3 + 2.6 * s[2];
    v.set(Math.sin(a) * r + 0.10 * Math.sin(TAU * (t * 2 + s[0])), FLOOR + t * (0.7 + 1.9 * s[3]), Math.cos(a) * r * 0.8);
    const age = 0.2 + 0.8 * t, alpha = 0.85 * Math.min(1, t * 8) * (1 - t) ** 1.1;
    tint.copy(hot).lerp(mid, Math.min(1, age * 2.2)).lerp(cold, Math.max(0, age * 1.6 - 0.6));
    sparkGeo.attributes.position.setXYZ(i, v.x, v.y, v.z); sparkGeo.attributes.color.setXYZW(i, tint.r, tint.g, tint.b, alpha);
  });
  sparkGeo.attributes.position.needsUpdate = true; sparkGeo.attributes.color.needsUpdate = true;
}

const HAT_Y = CY + EYE_H + 0.05;
function setPhase(p) {
  tip.position.set(0.02, HAT_Y + 0.018 * Math.sin(p * TAU * 2), 0);
  spin.rotation.set(0, -(TAU * p - 0.62 * Math.sin(TAU * p)), 0);   // one turn, slow while face-on
  earth.rotation.y = TAU * p - 0.35;                                // one turn to the east; it begins over the Atlantic
  for (const l of lights) l.light.position.copy(l.curve.getPointAt((l.off + l.turns * p) % 1));
  setSatellites(p);
  for (const s of screens) {
    s.g.position.y = s.home.y + 0.014 * Math.sin(TAU * p + s.k * 1.7);
    s.g.rotation.y = s.turn + 0.03 * Math.sin(TAU * p + s.k * 1.1);
  }
  for (const r of rings) { const t = (p + r.off) % 1; r.m.scale.setScalar(1.9 + t * 1.9); r.m.material.opacity = Math.pow(1 - t, 1.5) * 0.7 * Math.min(1, t * 8); }
  setSparks(p);
}

const depthOnly = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide });
window.renderFrame = (p, layer = 'solid') => {
  setPhase(p); renderer.clear();
  if (layer === 'fx') {
    for (const s of ghosts) s.visible = false;                   // what is see-through hides nothing
    fx.visible = false; world.visible = true; scene.overrideMaterial = depthOnly; renderer.render(scene, camera); scene.overrideMaterial = null;
    fx.visible = true; world.visible = false; renderer.render(scene, camera); world.visible = true;
    for (const s of ghosts) s.visible = true;
  } else {
    const upside = layer === 'mirror'; fx.visible = false;
    world.scale.y = upside ? -1 : 1; world.position.y = upside ? 2 * FLOOR : 0; world.updateMatrixWorld(true);
    renderer.render(scene, camera);
    world.scale.y = 1; world.position.y = 0; world.updateMatrixWorld(true);
  }
  return canvas.toDataURL('image/png');
};
window.floorY = () => { const v = V(0, FLOOR, 0).project(camera); return (1 - v.y) / 2 * H; };
window.glInfo = () => { const gl = renderer.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); };

try {
  await document.fonts.load('500 54px "DM Mono"');
  buildHat(); buildEye(); buildEarth(await (await fetch('./land.json')).json()); buildSatellites(); halo(); if (q.get('screens') !== '0') await buildScreens();   // the strip at the README's foot shows the eye alone
  setPhase(0); document.body.dataset.ready = '1';
} catch (e) { document.body.dataset.error = String(e && e.stack || e); }
