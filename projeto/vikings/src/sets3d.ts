// Cenários 3D da Inglaterra do século IX para "The Great Heathen Army". Tudo é montado por código: salões de madeira com
// telhado de palha, barcos vikings, mosteiros de pedra, muralhas romanas de York, acampamentos, pântanos e campos.
// Peças extras: Medieval Village MegaKit (Quaternius, CC0) e rochas/plantas/céus do Poly Haven (CC0).
// O id de um cenário é "tipo.semente@luz"; a semente muda o arranjo, a luz muda o céu. Nenhum id se repete no filme.
// Coordenadas do motor 2.5D: x direita, y cima, z para longe da câmera (no three: z = -z).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";

const L = new GLTFLoader();
const PECAS = new Map<string, Promise<THREE.Object3D>>();
const peca = (n: string) => { let p = PECAS.get(n); if (!p) { p = L.loadAsync(`assets/mvk/${n}.gltf`).then((g) => g.scene); PECAS.set(n, p); } return p; };
const NAT = new Map<string, Promise<THREE.Object3D>>();
const natureza = (n: string) => { let p = NAT.get(n); if (!p) { p = L.loadAsync(`assets/ph/${n}/1k/${n}_1k.gltf`).then((g) => g.scene); NAT.set(n, p); } return p; };
const HDR = new Map<string, Promise<THREE.Texture>>();
export const ceu = (n: string) => { let p = HDR.get(n); if (!p) { p = new HDRLoader().loadAsync(`assets/hdr/${n}.hdr`).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; }); HDR.set(n, p); } return p; };

export const rnd = (s: number) => { s = Math.floor(Math.abs(s) * 9301 + 49297) % 2147483647 || 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); };
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, -z);
const por = async (g: THREE.Object3D, n: string, x: number, y: number, z: number, ry = 0, s = 1) => { const o = (await peca(n)).clone(); o.position.copy(V(x, y, z)); o.rotation.y = ry; o.scale.setScalar(s); g.add(o); return o; };
const nat = async (g: THREE.Object3D, n: string, x: number, z: number, s = 1, ry = 0, y = 0) => { const o = (await natureza(n)).clone(); o.position.copy(V(x, y, z)); o.scale.setScalar(s); o.rotation.y = ry; g.add(o); return o; };

// ---------------- texturas pintadas ----------------
const TX = new Map<string, THREE.Texture>();
const pinta = (k: string, w: number, h: number, f: (c: CanvasRenderingContext2D, r: () => number) => void) => {
  let t = TX.get(k); if (t) return t; const cv = document.createElement("canvas"); cv.width = w; cv.height = h; const c = cv.getContext("2d")!; f(c, rnd(k.length * 31 + k.charCodeAt(0)));
  t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; TX.set(k, t); return t;
};
const ruido = (c: CanvasRenderingContext2D, r: () => number, w: number, h: number, n: number, cores: string[], tam = 3) => { for (let i = 0; i < n; i++) { c.fillStyle = cores[Math.floor(r() * cores.length)]; c.fillRect(r() * w, r() * h, tam * (0.5 + r()), tam * (0.5 + r())); } };
const TEX: Record<string, () => THREE.Texture> = {
  tabua: () => pinta("tabua", 256, 256, (c, r) => { for (let i = 0; i < 8; i++) { const tom = 70 + r() * 30; c.fillStyle = `rgb(${tom + 30},${tom + 5},${tom - 25})`; c.fillRect(i * 32, 0, 32, 256); c.fillStyle = "rgba(20,10,4,0.55)"; c.fillRect(i * 32, 0, 3, 256);
    for (let k = 0; k < 14; k++) { c.fillStyle = `rgba(40,22,8,${0.08 + r() * 0.12})`; c.fillRect(i * 32 + 4 + r() * 24, r() * 256, 1.5, 20 + r() * 60); } } }),
  tabuaEsc: () => pinta("tabuaEsc", 256, 256, (c, r) => { for (let i = 0; i < 8; i++) { const tom = 40 + r() * 20; c.fillStyle = `rgb(${tom + 18},${tom + 4},${tom - 12})`; c.fillRect(i * 32, 0, 32, 256); c.fillStyle = "rgba(0,0,0,0.6)"; c.fillRect(i * 32, 0, 3, 256); } ruido(c, r, 256, 256, 400, ["rgba(0,0,0,0.15)", "rgba(120,90,60,0.12)"], 2); }),
  palha: () => pinta("palha", 256, 256, (c, r) => { c.fillStyle = "#9a8048"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 2600; i++) { const x = r() * 256, y = r() * 256, l = 10 + r() * 18, t = 150 + r() * 70; c.strokeStyle = `rgba(${t},${t - 30},${t - 95},0.7)`; c.lineWidth = 1 + r(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 3, y + l); c.stroke(); }
    for (let y = 0; y < 256; y += 32) { c.fillStyle = "rgba(40,30,10,0.35)"; c.fillRect(0, y + 28, 256, 4); } }),
  pedra: () => pinta("pedra", 256, 256, (c, r) => { c.fillStyle = "#4a463e"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 32) { const off = (y / 32) % 2 ? 24 : 0; for (let x = -48; x < 256; x += 48) { const t = 88 + r() * 50; c.fillStyle = `rgb(${t},${t - 6},${t - 16})`; c.fillRect(x + off + 2, y + 2, 44, 28); c.fillStyle = "rgba(255,255,255,0.08)"; c.fillRect(x + off + 2, y + 2, 44, 4); } }
    ruido(c, r, 256, 256, 1600, ["rgba(0,0,0,0.16)", "rgba(70,96,50,0.28)", "rgba(255,255,255,0.05)", "rgba(90,70,40,0.15)"], 3); }),
  ardosia: () => pinta("ardosia", 256, 256, (c, r) => { c.fillStyle = "#3a3c42"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 16) for (let x = 0; x < 256; x += 22) { const t = 55 + r() * 25; c.fillStyle = `rgb(${t},${t + 2},${t + 8})`; c.fillRect(x + ((y / 16) % 2) * 11, y, 20, 14); } }),
  areia: () => pinta("areia", 256, 256, (c, r) => { c.fillStyle = "#c8b48a"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 3000, ["#b8a47a", "#d8c49a", "#a89468", "#e0d0aa"], 2); }),
  grama: () => pinta("grama", 256, 256, (c, r) => { c.fillStyle = "#4e6a30"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 4000, ["#5a7a36", "#44602a", "#6a8a40", "#3a5222", "#7a8a44"], 3); }),
  gramaSeca: () => pinta("gramaSeca", 256, 256, (c, r) => { c.fillStyle = "#7a7440"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 4000, ["#8a8048", "#6a6436", "#9a8a50", "#5a6030"], 3); }),
  terra: () => pinta("terra", 256, 256, (c, r) => { c.fillStyle = "#5a4630"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 3500, ["#6a5438", "#4a3a26", "#7a6444", "#3a2e20"], 3); }),
  lama: () => pinta("lama", 256, 256, (c, r) => { c.fillStyle = "#3e3a2a"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 3500, ["#4a4430", "#2e2a1e", "#56503a", "#3a4a3a"], 4); }),
  neve: () => pinta("neve", 256, 256, (c, r) => { c.fillStyle = "#e4e8ee"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 2000, ["#d4dae4", "#f4f6fa", "#c8d0dc"], 3); }),
  sulco: () => pinta("sulco", 256, 256, (c, r) => { for (let y = 0; y < 256; y += 16) { c.fillStyle = "#5e4a30"; c.fillRect(0, y, 256, 8); c.fillStyle = "#4a3824"; c.fillRect(0, y + 8, 256, 8); } ruido(c, r, 256, 256, 1500, ["rgba(90,120,50,0.5)", "rgba(0,0,0,0.12)"], 3); }),
  trigo: () => pinta("trigo", 256, 256, (c, r) => { c.fillStyle = "#a08a3a"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 12) { c.fillStyle = "rgba(60,70,20,0.35)"; c.fillRect(0, y, 256, 3); } ruido(c, r, 256, 256, 6000, ["#c8aa48", "#8a7a2a", "#d8b858", "#6a7a2a"], 3); }),
};
const MAT = new Map<string, THREE.Material>();
const mt = (k: string, rep = 1, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => { const id = k + rep + JSON.stringify(extra); let m = MAT.get(id); if (!m) { const base = TEX[k]?.(); let map = base; if (base && rep !== 1) { map = base.clone(); map.repeat.set(rep, rep); map.needsUpdate = true; }
  m = new THREE.MeshStandardMaterial({ map: map ?? undefined, color: map ? "#ffffff" : k, roughness: 0.92, ...extra }); MAT.set(id, m); } return m; };
const cor = (c: string, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => mt(c, 1, extra);
/** caixa com UV em metros (a textura não estica em paredes compridas): k = metros por repetição */
const uvBox = (geo: THREE.BoxGeometry, w: number, h: number, d: number, k = 3) => { const uv = geo.attributes.uv as THREE.BufferAttribute, dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]]; for (let f = 0; f < 6; f++) for (let v = 0; v < 4; v++) { const i = f * 4 + v; uv.setXY(i, uv.getX(i) * dims[f][0] / k, uv.getY(i) * dims[f][1] / k); } return geo; };
const bloco = (g: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, k = 3, ry = 0) => { const o = new THREE.Mesh(uvBox(new THREE.BoxGeometry(w, h, d), w, h, d, k), m); o.position.copy(V(x, y + h / 2, z)); o.rotation.y = ry; g.add(o); return o; };
const caixa = (g: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const o = new THREE.Mesh(uvBox(new THREE.BoxGeometry(w, h, d), w, h, d), m); o.position.copy(V(x, y + h / 2, z)); o.rotation.y = ry; g.add(o); return o; };
const cil = (g: THREE.Object3D, r0: number, r1: number, h: number, m: THREE.Material, x: number, y: number, z: number, seg = 10) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, seg), m); o.position.copy(V(x, y + h / 2, z)); g.add(o); return o; };

// ---------------- chão: terreno ondulado, plano no meio (onde os bonecos pisam) ----------------
const terreno = (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, tex: string, amp: number, seed: number, rep = 0.12, raio = 12, zc = 10, modo: "" | "lados" | "vale" = "") => {
  const nx = 90, nz = 90, geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, nx, nz); geo.rotateX(-Math.PI / 2); const r = rnd(seed), f = [r() * 6, r() * 6, r() * 6, r() * 6];
  const pos = geo.attributes.position as THREE.BufferAttribute, uv = geo.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i) + (x0 + x1) / 2, z = -(pos.getZ(i)) + (z0 + z1) / 2; const d = modo === "lados" ? Math.abs(x) : Math.hypot(x / 1.4, z - zc), k = THREE.MathUtils.smoothstep(d, raio, raio * 2.6);
    const h = modo === "vale" ? -amp * k * (0.75 + 0.25 * Math.sin(x * 0.03 + f[0]) * Math.cos(z * 0.04 + f[1])) + amp * 1.6 * THREE.MathUtils.smoothstep(z, 260, 480) * (0.6 + 0.4 * Math.sin(x * 0.02 + f[2])) : amp * k * (0.55 * Math.sin(x * 0.045 + f[0]) * Math.cos(z * 0.05 + f[1]) + 0.3 * Math.sin(x * 0.11 + z * 0.07 + f[2]) + 0.15 * Math.sin(x * 0.23 - z * 0.19 + f[3]) + 0.45);
    pos.setXYZ(i, pos.getX(i), h, pos.getZ(i)); uv.setXY(i, x * rep, z * rep); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mt(tex)); m.position.copy(V((x0 + x1) / 2, -0.01, (z0 + z1) / 2)); m.receiveShadow = true; g.add(m); return m;
};
const plano = (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, tex: string, y = 0, rep = 0.15) => {
  const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0); geo.rotateX(-Math.PI / 2); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (x1 - x0) * rep, uv.getY(i) * (z1 - z0) * rep);
  const m = new THREE.Mesh(geo, mt(tex)); m.position.copy(V((x0 + x1) / 2, y, (z0 + z1) / 2)); g.add(m); return m;
};
const mar = (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, cor0: string, seed: number, y = -0.25, onda = 0.18) => {
  const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 160, 120); geo.rotateX(-Math.PI / 2); const pos = geo.attributes.position as THREE.BufferAttribute, r = rnd(seed), f = r() * 6;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); pos.setY(i, onda * (Math.sin(x * 0.35 + f) * 0.6 + Math.sin(z * 0.5 + x * 0.12) * 0.5 + Math.sin(x * 1.3 - z * 0.9) * 0.15)); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: cor0, roughness: 0.18, metalness: 0.25 })); m.position.copy(V((x0 + x1) / 2, y, (z0 + z1) / 2)); g.add(m); return m;
};
const espuma = (g: THREE.Object3D, x0: number, x1: number, z: number, y = -0.12) => { for (let k = 0; k < 3; k++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, 0.35 - k * 0.08), new THREE.MeshBasicMaterial({ color: "#f4f8fa", transparent: true, opacity: 0.7 - k * 0.2 })); m.rotation.x = -Math.PI / 2; m.position.copy(V((x0 + x1) / 2, y + 0.01, z + k * 0.9)); g.add(m); } };

// ---------------- árvores, juncos, rochas ----------------
const carvalho = (g: THREE.Object3D, x: number, z: number, s: number, seed: number, outono = false) => {
  const r = rnd(seed), t = new THREE.Group(); t.position.copy(V(x, 0, z)); t.scale.setScalar(s); g.add(t);
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.32, 3.2, 8), cor("#4a3424")); tr.position.y = 1.6; t.add(tr);
  const fol = ["#3e5a26", "#4a6a2c", "#56742e", "#35501f"], fo = ["#8a6a24", "#a0521e", "#7a7a2a", "#b08030"];
  for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.9 + r() * 0.8, 1), cor((outono ? fo : fol)[Math.floor(r() * 4)], { flatShading: true }));
    b.position.set((r() - 0.5) * 2.6, 3.2 + r() * 2.0, (r() - 0.5) * 2.6); t.add(b); }
};
const pinheiro = async (g: THREE.Object3D, x: number, z: number, s: number, r: () => number) => nat(g, r() < 0.6 ? "fir_sapling_medium" : "fir_sapling", x, z, s, r() * 6);
const juncos = (g: THREE.Object3D, x: number, z: number, n: number, r: () => number, alt = 1.4) => { const m = cor("#7a7a3a"); for (let i = 0; i < n; i++) { const h = alt * (0.6 + r() * 0.6), o = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.025, h, 4), m); o.position.copy(V(x + (r() - 0.5) * 1.6, h / 2 - 0.2, z + (r() - 0.5) * 1.6)); o.rotation.z = (r() - 0.5) * 0.3; o.rotation.x = (r() - 0.5) * 0.3; g.add(o); } };
const ROCHAS = ["coast_rocks_05", "coast_land_rocks_02", "boulder_01"], CAMPOS_ROCHA = ["coast_rocks_01", "coast_rocks_02", "coast_rocks_03"];
const FALES = ["coastal_cliff_01", "coastal_cliff_02", "coastal_cliff_04"];

// ---------------- construções do século IX ----------------
/** salão anglo-saxão / casa longa: paredes de tábua, telhado de palha íngreme, porta na frente */
const salao = (g: THREE.Object3D, x: number, z: number, comp: number, larg: number, ry = 0, alt = 2.4, esc = false, tex = "tabua") => {
  const h = new THREE.Group(); h.position.copy(V(x, 0, z)); h.rotation.y = ry; g.add(h);
  const pm = mt(esc ? "tabuaEsc" : tex);
  const par = (w: number, px: number, pz: number, r0: number) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, alt, 0.22), pm); o.position.set(px, alt / 2, pz); o.rotation.y = r0; const uv = o.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 2, uv.getY(i) * alt / 2); h.add(o); };
  par(comp, 0, larg / 2, 0); par(comp, 0, -larg / 2, 0); par(larg, comp / 2, 0, Math.PI / 2); par(larg, -comp / 2, 0, Math.PI / 2);
  for (const [px, pz] of [[comp / 2, larg / 2], [-comp / 2, larg / 2], [comp / 2, -larg / 2], [-comp / 2, -larg / 2]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, alt + 0.2, 8), cor("#3a2818")); p.position.set(px, alt / 2, pz); h.add(p); }
  const porta = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.9, 0.1), cor("#1a120c")); porta.position.set(0, 0.95, -larg / 2 - 0.08); h.add(porta);
  const umbral = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.18, 0.3), cor("#3a2818")); umbral.position.set(0, 1.95, -larg / 2 - 0.1); h.add(umbral);
  // telhado: duas águas de palha, beiral largo, empenas de tábua
  const ab = larg / 2 + 0.6, hr = larg * 0.85, inc = Math.atan2(hr, ab), lado = Math.hypot(ab, hr);
  const tm = mt("palha", 1); for (const s of [1, -1]) { const geo = new THREE.BoxGeometry(comp + 1.2, 0.35, lado); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (comp + 1.2) / 3, uv.getY(i) * lado / 3);
    const t = new THREE.Mesh(geo, tm); t.position.set(0, alt + hr / 2 - 0.1, s * ab / 2); t.rotation.x = s * inc; h.add(t); }
  const emp = new THREE.Shape([new THREE.Vector2(-larg / 2, 0), new THREE.Vector2(larg / 2, 0), new THREE.Vector2(0, hr - 0.2)]);
  for (const s of [1, -1]) { const e = new THREE.Mesh(new THREE.ShapeGeometry(emp), cor(esc ? "#3a2818" : "#5a4028", { side: THREE.DoubleSide })); e.position.set(s * comp / 2, alt, 0); e.rotation.y = Math.PI / 2; h.add(e); }
  const cume = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, comp + 1.3, 8), cor("#5a4626")); cume.rotation.z = Math.PI / 2; cume.position.set(0, alt + hr + 0.05, 0); h.add(cume);
  // cruzes de empena (chifres) nas pontas do cume
  for (const s of [1, -1]) { for (const k of [1, -1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.1, 0.12), cor("#4a3420")); c.position.set(s * (comp / 2 + 0.55), alt + hr + 0.35, k * 0.18); c.rotation.x = k * 0.5; h.add(c); } }
  return h;
};
/** igreja/mosteiro de pedra: nave, telhado de ardósia ou palha, campanário quadrado opcional */
const igreja = async (g: THREE.Object3D, x: number, z: number, comp: number, larg: number, ry = 0, torre = true, palha = false) => {
  const h = new THREE.Group(); h.position.copy(V(x, 0, z)); h.rotation.y = ry; g.add(h); const alt = 4.2, pm = mt("pedra");
  const par = (w: number, px: number, pz: number, r0: number, a = alt) => { const geo = new THREE.BoxGeometry(w, a, 0.6); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 3, uv.getY(i) * a / 3); const o = new THREE.Mesh(geo, pm); o.position.set(px, a / 2, pz); o.rotation.y = r0; h.add(o); };
  par(comp, 0, larg / 2, 0); par(comp, 0, -larg / 2, 0); par(larg + 0.6, comp / 2, 0, Math.PI / 2); par(larg + 0.6, -comp / 2, 0, Math.PI / 2);
  for (let i = 0; i < Math.floor(comp / 3); i++) { const jx = -comp / 2 + 2 + i * 3; const j = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.2, 0.1), cor("#141018")); j.position.set(jx, 2.6, -larg / 2 - 0.32); h.add(j); const a = new THREE.Mesh(new THREE.CircleGeometry(0.25, 12, 0, Math.PI), cor("#141018")); a.position.set(jx, 3.2, -larg / 2 - 0.33); a.rotation.y = Math.PI; h.add(a); }
  const porta = new THREE.Mesh(new THREE.BoxGeometry(1.4, 2.4, 0.1), cor("#2a1a10")); porta.position.set(comp / 2 + 0.33, 1.2, 0); porta.rotation.y = Math.PI / 2; h.add(porta);
  const ab = larg / 2 + 0.5, hr = larg * 0.7, inc = Math.atan2(hr, ab), lado = Math.hypot(ab, hr), tm = mt(palha ? "palha" : "ardosia");
  for (const s of [1, -1]) { const geo = new THREE.BoxGeometry(comp + 0.8, 0.3, lado); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (comp + 0.8) / 3, uv.getY(i) * lado / 3); const t = new THREE.Mesh(geo, tm); t.position.set(0, alt + hr / 2 - 0.1, s * ab / 2); t.rotation.x = s * inc; h.add(t); }
  const emp = new THREE.Shape([new THREE.Vector2(-larg / 2 - 0.3, 0), new THREE.Vector2(larg / 2 + 0.3, 0), new THREE.Vector2(0, hr)]);
  for (const s of [1, -1]) { const e = new THREE.Mesh(new THREE.ExtrudeGeometry(emp, { depth: 0.6, bevelEnabled: false }), pm); e.position.set(s * comp / 2 - 0.3, alt, 0); e.rotation.y = Math.PI / 2; h.add(e); }
  const cz = new THREE.Group(); cz.position.set(comp / 2, alt + hr + 0.1, 0); h.add(cz); const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.0, 0.16), pm); b1.position.y = 0.5; cz.add(b1); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 0.6), pm); b2.position.y = 0.68; cz.add(b2);
  if (torre) { const tw = 3.4, th = 9; const t = new THREE.Mesh(new THREE.BoxGeometry(tw, th, tw), pm); const uv = t.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 1.2, uv.getY(i) * 3); t.position.set(-comp / 2 - tw / 2 + 0.3, th / 2, 0); h.add(t);
    const tp = new THREE.Mesh(new THREE.ConeGeometry(tw * 0.78, 2.6, 4), mt("ardosia")); tp.rotation.y = Math.PI / 4; tp.position.set(-comp / 2 - tw / 2 + 0.3, th + 1.3, 0); h.add(tp);
    for (const s of [-1, 1]) { const j = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.2, 0.1), cor("#141018")); j.position.set(-comp / 2 - tw / 2 + 0.3 + s * 0.7, th - 1.8, -tw / 2 - 0.06); h.add(j); } }
  return h;
};
/** cruz alta de pedra (estilo anglo-saxão/celta com anel) */
const cruzAlta = (g: THREE.Object3D, x: number, z: number, s = 1, ry = 0) => { const h = new THREE.Group(); h.position.copy(V(x, 0, z)); h.scale.setScalar(s); h.rotation.y = ry; g.add(h); const m = mt("pedra");
  const base = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.6, 0.7), m); base.position.y = 0.3; h.add(base); const fuste = new THREE.Mesh(new THREE.BoxGeometry(0.42, 3.2, 0.3), m); fuste.position.y = 2.2; h.add(fuste);
  const bra = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.38, 0.3), m); bra.position.y = 3.2; h.add(bra); const anel = new THREE.Mesh(new THREE.TorusGeometry(0.48, 0.07, 6, 20), m); anel.position.y = 3.2; h.add(anel); };
const lapide = (g: THREE.Object3D, x: number, z: number, r: () => number) => { const o = caixa(g, 0.45, 0.55 + r() * 0.35, 0.12, mt("pedra"), x, 0, z, (r() - 0.5) * 0.4); o.rotation.z = (r() - 0.5) * 0.15; };
const palicada = (g: THREE.Object3D, x0: number, z0: number, x1: number, z1: number, alt = 3, r: () => number = rnd(3)) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 0.36), m = cor("#5a4028"), mp = cor("#4a3420");
  for (let i = 0; i <= n; i++) { const k = i / n, h = alt * (0.88 + r() * 0.2); const o = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.19, h, 7), m); o.position.copy(V(x0 + (x1 - x0) * k, h / 2, z0 + (z1 - z0) * k)); g.add(o); const p = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.4, 7), mp); p.position.copy(V(x0 + (x1 - x0) * k, h + 0.2, z0 + (z1 - z0) * k)); g.add(p); } };
const cerca = (g: THREE.Object3D, x0: number, z0: number, x1: number, z1: number) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 2), m = cor("#6a5034"), a = Math.atan2(z1 - z0, x1 - x0);
  for (let i = 0; i <= n; i++) { const k = i / n; cil(g, 0.06, 0.06, 1.1, m, x0 + (x1 - x0) * k, 0, z0 + (z1 - z0) * k, 6); }
  for (const y of [0.45, 0.9]) { const o = new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(x1 - x0, z1 - z0), 0.07, 0.05), m); o.position.copy(V((x0 + x1) / 2, y, (z0 + z1) / 2)); o.rotation.y = a; g.add(o); } };
const tenda = (g: THREE.Object3D, x: number, z: number, ry: number, c0: string) => { const h = new THREE.Group(); h.position.copy(V(x, 0, z)); h.rotation.y = ry; g.add(h); const L2 = 3.4, W2 = 2.6, H2 = 2.2, inc = Math.atan2(H2, W2 / 2), ld = Math.hypot(H2, W2 / 2);
  for (const s of [1, -1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(L2, ld), cor(c0, { side: THREE.DoubleSide })); p.position.set(0, H2 / 2, s * W2 / 4); p.rotation.x = -s * (Math.PI / 2 - inc); h.add(p); }
  for (const sx of [1, -1]) for (const s of [1, -1]) { const v = new THREE.Mesh(new THREE.BoxGeometry(0.1, ld + 0.7, 0.1), cor("#5a3a22")); v.position.set(sx * L2 / 2, H2 / 2 + 0.25, s * W2 / 4 - s * 0.1); v.rotation.x = s * (Math.PI / 2 - inc) * -1 + (s > 0 ? 0 : 0); v.rotation.x = -s * (Math.PI / 2 - inc) + s * Math.PI / 2 - s * Math.PI / 2; h.add(v);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(0.14, 6, 5), cor("#7a4a22")); cab.position.set(sx * L2 / 2, H2 + 0.45, s * 0.25); h.add(cab); } };
const fogueira = (g: THREE.Object3D, x: number, z: number, C: Cenario, forca = 16) => { const m = cor("#3a2414"); for (let i = 0; i < 5; i++) { const o = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.0, 6), m); o.position.copy(V(x, 0.12, z)); o.rotation.z = Math.PI / 2; o.rotation.y = (i / 5) * Math.PI; g.add(o); }
  for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.28; cil(g, 0.12, 0.1, 0.18, mt("pedra"), x + Math.cos(a) * 0.65, 0, z + Math.sin(a) * 0.65, 6); } (C.luzes ??= []).push([x, 0.9, z, "#ff8a30", forca, 14]); };
const feno = (g: THREE.Object3D, x: number, z: number, s = 1) => { const o = new THREE.Mesh(new THREE.ConeGeometry(1.1 * s, 2.2 * s, 10), mt("palha")); o.position.copy(V(x, 1.1 * s, z)); g.add(o); const b = new THREE.Mesh(new THREE.CylinderGeometry(1.1 * s, 1.15 * s, 0.6 * s, 10), mt("palha")); b.position.copy(V(x, 0.3 * s, z)); g.add(b); };
const barraca = (g: THREE.Object3D, x: number, z: number, c0: string, r: () => number) => { caixa(g, 2.4, 0.9, 1.0, mt("tabua"), x, 0, z); for (const sx of [-1.1, 1.1]) cil(g, 0.05, 0.05, 2.3, cor("#5a3a22"), x + sx, 0, z + 0.4, 5);
  const t = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.06, 1.6), cor(c0)); t.position.copy(V(x, 2.25, z + 0.1)); t.rotation.x = -0.25; g.add(t); for (let i = 0; i < 4; i++) caixa(g, 0.3, 0.2 + r() * 0.2, 0.3, cor(["#b8902a", "#8a3a2a", "#3a6a4a", "#c8c0a8"][i]), x - 0.8 + i * 0.5, 0.9, z); };

// ---------------- o barco viking (drakkar) ----------------
/** casco de tábuas sobrepostas, proa e popa curvas com cabeça de dragão, mastro, vela listrada, escudos na amurada */
export const barco = (g: THREE.Object3D, x: number, z: number, ry: number, s: number, seed: number, o: { vela?: boolean; velaCor?: [string, string]; remos?: boolean; y?: number; inclina?: number } = {}) => {
  const r = rnd(seed), h = new THREE.Group(); h.position.copy(V(x, o.y ?? 0, z)); h.rotation.y = ry; h.rotation.z = o.inclina ?? 0; h.scale.setScalar(s); g.add(h);
  const Lc = 18, Wc = 4.4, NS = 5, n = 40, madeira = mt("tabuaEsc", 1, { side: THREE.DoubleSide });
  const borda = (t: number, k: number) => { const u = k / NS; const y = 0.15 + u * 1.25 + Math.pow(Math.abs(t), 5) * (1.0 + u * 1.3); const w = (Wc / 2) * Math.pow(Math.max(0, 1 - t * t), 0.55) * (0.35 + 0.65 * Math.sqrt(u)); return [t * Lc / 2 * (1 + 0.03 * u), y, w] as const; };
  for (const sd of [1, -1]) { const pos: number[] = [], uv: number[] = [], idx: number[] = [];
    for (let k = 0; k <= NS; k++) for (let i = 0; i <= n; i++) { const t = -1 + (2 * i) / n, [px, py, pw] = borda(t, k); pos.push(px, py, sd * pw); uv.push(i / 4, k / 2); }
    for (let k = 0; k < NS; k++) for (let i = 0; i < n; i++) { const a = k * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals(); h.add(new THREE.Mesh(geo, madeira));
    for (let k = 1; k <= NS; k++) { const pts: THREE.Vector3[] = []; for (let i = 2; i <= n - 2; i++) { const t = -1 + (2 * i) / n, [px, py, pw] = borda(t, k); pts.push(new THREE.Vector3(px, py, sd * (pw + 0.02))); } h.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.035, 4), cor("#1e140c"))); } }
  // convés
  const conv = new THREE.Mesh(new THREE.BoxGeometry(Lc * 0.8, 0.08, Wc * 0.62), cor("#5a4026")); conv.position.y = 0.75; h.add(conv);
  // proa e popa: hastes curvas que sobem e enrolam, cabeça de dragão na proa
  for (const sd of [1, -1]) { const pts: THREE.Vector3[] = []; for (let i = 0; i <= 12; i++) { const a = i / 12; pts.push(new THREE.Vector3(sd * (Lc / 2 * (0.94 + 0.08 * a) + (sd > 0 ? 0.6 : 0.3) * Math.sin(a * 2.2)), 1.0 + a * 2.9, 0)); }
    h.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.16, 6), cor("#3a2616")));
    const tip = pts[pts.length - 1]; if (sd > 0) { const cab = new THREE.Mesh(new THREE.ConeGeometry(0.28, 1.0, 6), cor("#3a2616")); cab.position.set(tip.x + 0.45, tip.y + 0.1, 0); cab.rotation.z = -Math.PI / 2 - 0.3; h.add(cab);
      const cr = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.42, 0.34), cor("#3a2616")); cr.position.set(tip.x, tip.y + 0.12, 0); h.add(cr); for (const zz of [-0.18, 0.18]) { const ol = new THREE.Mesh(new THREE.SphereGeometry(0.06, 6, 5), cor("#e8c040", { emissive: "#6a4a10" })); ol.position.set(tip.x + 0.25, tip.y + 0.22, zz); h.add(ol); } }
    else { const cur = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.13, 6, 12, Math.PI * 1.4), cor("#3a2616")); cur.position.set(tip.x - 0.2, tip.y + 0.2, 0); h.add(cur); } }
  // escudos na amurada
  const cores = [["#b8282a", "#f0e6d0"], ["#e8c040", "#1e2a4a"], ["#1e3a6a", "#e8dcc0"], ["#2a5a2a", "#e8c040"], ["#f0e6d0", "#8a1a1a"], ["#3a2a1a", "#c8a040"]];
  for (const sd of [1, -1]) for (let i = 0; i < 13; i++) { const t = -0.72 + (i / 12) * 1.44, [px, py, pw] = borda(t, NS); const c = cores[Math.floor(r() * cores.length)];
    const e = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 16), cor(c[0])); e.rotation.x = Math.PI / 2; e.position.set(px, py - 0.2, sd * (pw + 0.05)); h.add(e);
    const f = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.14, 0.02), cor(c[1])); f.position.set(px, py - 0.2, sd * (pw + 0.09)); f.rotation.z = r() * 3; h.add(f);
    const bo = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), cor("#9aa2ac", { metalness: 0.6, roughness: 0.4 })); bo.position.set(px, py - 0.2, sd * (pw + 0.1)); h.add(bo); }
  if (o.remos) for (const sd of [1, -1]) for (let i = 0; i < 8; i++) { const t = -0.55 + (i / 7) * 1.1, [px, py, pw] = borda(t, NS - 1); const re = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 5.2, 5), cor("#6a4a2a")); re.position.set(px, py - 0.9, sd * (pw + 1.9)); re.rotation.x = sd * (Math.PI / 2 - 0.5); re.rotation.z = Math.sin(seed + i) * 0.15; h.add(re); }
  if (o.vela !== false) { const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.15, 10, 8), cor("#4a3420")); mast.position.y = 5.5; h.add(mast);
    const verga = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 9, 6), cor("#4a3420")); verga.rotation.x = Math.PI / 2; verga.position.y = 9.6; h.add(verga);
    const [c1, c2] = o.velaCor ?? [["#b8282a", "#efe6d0"], ["#1e3a6a", "#e8dcc0"], ["#8a1a1a", "#e8c040"], ["#efe6d0", "#2a2a2a"]][Math.floor(r() * 4)] as [string, string];
    const cv = document.createElement("canvas"); cv.width = 128; cv.height = 128; const cx = cv.getContext("2d")!; for (let i = 0; i < 8; i++) { cx.fillStyle = i % 2 ? c1 : c2; cx.fillRect(i * 16, 0, 16, 128); } cx.strokeStyle = "rgba(0,0,0,0.25)"; for (let i = 0; i < 6; i++) { cx.beginPath(); cx.moveTo(0, i * 22); cx.lineTo(128, i * 22); cx.stroke(); }
    const tv = new THREE.CanvasTexture(cv); tv.colorSpace = THREE.SRGBColorSpace; const vg = new THREE.PlaneGeometry(8.4, 6.6, 16, 10); const vp = vg.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < vp.count; i++) { const vx = vp.getX(i), vy = vp.getY(i); vp.setZ(i, -0.9 * (1 - Math.pow(vx / 4.2, 2)) * (0.6 + 0.4 * Math.sin(((vy + 3.3) / 6.6) * Math.PI))); }
    vg.computeVertexNormals(); const vela = new THREE.Mesh(vg, new THREE.MeshStandardMaterial({ map: tv, side: THREE.DoubleSide, roughness: 0.95 })); vela.rotation.y = Math.PI / 2; vela.position.set(0.2, 6.3, 0); h.add(vela); }
  return h;
};

// ---------------- luzes (céus) ----------------
type Luz = { ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; noite?: boolean; mar: string };
const LUZ: Record<string, Luz> = {
  dia: { ceu: "kloofendal_48d_partly_cloudy_puresky", sol: [-12, 22, 8], corSol: "#fff1dc", forca: 3.0, amb: 0.75, neblina: ["#c8d6e6", 60, 300], mar: "#2a5a7a" },
  manha: { ceu: "qwantani_morning_puresky", sol: [14, 12, 10], corSol: "#ffe8c8", forca: 2.6, amb: 0.8, neblina: ["#d0dce8", 60, 320], mar: "#2e6280" },
  nevoa: { ceu: "kloofendal_misty_morning_puresky", sol: [-10, 10, 14], corSol: "#f0e8d8", forca: 1.4, amb: 0.95, neblina: ["#c8ccd0", 18, 140], mar: "#4a6470" },
  neblina: { ceu: "kloofendal_28d_misty_puresky", sol: [8, 16, 10], corSol: "#e8ecf0", forca: 1.2, amb: 1.0, neblina: ["#b8c0c8", 14, 110], mar: "#3a5664" },
  alvorada: { ceu: "qwantani_dawn_puresky", sol: [16, 4, 30], corSol: "#ffb890", forca: 1.8, amb: 0.6, neblina: ["#c8a8a0", 40, 240], mar: "#3a4a6a" },
  nascer: { ceu: "qwantani_sunrise_puresky", sol: [-20, 5, 30], corSol: "#ffc080", forca: 2.4, amb: 0.65, neblina: ["#e0b090", 40, 240], mar: "#3a5070" },
  tarde: { ceu: "qwantani_late_afternoon_puresky", sol: [-16, 10, 10], corSol: "#ffe0a8", forca: 2.8, amb: 0.7, neblina: ["#d8c8a8", 60, 300], mar: "#2a5068" },
  dourado: { ceu: "autumn_field_puresky", sol: [14, 9, 12], corSol: "#ffd090", forca: 2.6, amb: 0.7, neblina: ["#d8c098", 50, 260], mar: "#2a4a60" },
  campo: { ceu: "farm_field_puresky", sol: [-10, 18, 6], corSol: "#fff0d8", forca: 2.8, amb: 0.8, neblina: ["#cad8e4", 70, 320], mar: "#2a5a78" },
  colinas: { ceu: "hilly_terrain_01_puresky", sol: [12, 20, 10], corSol: "#fff4e0", forca: 2.8, amb: 0.8, neblina: ["#c8d8e8", 70, 320], mar: "#2a5a7a" },
  rocha: { ceu: "rocky_ridge_puresky", sol: [-14, 16, 4], corSol: "#fff0d8", forca: 2.8, amb: 0.75, neblina: ["#c0d0e0", 60, 300], mar: "#26567a" },
  montanha: { ceu: "drakensberg_solitary_mountain_puresky", sol: [10, 14, 10], corSol: "#fff0dc", forca: 2.6, amb: 0.75, neblina: ["#c4d2e0", 60, 300], mar: "#2a5876" },
  tumulos: { ceu: "scythian_tombs_puresky", sol: [-12, 14, 10], corSol: "#ffecd0", forca: 2.6, amb: 0.75, neblina: ["#d0d4d8", 60, 300], mar: "#2e5a74" },
  kloppen: { ceu: "kloppenheim_06_puresky", sol: [-14, 10, 12], corSol: "#ffd8a8", forca: 2.2, amb: 0.7, neblina: ["#c8c0b8", 50, 260], mar: "#2a4a60" },
  nublado: { ceu: "kloofendal_overcast_puresky", sol: [-8, 20, 8], corSol: "#e8eef4", forca: 1.1, amb: 0.95, neblina: ["#a8b0b8", 40, 220], mar: "#36505e" },
  cinza: { ceu: "overcast_soil_puresky", sol: [6, 20, 8], corSol: "#e0e4e8", forca: 1.0, amb: 0.95, neblina: ["#9aa2aa", 35, 200], mar: "#34484e" },
  tempestade: { ceu: "wasteland_clouds_puresky", sol: [-10, 14, 10], corSol: "#d8d0c8", forca: 1.3, amb: 0.75, neblina: ["#7a7a7a", 30, 180], mar: "#28383e" },
  lama: { ceu: "mud_road_puresky", sol: [10, 16, 10], corSol: "#f0e8d8", forca: 2.0, amb: 0.8, neblina: ["#b8b8b0", 50, 260], mar: "#34505a" },
  neve: { ceu: "snow_field_puresky", sol: [-10, 12, 10], corSol: "#f4f6ff", forca: 1.8, amb: 0.95, neblina: ["#d8e0ea", 40, 220], mar: "#3a5468" },
  por: { ceu: "qwantani_sunset_puresky", sol: [-20, 4, 30], corSol: "#ff9a5a", forca: 2.4, amb: 0.55, neblina: ["#d89070", 40, 240], mar: "#3a3a58" },
  crepusculo: { ceu: "qwantani_dusk_2_puresky", sol: [-18, 6, 10], corSol: "#ffb070", forca: 2.2, amb: 0.55, neblina: ["#e8a878", 40, 220], mar: "#2e3a58" },
  belfast: { ceu: "belfast_sunset_puresky", sol: [18, 5, 30], corSol: "#ffa868", forca: 2.2, amb: 0.55, neblina: ["#d09878", 40, 220], mar: "#33405a" },
  fogo: { ceu: "industrial_sunset_02_puresky", sol: [-16, 6, 20], corSol: "#ff7a3a", forca: 2.2, amb: 0.5, neblina: ["#a85a3a", 30, 200], mar: "#3a2a30" },
  lua: { ceu: "qwantani_moonrise_puresky", sol: [14, 12, 20], corSol: "#a8b8e8", forca: 0.8, amb: 0.35, neblina: ["#1a2034", 25, 140], noite: true, exposicao: 1.2, mar: "#141c30" },
  noite: { ceu: "qwantani_night_puresky", sol: [10, 20, 5], corSol: "#7a8ac8", forca: 0.6, amb: 0.25, neblina: ["#0a0e1c", 25, 120], noite: true, exposicao: 1.15, mar: "#0c1424" },
};
export const LUZES = Object.keys(LUZ);
export const ehNoite = (id: string) => !!LUZ[id.split("@")[1] ?? "dia"]?.noite;

// ---------------- os cenários ----------------
export type Cenario = { grupo: THREE.Group; ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; interior?: boolean; luzes?: [number, number, number, string, number, number][] };
const CACHE = new Map<string, Promise<Cenario>>();
export const cenario = (id: string) => { let p = CACHE.get(id); if (!p) { p = construir(id); CACHE.set(id, p); } return p; };
/** libera a memória de um cenário já fotografado (cada id aparece uma vez só no filme) */
export const liberar = (id: string) => { const p = CACHE.get(id); CACHE.delete(id); p?.then((C) => C.grupo.traverse((o: any) => { if (o.isMesh) { o.geometry?.dispose?.(); } })); };
const construir = async (id: string): Promise<Cenario> => {
  const [tipoSem, nomeLuz = "dia"] = id.split("@"), [tipo, sem0 = "1"] = tipoSem.split("."), sem = +sem0, r = rnd(sem * 7 + tipo.length * 131);
  const lz = LUZ[nomeLuz]; if (!lz) throw new Error("luz " + id);
  const g = new THREE.Group(), C: Cenario = { grupo: g, ...lz };
  const neve = nomeLuz === "neve", outono = nomeLuz === "dourado" || nomeLuz === "kloppen", gram = neve ? "neve" : outono ? "gramaSeca" : "grama";
  const arvores = async (n: number, xa: number, xb: number, za: number, zb: number, pin = 0.5, livre = 7) => { for (let i = 0; i < n; i++) { const x = xa + r() * (xb - xa), z = za + r() * (zb - za); if (Math.abs(x) < livre && z < 22) continue; if (r() < pin) await pinheiro(g, x, z, 2.6 + r() * 2.6, r); else carvalho(g, x, z, 0.8 + r() * 0.6, sem * 100 + i, outono); } };
  const frota = (n: number, za: number, zb: number, xa = -60, xb = 60, s = 1, remos = true) => { for (let i = 0; i < n; i++) barco(g, xa + r() * (xb - xa), za + r() * (zb - za), (r() < 0.7 ? -Math.PI / 2 + (r() - 0.5) * 0.8 : (r() < 0.5 ? 0 : Math.PI) + (r() - 0.5) * 0.5), s * (0.85 + r() * 0.3), sem * 50 + i, { remos, y: -0.55, inclina: (r() - 0.5) * 0.05 }); };
  switch (tipo) {
    case "costa": { // praia em primeiro plano, falésias dos lados, o mar ao fundo; barcos vikings chegando
      const zMar = 12 + r() * 6; terreno(g, -160, 160, -40, zMar + 2, r() < 0.5 ? "areia" : gram, 0, sem); terreno(g, -160, 160, -40, zMar - 4, gram, 6 + r() * 6, sem + 1, 0.12, 16 + r() * 8, 0, "lados");
      mar(g, -400, 400, zMar - 2, 600, lz.mar, sem); espuma(g, -200, 200, zMar - 1.2);
      for (let i = 0; i < 3; i++) { const s = i % 2 ? 1 : -1; await nat(g, FALES[Math.floor(r() * 3)], s * (45 + r() * 50), zMar + 18 + r() * 50, 0.9 + r() * 0.8, (s > 0 ? -1 : 1) * (0.4 + r() * 0.6), -1); }
      for (let i = 0; i < 2; i++) await nat(g, CAMPOS_ROCHA[Math.floor(r() * 3)], (i ? 1 : -1) * (24 + r() * 16), zMar + r() * 6, 0.22 + r() * 0.15, r() * 6, -0.4);
      for (let i = 0; i < 8; i++) { const x = (r() < 0.5 ? -1 : 1) * (5 + r() * 25); await nat(g, ROCHAS[Math.floor(r() * ROCHAS.length)], x, zMar - 4 + r() * 8, 0.6 + r() * 1.0, r() * 6, -0.2); }
      frota(2 + Math.floor(r() * 9), zMar + 25, zMar + 160, -70, 70, 1.1);
      if (r() < 0.6) salao(g, -18 - r() * 8, 4 + r() * 4, 9, 5, 0.3 + r() * 0.4, 2.2); if (r() < 0.5) await arvores(8, -60, 60, -10, zMar - 6, 0.4, 14);
      break; }
    case "mar": { // mar aberto: um barco perto (herói) e outros atrás
      mar(g, -500, 500, -60, 700, lz.mar, sem, -0.4, 0.35); const heroi = r() < 0.6;
      if (heroi) barco(g, (r() - 0.5) * 6, 16 + r() * 6, (r() < 0.5 ? 0 : Math.PI) + (r() - 0.5) * 0.4, 1, sem * 3, { remos: true, y: -0.6, inclina: (r() - 0.5) * 0.06 });
      frota(3 + Math.floor(r() * 14), 35, 260, -110, 110, 1.1);
      if (r() < 0.5) for (let i = 0; i < 3; i++) await nat(g, FALES[i], -120 + i * 110 + r() * 30, 230 + r() * 80, 1.4 + r() * 1.0, (r() - 0.5) * 0.8, -2);
      break; }
    case "deque": { // a bordo: convés de um barco em close, o mar e a frota em volta
      mar(g, -500, 500, -60, 700, lz.mar, sem, -0.35, 0.3); barco(g, 4 + r() * 2, 8, (r() - 0.5) * 0.06, 1.25, sem * 9, { remos: false, y: -0.94, inclina: (r() - 0.5) * 0.04 });
      frota(4 + Math.floor(r() * 10), 30, 200, -100, 100, 1.1); break; }
    case "rio": case "vau": { // rio: entra terra adentro (barcos subindo); vau: o rio atravessa a cena na frente da câmera
      const eixoX = tipo === "vau", larg = eixoX ? 8 + r() * 4 : 10 + r() * 8; terreno(g, -200, 200, -40, 260, gram, 5 + r() * 6, sem, 0.12, 10, 6);
      if (eixoX) { const zr = 18 + r() * 6; mar(g, -300, 300, zr - larg / 2, zr + larg / 2, lz.mar, sem, -0.15, 0.05); frota(1 + Math.floor(r() * 4), zr - 1, zr + 1, -30, 30, 0.8); await arvores(40, -80, 80, zr + larg / 2 + 2, 120); for (let i = 0; i < 10; i++) juncos(g, -40 + r() * 80, zr - larg / 2 - 0.5, 20, r); }
      else { const geo = new THREE.PlaneGeometry(larg, 300); geo.rotateX(-Math.PI / 2); const w = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: lz.mar, roughness: 0.1, metalness: 0.25 })); w.position.copy(V(0, 0.02, 150)); g.add(w);
        for (let i = 0; i < 3; i++) barco(g, (r() - 0.5) * (larg - 6), 18 + i * (14 + r() * 10), -Math.PI / 2 + (r() - 0.5) * 0.2, 0.75, sem * 13 + i, { remos: true, y: -0.35 });
        for (const s of [-1, 1]) { for (let i = 0; i < 24; i++) { const z = 22 + r() * 140, x = s * (larg / 2 + 3 + r() * 30); if (r() < 0.5) await pinheiro(g, x, z, 2.4 + r() * 2.4, r); else carvalho(g, x, z, 0.8 + r() * 0.6, sem * 70 + i + (s > 0 ? 40 : 0), outono); } for (let i = 0; i < 10; i++) juncos(g, s * (larg / 2 + 0.3), 4 + r() * 60, 18, r); }
        if (r() < 0.6) salao(g, (r() < 0.5 ? -1 : 1) * (larg / 2 + 9), 26 + r() * 20, 10, 5, Math.PI / 2, 2.3); }
      break; }
    case "mosteiro": { // mosteiro na costa (como Lindisfarne): igreja de pedra, celas, cruz alta, túmulos, mar ao fundo
      const zMar = 34 + r() * 20; terreno(g, -160, 160, -40, zMar + 2, gram, 3, sem, 0.12, 14); mar(g, -400, 400, zMar - 2, 600, lz.mar, sem); espuma(g, -200, 200, zMar - 1.2);
      const ix = (r() - 0.5) * 16; await igreja(g, ix, 24 + r() * 6, 12 + r() * 4, 6, -Math.PI / 2 + (r() - 0.5) * 0.5, r() < 0.7, r() < 0.3);
      for (let i = 0; i < 3; i++) salao(g, ix + (i - 1) * 11 + (r() - 0.5) * 3, 34 + r() * 4, 6, 4, (r() - 0.5) * 0.3, 2.0);
      cruzAlta(g, (r() - 0.5) * 8, 9 + r() * 4, 0.9 + r() * 0.3, (r() - 0.5) * 0.5); for (let i = 0; i < 12; i++) lapide(g, -9 + r() * 18, 12 + r() * 6, r);
      for (let i = 0; i < 14; i++) caixa(g, 1.0, 0.8 + r() * 0.3, 0.8, mt("pedra"), -30 + i * 1.0, 0, 6 + Math.sin(i) * 0.3);
      if (r() < 0.6) frota(1 + Math.floor(r() * 6), zMar + 20, zMar + 120, -70, 70); await arvores(10, -80, 80, 0, zMar - 6, 0.3, 18);
      break; }
    case "aldeia": { // aldeia anglo-saxã: casas longas, cercas, feno, plantações
      terreno(g, -200, 200, -40, 260, gram, 4 + r() * 5, sem, 0.12, 16, 12); const n = 4 + Math.floor(r() * 4);
      for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI + (r() - 0.5) * 0.4; salao(g, Math.cos(a) * (12 + r() * 6), 16 + Math.sin(a) * (10 + r() * 6), 7 + r() * 6, 4.4 + r() * 1.4, a + Math.PI / 2 + (r() - 0.5) * 0.4, 2.1 + r() * 0.4, r() < 0.3); }
      for (let i = 0; i < 3; i++) cerca(g, -14 + r() * 28, 6 + r() * 10, -14 + r() * 28, 6 + r() * 10);
      for (let i = 0; i < 4; i++) feno(g, (r() < 0.5 ? -1 : 1) * (6 + r() * 14), 10 + r() * 20, 0.8 + r() * 0.4);
      if (r() < 0.5) plano(g, -60, 60, 40, 80, r() < 0.5 ? "sulco" : "trigo", 0.05, 0.25); await arvores(30, -100, 100, 30, 140, 0.35, 10);
      if (r() < 0.4) await por(g, "Prop_Wagon", 4 + r() * 4, 0, 9 + r() * 4, r() * 6);
      break; }
    case "york": { // York (Eoforwic): muralha romana de pedra com torres e portão, casas e a igreja atrás, o rio Ouse
      const zm = 18 + r() * 8; terreno(g, -200, 200, -40, 260, gram, 3, sem, 0.12, 12, zm - 6);
      const ws = mt("pedra", 1); for (let x = -60; x <= 60; x += 4) { if (Math.abs(x) < 3) continue; const o = new THREE.Mesh(new THREE.BoxGeometry(4.02, 6, 2.4), ws); const uv = o.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 1.4, uv.getY(i) * 2); o.position.copy(V(x, 3, zm)); g.add(o);
        for (const dx of [-1.2, 1.2]) caixa(g, 1.0, 0.9, 2.4, ws, x + dx, 6, zm); }
      for (const x of [-30, -6, 6, 30]) { const t = new THREE.Mesh(new THREE.BoxGeometry(5, 10, 5), ws); t.position.copy(V(x + (Math.abs(x) === 6 ? Math.sign(x) * 0.6 : 0), 5, zm)); g.add(t); for (const dx of [-1.6, 0, 1.6]) caixa(g, 1, 1, 5, ws, x + dx, 10, zm); }
      caixa(g, 7, 2.2, 2.6, ws, 0, 5.2, zm); // arco do portão (vão aberto embaixo)
      for (let i = 0; i < 14; i++) salao(g, -40 + r() * 80, zm + 8 + r() * 30, 6 + r() * 5, 4 + r() * 1.5, r() * 0.6 - 0.3, 2.3 + r() * 0.8, r() < 0.4);
      await igreja(g, -8 + r() * 16, zm + 34, 18, 8, 0, true);
      if (r() < 0.6) { mar(g, -300, 300, zm - 14, zm - 6, lz.mar, sem, -0.15, 0.04); frota(1 + Math.floor(r() * 3), zm - 11, zm - 9, -40, 40, 0.7); }
      await arvores(10, -120, 120, -10, zm - 16, 0.3, 14);
      break; }
    case "ruas": { // dentro de York: rua de terra entre casas de madeira, a muralha ao fundo
      plano(g, -40, 40, -20, 90, "lama", 0, 0.2); const zm = 46 + r() * 12;
      for (let i = 0; i < 5; i++) { salao(g, -9 - r() * 2, 2 + i * 8.5, 7, 4.6, Math.PI / 2, 2.4 + r() * 0.6, r() < 0.5); salao(g, 9 + r() * 2, 4 + i * 8.5, 7, 4.6, -Math.PI / 2, 2.4 + r() * 0.6, r() < 0.5); }
      for (let x = -40; x <= 40; x += 4) caixa(g, 4.02, 7, 2.4, mt("pedra"), x, 0, zm); await igreja(g, 0, zm + 20, 20, 9, 0, true);
      for (let i = 0; i < 4; i++) barraca(g, (r() < 0.5 ? -1 : 1) * (4 + r()), 8 + r() * 26, ["#8a2a2a", "#2a4a6a", "#c8a040", "#3a6a3a"][i], r);
      break; }
    case "acampamento": { // acampamento de inverno viking: tendas, paliçada, barcos na margem, fogueiras
      terreno(g, -200, 200, -40, 260, neve ? "neve" : r() < 0.5 ? "lama" : gram, 3 + r() * 4, sem, 0.12, 14, 14);
      for (let i = 0; i < 14 + Math.floor(r() * 8); i++) { const x = -28 + r() * 56, z = 12 + r() * 26; if (Math.abs(x) < 3 && z < 16) continue; tenda(g, x, z, (r() - 0.5) * 1.2, ["#d8ccb0", "#b8a888", "#8a3a2a", "#e8e0d0", "#6a5a4a"][Math.floor(r() * 5)]); }
      palicada(g, -40, 44, 40, 44, 3.2, r); palicada(g, -40, 6, -40, 44, 3.2, r); palicada(g, 40, 6, 40, 44, 3.2, r);
      for (let i = 0; i < 4; i++) fogueira(g, -14 + r() * 28, 8 + r() * 18, C, 14);
      if (r() < 0.6) { mar(g, -300, 300, 52, 80, lz.mar, sem, -0.15, 0.06); for (let i = 0; i < 5; i++) barco(g, -40 + i * 18 + r() * 6, 58 + r() * 8, Math.PI / 2 + (r() - 0.5) * 0.3, 0.9, sem * 17 + i, { remos: false, vela: r() < 0.4, y: -0.4 }); }
      await arvores(20, -120, 120, 50, 160, 0.8, 10);
      break; }
    case "salao": case "salaoR": { // interior de salão comprido: lareira no meio, colunas, bancos, escudos, tapeçarias, porta iluminada no fundo
      const zf = 16 + r() * 4, lg = 6 + r() * 2, real = tipo === "salaoR"; C.interior = true; plano(g, -lg, lg, -14, zf, "terra", 0, 0.3);
      const pm = mt(r() < 0.5 ? "tabuaEsc" : "tabua"); for (const sx of [-1, 1]) bloco(g, 0.3, 6, 36, pm, sx * lg, 0, zf - 18, 2.4);
      bloco(g, lg * 2, 6, 0.3, pm, 0, 0, zf, 2.4); bloco(g, lg * 2, 0.3, 36, cor("#1e140c"), 0, 6, zf - 18);
      for (let i = 0; i < 9; i++) bloco(g, lg * 2, 0.35, 0.35, cor("#3a2616"), 0, 5.5, zf - 1 - i * 3.4);
      for (const sx of [-1, 1]) for (let i = 0; i < 8; i++) cil(g, 0.24, 0.22, 6, cor("#3a2616"), sx * (lg - 2), 0, zf - 2 - i * 3.4, 8);
      bloco(g, 1.6, 0.28, 12, mt("pedra"), 0, 0, zf - 10, 1.2); fogueira(g, 0, zf - 8, C, 26); fogueira(g, 0, zf - 13, C, 18);
      for (const sx of [-1, 1]) bloco(g, 0.7, 0.5, 26, mt("tabua"), sx * (lg - 0.9), 0, zf - 14, 2);
      // porta do fundo com luz do dia entrando
      const portaL = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 2.8), new THREE.MeshBasicMaterial({ color: real ? "#ffe6b0" : "#d8e4f0" })); portaL.position.copy(V(real ? -lg + 2.2 : 0, 1.4, zf - 0.17)); portaL.rotation.y = Math.PI; g.add(portaL);
      (C.luzes ??= []).push([real ? -lg + 2.2 : 0, 2.2, zf - 1.2, real ? "#ffe0a0" : "#c8d8f0", 14, 12]);
      const cores = [["#b8282a", "#f0e6d0"], ["#e8c040", "#1e2a4a"], ["#1e3a6a", "#e8dcc0"], ["#2a5a2a", "#e8c040"], ["#f0e6d0", "#141414"]];
      const escudo = (x: number, y: number, z: number, ry: number) => { const c = cores[Math.floor(r() * cores.length)], e = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.06, 18), cor(c[0])); e.rotation.x = Math.PI / 2; e.rotation.z = ry; e.position.copy(V(x, y, z)); g.add(e);
        const b = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), cor("#9aa2ac", { metalness: 0.6, roughness: 0.4 })); b.position.copy(V(x, y, z - 0.06)); g.add(b); };
      for (let i = 0; i < 5; i++) if (Math.abs(-lg + 1.6 + i * (lg * 2 - 3.2) / 4 - (real ? -lg + 2.2 : 0)) > 1.3) escudo(-lg + 1.6 + i * (lg * 2 - 3.2) / 4, 3.4, zf - 0.22, 0);
      const tape = (x: number, c0: string, c1: string) => { const cv = document.createElement("canvas"); cv.width = 96; cv.height = 256; const k = cv.getContext("2d")!; k.fillStyle = c0; k.fillRect(0, 0, 96, 256); k.fillStyle = c1; k.fillRect(0, 0, 96, 10); k.fillRect(0, 230, 96, 10);
        k.strokeStyle = c1; k.lineWidth = 5; k.beginPath(); if (real) { k.moveTo(20, 150); k.quadraticCurveTo(48, 60, 76, 120); k.quadraticCurveTo(60, 170, 30, 140); } else { k.moveTo(48, 60); k.lineTo(48, 200); k.moveTo(18, 100); k.lineTo(78, 100); } k.stroke();
        const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 3.4), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 })); m.position.copy(V(x, 3.0, zf - 0.2)); m.rotation.y = Math.PI; g.add(m); };
      if (real) { tape(-1.6, "#2a3a7a", "#e8c040"); tape(1.6, "#7a1a2a", "#e8c040"); bloco(g, 3.6, 0.35, 2.2, mt("tabua"), 0, 0, zf - 1.4, 1.5); } else { tape(-2.4, "#3a2a1a", "#c8a040"); tape(2.4, "#5a1a1a", "#e8dcc0"); }
      for (const sx of [-1, 1]) for (let i = 0; i < 6; i++) escudo(sx * (lg - 0.2), 2.8, zf - 3 - i * 3.4, Math.PI / 2);
      Object.assign(C, { sol: [-6, 8, 30], corSol: "#ffe6c0", forca: 0.6, amb: 0.18, neblina: ["#1a1008", 14, 40] });
      break; }
    case "igreja": { // interior de igreja: pedra, arco, altar, cruz, janelas estreitas com luz
      const zf = 14 + r() * 4, lg = 5 + r() * 2; C.interior = true; plano(g, -lg, lg, -14, zf, "pedra", 0, 0.5);
      const pm = mt("pedra"); for (const sx of [-1, 1]) bloco(g, 0.5, 8, 36, pm, sx * lg, 0, zf - 18, 2.2); bloco(g, lg * 2, 8, 0.5, pm, 0, 0, zf, 2.2); bloco(g, lg * 2, 0.3, 36, cor("#2a2018"), 0, 8, zf - 18);
      for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 1.8), new THREE.MeshBasicMaterial({ color: "#f8ecd0" })); j.position.copy(V(sx * (lg - 0.26), 4.4, zf - 3 - i * 4)); j.rotation.y = sx * Math.PI / 2; g.add(j); }
      const jan = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 2.6), new THREE.MeshBasicMaterial({ color: "#fff4d8" })); jan.position.copy(V(0, 5.2, zf - 0.26)); jan.rotation.y = Math.PI; g.add(jan);
      bloco(g, 2.8, 1.05, 1.1, pm, 0, 0, zf - 1.6, 1); caixa(g, 3.0, 0.08, 1.3, cor("#e8dcc0"), 0, 1.05, zf - 1.6);
      const cz = cor("#c9a24a", { metalness: 0.6, roughness: 0.35 }); caixa(g, 0.1, 1.2, 0.1, cz, 0, 1.1, zf - 1.6); caixa(g, 0.6, 0.1, 0.1, cz, 0, 1.85, zf - 1.6);
      const arc = new THREE.Mesh(new THREE.TorusGeometry(lg - 1, 0.45, 6, 20, Math.PI), pm); arc.position.copy(V(0, 5, zf - 5)); g.add(arc); for (const sx of [-1, 1]) cil(g, 0.45, 0.45, 5, pm, sx * (lg - 1), 0, zf - 5, 10);
      for (let i = 0; i < 4; i++) for (const sx of [-1, 1]) caixa(g, 2.2, 0.45, 0.5, mt("tabua"), sx * 2.0, 0, zf - 7 - i * 1.6);
      for (let i = 0; i < 6; i++) { const x = (r() - 0.5) * (lg * 1.6), z = zf - 2 - r() * 10; cil(g, 0.04, 0.04, 1.1, cz, x, 0, z, 6); (C.luzes ??= []).push([x, 1.3, z, "#ffb060", 3, 5]); }
      Object.assign(C, { sol: [-4, 8, 30], corSol: "#ffe8c8", forca: 0.8, amb: 0.22, neblina: ["#1a140e", 16, 44] }); (C.luzes ??= []).push([-1.2, 1.6, zf - 2, "#ffb060", 8, 9], [1.2, 1.6, zf - 2, "#ffb060", 8, 9]);
      break; }
    case "batalha": { // campo aberto de colinas (Ashdown, Englefield, Edington): espaço para dois exércitos
      terreno(g, -260, 260, -40, 320, outono ? "gramaSeca" : gram, 10 + r() * 12, sem, 0.1, 22, 18);
      const espinheiro = r() < 0.7; if (espinheiro) carvalho(g, (r() - 0.5) * 30, 34 + r() * 12, 1.0 + r() * 0.4, sem * 3, true);
      await arvores(24, -200, 200, 40, 260, 0.3, 26); for (let i = 0; i < 10; i++) await nat(g, "boulder_01", -40 + r() * 80, 6 + r() * 40, 0.5 + r() * 1.2, r() * 6);
      if (r() < 0.4) for (let i = 0; i < 6; i++) await nat(g, "dead_tree_trunk", -30 + r() * 60, 10 + r() * 30, 0.8 + r() * 0.6, r() * 6);
      break; }
    case "floresta": { // floresta fechada, trilha no meio
      terreno(g, -200, 200, -40, 260, r() < 0.5 ? "terra" : gram, 4, sem, 0.15, 6, 8); plano(g, -2.2, 2.2, -10, 120, "lama", 0.02, 0.3);
      for (let i = 0; i < 90; i++) { const s = r() < 0.5 ? -1 : 1, x = s * (3.5 + r() * 40), z = r() * 120; if (Math.abs(x) < 16 && z < 18) continue; if (r() < 0.65) await pinheiro(g, x, z, 2.6 + r() * 3, r); else carvalho(g, x, z, 0.8 + r() * 0.7, sem * 300 + i, outono); }
      for (let i = 0; i < 40; i++) await nat(g, "fern_02", (r() < 0.5 ? -1 : 1) * (3 + r() * 8), r() * 30, 0.8 + r() * 0.6, r() * 6);
      if (r() < 0.6) await nat(g, "dead_tree_trunk_02", (r() - 0.5) * 10, 8 + r() * 10, 1 + r() * 0.5, r() * 6);
      break; }
    case "florestaM": { // floresta sombria: árvores mortas retorcidas, troncos caídos, pinheiros escuros, chão de lama, névoa
      terreno(g, -200, 200, -40, 260, "lama", 3, sem, 0.15, 6, 8); plano(g, -2.2, 2.2, -10, 120, "terra", 0.02, 0.3);
      const morta = (x: number, z: number, h: number) => { const m = cor("#2a241e"); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12 * h / 6, 0.32 * h / 6, h, 7), m); tr.position.copy(V(x, h / 2, z)); tr.rotation.z = (r() - 0.5) * 0.25; g.add(tr);
        for (let k = 0; k < 6; k++) { const L2 = h * (0.25 + r() * 0.3), gb = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.07, L2, 5), m), a2 = r() * 6.28, y = h * (0.45 + r() * 0.5); gb.position.copy(V(x + Math.cos(a2) * L2 * 0.4, y + L2 * 0.3, z + Math.sin(a2) * L2 * 0.4)); gb.rotation.set(Math.sin(a2) * 0.9, 0, Math.cos(a2) * 0.9 + (r() - 0.5)); g.add(gb); } };
      for (let i = 0; i < 70; i++) { const sd = r() < 0.5 ? -1 : 1, x = sd * (3.5 + r() * 40), z = r() * 120; if (Math.abs(x) < 4 && z < 6) continue; if (z < 30 || r() < 0.8) morta(x, z, 5 + r() * 7); else await pinheiro(g, x, z, 1.6 + r() * 1.5, r); }
      for (let i = 0; i < 12; i++) await nat(g, r() < 0.5 ? "dead_tree_trunk" : "dead_tree_trunk_02", (r() < 0.5 ? -1 : 1) * (3 + r() * 14), 4 + r() * 40, 1 + r() * 0.6, r() * 6);
      for (let i = 0; i < 14; i++) await nat(g, "boulder_01", (r() < 0.5 ? -1 : 1) * (3 + r() * 10), 4 + r() * 30, 0.6 + r() * 1.2, r() * 6);
      C.neblina = ["#1c2420", 8, 70];
      break; }
    case "pantano": { // pântano de Somerset (Athelney): água rasa, juncos, ilhotas, névoa
      terreno(g, -200, 200, -40, 260, "lama", 1.5, sem, 0.12, 10, 10); for (let i = 0; i < 14; i++) { const x = -60 + r() * 120, z = 10 + r() * 80, rx = 4 + r() * 10; const w = new THREE.Mesh(new THREE.CircleGeometry(rx, 20), new THREE.MeshStandardMaterial({ color: lz.mar, roughness: 0.08, metalness: 0.3 })); w.rotation.x = -Math.PI / 2; w.scale.y = 0.5 + r() * 0.5; w.position.copy(V(x, 0.06, z)); g.add(w); }
      for (let i = 0; i < 60; i++) juncos(g, -50 + r() * 100, 2 + r() * 60, 16, r, 1.8); for (let i = 0; i < 10; i++) await nat(g, "dead_tree_trunk", -50 + r() * 100, 10 + r() * 60, 0.8 + r() * 0.8, r() * 6);
      await arvores(16, -150, 150, 40, 200, 0.2, 10); if (r() < 0.6) salao(g, (r() - 0.5) * 20, 30 + r() * 15, 6, 4, r(), 2.0, true);
      break; }
    case "fazenda": { // Danelaw: vikings que viraram fazendeiros: campo arado, casa longa, cercas
      terreno(g, -200, 200, -40, 260, gram, 4, sem, 0.12, 16, 12); plano(g, -40 + r() * 10, 30 + r() * 10, 8, 40, r() < 0.5 ? "sulco" : "trigo", 0.05, 0.25);
      salao(g, (r() < 0.5 ? -1 : 1) * (14 + r() * 6), 30 + r() * 8, 12 + r() * 4, 5.6, (r() - 0.5) * 0.4, 2.4); if (r() < 0.6) salao(g, (r() - 0.5) * 20, 50 + r() * 8, 8, 4.4, r(), 2.2);
      cerca(g, -30, 6, 30, 6); cerca(g, -30, 6, -30, 42); for (let i = 0; i < 3; i++) feno(g, -20 + r() * 40, 44 + r() * 8, 0.9);
      await arvores(26, -150, 150, 50, 200, 0.4, 10); if (r() < 0.5) await por(g, "Prop_Wagon", -6 + r() * 12, 0, 7 + r() * 3, r() * 6);
      break; }
    case "mercado": { // comércio no cais: barcos atracados, barracas, caixas, carroça
      plano(g, -60, 60, -20, 20, "lama", 0, 0.2); mar(g, -300, 300, 20, 400, lz.mar, sem, -0.3, 0.08);
      for (let x = -40; x < 40; x += 2) caixa(g, 2, 0.5, 4, mt("tabua"), x, -0.2, 20); for (let i = 0; i < 4; i++) barco(g, -30 + i * 18 + r() * 6, 26 + r() * 3, (r() < 0.5 ? 0 : Math.PI), 0.8, sem * 21 + i, { vela: r() < 0.5, y: -0.6 });
      for (let i = 0; i < 6; i++) barraca(g, -14 + i * 5.5 + (r() - 0.5), 6 + r() * 8, ["#8a2a2a", "#2a4a6a", "#c8a040", "#3a6a3a", "#6a3a6a", "#c86a2a"][i], r);
      for (let i = 0; i < 8; i++) await por(g, "Prop_Crate", -20 + r() * 40, 0, 12 + r() * 6, r() * 6, 0.7); await por(g, "Prop_Wagon", -8 + r() * 16, 0, 4 + r() * 4, r() * 6);
      for (let i = 0; i < 8; i++) salao(g, -45 + i * 12 + r() * 3, -6 - r() * 4, 6, 4, r() * 0.4, 2.3);
      break; }
    case "colina": { // alto de uma colina, vista larga do campo inglês, vilarejos ao longe (panorama para títulos)
      const fundoV = 30 + r() * 16; terreno(g, -500, 500, -40, 520, gram, fundoV, sem, 0.08, 9, 10, "vale"); C.neblina = [lz.neblina![0], 150, 1400]; for (let i = 0; i < 50; i++) { const x = -300 + r() * 600, z = 60 + r() * 300; if (r() < 0.4) await pinheiro(g, x, z, 3 + r() * 3, r); else carvalho(g, x, z, 1 + r() * 0.8, sem * 40 + i, outono); }
      const vy = -fundoV * 0.9; for (let i = 0; i < 6; i++) { const h = new THREE.Group(); h.position.y = vy; g.add(h); salao(h, -120 + r() * 240, 90 + r() * 140, 10, 5, r() * 3, 2.4); } if (r() < 0.6) { const h = new THREE.Group(); h.position.y = vy; g.add(h); await igreja(h, -50 + r() * 100, 120 + r() * 60, 14, 7, r(), true); }
      if (r() < 0.6) mar(g, -600, 600, 380 + r() * 60, 900, lz.mar, sem, vy + 1, 0.1); for (let i = 0; i < 8; i++) carvalho(g, (r() < 0.5 ? -1 : 1) * (10 + r() * 20), 2 + r() * 14, 0.8 + r() * 0.5, sem * 90 + i, outono);
      break; }
    default: throw new Error("cenário " + id);
  }
  g.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return C;
};
