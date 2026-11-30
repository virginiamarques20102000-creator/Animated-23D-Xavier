// Cenários 3D do Reino de Jerusalém (século XII) para "Baldwin IV, the Leper King". Tudo montado por código: muralhas e torres de
// calcário, casas de teto plano, cúpulas, arcadas, palácio, Santo Sepulcro, acampamento de Saladino com pavilhões, costa de Ascalon,
// fortaleza templária de Gaza, colinas secas de Montgisard. Peças extras do Poly Haven (CC0): rochas áridas, arbustos, árvores, móveis góticos, portões.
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


// =====================================================================================================================
// ---------------- Terra Santa, século XII ----------------
// =====================================================================================================================
Object.assign(TEX, {
  calcario: () => pinta("calcario", 256, 256, (c, r) => { c.fillStyle = "#a89878"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 32) { const off = (y / 32) % 2 ? 28 : 0; for (let x = -56; x < 256; x += 56) { const t = 186 + r() * 38; c.fillStyle = `rgb(${t},${t - 14},${t - 44})`; c.fillRect(x + off + 2, y + 2, 52, 28); c.fillStyle = "rgba(255,250,230,0.12)"; c.fillRect(x + off + 2, y + 2, 52, 4); c.fillStyle = "rgba(90,70,40,0.14)"; c.fillRect(x + off + 2, y + 25, 52, 5); } }
    ruido(c, r, 256, 256, 2200, ["rgba(0,0,0,0.09)", "rgba(255,250,230,0.10)", "rgba(140,110,70,0.16)"], 3); }),
  calcarioV: () => pinta("calcarioV", 256, 256, (c, r) => { c.fillStyle = "#8a7a5e"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 42) { const off = (y / 42) % 2 ? 36 : 0; for (let x = -72; x < 256; x += 72) { const t = 160 + r() * 40; c.fillStyle = `rgb(${t},${t - 16},${t - 48})`; c.fillRect(x + off + 3, y + 3, 66, 36); c.fillStyle = "rgba(60,46,26,0.2)"; c.fillRect(x + off + 3, y + 33, 66, 6); } }
    ruido(c, r, 256, 256, 2600, ["rgba(0,0,0,0.14)", "rgba(255,240,210,0.08)", "rgba(90,80,50,0.2)", "rgba(70,60,40,0.18)"], 4); for (let i = 0; i < 6; i++) { c.fillStyle = "rgba(60,50,30,0.12)"; c.fillRect(r() * 256, 0, 6 + r() * 10, 256); } }),
  reboco: () => pinta("reboco", 256, 256, (c, r) => { c.fillStyle = "#e2d6bc"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 3000, ["rgba(180,160,120,0.25)", "rgba(255,255,245,0.25)", "rgba(120,100,70,0.12)"], 5); }),
  areiaD: () => pinta("areiaD", 256, 256, (c, r) => { c.fillStyle = "#d4b47c"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 9) { c.strokeStyle = "rgba(150,110,60,0.18)"; c.lineWidth = 2; c.beginPath(); for (let x = 0; x <= 256; x += 8) c.lineTo(x, y + Math.sin(x * 0.05 + y) * 3); c.stroke(); } ruido(c, r, 256, 256, 2500, ["#c8a870", "#e0c490", "#b89660"], 2); }),
  terraSeca: () => pinta("terraSeca", 256, 256, (c, r) => { c.fillStyle = "#a28a62"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 4000, ["#b09a70", "#8a7450", "#c0a880", "#7a6444", "#9a9060"], 3); for (let i = 0; i < 30; i++) { c.strokeStyle = "rgba(70,50,30,0.25)"; c.lineWidth = 1; c.beginPath(); let x = r() * 256, y = r() * 256; c.moveTo(x, y); for (let k = 0; k < 4; k++) { x += (r() - 0.5) * 30; y += (r() - 0.5) * 30; c.lineTo(x, y); } c.stroke(); } }),
  capim: () => pinta("capim", 256, 256, (c, r) => { c.fillStyle = "#a6965a"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 5000, ["#b8a868", "#8e8048", "#c8b878", "#7a7a40", "#9a8a50", "#6e7a3e"], 3); }),
  capimVerde: () => pinta("capimVerde", 256, 256, (c, r) => { c.fillStyle = "#6e7a3e"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 5000, ["#7a8a44", "#5e6a34", "#8a9a50", "#a09a5a", "#6a7a3a"], 3); }),
  piso: () => pinta("piso", 256, 256, (c, r) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const t = (x + y) % 2 ? 200 + r() * 20 : 150 + r() * 20; c.fillStyle = (x + y) % 2 ? `rgb(${t},${t - 12},${t - 40})` : `rgb(${t},${t - 60},${t - 80})`; c.fillRect(x * 32, y * 32, 32, 32); }
    c.strokeStyle = "rgba(60,40,20,0.5)"; c.lineWidth = 2; for (let k = 0; k <= 256; k += 32) { c.beginPath(); c.moveTo(k, 0); c.lineTo(k, 256); c.moveTo(0, k); c.lineTo(256, k); c.stroke(); } ruido(c, r, 256, 256, 800, ["rgba(0,0,0,0.08)", "rgba(255,255,255,0.08)"], 3); }),
  marmore: () => pinta("marmore", 256, 256, (c, r) => { c.fillStyle = "#e8e0d0"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(140,130,120,${0.1 + r() * 0.2})`; c.lineWidth = 1 + r() * 2; c.beginPath(); let x = r() * 256, y = r() * 256; c.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.3) * 40; y += (r() - 0.5) * 30; c.lineTo(x, y); } c.stroke(); }
    c.strokeStyle = "rgba(90,80,70,0.35)"; c.lineWidth = 2; for (let k = 0; k <= 256; k += 64) { c.beginPath(); c.moveTo(k, 0); c.lineTo(k, 256); c.moveTo(0, k); c.lineTo(256, k); c.stroke(); } }),
  mosaico: () => pinta("mosaico", 256, 256, (c, r) => { c.fillStyle = "#1e4a8a"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 32) for (let x = 0; x < 256; x += 32) { c.fillStyle = "#e8e0c8"; c.beginPath(); c.moveTo(x + 16, y + 3); c.lineTo(x + 29, y + 16); c.lineTo(x + 16, y + 29); c.lineTo(x + 3, y + 16); c.fill(); c.fillStyle = (x + y) % 64 ? "#2a7a6a" : "#c9a24a"; c.beginPath(); c.arc(x + 16, y + 16, 6, 0, 7); c.fill(); }
    c.fillStyle = "#c9a24a"; c.fillRect(0, 0, 256, 6); c.fillRect(0, 250, 256, 6); ruido(c, r, 256, 256, 1500, ["rgba(255,255,255,0.08)", "rgba(0,0,0,0.1)"], 2); }),
  ouroM: () => pinta("ouroM", 128, 128, (c, r) => { for (let y = 0; y < 128; y += 4) for (let x = 0; x < 128; x += 4) { const t = 180 + r() * 70; c.fillStyle = `rgb(${t},${t * 0.78 | 0},${t * 0.3 | 0})`; c.fillRect(x, y, 4, 4); } }),
  tapete: () => pinta("tapete", 256, 256, (c, r) => { c.fillStyle = "#7a1a1a"; c.fillRect(0, 0, 256, 256); c.strokeStyle = "#d8b060"; c.lineWidth = 6; c.strokeRect(12, 12, 232, 232); c.strokeStyle = "#1e2a5a"; c.lineWidth = 10; c.strokeRect(26, 26, 204, 204);
    for (let y = 56; y < 220; y += 40) for (let x = 56; x < 220; x += 40) { c.fillStyle = (x + y) % 80 ? "#d8b060" : "#e8dcc0"; c.beginPath(); c.moveTo(x, y - 14); c.lineTo(x + 14, y); c.lineTo(x, y + 14); c.lineTo(x - 14, y); c.fill(); } ruido(c, r, 256, 256, 1500, ["rgba(0,0,0,0.12)", "rgba(255,220,180,0.06)"], 2); }),
  chumbo: () => pinta("chumbo", 128, 128, (c, r) => { c.fillStyle = "#7a7e84"; c.fillRect(0, 0, 128, 128); for (let x = 0; x < 128; x += 16) { c.fillStyle = "rgba(40,44,50,0.35)"; c.fillRect(x, 0, 2, 128); } ruido(c, r, 128, 128, 800, ["rgba(255,255,255,0.08)", "rgba(0,0,0,0.12)", "rgba(90,110,100,0.15)"], 3); }),
  palmeiraT: () => pinta("palmeiraT", 64, 256, (c, r) => { c.fillStyle = "#6a5236"; c.fillRect(0, 0, 64, 256); for (let y = 0; y < 256; y += 10) { c.fillStyle = "rgba(40,28,14,0.5)"; c.fillRect(0, y, 64, 3); c.fillStyle = "rgba(150,120,80,0.3)"; c.fillRect(0, y + 3, 64, 2); } }),
});
const LISTRA = new Map<string, THREE.Material>();
/** tecido listrado (pavilhões, toldos): duas cores, n listras */
const listra = (c0: string, c1: string, n = 8, side = THREE.DoubleSide) => { const k = c0 + c1 + n; let m = LISTRA.get(k); if (m) return m; const cv = document.createElement("canvas"); cv.width = 256; cv.height = 64; const c = cv.getContext("2d")!;
  for (let i = 0; i < n; i++) { c.fillStyle = i % 2 ? c1 : c0; c.fillRect((i * 256) / n, 0, 256 / n + 1, 64); } c.fillStyle = "rgba(0,0,0,0.06)"; for (let i = 0; i < 300; i++) c.fillRect(Math.random() * 256, Math.random() * 64, 2, 2);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95, side }); LISTRA.set(k, m); return m; };
const OURO = () => cor("#d8a83a", { metalness: 0.85, roughness: 0.3 });
const madeira = () => mt("tabua");
const sombraTodos = (o: THREE.Object3D) => o.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });

// ---------------- arquitetura ----------------
/** arco ogival (pontudo) como furo numa forma */
const furoOgiva = (x: number, y: number, w: number, h: number) => { const R = w * 0.85, sobe = Math.sqrt(R * R - (R - w / 2) ** 2), yS = y + h - sobe, cL = x - w / 2 + R, cR = x + w / 2 - R, p = new THREE.Path();
  p.moveTo(x - w / 2, y); p.lineTo(x - w / 2, yS); p.absarc(cL, yS, R, Math.PI, Math.acos((w / 2 - R) / R), true); p.absarc(cR, yS, R, Math.acos((R - w / 2) / R), 0, true); p.lineTo(x + w / 2, y); p.lineTo(x - w / 2, y); return p; };
/** parede com vãos em arco (arcada): n vãos de largura vao, altura h; pilares grossos entre eles */
const arcada = (g: THREE.Object3D, x: number, z: number, n: number, vao: number, h: number, ry = 0, tex = "calcario", esp = 0.6, colunas = true) => {
  const W = n * vao, H = h + 1.4, sh = new THREE.Shape(); sh.moveTo(-W / 2, 0); sh.lineTo(W / 2, 0); sh.lineTo(W / 2, H); sh.lineTo(-W / 2, H); sh.lineTo(-W / 2, 0);
  for (let i = 0; i < n; i++) sh.holes.push(furoOgiva(-W / 2 + vao * (i + 0.5), 0, vao * 0.72, h));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: esp, bevelEnabled: false }); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 2.5, uv.getY(i) / 2.5);
  const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.y = ry; g.add(grp); const m = new THREE.Mesh(geo, mt(tex)); m.position.z = -esp / 2; grp.add(m);
  if (colunas) for (let i = 0; i <= n; i++) { const cx = -W / 2 + vao * i; if (i === 0 || i === n) continue; const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.2, h - vao * 0.4, 10), mt("marmore")); c0.position.set(cx, (h - vao * 0.4) / 2, esp / 2 + 0.2); grp.add(c0);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.22, 0.5), mt(tex)); cap.position.set(cx, h - vao * 0.4, esp / 2 + 0.2); grp.add(cap); }
  return grp; };
/** casa de teto plano de calcário: janelas pequenas em arco, porta, parapeito, às vezes cúpula, vigas, toldo */
const casaPlana = (g: THREE.Object3D, x: number, z: number, w: number, d: number, h: number, r: () => number, ry = 0, tex = "calcario") => {
  const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.y = ry; g.add(grp); const m = mt(r() < 0.25 ? "reboco" : tex);
  const corpo = new THREE.Mesh(uvBox(new THREE.BoxGeometry(w, h, d), w, h, d, 2.5), m); corpo.position.y = h / 2; grp.add(corpo);
  for (const [px, pz, lw, ld] of [[0, d / 2 - 0.1, w, 0.2], [0, -d / 2 + 0.1, w, 0.2], [w / 2 - 0.1, 0, 0.2, d], [-w / 2 + 0.1, 0, 0.2, d]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(lw, 0.5, ld), m); p.position.set(px, h + 0.25, pz); grp.add(p); }
  const esc = cor("#1a120c"); const nj = Math.max(1, Math.floor(w / 1.8)), andares = Math.max(1, Math.floor(h / 2.6));
  for (let a = 0; a < andares; a++) for (let i = 0; i < nj; i++) { if (r() < 0.35) continue; const jx = -w / 2 + (i + 0.5) * (w / nj), jy = 1.4 + a * 2.6; if (a === 0 && Math.abs(jx) < 0.8) continue;
    const j = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.7), esc); j.position.set(jx, jy, d / 2 + 0.01); grp.add(j); const t = new THREE.Mesh(new THREE.CircleGeometry(0.21, 10, 0, Math.PI), esc); t.position.set(jx, jy + 0.35, d / 2 + 0.01); grp.add(t);
    if (r() < 0.3) { const gr = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.8, 0.12), cor("#5a3a22")); gr.position.set(jx, jy, d / 2 + 0.08); grp.add(gr); } }
  if (r() < 0.75) { const pw = 0.9 + r() * 0.4, ph = 1.9; const p = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), cor(r() < 0.5 ? "#3a2414" : "#1a120c")); p.position.set((r() - 0.5) * (w - 2) * 0.5, ph / 2, d / 2 + 0.01); grp.add(p);
    const t = new THREE.Mesh(new THREE.CircleGeometry(pw / 2, 12, 0, Math.PI), p.material as THREE.Material); t.position.set(p.position.x, ph, d / 2 + 0.01); grp.add(t);
    if (r() < 0.45) { const c0 = ["#b8282a", "#e8dcc0", "#2a5a8a", "#c88a2a", "#3a6a3a", "#8a3a6a"][Math.floor(r() * 6)]; const tl = new THREE.Mesh(new THREE.PlaneGeometry(pw + 1.4, 1.3), listra(c0, "#efe6d0", 10)); tl.position.set(p.position.x, ph + 0.7, d / 2 + 0.55); tl.rotation.x = -1.0; grp.add(tl); } }
  if (r() < 0.4) for (let i = 0; i < Math.floor(w / 1.1); i++) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.6, 6), cor("#4a3420")); v.rotation.x = Math.PI / 2; v.position.set(-w / 2 + 0.5 + i * 1.1, h - 0.3, d / 2 + 0.25); grp.add(v); }
  if (r() < 0.22) { const rr = Math.min(w, d) * 0.32; const dm = new THREE.Mesh(new THREE.SphereGeometry(rr, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), m); dm.position.set((r() - 0.5) * w * 0.3, h, (r() - 0.5) * d * 0.3); grp.add(dm); }
  if (r() < 0.2) { const cx0 = (r() - 0.5) * w * 0.5; for (const s of [-1, 1]) { const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.2, 4), cor("#4a3420")); pl.position.set(cx0 + s * 0.8, h + 0.6, 0); grp.add(pl); } const pano = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.9), cor(["#c8b090", "#8a5a3a", "#e8dcc0"][Math.floor(r() * 3)], { side: THREE.DoubleSide })); pano.position.set(cx0, h + 0.85, 0); grp.add(pano); }
  return grp; };
/** cúpula sobre tambor */
const domo = (g: THREE.Object3D, x: number, y: number, z: number, raio: number, m: THREE.Material, tambor = 0, mt2?: THREE.Material) => { if (tambor > 0) { const t = new THREE.Mesh(new THREE.CylinderGeometry(raio * 1.02, raio * 1.02, tambor, 24), mt2 ?? m); t.position.copy(V(x, y + tambor / 2, z)); g.add(t); }
  const d = new THREE.Mesh(new THREE.SphereGeometry(raio, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), m); d.position.copy(V(x, y + tambor, z)); g.add(d); return y + tambor + raio; };
const cruzTopo = (g: THREE.Object3D, x: number, y: number, z: number, s = 1, m = OURO()) => { caixa(g, 0.12 * s, 1.0 * s, 0.12 * s, m, x, y, z); caixa(g, 0.6 * s, 0.12 * s, 0.12 * s, m, x, y + 0.62 * s, z); };
/** Domo da Rocha (Templum Domini dos cruzados): octógono de mosaico, tambor, cúpula dourada e a cruz no topo */
const domoRocha = (g: THREE.Object3D, x: number, z: number, s = 1) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.scale.setScalar(s); g.add(grp);
  const pl = new THREE.Mesh(new THREE.BoxGeometry(34, 1.6, 34), mt("calcarioV")); pl.position.y = 0.8; grp.add(pl);
  const oct = new THREE.Mesh(new THREE.CylinderGeometry(10.5, 10.5, 9.5, 8), mt("mosaico")); oct.position.y = 1.6 + 4.75; oct.rotation.y = Math.PI / 8; grp.add(oct);
  const beir = new THREE.Mesh(new THREE.CylinderGeometry(10.9, 10.9, 0.5, 8), mt("calcario")); beir.position.y = 11.2; beir.rotation.y = Math.PI / 8; grp.add(beir);
  const tb = new THREE.Mesh(new THREE.CylinderGeometry(5.6, 5.6, 4.2, 20), mt("mosaico")); tb.position.y = 13.4; grp.add(tb);
  const dm = new THREE.Mesh(new THREE.SphereGeometry(5.9, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), OURO()); dm.scale.y = 1.18; dm.position.y = 15.5; grp.add(dm);
  const c1 = new THREE.Mesh(new THREE.BoxGeometry(0.35, 3.2, 0.35), OURO()); c1.position.y = 23.6; grp.add(c1); const c2 = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.35, 0.35), OURO()); c2.position.y = 24.3; grp.add(c2); };
/** Santo Sepulcro por fora: rotunda com cúpula de chumbo, cúpula menor, campanário */
const sepulcroExt = (g: THREE.Object3D, x: number, z: number, s = 1) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.scale.setScalar(s); g.add(grp); const m = mt("calcarioV");
  const rot = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 12, 24), m); rot.position.y = 6; grp.add(rot); const d1 = new THREE.Mesh(new THREE.SphereGeometry(9.2, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), mt("chumbo")); d1.position.y = 12; grp.add(d1);
  const nave = new THREE.Mesh(uvBox(new THREE.BoxGeometry(14, 11, 12), 14, 11, 12, 3), m); nave.position.set(12, 5.5, 0); grp.add(nave); const d2 = new THREE.Mesh(new THREE.SphereGeometry(4.5, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), mt("chumbo")); d2.position.set(13, 11, 0); grp.add(d2);
  const tw = new THREE.Mesh(uvBox(new THREE.BoxGeometry(5, 22, 5), 5, 22, 5, 3), m); tw.position.set(-4, 11, 9); grp.add(tw); const tp = new THREE.Mesh(new THREE.ConeGeometry(3.6, 4, 4), mt("chumbo")); tp.rotation.y = Math.PI / 4; tp.position.set(-4, 24, 9); grp.add(tp);
  for (const k of [-1.6, 1.6]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 4.4), cor("#1a120c")); p.position.set(12 + k * 2, 2.2, 6.02); grp.add(p); } };
/** muralha reta com ameias */
const muralha = (g: THREE.Object3D, x0: number, z0: number, x1: number, z1: number, h: number, esp = 2.4, tex = "calcarioV") => {
  const L = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(z1 - z0, x1 - x0), grp = new THREE.Group(); grp.position.copy(V((x0 + x1) / 2, 0, (z0 + z1) / 2)); grp.rotation.y = a; g.add(grp); const m = mt(tex);
  const c = new THREE.Mesh(uvBox(new THREE.BoxGeometry(L, h, esp), L, h, esp, 3), m); c.position.y = h / 2; grp.add(c);
  const n = Math.floor(L / 1.3); for (const s of [1, -1]) for (let i = 0; i < n; i++) { const me = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.95, 0.5), m); me.position.set(-L / 2 + (i + 0.5) * (L / n), h + 0.47, s * (esp / 2 - 0.25)); grp.add(me); }
  const sp = new THREE.Mesh(new THREE.BoxGeometry(L, 0.3, esp + 0.3), m); sp.position.y = h * 0.08; grp.add(sp); return grp; };
const torreQ = (g: THREE.Object3D, x: number, z: number, w: number, h: number, tex = "calcarioV") => { const m = mt(tex); bloco(g, w, h, w, m, x, 0, z, 3);
  const n = Math.max(3, Math.floor(w / 1.2)); for (let i = 0; i < n; i++) for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const t = -w / 2 + (i + 0.5) * (w / n); caixa(g, dz ? 0.7 : 0.5, 1.0, dz ? 0.5 : 0.7, m, x + (dx ? dx * (w / 2 - 0.25) : t), h, z + (dz ? dz * (w / 2 - 0.25) : t)); }
  for (let k = 0; k < Math.floor(h / 4); k++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 0.9), cor("#120c08")); j.position.copy(V(x, 2.5 + k * 4, z - w / 2 - 0.01)); j.rotation.y = Math.PI; g.add(j); } };
/** portão: arco ogival numa massa de pedra entre duas torres, porta de madeira (modelo do Poly Haven) */
const portao = async (g: THREE.Object3D, x: number, z: number, h = 9, w = 6, aberto = false) => { const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2, h); sh.lineTo(-w / 2, h); sh.lineTo(-w / 2, 0); sh.holes.push(furoOgiva(0, 0, 3.2, 5.2));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 3, bevelEnabled: false }); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 3, uv.getY(i) / 3);
  const m = new THREE.Mesh(geo, mt("calcarioV")); m.position.copy(V(x, 0, z + 1.5)); g.add(m); for (const s of [-1, 1]) torreQ(g, x + s * (w / 2 + 2.2), z, 4.4, h + 3);
  const nm = Math.floor(w / 1.3); for (let i = 0; i < nm; i++) caixa(g, 0.7, 0.95, 0.5, mt("calcarioV"), x - w / 2 + (i + 0.5) * (w / nm), h, z - 1.2);
  if (!aberto) { const pt = await nat(g, "large_castle_door", x, z - 1.4, 1.65, 0); void pt; } else { const esc = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 5.2), cor("#140e0a")); esc.position.copy(V(x, 2.6, z + 2.9)); esc.rotation.y = Math.PI; g.add(esc); } };
/** palmeira: tronco curvo anelado e folhas pendentes */
const palmeira = (g: THREE.Object3D, x: number, z: number, h: number, r: () => number) => { const curva = (r() - 0.5) * 1.6, inc = (r() - 0.5) * 1.2, pts: THREE.Vector3[] = [];
  for (let i = 0; i <= 8; i++) { const k = i / 8; pts.push(new THREE.Vector3(curva * k * k, h * k, inc * k * k)); } const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); g.add(grp);
  const tr = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.2, 8), mt("palmeiraT")); grp.add(tr); const topo = pts[8];
  const verdes = ["#4a6a2a", "#5a7a32", "#3e5a24", "#6a7a3a"]; const nf = 11 + Math.floor(r() * 5);
  for (let i = 0; i < nf; i++) { const a = (i / nf) * Math.PI * 2 + r() * 0.3, cai = 0.25 + r() * 0.75, L = 2.2 + r() * 1.2; const f = new THREE.Group(); f.position.copy(topo); f.rotation.y = a; grp.add(f);
    const segs: THREE.Vector3[] = []; for (let k = 0; k <= 6; k++) { const u = k / 6; segs.push(new THREE.Vector3(L * u, 0.6 * u - cai * L * u * u, 0)); }
    const shape = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(segs), 10, 0.05, 4); f.add(new THREE.Mesh(shape, cor("#5a6a2a")));
    const cv = new THREE.CatmullRomCurve3(segs); for (let k = 1; k < 22; k++) { const u = k / 22, p = cv.getPoint(u); for (const s of [-1, 1]) { const fo = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 1.0 * (1 - u * 0.65)), cor(verdes[(i + k) % 4], { side: THREE.DoubleSide })); fo.position.set(p.x, p.y - 0.28, s * 0.22 * (1 - u * 0.5)); fo.rotation.x = s * 0.55; fo.rotation.z = 0.5; f.add(fo); } } }
  if (r() < 0.5) for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.22, 6, 5), cor("#b86a2a")); c.position.set(topo.x + Math.cos(i * 1.6) * 0.3, topo.y - 0.4, topo.z + Math.sin(i * 1.6) * 0.3); grp.add(c); } };
const cipreste = (g: THREE.Object3D, x: number, z: number, h: number) => { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), cor("#2e4a26", { flatShading: true })); c.scale.set(0.75, h / 2, 0.75); c.position.copy(V(x, h / 2 + 0.3, z)); g.add(c); cil(g, 0.1, 0.1, 0.6, cor("#4a3424"), x, 0, z, 6); };
const oliveira = (g: THREE.Object3D, x: number, z: number, s: number, r: () => number) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.scale.setScalar(s); grp.rotation.y = r() * 6; g.add(grp);
  for (let k = 0; k < 3; k++) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.22, 2.2, 7), cor("#5a4a3a")); t.position.set((k - 1) * 0.18, 1.0, (r() - 0.5) * 0.2); t.rotation.z = (k - 1) * 0.35 + (r() - 0.5) * 0.2; grp.add(t); }
  for (let i = 0; i < 8; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.7 + r() * 0.5, 1), cor(["#7a8a5a", "#8a9a6a", "#6a7a4a", "#9aa478"][Math.floor(r() * 4)], { flatShading: true })); b.scale.y = 0.65; b.position.set((r() - 0.5) * 2.8, 2.2 + r() * 1.0, (r() - 0.5) * 2.8); grp.add(b); } };
/** pavilhão redondo listrado (tenda de Saladino e dos emires) com mastro e flâmula */
const pavilhao = (g: THREE.Object3D, x: number, z: number, raio: number, h: number, c0: string, c1: string, flamula = "#e8c040") => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); g.add(grp);
  const par = new THREE.Mesh(new THREE.CylinderGeometry(raio, raio, h, 28, 1, true), listra(c0, c1, 16)); par.position.y = h / 2; grp.add(par);
  const teto = new THREE.Mesh(new THREE.ConeGeometry(raio * 1.12, h * 0.95, 28, 1, true), listra(c0, c1, 16)); teto.position.y = h + h * 0.47; grp.add(teto);
  const bd = new THREE.Mesh(new THREE.CylinderGeometry(raio * 1.13, raio * 1.13, 0.35, 28, 1, true), cor(c1, { side: THREE.DoubleSide })); bd.position.y = h; grp.add(bd);
  const pt = new THREE.Mesh(new THREE.PlaneGeometry(raio * 0.7, h * 0.85), cor("#1a120c")); pt.position.set(0, h * 0.42, raio + 0.02); grp.add(pt);
  const m0 = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.2, 5), cor("#4a3420")); m0.position.y = h * 1.95 + 0.9; grp.add(m0); const fl = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.5), cor(flamula, { side: THREE.DoubleSide })); fl.position.set(0.7, h * 1.95 + 1.7, 0); grp.add(fl);
  const bola = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), OURO()); bola.position.y = h * 1.95 + 2.0; grp.add(bola); };
/** tenda simples de soldado (duas águas) com tecido claro */
const tendaS = (g: THREE.Object3D, x: number, z: number, ry: number, c0: string) => tenda(g, x, z, ry, c0);
const BAND = new Map<string, THREE.Texture>();
/** pano de bandeira: jerusalem (cruz de ouro em branco), templo (Beauséant preto e branco), cruzV (cruz vermelha), aguia (águia de Saladino em amarelo), liso */
const panoBandeira = (tipo: string, c0 = "#e8c040") => { const k = tipo + c0; let t = BAND.get(k); if (t) return t; const cv = document.createElement("canvas"); cv.width = 128; cv.height = 192; const c = cv.getContext("2d")!;
  if (tipo === "jerusalem") { c.fillStyle = "#f4efe2"; c.fillRect(0, 0, 128, 192); c.fillStyle = "#d8a83a"; c.fillRect(54, 40, 20, 100); c.fillRect(24, 80, 80, 20); for (const [x, y] of [[30, 52], [98, 52], [30, 128], [98, 128]]) { c.fillRect(x - 3, y - 10, 6, 20); c.fillRect(x - 10, y - 3, 20, 6); } }
  else if (tipo === "templo") { c.fillStyle = "#141414"; c.fillRect(0, 0, 128, 70); c.fillStyle = "#f4efe2"; c.fillRect(0, 70, 128, 122); }
  else if (tipo === "cruzV") { c.fillStyle = "#f4efe2"; c.fillRect(0, 0, 128, 192); c.fillStyle = "#b01e1e"; c.fillRect(52, 30, 24, 120); c.fillRect(20, 72, 88, 24); }
  else if (tipo === "aguia") { c.fillStyle = c0; c.fillRect(0, 0, 128, 192); c.fillStyle = "#6a1a10"; c.beginPath(); c.moveTo(64, 50); c.lineTo(20, 70); c.lineTo(34, 92); c.lineTo(50, 86); c.lineTo(56, 130); c.lineTo(64, 120); c.lineTo(72, 130); c.lineTo(78, 86); c.lineTo(94, 92); c.lineTo(108, 70); c.closePath(); c.fill(); c.beginPath(); c.arc(64, 46, 8, 0, 7); c.fill(); }
  else { c.fillStyle = c0; c.fillRect(0, 0, 128, 192); c.fillStyle = "rgba(255,255,255,0.25)"; c.fillRect(0, 170, 128, 10); }
  for (let i = 0; i < 6; i++) { const gr = c.createLinearGradient(i * 21, 0, i * 21 + 21, 0); gr.addColorStop(0, "rgba(0,0,0,0.12)"); gr.addColorStop(1, "rgba(255,255,255,0.06)"); c.fillStyle = gr; c.fillRect(i * 21, 0, 21, 192); }
  t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; BAND.set(k, t); return t; };
const bandeira = (g: THREE.Object3D, x: number, z: number, h: number, tipo: string, c0?: string, s = 1) => { cil(g, 0.05 * s, 0.05 * s, h, cor("#4a3420"), x, 0, z, 6);
  const geo = new THREE.PlaneGeometry(1.2 * s, 1.8 * s, 8, 1); const pos = geo.attributes.position as THREE.BufferAttribute; for (let i = 0; i < pos.count; i++) pos.setZ(i, Math.sin(pos.getX(i) * 3 + x) * 0.12 * s);
  const p = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: panoBandeira(tipo, c0), side: THREE.DoubleSide, roughness: 0.9 })); p.position.copy(V(x + 0.62 * s, h - 0.95 * s, z)); g.add(p); };
/** estandarte pendurado na parede (interior) */
const tapecaria = (g: THREE.Object3D, x: number, y: number, z: number, tipo: string, c0?: string, s = 1, ry = 0) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.3 * s, 2.6 * s), new THREE.MeshStandardMaterial({ map: panoBandeira(tipo, c0), roughness: 0.9 })); p.position.copy(V(x, y, z)); p.rotation.y = Math.PI + ry; g.add(p); };
const braseiro = (g: THREE.Object3D, x: number, z: number, C: Cenario, forca = 10) => { for (let k = 0; k < 3; k++) { const a = (k / 3) * 6.28, p = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.1, 5), cor("#2a2622", { metalness: 0.5 })); p.position.copy(V(x + Math.cos(a) * 0.2, 0.5, z + Math.sin(a) * 0.2)); p.rotation.z = Math.cos(a) * 0.25; p.rotation.x = Math.sin(a) * 0.25; g.add(p); }
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.25, 0.3, 14), cor("#3a3430", { metalness: 0.6, roughness: 0.4 })); b.position.copy(V(x, 1.1, z)); g.add(b); const br = new THREE.Mesh(new THREE.CircleGeometry(0.38, 12), new THREE.MeshBasicMaterial({ color: "#ff9a40" })); br.rotation.x = -Math.PI / 2; br.position.copy(V(x, 1.26, z)); g.add(br);
  (C.luzes ??= []).push([x, 1.8, z, "#ff9a48", forca, 10]); };
const jarro = (g: THREE.Object3D, x: number, z: number, s: number, c0 = "#a8623a") => { const pts = [[0, 0], [0.14, 0.02], [0.24, 0.2], [0.26, 0.42], [0.18, 0.6], [0.09, 0.66], [0.1, 0.74], [0, 0.74]].map(([a, b]) => new THREE.Vector2(a * s * 1.6, b * s * 1.6));
  const o = new THREE.Mesh(new THREE.LatheGeometry(pts, 14), cor(c0)); o.position.copy(V(x, 0, z)); g.add(o); };
const fonte = (g: THREE.Object3D, x: number, z: number) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.8, 0.6, 8), mt("marmore")); b.position.copy(V(x, 0.3, z)); g.add(b);
  const ag = new THREE.Mesh(new THREE.CylinderGeometry(1.55, 1.55, 0.05, 8), new THREE.MeshStandardMaterial({ color: "#4a7a8a", roughness: 0.1, metalness: 0.3 })); ag.position.copy(V(x, 0.52, z)); g.add(ag); cil(g, 0.16, 0.12, 1.4, mt("marmore"), x, 0.5, z, 10);
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.3, 0.15, 10), mt("marmore")); t.position.copy(V(x, 1.95, z)); g.add(t); };
const tapeteChao = (g: THREE.Object3D, x: number, z: number, w: number, d: number, y = 0.012) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mt("tapete")); p.rotation.x = -Math.PI / 2; p.position.copy(V(x, y, z)); g.add(p); };
const almofada = (g: THREE.Object3D, x: number, z: number, c0: string) => { const o = new THREE.Mesh(new THREE.SphereGeometry(0.4, 10, 6), cor(c0)); o.scale.set(1.2, 0.4, 0.9); o.position.copy(V(x, 0.16, z)); g.add(o); };
const vela3 = (g: THREE.Object3D, x: number, y: number, z: number, C: Cenario, f = 2.5) => { cil(g, 0.04, 0.04, 0.3, cor("#f4ecd8"), x, y, z, 6); const ch = new THREE.Mesh(new THREE.SphereGeometry(0.035, 6, 5), new THREE.MeshBasicMaterial({ color: "#ffd070" })); ch.position.copy(V(x, y + 0.34, z)); g.add(ch); (C.luzes ??= []).push([x, y + 0.45, z, "#ffb860", f, 5]); };
const candelabro = (g: THREE.Object3D, x: number, z: number, C: Cenario, h = 1.6) => { cil(g, 0.05, 0.05, h, OURO(), x, 0, z, 6); cil(g, 0.25, 0.25, 0.04, OURO(), x, 0, z, 10); for (const k of [-0.25, 0, 0.25]) vela3(g, x + k, h, z, C, 1.6); };
const clampN = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const PEDRAS_A = ["namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_boulder_05", "rock_07", "rock_09", "stone_01", "boulder_01"];
const ARBUSTOS = ["shrub_01", "shrub_02", "shrub_03", "shrub_04", "searsia_lucida", "wild_rooibos_bush", "dry_branches_medium_01"];
const ARVORES = ["island_tree_01", "island_tree_02", "island_tree_03", "tree_small_02"];
/** espalha vegetação e pedras áridas fora do corredor da câmera */
const aridos = async (g: THREE.Object3D, r: () => number, n: number, xa: number, xb: number, za: number, zb: number, livre = 6, kArv = 0.25, kPed = 0.35) => {
  for (let i = 0; i < n; i++) { const z = za + r() * (zb - za), cone = 10 + Math.max(0, z) * 0.62, x = r() < 0.75 ? clampN((r() - 0.5) * 2 * cone, xa, xb) : xa + r() * (xb - xa); if (Math.abs(x) < livre && z < 22) continue; const q = r();
    if (q < kArv) { if (r() < 0.55) oliveira(g, x, z, 0.8 + r() * 0.6, r); else await nat(g, ARVORES[Math.floor(r() * ARVORES.length)], x, z, 0.9 + r() * 0.5, r() * 6); }
    else if (q < kArv + kPed) await nat(g, PEDRAS_A[Math.floor(r() * PEDRAS_A.length)], x, z, 0.5 + r() * 1.3, r() * 6, -0.1);
    else await nat(g, ARBUSTOS[Math.floor(r() * ARBUSTOS.length)], x, z, 0.8 + r() * 1.0, r() * 6); } };
/** cidade ao longe (silhueta de casas, cúpulas, torres e muralha) — pano de fundo para planos de Jerusalém, Ramla, Ascalon */
const cidadeLonge = async (g0: THREE.Object3D, r: () => number, zc: number, larg: number, com = { rocha: false, sepulcro: false, muro: true }, alt = 0) => {
  const g = new THREE.Group(); g.position.y = alt; g0.add(g); if (alt > 0) { const pl = new THREE.Mesh(new THREE.BoxGeometry(larg * 1.3, alt + 2, 88), mt("capim", 20)); pl.position.copy(V(0, (alt - 2) / 2 - alt, zc + 37)); g.add(pl); }
  if (com.muro) { muralha(g, -larg / 2, zc - 8, larg / 2, zc - 8, 9 + r() * 3, 3); for (let i = 0; i <= 6; i++) torreQ(g, -larg / 2 + (i * larg) / 6, zc - 8, 5, 13 + r() * 3); }
  for (let i = 0; i < 80; i++) { const x = (r() - 0.5) * larg, z = zc + r() * 40; casaPlana(g, x, z, 4 + r() * 6, 4 + r() * 5, 4 + r() * 8, r, (r() - 0.5) * 0.3); }
  for (let i = 0; i < 5; i++) domo(g, (r() - 0.5) * larg * 0.8, 6 + r() * 4, zc + 6 + r() * 30, 2.4 + r() * 2.5, r() < 0.5 ? mt("chumbo") : mt("calcario"), 2, mt("calcario"));
  for (let i = 0; i < 3; i++) { const x = (r() - 0.5) * larg * 0.8, z = zc + 4 + r() * 30; bloco(g, 3, 18 + r() * 8, 3, mt("calcario"), x, 0, z, 3); }
  if (com.rocha) domoRocha(g, larg * (r() < 0.5 ? 0.22 : -0.18), zc + 26, 0.9);
  if (com.sepulcro) sepulcroExt(g, -larg * (r() < 0.5 ? 0.2 : -0.25), zc + 18, 0.8);
  for (let i = 0; i < 12; i++) cipreste(g, (r() - 0.5) * larg, zc + r() * 36, 5 + r() * 4); };

// ---------------- luzes (céus): sol forte do Levante, entardeceres, noites, tempestade da retirada ----------------
type Luz = { ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; noite?: boolean; mar: string };
const L0 = (ceu: string, sol: [number, number, number], corSol: string, forca: number, amb: number, neb: [string, number, number], mar = "#2a6a8a", extra: Partial<Luz> = {}): Luz => ({ ceu: ceu + "_puresky", sol, corSol, forca, amb, neblina: neb, mar, ...extra });
const LUZ: Record<string, Luz> = {
  dia: L0("kloofendal_43d_clear", [-12, 22, 8], "#fff1dc", 3.2, 0.8, ["#d8dce4", 70, 340]),
  claro: L0("syferfontein_0d_clear", [14, 20, 10], "#fff4e0", 3.3, 0.8, ["#dce0e6", 80, 360]),
  meio: L0("qwantani_noon", [-6, 26, 4], "#fff6e8", 3.4, 0.85, ["#e0e2e6", 80, 360]),
  manha: L0("qwantani_morning", [14, 12, 10], "#ffe8c8", 2.8, 0.8, ["#d8dce4", 60, 320]),
  manha2: L0("qwantani_mid_morning", [12, 16, 8], "#fff0d8", 3.0, 0.8, ["#dadee4", 70, 340]),
  tarde: L0("qwantani_afternoon", [-14, 14, 10], "#ffe8c0", 3.0, 0.75, ["#dcd6c8", 70, 320]),
  tarde2: L0("lonely_road_afternoon", [16, 14, 10], "#ffe4b8", 2.9, 0.75, ["#ddd4c0", 70, 320]),
  tardeLonga: L0("qwantani_late_afternoon", [-16, 10, 10], "#ffe0a8", 2.9, 0.7, ["#d8c8a8", 60, 300]),
  quente: L0("syferfontein_18d_clear", [-14, 12, 12], "#ffdca0", 3.0, 0.72, ["#e0cca8", 60, 300]),
  baixo: L0("syferfontein_6d_clear", [16, 6, 20], "#ffc880", 2.6, 0.62, ["#e0b890", 50, 280]),
  nascer: L0("syferfontein_1d_clear", [-18, 4, 26], "#ffb878", 2.2, 0.55, ["#d8a888", 40, 260]),
  veld: L0("mpumalanga_veld", [10, 18, 8], "#fff0d4", 3.0, 0.8, ["#d4dae0", 70, 340]),
  koppie: L0("rustig_koppie", [-12, 16, 10], "#fff0d8", 3.0, 0.78, ["#d6dae0", 70, 340]),
  pomar: L0("citrus_orchard", [12, 18, 8], "#fff2dc", 3.0, 0.8, ["#d8dce2", 70, 340]),
  estrada: L0("citrus_orchard_road", [-10, 18, 8], "#fff0d8", 3.0, 0.8, ["#d8dce2", 70, 340]),
  mesa: L0("table_mountain_1", [12, 16, 10], "#fff0d8", 3.0, 0.78, ["#d0d8e2", 70, 340]),
  mesa2: L0("table_mountain_2", [-12, 16, 10], "#fff0d8", 3.0, 0.78, ["#d0d8e2", 70, 340]),
  pedreira: L0("quarry_01", [10, 20, 8], "#fff2e0", 3.1, 0.8, ["#dcdcdc", 70, 340]),
  pedreira2: L0("quarry_04", [-10, 20, 8], "#fff2e0", 3.1, 0.8, ["#dcdcdc", 70, 340]),
  drack: L0("drackenstein_quarry", [12, 16, 10], "#ffecd0", 3.0, 0.78, ["#d8d8d8", 70, 340]),
  entardecer: L0("evening_road_01", [-16, 6, 22], "#ffb070", 2.4, 0.55, ["#d8a080", 40, 260], "#3a4a6a"),
  rosendal: L0("rosendal_park_sunset", [18, 5, 26], "#ffa868", 2.3, 0.55, ["#d09878", 40, 240], "#33405a"),
  por: L0("qwantani_sunset", [-20, 4, 30], "#ff9a5a", 2.4, 0.55, ["#d89070", 40, 240], "#3a3a58"),
  dusk1: L0("qwantani_dusk_1", [18, 5, 24], "#ffb070", 2.2, 0.55, ["#e0a078", 40, 230], "#2e3a58"),
  crepusculo: L0("qwantani_dusk_2", [-18, 6, 10], "#ffb070", 2.2, 0.55, ["#e8a878", 40, 220], "#2e3a58"),
  alvorada: L0("qwantani_dawn", [16, 4, 30], "#ffb890", 1.8, 0.6, ["#c8a8a0", 40, 240], "#3a4a6a"),
  aurora: L0("qwantani_sunrise", [-20, 5, 30], "#ffc080", 2.4, 0.65, ["#e0b090", 40, 240], "#3a5070"),
  belfast: L0("belfast_sunset", [18, 5, 30], "#ffa868", 2.2, 0.55, ["#d09878", 40, 220], "#33405a"),
  fogo: L0("industrial_sunset_02", [-16, 6, 20], "#ff7a3a", 2.2, 0.5, ["#a85a3a", 30, 200], "#3a2a30"),
  fogo2: L0("industrial_sunset", [16, 6, 20], "#ff8a4a", 2.2, 0.5, ["#b06a48", 30, 200], "#3a2a30"),
  nublado: L0("kloofendal_overcast", [-8, 20, 8], "#e8eef4", 1.1, 0.95, ["#a8b0b8", 40, 220], "#36505e"),
  cinza: L0("overcast_soil", [6, 20, 8], "#e0e4e8", 1.0, 0.95, ["#9aa2aa", 35, 200], "#34484e"),
  tempestade: L0("wasteland_clouds", [-10, 14, 10], "#d8d0c8", 1.3, 0.75, ["#7a7a7a", 30, 180], "#28383e"),
  nevoa: L0("kloofendal_misty_morning", [-10, 10, 14], "#f0e8d8", 1.4, 0.95, ["#c8ccd0", 18, 140], "#4a6470"),
  lua: L0("qwantani_moonrise", [14, 12, 20], "#a8b8e8", 0.8, 0.35, ["#1a2034", 25, 140], "#141c30", { noite: true, exposicao: 1.2 }),
  noite: L0("qwantani_night", [10, 20, 5], "#7a8ac8", 0.6, 0.25, ["#0a0e1c", 25, 120], "#0c1424", { noite: true, exposicao: 1.15 }),
  luaDia: L0("qwantani_moon_noon", [-10, 20, 8], "#fff0dc", 2.8, 0.75, ["#d0d8e0", 70, 320]),
  pernice: L0("pizzo_pernice", [12, 16, 10], "#fff0d8", 2.9, 0.78, ["#d0d8e2", 70, 340]),
  kl1: L0("kloppenheim_01", [-12, 12, 12], "#ffe0b8", 2.4, 0.7, ["#c8c4bc", 50, 280]),
  kl2: L0("kloppenheim_02", [12, 10, 12], "#ffd8a8", 2.3, 0.68, ["#c8c0b8", 50, 260]),
  kl3: L0("kloppenheim_03", [-12, 10, 14], "#ffd8a0", 2.2, 0.66, ["#c8bcb0", 50, 260]),
  kl5: L0("kloppenheim_05", [10, 14, 10], "#ffe8c8", 2.4, 0.72, ["#c8c8c8", 50, 280]),
  kl6: L0("kloppenheim_06", [-14, 10, 12], "#ffd8a8", 2.2, 0.7, ["#c8c0b8", 50, 260]),
  kl7: L0("kloppenheim_07", [14, 8, 16], "#ffc890", 2.2, 0.65, ["#c8b8a8", 50, 260]),
  kf38: L0("kloofendal_38d_partly_cloudy", [-12, 20, 8], "#fff1dc", 3.0, 0.78, ["#d0d8e2", 70, 330]),
  kf48: L0("kloofendal_48d_partly_cloudy", [12, 22, 8], "#fff1dc", 3.0, 0.78, ["#d0d8e2", 70, 330]),
  drakens: L0("drakensberg_solitary_mountain", [10, 14, 10], "#fff0dc", 2.8, 0.75, ["#c4d2e0", 60, 300]),
  colinas: L0("hilly_terrain_01", [12, 20, 10], "#fff4e0", 2.9, 0.8, ["#c8d8e8", 70, 320]),
  rocha: L0("rocky_ridge", [-14, 16, 4], "#fff0d8", 2.9, 0.75, ["#c0d0e0", 60, 300]),
  tumulos: L0("scythian_tombs", [-12, 14, 10], "#ffecd0", 2.7, 0.75, ["#d0d4d8", 60, 300]),
  dourado: L0("autumn_field", [14, 9, 12], "#ffd090", 2.7, 0.7, ["#d8c098", 50, 260]),
  campo: L0("farm_field", [-10, 18, 6], "#fff0d8", 2.9, 0.8, ["#cad8e4", 70, 320]),
  aristea: L0("aristea_wreck", [12, 14, 10], "#ffecd0", 2.8, 0.78, ["#c8d4dc", 60, 320]),
  lama: L0("mud_road", [10, 16, 10], "#f0e8d8", 2.0, 0.8, ["#b8b8b0", 50, 260]),
  misto: L0("kloofendal_28d_misty", [8, 16, 10], "#e8ecf0", 1.3, 1.0, ["#b8c0c8", 16, 120]),
};
export const LUZES = Object.keys(LUZ);
export const ehNoite = (id: string) => !!LUZ[id.split("@")[1] ?? "dia"]?.noite;

// ---------------- os cenários ----------------
export type Cenario = { grupo: THREE.Group; ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; interior?: boolean; luzes?: [number, number, number, string, number, number][] };
const CACHE = new Map<string, Promise<Cenario>>();
export const cenario = (id: string) => { let p = CACHE.get(id); if (!p) { p = construir(id); CACHE.set(id, p); } return p; };
export const liberar = (id: string) => { const p = CACHE.get(id); CACHE.delete(id); p?.then((C) => C.grupo.traverse((o: any) => { if (o.isMesh) { o.geometry?.dispose?.(); } })); };
const construir = async (id: string): Promise<Cenario> => {
  const [tipoSem, nomeLuz = "dia"] = id.split("@"), [tipo, sem0 = "1"] = tipoSem.split("."), sem = +sem0, r = rnd(sem * 7 + tipo.length * 131);
  const lz = LUZ[nomeLuz]; if (!lz) throw new Error("luz " + id);
  const g = new THREE.Group(), C: Cenario = { grupo: g, ...lz }, chuva = nomeLuz === "tempestade" || nomeLuz === "cinza" || nomeLuz === "nublado";
  const chao = (k: number) => (chuva ? (k < 0.5 ? "lama" : "terra") : k < 0.3 ? "capim" : k < 0.55 ? "terraSeca" : k < 0.8 ? "capim" : "areia");
  const INT = (zf: number, lg: number, alt: number, tex: string, piso: string) => { C.interior = true; plano(g, -lg, lg, -14, zf, piso, 0, 0.35); const pm = mt(tex);
    for (const sx of [-1, 1]) bloco(g, 0.5, alt, 40, pm, sx * lg, 0, zf - 20, 2.6); bloco(g, lg * 2, alt, 0.5, pm, 0, 0, zf, 2.6); bloco(g, lg * 2 + 1, 0.4, 40, mt(tex === "reboco" ? "calcario" : tex), 0, alt, zf - 20); return pm; };
  switch (tipo) {
    // ===================== EXTERIORES =====================
    case "jerusalem": { // panorama da cidade santa vista do Monte das Oliveiras: muralha, casas, Domo da Rocha (com a cruz), Santo Sepulcro
      terreno(g, -300, 300, -40, 70, chao(r()), 3, sem, 0.1, 70, 6); const zc = 46 + r() * 20;
      await cidadeLonge(g, r, zc, 160 + r() * 60, { rocha: true, sepulcro: true, muro: true }, 3 + r() * 3); terreno(g, -400, 400, zc + 40, 600, "capim", 30 + r() * 30, sem + 2, 0.06, 30, zc + 120, "vale");
      await aridos(g, r, 36, -60, 60, -6, zc - 12, 7, 0.5, 0.25); for (let i = 0; i < 10; i++) oliveira(g, (r() < 0.5 ? -1 : 1) * (8 + r() * 30), 4 + r() * 20, 0.9 + r() * 0.4, r);
      break; }
    case "rua": { // rua estreita de Jerusalém: casas altas de pedra dos dois lados, arcos sobre a rua, toldos, jarros, a cidade continua ao fundo
      const L = 60, lr = 2.6 + r() * 1.6; plano(g, -30, 30, -20, L, r() < 0.5 ? "calcarioV" : "terraSeca", 0, 0.4);
      for (const sx of [-1, 1]) { let z = -10; while (z < L) { const w = 4 + r() * 4, h = 5 + r() * 6; casaPlana(g, sx * (lr + 3), z + w / 2, 6, w, h, r, sx * Math.PI / 2 * -1); z += w + 0.1; } }
      for (let i = 0; i < 2 + Math.floor(r() * 3); i++) { const z = 12 + i * (8 + r() * 8); arcada(g, 0, z, 1, lr * 2 + 0.6, 4.2 + r(), 0, "calcarioV", 0.8, false); }
      for (let i = 0; i < 10; i++) jarro(g, (r() < 0.5 ? -1 : 1) * (lr - 0.4), 2 + r() * 30, 0.5 + r() * 0.5, ["#a8623a", "#c88a5a", "#8a5a3a"][Math.floor(r() * 3)]);
      if (r() < 0.6) palmeira(g, (r() < 0.5 ? -1 : 1) * (lr + 0.5), 30 + r() * 10, 7 + r() * 3, r); domo(g, (r() - 0.5) * 6, 10, 70 + r() * 20, 6, r() < 0.5 ? OURO() : mt("chumbo"), 3, mt("calcario"));
      C.neblina = [lz.neblina![0], 40, 160]; break; }
    case "patio": { // pátio do palácio real: arcadas em volta, fonte no meio, ciprestes, piso de mármore e terracota
      plano(g, -30, 30, -20, 50, r() < 0.5 ? "piso" : "marmore", 0, 0.3); const zf = 18 + r() * 6, lg = 9 + r() * 4;
      arcada(g, 0, zf, Math.round(lg / 2.4) * 2, 2.4, 4.4, 0, "calcario"); for (const sx of [-1, 1]) arcada(g, sx * lg, zf - 10, 5, 2.4, 4.4, Math.PI / 2, "calcario");
      bloco(g, lg * 2 + 4, 4, 6, mt("calcario"), 0, 5.8, zf + 3); for (const sx of [-1, 1]) bloco(g, 6, 9, 24, mt("calcario"), sx * (lg + 3.5), 0, zf - 10);
      fonte(g, (r() - 0.5) * 3, zf - 7 - r() * 3); for (let i = 0; i < 6; i++) cipreste(g, (i % 2 ? -1 : 1) * (lg - 2), zf - 2 - Math.floor(i / 2) * 4, 5 + r() * 2);
      for (let i = 0; i < 6; i++) jarro(g, (r() - 0.5) * lg * 1.6, zf - 1.5 - r() * 3, 0.7, "#b8723a"); if (r() < 0.6) palmeira(g, -lg + 3, zf - 4, 7, r);
      domo(g, (r() - 0.5) * 8, 10, zf + 6, 3.2, r() < 0.5 ? mt("chumbo") : OURO(), 1.5, mt("calcario")); break; }
    case "campo": { // campos secos da Judeia: colinas, oliveiras, terraços de pedra, muretas
      terreno(g, -300, 300, -40, 360, chao(r()), 10 + r() * 14, sem, 0.1, 45, 12); await aridos(g, r, 90, -150, 150, -8, 220, 7, 0.4, 0.3);
      for (let i = 0; i < 6; i++) { const z = 14 + r() * 40, x = (r() - 0.5) * 80; if (Math.abs(x) < 10 && z < 24) continue; bloco(g, 6 + r() * 10, 0.7, 0.6, mt("calcarioV"), x, 0, z, 1); }
      if (r() < 0.5) for (let i = 0; i < 4; i++) casaPlana(g, -60 + r() * 120, 90 + r() * 60, 5, 5, 3.5, r, r());
      break; }
    case "deserto": { // deserto do Sinai/Neguev: dunas, rochas, céu enorme
      terreno(g, -400, 400, -40, 500, r() < 0.6 ? "areiaD" : "terraSeca", 10 + r() * 16, sem, 0.08, 40, 10); for (let i = 0; i < 18; i++) { const x = (r() - 0.5) * 200, z = 12 + r() * 160; if (Math.abs(x) < 10 && z < 24) continue; await nat(g, PEDRAS_A[Math.floor(r() * PEDRAS_A.length)], x, z, 0.8 + r() * 2.2, r() * 6, -0.3); }
      for (let i = 0; i < 3; i++) await nat(g, r() < 0.5 ? "namaqualand_cliff_01" : "namaqualand_cliff_02", (r() < 0.5 ? -1 : 1) * (40 + r() * 80), 80 + r() * 120, 3 + r() * 4, r() * 6, -1);
      for (let i = 0; i < 10; i++) await nat(g, "dry_branches_medium_01", (r() - 0.5) * 60, 8 + r() * 40, 1 + r(), r() * 6); break; }
    case "aldeia": { // aldeia da Palestina: casinhas de pedra de teto plano, poço, palmeiras, figueiras, muretas
      terreno(g, -260, 260, -40, 300, chao(r()), 8 + r() * 8, sem, 0.12, 16, 12);
      for (let i = 0; i < 14; i++) { const x = (r() - 0.5) * 50, z = 12 + r() * 40; if (Math.abs(x) < 7 && z < 22) continue; casaPlana(g, x, z, 3.5 + r() * 3, 3.5 + r() * 3, 2.6 + r() * 1.6, r, (r() - 0.5) * 0.6, "calcarioV"); }
      cil(g, 0.9, 0.9, 0.8, mt("calcarioV"), (r() < 0.5 ? -1 : 1) * (4 + r() * 3), 0, 10 + r() * 4, 14); for (let i = 0; i < 5; i++) palmeira(g, (r() - 0.5) * 60, 14 + r() * 40, 6 + r() * 4, r);
      await aridos(g, r, 30, -80, 80, -6, 120, 8, 0.35, 0.3); for (let i = 0; i < 8; i++) jarro(g, (r() - 0.5) * 20, 10 + r() * 10, 0.6, "#a8623a"); break; }
    case "ramla": { // Ramla: cidade da planície, a Torre Branca, casas, mesquita-igreja, pomares
      terreno(g, -300, 300, -40, 360, chao(r()), 6, sem, 0.1, 18, 12); const zc = 24 + r() * 14;
      for (let i = 0; i < 40; i++) { const x = (r() - 0.5) * 90, z = zc + r() * 50; if (Math.abs(x) < 8 && z < 24) continue; casaPlana(g, x, z, 4 + r() * 4, 4 + r() * 4, 3 + r() * 4, r, (r() - 0.5) * 0.4); }
      torreQ(g, (r() < 0.5 ? -1 : 1) * (8 + r() * 14), zc + 20, 5, 26, "calcario"); for (let i = 0; i < 3; i++) domo(g, (r() - 0.5) * 50, 5, zc + 10 + r() * 30, 3 + r() * 2, mt("calcario"), 1.5);
      await aridos(g, r, 40, -120, 120, -6, zc - 4, 7, 0.45, 0.25); for (let i = 0; i < 8; i++) palmeira(g, (r() - 0.5) * 80, zc - 6 + r() * 20, 6 + r() * 4, r); break; }
    case "ascalon": { // Ascalon: grandes muralhas em arco à beira-mar, torres, portão de Jerusalém; o mar à direita ou à esquerda
      const lado = r() < 0.5 ? -1 : 1, xm = lado * (11 + r() * 5); terreno(g, lado > 0 ? -300 : xm, lado > 0 ? xm : 300, -40, 200, r() < 0.5 ? "areia" : "capim", 3, sem, 0.12, 30, 10); mar(g, -400, 400, -60, 500, lz.mar, sem); espuma(g, lado > 0 ? xm : -200, lado > 0 ? 200 : xm, -20);
      const zm = 24 + r() * 12, xg = -lado * 7, xa0 = lado > 0 ? -140 : xm + 3, xb0 = lado > 0 ? xm - 3 : 140; muralha(g, xa0, zm, xg - 4.5, zm, 12, 3.2); muralha(g, xg + 4.5, zm, xb0, zm, 12, 3.2); for (let x = xa0; x <= xb0; x += 22) if (Math.abs(x - xg) > 8) torreQ(g, x, zm, 6, 17);
      muralha(g, lado > 0 ? xb0 : xa0, zm, (lado > 0 ? xb0 : xa0) + lado * 4, zm + 40, 12, 3.2); torreQ(g, lado > 0 ? xb0 : xa0, zm, 7, 19);
      await portao(g, xg, zm - 0.3, 12, 7, r() < 0.5); for (let i = 0; i < 16; i++) casaPlana(g, (lado > 0 ? -1 : 1) * r() * 60, zm + 10 + r() * 30, 5, 5, 8 + r() * 8, r);
      for (let i = 0; i < 3; i++) domo(g, (r() - 0.5) * 50, 12, zm + 18 + r() * 20, 3.5, mt("calcario"), 2); await aridos(g, r, 26, -80, 80, -6, zm - 6, 7, 0.2, 0.4); for (let i = 0; i < 5; i++) palmeira(g, (r() - 0.5) * 50, zm - 8 + r() * 6, 6 + r() * 4, r); break; }
    case "costa": { // estrada da costa: praia, dunas, rochas, o Mediterrâneo; um forte ou torre ao longe
      const lado = r() < 0.5 ? -1 : 1, zMar = 12 + r() * 10; terreno(g, -300, 300, -40, zMar + 1.5, r() < 0.5 ? "areia" : "areiaD", 6 + r() * 6, sem, 0.1, 14, 8, "lados");
      const ag = mar(g, -400, 400, zMar, 600, lz.mar, sem); ag.position.x += lado * 0; espuma(g, -300, 300, zMar + 1);
      for (let i = 0; i < 8; i++) await nat(g, ["coast_rocks_05", "coast_land_rocks_02", "coast_rocks_01"][Math.floor(r() * 3)], (r() - 0.5) * 120, zMar - 2 + r() * 6, 0.3 + r() * 0.5, r() * 6, -0.3);
      for (let i = 0; i < 20; i++) { const x = (r() - 0.5) * 140, z = -4 + r() * (zMar - 4); if (Math.abs(x) < 8 && z < 20) continue; await nat(g, ARBUSTOS[Math.floor(r() * 4)], x, z, 1 + r(), r() * 6); }
      if (r() < 0.6) { torreQ(g, lado * (40 + r() * 30), zMar + 40, 6, 14); } for (let i = 0; i < 4; i++) palmeira(g, (r() - 0.5) * 80, 4 + r() * 10, 6 + r() * 3, r); break; }
    case "gaza": { // Gaza: a fortaleza dos Templários (muralhas, torres, portão, estandartes Beauséant e cruz vermelha)
      terreno(g, -300, 300, -40, 300, r() < 0.5 ? "areia" : "terraSeca", 6, sem, 0.12, 14, 10); const zf = 22 + r() * 10;
      muralha(g, -34, zf, -5, zf, 11, 3); muralha(g, 5, zf, 34, zf, 11, 3); await portao(g, 0, zf - 0.3, 11, 8, r() < 0.4); for (const sx of [-1, 1]) torreQ(g, sx * 36, zf, 7, 16); for (const sx of [-1, 1]) muralha(g, sx * 36, zf, sx * 36, zf + 30, 11, 3);
      bloco(g, 12, 22, 12, mt("calcarioV"), (r() - 0.5) * 10, 0, zf + 16, 3); for (let i = 0; i < 4; i++) bandeira(g, -22 + i * 14 + (i > 1 ? 4 : -4), zf - 3, 6, i % 2 ? "templo" : "cruzV");
      await aridos(g, r, 26, -90, 90, -6, zf - 8, 8, 0.2, 0.4); for (let i = 0; i < 4; i++) palmeira(g, (r() - 0.5) * 60, zf - 10 + r() * 4, 7, r); break; }
    case "acampamento": { // acampamento de Saladino: pavilhões listrados, tendas, estandartes amarelos da águia, cavalos amarrados, fogueiras
      terreno(g, -300, 300, -40, 360, r() < 0.5 ? "areiaD" : "terraSeca", 8 + r() * 10, sem, 0.1, 16, 12);
      const CORES: [string, string][] = [["#e8c040", "#f4ecd8"], ["#2a6a4a", "#f0e6d0"], ["#b8282a", "#f0e6d0"], ["#1e3a6a", "#e8dcc0"], ["#e8dcc0", "#8a5a2a"], ["#c88a2a", "#3a2a1a"]];
      for (let i = 0; i < 22; i++) { const x = (r() - 0.5) * 90, z = 14 + r() * 60; if (Math.abs(x) < 8 && z < 22) continue; const c = CORES[Math.floor(r() * CORES.length)]; if (r() < 0.5) pavilhao(g, x, z, 2.2 + r() * 2.2, 2.2 + r(), c[0], c[1]); else tendaS(g, x, z, r() * 3, c[1]); }
      pavilhao(g, (r() - 0.5) * 16, 30 + r() * 10, 5.5, 3.6, "#e8c040", "#f4ecd8", "#e8c040"); for (let i = 0; i < 6; i++) bandeira(g, (r() - 0.5) * 60, 12 + r() * 30, 7, "aguia", "#e8c040", 1.2);
      for (let i = 0; i < 5; i++) fogueira(g, (r() - 0.5) * 40, 12 + r() * 20, C, 10); await aridos(g, r, 24, -120, 120, -6, 120, 9, 0.15, 0.5); break; }
    case "cairo": { // Cairo: terraço do palácio, palmeiras, o Nilo e as pirâmides de Gizé no horizonte
      plano(g, -20, 20, -20, 14, "piso", 0, 0.3); bloco(g, 40, 1.1, 0.5, mt("calcario"), 0, 0, 14, 1.5); terreno(g, -400, 400, 14, 500, "areiaD", 8, sem, 0.08, 70, 14);
      mar(g, -400, 400, 60, 120, "#3a6a6a", sem, -0.3, 0.05); for (let i = 0; i < 3; i++) { const p = new THREE.Mesh(new THREE.ConeGeometry(40 - i * 12, 46 - i * 14, 4), mt("areia")); p.rotation.y = Math.PI / 4 + r() * 0.2; p.position.copy(V(-80 + i * 55 + r() * 20, 23 - i * 7, 260 + i * 30)); g.add(p); }
      for (let i = 0; i < 14; i++) palmeira(g, (r() - 0.5) * 120, 20 + r() * 40, 7 + r() * 5, r); 
      for (let i = 0; i < 6; i++) casaPlana(g, (r() - 0.5) * 120, 30 + r() * 30, 6, 6, 5, r); domo(g, (r() - 0.5) * 60, 4, 40 + r() * 10, 5, mt("calcario"), 3); bloco(g, 2.2, 28, 2.2, mt("calcario"), (r() - 0.5) * 60, 0, 45, 2); break; }
    case "montgisard": { // campo de Montgisard: colinas onduladas de capim seco, um tell (morro), aldeia pequena ao longe
      terreno(g, -360, 360, -40, 420, r() < 0.65 ? "capim" : "capimVerde", 10 + r() * 10, sem, 0.1, 40, 18); const tell = new THREE.Mesh(new THREE.SphereGeometry(40, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), mt("capim", 6)); tell.scale.y = 0.35; tell.position.copy(V((r() - 0.5) * 120, -2, 140 + r() * 60)); g.add(tell);
      for (let i = 0; i < 8; i++) casaPlana(g, tell.position.x + (r() - 0.5) * 30, -tell.position.z + (r() - 0.5) * 20, 3.5, 3.5, 3, r); await aridos(g, r, 50, -180, 180, 20, 260, 26, 0.3, 0.35);
      for (let i = 0; i < 8; i++) await nat(g, PEDRAS_A[Math.floor(r() * PEDRAS_A.length)], -40 + r() * 80, 6 + r() * 30, 0.4 + r() * 0.8, r() * 6, -0.1); break; }
    case "vale": { // Marj Ayyun: vale verde entre montanhas do Líbano, rio, choupos
      terreno(g, -360, 360, -40, 420, "capimVerde", 34 + r() * 26, sem, 0.08, 34, 30, "lados"); mar(g, -400, 400, 30 + r() * 10, 38 + r() * 10, "#4a6a7a", sem, -0.2, 0.04);
      for (let i = 0; i < 30; i++) { const x = (r() - 0.5) * 220, z = 20 + r() * 120; if (Math.abs(x) < 12 && z < 26) continue; if (r() < 0.5) cipreste(g, x, z, 6 + r() * 5); else await nat(g, ARVORES[Math.floor(r() * 4)], x, z, 1 + r() * 0.6, r() * 6); }
      await aridos(g, r, 26, -100, 100, -6, 40, 8, 0.2, 0.4); break; }
    case "hattin": { // os Cornos de Hattin: dois morros vulcânicos, capim seco queimado, fumaça, o Mar da Galileia lá embaixo
      terreno(g, -360, 360, -40, 420, r() < 0.5 ? "capim" : "terraSeca", 10, sem, 0.1, 22, 16); for (const sx of [-1, 1]) { const m = new THREE.Mesh(new THREE.SphereGeometry(40, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), mt("terraSeca", 8)); m.scale.set(1, 0.7 + r() * 0.25, 0.8); m.position.copy(V(sx * (34 + r() * 16), -4, 150 + r() * 40)); g.add(m); }
      mar(g, -400, 400, 300, 600, "#5a7a8a", sem, 8, 0.03); await aridos(g, r, 40, -160, 160, -6, 200, 9, 0.05, 0.5); break; }
    case "muralhaTopo": { // em cima da muralha (Ascalon / Jerusalém): passarela, ameias na frente, a paisagem lá embaixo
      plano(g, -40, 40, -20, 8, "calcarioV", 0, 0.4); for (let i = 0; i < 26; i++) caixa(g, 0.9, 1.25, 0.6, mt("calcarioV"), -26 + i * 2.1, 0.9, 7.6); caixa(g, 56, 0.9, 0.6, mt("calcarioV"), 0, 0, 7.6);
      torreQ(g, (r() < 0.5 ? -1 : 1) * (9 + r() * 4), 4, 5, 6); const fora = new THREE.Group(); fora.position.y = -12; g.add(fora);
      terreno(fora, -400, 400, 9, 500, r() < 0.5 ? "capim" : "areiaD", 10 + r() * 10, sem, 0.08, 12, 40); if (r() < 0.5) { mar(fora, -400, 400, 60, 500, lz.mar, sem, 0.3); }
      await aridos(fora, r, 40, -140, 140, 14, 220, 0, 0.35, 0.3); if (r() < 0.5) for (let i = 0; i < 6; i++) pavilhao(fora, -60 + r() * 120, 120 + r() * 60, 3, 2.4, "#e8c040", "#f4ecd8");
      break; }
    case "estrada": { // estrada de terra entre colinas (marcha do exército, viagens, a retirada)
      terreno(g, -300, 300, -40, 360, chao(r()), 10 + r() * 12, sem, 0.1, 30, 10); plano(g, -60, 60, 8, 11.5, chuva ? "lama" : "terraSeca", 0.03, 0.3);
      await aridos(g, r, 60, -150, 150, -6, 200, 8, 0.3, 0.35); break; }
    // ===================== INTERIORES =====================
    case "salao": { // salão do trono na Torre de Davi: arcos ogivais, colunas, estandartes de Jerusalém, tapetes, braseiros
      const zf = 15 + r() * 4, lg = 6 + r() * 2, alt = 7; INT(zf, lg, alt, "calcario", r() < 0.5 ? "piso" : "marmore");
      for (const sx of [-1, 1]) arcada(g, sx * (lg - 1.6), zf - 10, 4, 3, 5, Math.PI / 2, "calcario", 0.5);
      tapeteChao(g, 0, zf - 7, 2.4, 10); for (const sx of [-1, 1]) { tapecaria(g, sx * 2.4, 3.6, zf - 0.27, "jerusalem", undefined, 1.2); braseiro(g, sx * 3.0, zf - 5 - r() * 2, C, 12); }
      for (let i = 0; i < 3; i++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 2.0), new THREE.MeshBasicMaterial({ color: "#fff2d0" })); j.position.copy(V((i - 1) * 4.2 + (i === 1 ? 0 : 0), 5.4, zf - 0.27)); j.rotation.y = Math.PI; if (i !== 1) g.add(j); }
      Object.assign(C, { sol: [-6, 10, 30], corSol: "#ffe6c0", forca: 0.9, amb: 0.3, neblina: ["#1a1008", 16, 46] }); break; }
    case "estudo": { // biblioteca de Guilherme de Tiro: estantes, mesa com manuscritos, velas, janela com luz
      const zf = 10.5, lg = 4.5 + r() * 1.5; INT(zf, lg, 5, r() < 0.5 ? "calcario" : "reboco", "tabua");
      for (let i = 0; i < 3; i++) { const bx = -lg + 1.5 + i * 1.6; await nat(g, "wooden_bookshelf_worn", bx, zf - 0.6, 1.3, Math.PI); for (let k = 0; k < 4; k++) for (let b = 0; b < 7; b++) if (r() < 0.8) caixa(g, 0.1, 0.26 + r() * 0.1, 0.26, cor(["#6a1a1a", "#3a2a1a", "#2a3a5a", "#5a4a2a", "#7a5a2a"][Math.floor(r() * 5)]), bx - 0.5 + b * 0.14, 0.42 + k * 0.48, zf - 0.6); } await nat(g, r() < 0.5 ? "WoodenTable_01" : "WoodenTable_02", 0, 7.3, 1.1, 0);
      const jx = lg - 1.6; const j = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.7), new THREE.MeshBasicMaterial({ color: "#fff6dc" })); j.position.copy(V(jx, 2.6, zf - 0.27)); j.rotation.y = Math.PI; g.add(j); (C.luzes ??= []).push([jx, 2.6, zf - 1.5, "#fff0d0", 10, 9]);
      for (let i = 0; i < 3; i++) vela3(g, -0.9 + r() * 0.4 + i * 0.7, 0.8, 7.5 + (r() - 0.5) * 0.2, C, 2); tapeteChao(g, 0, 6.5, 3, 3);
      Object.assign(C, { sol: [8, 8, 20], corSol: "#ffeccc", forca: 0.8, amb: 0.3, neblina: ["#1a120a", 12, 30] }); break; }
    case "quarto": { // quarto do rei doente: cama gótica, cortinas, velas, cômoda, luz baixa
      const zf = 9.5, lg = 4.5 + r() * 1.5; INT(zf, lg, 5, r() < 0.5 ? "calcario" : "reboco", r() < 0.5 ? "tabua" : "piso");
      await nat(g, "GothicBed_01", 0, 7.6, 1.25, Math.PI / 2 * (r() < 0.5 ? 1 : -1)); await nat(g, r() < 0.5 ? "GothicCabinet_01" : "GothicCommode_01", (r() < 0.5 ? -1 : 1) * (lg - 0.8), zf - 1.2, 1.1, Math.PI);
      for (const sx of [-1, 1]) { const c0 = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 4.2), cor(r() < 0.5 ? "#6a1a1a" : "#2a3a6a", { side: THREE.DoubleSide })); c0.position.copy(V(sx * 2.4, 2.4, zf - 0.3)); g.add(c0); }
      tapecaria(g, 0, 3.6, zf - 0.27, "jerusalem", undefined, 1.0); for (let i = 0; i < 5; i++) vela3(g, (r() - 0.5) * lg * 1.4, r() < 0.5 ? 0.9 : 1.1, zf - 1 - r() * 3, C, 2.6); tapeteChao(g, 0, zf - 4, 3, 2.4);
      Object.assign(C, { sol: [-6, 8, 20], corSol: "#ffe0b8", forca: 0.5, amb: 0.2, neblina: ["#140c06", 10, 26] }); break; }
    case "sepulcro": { // Igreja do Santo Sepulcro por dentro: rotunda de colunas, cúpula com óculo (feixe de luz), altar dourado, velas, mosaicos
      const zf = 16 + r() * 4, lg = 7 + r() * 2; INT(zf, lg, 10, "calcarioV", "marmore");
      for (let i = 0; i < 9; i++) { const a = Math.PI * (0.08 + 0.84 * (i / 8)), x = Math.cos(a) * (lg - 1.2), z = zf - 1.6 - Math.sin(a) * 3.2; if (Math.abs(x) < 2.2) continue; cil(g, 0.4, 0.4, 7, mt("marmore"), x, 0, z, 14); caixa(g, 1.0, 0.4, 1.0, mt("calcario"), x, 7, z); }
      const ab = new THREE.Mesh(new THREE.PlaneGeometry(lg * 2, 4), mt("ouroM")); ab.position.copy(V(0, 8, zf - 0.28)); ab.rotation.y = Math.PI; g.add(ab);
      arcada(g, 0, zf - 0.6, 3, (lg * 2 - 1) / 3, 6.5, 0, "calcarioV", 0.5, false); bloco(g, 3.2, 1.1, 1.3, mt("marmore"), 0, 0, zf - 2.5, 1); caixa(g, 3.4, 0.08, 1.5, cor("#e8dcc0"), 0, 1.1, zf - 2.5); cruzTopo(g, 0, 1.18, zf - 2.5, 1.2);
      for (const sx of [-1, 1]) candelabro(g, sx * 2.2, zf - 2.4, C, 1.8); for (let i = 0; i < 10; i++) vela3(g, (r() - 0.5) * lg * 1.6, 0, zf - 4 - r() * 8, C, 1.4);
      for (const sx of [-1, 1]) tapecaria(g, sx * 4.4, 4, zf - 0.27, "jerusalem", undefined, 1.3); (C.luzes ??= []).push([0, 9, zf - 6, "#fff2d0", 30, 16]);
      Object.assign(C, { sol: [-2, 14, 30], corSol: "#fff0d0", forca: 1.0, amb: 0.25, neblina: ["#1a140e", 18, 50] }); break; }
    case "conselho": { // sala do conselho: mesa comprida, cadeiras, mapa, estandartes, janelas ogivais
      const zf = 13.5, lg = 5.5 + r() * 2; INT(zf, lg, 6, r() < 0.5 ? "calcario" : "calcarioV", r() < 0.5 ? "piso" : "tabua");
      await nat(g, "dining_table", 0, zf - 5, 1.6, 0); for (let i = 0; i < 4; i++) for (const sx of [-1, 1]) await nat(g, "WoodenChair_01", sx * 1.2, zf - 6.6 + i * 1.1, 1, sx * Math.PI / 2);
      const mp = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.6), mt("areia")); mp.rotation.x = -Math.PI / 2; mp.position.copy(V(0, 1.27, zf - 5)); g.add(mp);
      for (let i = 0; i < 3; i++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 2.2), new THREE.MeshBasicMaterial({ color: "#fff2d4" })); j.position.copy(V((i - 1) * 3.2, 3.6, zf - 0.27)); j.rotation.y = Math.PI; g.add(j); }
      for (const sx of [-1, 1]) { tapecaria(g, sx * (lg - 0.3), 3.4, zf - 4, sx < 0 ? "jerusalem" : "cruzV", undefined, 1, sx * Math.PI / 2); braseiro(g, sx * (lg - 1.2), zf - 2, C, 8); }
      Object.assign(C, { sol: [4, 10, 30], corSol: "#ffecc8", forca: 1.0, amb: 0.3, neblina: ["#1a120a", 14, 40] }); break; }
    case "tenda": { // dentro do pavilhão de Saladino: panos listrados, tapetes, almofadas, lanternas, braseiro
      C.interior = true; const zf = 8, cc = [["#e8c040", "#f4ecd8"], ["#2a6a4a", "#f0e6d0"], ["#b8282a", "#f0e6d0"]][Math.floor(r() * 3)];
      plano(g, -12, 12, -10, zf + 2, "areiaD", 0, 0.3); const par = new THREE.Mesh(new THREE.CylinderGeometry(zf, zf, 5, 40, 1, true, Math.PI * 0.55, Math.PI * 0.9), listra(cc[0], cc[1], 30)); par.position.copy(V(0, 2.5, 0)); par.rotation.y = 0; g.add(par);
      const t = new THREE.Mesh(new THREE.ConeGeometry(zf * 1.05, 4, 40, 1, true), listra(cc[0], cc[1], 30)); t.position.copy(V(0, 7, 0)); g.add(t);
      tapeteChao(g, 0, zf - 3, 6, 4); tapeteChao(g, -1.5, zf - 5.5, 3, 2.2, 0.015); for (let i = 0; i < 7; i++) almofada(g, -2.8 + i * 0.95, zf - 1.5 + Math.abs(i - 3) * 0.12, ["#c8a040", "#8a2a2a", "#2a4a6a", "#e8dcc0"][i % 4]);
      cil(g, 0.08, 0.08, 7, cor("#6a4a2a"), (r() < 0.5 ? -1 : 1) * 3.2, 0, zf - 1.2, 6); braseiro(g, (r() < 0.5 ? -1 : 1) * 2.2, zf - 4, C, 10); for (let i = 0; i < 3; i++) jarro(g, 2.6 + i * 0.4, zf - 1.8, 0.45, "#c9a24a");
      for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffcc70" })); l.position.copy(V(-2 + i * 2, 3.2, zf - 2)); g.add(l); (C.luzes ??= []).push([-2 + i * 2, 3.2, zf - 2, "#ffc070", 5, 7]); }
      Object.assign(C, { sol: [6, 12, 10], corSol: "#ffe0b0", forca: 0.6, amb: 0.35, neblina: ["#2a1a0a", 10, 30] }); break; }
    case "capela": { // capela do palácio / sepultura: abóbada, túmulo de pedra, velas, luz da janela
      const zf = 11 + r() * 3, lg = 4.5 + r() * 1.5; INT(zf, lg, 7, "calcarioV", "marmore");
      for (const sx of [-1, 1]) { arcada(g, sx * (lg - 0.4), zf - 5, 3, 2.6, 4.2, Math.PI / 2, "calcarioV", 0.4); tapecaria(g, sx * 2.4, 3.6, zf - 0.27, sx < 0 ? "jerusalem" : "cruzV", undefined, 1); } bloco(g, 2.6, 1.0, 1.2, mt("marmore"), 0, 0, zf - 3.5, 1); caixa(g, 2.7, 0.15, 1.3, mt("calcario"), 0, 1.0, zf - 3.5); cruzTopo(g, 0, 0, zf - 0.6, 1.6, mt("calcarioV"));
      const j = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 2.6), new THREE.MeshBasicMaterial({ color: "#fff2d0" })); j.position.copy(V(0, 4.4, zf - 0.27)); j.rotation.y = Math.PI; g.add(j);
      for (let i = 0; i < 8; i++) vela3(g, (r() - 0.5) * lg * 1.5, 0, zf - 2 - r() * 6, C, 1.6); for (const sx of [-1, 1]) candelabro(g, sx * 1.8, zf - 3.4, C, 1.4);
      Object.assign(C, { sol: [-2, 12, 30], corSol: "#fff0d0", forca: 0.9, amb: 0.22, neblina: ["#140e0a", 12, 36] }); (C.luzes ??= []).push([0, 5, zf - 3, "#fff0d0", 14, 12]); break; }
    default: throw new Error("cenário " + id);
  }
  g.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return C;
};
void sombraTodos; void madeira;
