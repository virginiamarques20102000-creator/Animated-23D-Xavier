// Cenários 3D de Roma e da Itália no fim do século IX para "The Cadaver Synod". Tudo montado por código: basílicas paleocristãs
// (colunatas, arcos redondos, abside de mosaico dourado, tesouras de madeira), ruínas da Roma antiga, casas de tijolo e telha,
// campanários, muralha Aureliana, o Tibre, cemitério, cripta, prisão, fortaleza de Spoleto, passo dos Alpes, Plisca (Bulgária).
// Peças extras do Poly Haven (CC0): portões, cais de madeira, castiçais, lanternas, móveis góticos, rochas, árvores.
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
  else if (tipo === "papal") { c.fillStyle = "#a81e22"; c.fillRect(0, 0, 128, 192); c.strokeStyle = "#e8c040"; c.lineWidth = 11; for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(64 - sd * 36, 40); c.lineTo(64 + sd * 30, 150); c.stroke(); c.beginPath(); c.arc(64 - sd * 38, 34, 12, 0, 7); c.stroke(); } }
  else if (tipo === "spoleto") { c.fillStyle = "#e8c040"; c.fillRect(0, 0, 64, 192); c.fillStyle = "#a81e22"; c.fillRect(64, 0, 64, 192); c.fillStyle = "#141414"; c.beginPath(); c.arc(64, 86, 20, 0, 7); c.fill(); }
  else if (tipo === "franco") { c.fillStyle = "#1e3a7a"; c.fillRect(0, 0, 128, 192); c.fillStyle = "#e8c040"; c.beginPath(); c.moveTo(64, 40); c.lineTo(16, 62); c.lineTo(38, 84); c.lineTo(54, 124); c.lineTo(64, 112); c.lineTo(74, 124); c.lineTo(90, 84); c.lineTo(112, 62); c.closePath(); c.fill(); c.beginPath(); c.arc(64, 36, 9, 0, 7); c.fill(); }
  else if (tipo === "arminho") { c.fillStyle = "#f4efe2"; c.fillRect(0, 0, 128, 192); c.fillStyle = "#141414"; for (let y = 20; y < 192; y += 34) for (let x = (y / 34) % 2 ? 16 : 36; x < 128; x += 40) { c.beginPath(); c.moveTo(x, y); c.lineTo(x - 5, y + 14); c.lineTo(x + 5, y + 14); c.fill(); c.fillRect(x - 6, y - 2, 12, 3); } }
  else if (tipo === "leoes") { c.fillStyle = "#a81e22"; c.fillRect(0, 0, 128, 192); c.fillStyle = "#e8c040"; for (const y of [36, 92, 148]) { c.beginPath(); c.ellipse(64, y, 30, 11, 0, 0, 7); c.fill(); c.beginPath(); c.arc(96, y - 8, 9, 0, 7); c.fill(); c.fillRect(36, y + 6, 6, 14); c.fillRect(80, y + 6, 6, 14); c.fillRect(28, y - 18, 4, 18); } }
  else if (tipo === "lirio") { c.fillStyle = "#1e3a8a"; c.fillRect(0, 0, 128, 192); c.fillStyle = "#e8c040"; for (const [x, y] of [[32, 40], [96, 40], [64, 96], [32, 152], [96, 152]]) { c.beginPath(); c.ellipse(x, y, 5, 16, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(x - 10, y + 2, 4, 11, -0.6, 0, 7); c.fill(); c.beginPath(); c.ellipse(x + 10, y + 2, 4, 11, 0.6, 0, 7); c.fill(); c.fillRect(x - 13, y + 6, 26, 4); } }
  else if (tipo === "bulgaro") { c.fillStyle = "#f4efe2"; c.fillRect(0, 0, 128, 64); c.fillStyle = "#2a6a3a"; c.fillRect(0, 64, 128, 64); c.fillStyle = "#b01e1e"; c.fillRect(0, 128, 128, 64); }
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


// =====================================================================================================================
// ---------------- Roma, fim do século IX ----------------
// =====================================================================================================================
Object.assign(TEX, {
  tijolo: () => pinta("tijolo", 256, 256, (c, r) => { c.fillStyle = "#b8a890"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 10) { const off = (y / 10) % 2 ? 22 : 0; for (let x = -44; x < 256; x += 44) { const t = 120 + r() * 50; c.fillStyle = `rgb(${t + 40},${t - 20},${t - 50})`; c.fillRect(x + off + 1, y + 1, 41, 7); } }
    ruido(c, r, 256, 256, 2200, ["rgba(0,0,0,0.12)", "rgba(255,240,220,0.08)", "rgba(80,90,60,0.15)", "rgba(60,40,30,0.15)"], 3); for (let i = 0; i < 5; i++) { c.fillStyle = "rgba(220,210,190,0.25)"; c.fillRect(r() * 256, r() * 256, 30 + r() * 60, 18 + r() * 40); } }),
  telha: () => pinta("telha", 256, 256, (c, r) => { c.fillStyle = "#8a4a2a"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 16) for (let x = 0; x < 256; x += 16) { const t = 140 + r() * 50; c.fillStyle = `rgb(${t + 30},${t - 40},${t - 80})`; c.beginPath(); c.ellipse(x + 8 + ((y / 16) % 2) * 8, y + 9, 7, 9, 0, 0, 7); c.fill(); c.fillStyle = "rgba(40,20,10,0.35)"; c.fillRect(x, y + 14, 16, 2); }
    ruido(c, r, 256, 256, 1500, ["rgba(0,0,0,0.15)", "rgba(90,100,60,0.2)", "rgba(255,230,200,0.08)"], 3); }),
  travertino: () => pinta("travertino", 256, 256, (c, r) => { c.fillStyle = "#c8b898"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 48) { const off = (y / 48) % 2 ? 40 : 0; for (let x = -80; x < 256; x += 80) { const t = 180 + r() * 30; c.fillStyle = `rgb(${t},${t - 10},${t - 34})`; c.fillRect(x + off + 2, y + 2, 76, 44); } }
    ruido(c, r, 256, 256, 3000, ["rgba(0,0,0,0.12)", "rgba(110,90,60,0.18)", "rgba(255,255,240,0.08)", "rgba(60,60,50,0.2)"], 2); for (let i = 0; i < 12; i++) { c.fillStyle = "rgba(40,36,30,0.18)"; c.fillRect(r() * 256, r() * 256, 2, 20 + r() * 50); } }),
  afresco: () => pinta("afresco", 256, 256, (c, r) => { c.fillStyle = "#d8c8a8"; c.fillRect(0, 0, 256, 256); c.fillStyle = "#7a2a1e"; c.fillRect(0, 196, 256, 60); c.fillStyle = "#c08a3a"; c.fillRect(0, 188, 256, 8); c.fillRect(0, 20, 256, 6);
    for (let k = 0; k < 2; k++) { const x = 40 + k * 128; c.fillStyle = "#3a4a6a"; c.beginPath(); c.ellipse(x, 70, 13, 15, 0, 0, 7); c.fill(); c.fillStyle = "#e8c070"; c.beginPath(); c.arc(x, 70, 20, 0, 7); c.globalAlpha = 0.35; c.fill(); c.globalAlpha = 1; c.fillStyle = ["#6a2a2a", "#2a4a5a"][k]; c.beginPath(); c.moveTo(x - 22, 180); c.lineTo(x - 14, 86); c.lineTo(x + 14, 86); c.lineTo(x + 22, 180); c.fill(); c.fillStyle = "#e8dcc0"; c.fillRect(x - 3, 90, 6, 80); }
    ruido(c, r, 256, 256, 2600, ["rgba(120,100,70,0.2)", "rgba(255,250,235,0.18)", "rgba(80,60,40,0.12)"], 5); for (let i = 0; i < 10; i++) { c.fillStyle = "rgba(230,220,200,0.6)"; c.beginPath(); c.ellipse(r() * 256, r() * 256, 6 + r() * 18, 4 + r() * 10, r(), 0, 7); c.fill(); } }),
  cosmati: () => pinta("cosmati", 256, 256, (c, r) => { c.fillStyle = "#b4aa98"; c.fillRect(0, 0, 256, 256); c.strokeStyle = "rgba(60,50,40,0.6)"; c.lineWidth = 2; c.strokeRect(4, 4, 248, 248);
    c.fillStyle = "#6a1a22"; c.beginPath(); c.arc(128, 128, 70, 0, 7); c.fill(); c.fillStyle = "#b4aa98"; c.beginPath(); c.arc(128, 128, 56, 0, 7); c.fill(); c.fillStyle = "#2a4a3a"; c.beginPath(); c.arc(128, 128, 40, 0, 7); c.fill();
    for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.283; c.fillStyle = i % 2 ? "#c9a24a" : "#1a1a1a"; c.beginPath(); c.moveTo(128 + Math.cos(a) * 56, 128 + Math.sin(a) * 56); c.lineTo(128 + Math.cos(a + 0.2) * 70, 128 + Math.sin(a + 0.2) * 70); c.lineTo(128 + Math.cos(a - 0.2) * 70, 128 + Math.sin(a - 0.2) * 70); c.fill(); }
    for (const [x, y] of [[0, 0], [256, 0], [0, 256], [256, 256]]) { c.fillStyle = "#6a1a22"; c.beginPath(); c.arc(x, y, 34, 0, 7); c.fill(); } ruido(c, r, 256, 256, 1500, ["rgba(0,0,0,0.1)", "rgba(255,255,255,0.1)"], 2); }),
  absMosaico: () => pinta("absMosaico", 512, 256, (c, r) => { for (let y = 0; y < 256; y += 4) for (let x = 0; x < 512; x += 4) { const t = 170 + r() * 80; c.fillStyle = `rgb(${t},${t * 0.76 | 0},${t * 0.28 | 0})`; c.fillRect(x, y, 4, 4); }
    c.fillStyle = "#1e3a6a"; c.fillRect(0, 196, 512, 60); c.fillStyle = "#3a6a4a"; c.fillRect(0, 224, 512, 32); for (let i = 0; i < 12; i++) { c.fillStyle = "#f4efe2"; c.beginPath(); c.ellipse(24 + i * 42, 214, 12, 7, 0, 0, 7); c.fill(); }
    c.fillStyle = "#f4efe2"; c.beginPath(); c.arc(256, 70, 32, 0, 7); c.globalAlpha = 0.5; c.fill(); c.globalAlpha = 1; c.fillStyle = "#4a2a1a"; c.beginPath(); c.ellipse(256, 70, 15, 19, 0, 0, 7); c.fill(); c.fillStyle = "#7a1a2a"; c.beginPath(); c.moveTo(220, 190); c.lineTo(236, 92); c.lineTo(276, 92); c.lineTo(292, 190); c.fill(); c.fillStyle = "#f4efe2"; c.fillRect(252, 96, 8, 90);
    for (const sx of [-1, 1]) { const x = 256 + sx * 130; c.fillStyle = "#e8dcc0"; c.beginPath(); c.moveTo(x - 18, 190); c.lineTo(x - 10, 100); c.lineTo(x + 10, 100); c.lineTo(x + 18, 190); c.fill(); c.fillStyle = "#4a3020"; c.beginPath(); c.ellipse(x, 84, 11, 14, 0, 0, 7); c.fill(); }
    c.fillStyle = "#1e3a6a"; for (let i = 0; i < 6; i++) { c.beginPath(); c.arc(60 + i * 80, 24, 6, 0, 7); c.fill(); } }),
  terraCova: () => pinta("terraCova", 256, 256, (c, r) => { c.fillStyle = "#3a2e22"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 4000, ["#4a3a2a", "#2a2018", "#5a4a36", "#30281e", "#6a5a44"], 4); }),
  palhaChao: () => pinta("palhaChao", 256, 256, (c, r) => { c.fillStyle = "#5a4a2e"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 1800; i++) { const x = r() * 256, y = r() * 256, a = r() * 6.28, l = 6 + r() * 14, t = 110 + r() * 70; c.strokeStyle = `rgba(${t},${t - 20},${t - 70},0.7)`; c.lineWidth = 1; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); } }),
  basalto: () => pinta("basalto", 256, 256, (c, r) => { c.fillStyle = "#2e2c2a"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 60; i++) { const x = r() * 256, y = r() * 256, rr = 14 + r() * 12, t = 70 + r() * 40; c.fillStyle = `rgb(${t},${t - 2},${t - 6})`; c.beginPath(); for (let k = 0; k < 6; k++) { const a = (k / 6) * 6.28 + r() * 0.4; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.fill(); }
    ruido(c, r, 256, 256, 1200, ["rgba(90,110,60,0.25)", "rgba(0,0,0,0.2)"], 3); }),
  pedraEsc: () => pinta("pedraEsc", 256, 256, (c, r) => { c.fillStyle = "#2a2724"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 36) { const off = (y / 36) % 2 ? 30 : 0; for (let x = -60; x < 256; x += 60) { const t = 60 + r() * 34; c.fillStyle = `rgb(${t},${t - 4},${t - 10})`; c.fillRect(x + off + 3, y + 3, 54, 30); } }
    ruido(c, r, 256, 256, 2400, ["rgba(0,0,0,0.25)", "rgba(60,80,50,0.25)", "rgba(255,255,255,0.04)", "rgba(40,30,20,0.3)"], 3); }),
  madeiraV: () => pinta("madeiraV", 256, 256, (c, r) => { for (let i = 0; i < 8; i++) { const t = 50 + r() * 26; c.fillStyle = `rgb(${t + 24},${t + 8},${t - 8})`; c.fillRect(0, i * 32, 256, 32); c.fillStyle = "rgba(0,0,0,0.5)"; c.fillRect(0, i * 32, 256, 2); for (let k = 0; k < 10; k++) { c.fillStyle = `rgba(20,10,4,${0.1 + r() * 0.15})`; c.fillRect(r() * 256, i * 32 + 4 + r() * 24, 30 + r() * 80, 1.5); } } }),
});
/** arco redondo (romano) como furo */
const furoRedondo = (x: number, y: number, w: number, h: number) => { const p = new THREE.Path(), yS = y + h - w / 2; p.moveTo(x - w / 2, y); p.lineTo(x - w / 2, yS); p.absarc(x, yS, w / 2, Math.PI, 0, true); p.lineTo(x + w / 2, y); p.lineTo(x - w / 2, y); return p; };
/** arcada de arcos redondos sobre colunas de mármore (nave paleocristã), parede alta por cima (clerestório) com janelas */
const arcadaR = (g: THREE.Object3D, x: number, z: number, n: number, vao: number, h: number, ry = 0, tex = "tijolo", esp = 0.6, colunas = true, alto = 1.6, janelas = 0) => {
  const W = n * vao, H = h + alto, sh = new THREE.Shape(); sh.moveTo(-W / 2, 0); sh.lineTo(W / 2, 0); sh.lineTo(W / 2, H); sh.lineTo(-W / 2, H); sh.lineTo(-W / 2, 0);
  for (let i = 0; i < n; i++) sh.holes.push(furoRedondo(-W / 2 + vao * (i + 0.5), 0, vao * (colunas ? 0.88 : 0.76), h));
  if (janelas) for (let i = 0; i < n; i++) sh.holes.push(furoRedondo(-W / 2 + vao * (i + 0.5), h + 1.2, 0.9, janelas));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: esp, bevelEnabled: false }); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 2.5, uv.getY(i) / 2.5);
  const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.y = ry; g.add(grp); const m = new THREE.Mesh(geo, mt(tex)); m.position.z = -esp / 2; grp.add(m);
  if (colunas) for (let i = 1; i < n; i++) { const cx = -W / 2 + vao * i, hc = h - vao * 0.38; const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, hc, 14), mt("marmore")); c0.position.set(cx, hc / 2, 0); grp.add(c0);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.26, 0.4, 10), mt("travertino")); cap.position.set(cx, hc - 0.05, 0); grp.add(cap); const bs = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.3, 0.62), mt("travertino")); bs.position.set(cx, 0.15, 0); grp.add(bs); }
  if (janelas) for (let i = 0; i < n; i++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.9, janelas), new THREE.MeshBasicMaterial({ color: "#fff0d0" })); j.position.set(-W / 2 + vao * (i + 0.5), h + 1.2 + janelas / 2, -esp / 2 - 0.02); grp.add(j); }
  return grp; };
/** abside: meio cilindro com mosaico dourado e meia cúpula */
const abside = (g: THREE.Object3D, x: number, z: number, raio: number, h: number) => {
  const m = new THREE.MeshStandardMaterial({ map: TEX.absMosaico(), side: THREE.DoubleSide, roughness: 0.35, metalness: 0.55 });
  const par = new THREE.Mesh(new THREE.CylinderGeometry(raio, raio, h, 32, 1, true, Math.PI / 2, Math.PI), mt("travertino", 1, { side: THREE.DoubleSide })); par.position.copy(V(x, h / 2, z)); g.add(par);
  const cup = new THREE.Mesh(new THREE.SphereGeometry(raio, 32, 16, Math.PI, Math.PI, 0, Math.PI / 2), m); cup.position.copy(V(x, h, z)); g.add(cup);
  const faixa = new THREE.Mesh(new THREE.CylinderGeometry(raio * 0.99, raio * 0.99, h * 0.45, 32, 1, true, Math.PI / 2, Math.PI), m); faixa.position.copy(V(x, h * 0.72, z)); g.add(faixa); };
/** tesouras de madeira do teto (basílica) */
const tesouras = (g: THREE.Object3D, lg: number, y: number, z0: number, z1: number, passo = 3) => { const m = mt("madeiraV"); for (let z = z0; z < z1; z += passo) { caixa(g, lg * 2, 0.35, 0.35, m, 0, y, z); for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.BoxGeometry(lg * 1.15, 0.28, 0.28), m); o.position.copy(V(s * lg * 0.5, y + lg * 0.25, z)); o.rotation.z = -s * 0.42; g.add(o); } caixa(g, 0.25, lg * 0.5, 0.25, m, 0, y, z); }
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(lg * 2.2, z1 - z0), cor("#2a1a10", { side: THREE.DoubleSide })); teto.rotation.x = Math.PI / 2; teto.position.copy(V(0, y + lg * 0.5 + 0.3, (z0 + z1) / 2)); g.add(teto); };
/** policandelo: aro de bronze pendurado com lamparinas */
const policandelo = (g: THREE.Object3D, x: number, y: number, z: number, C: Cenario, f = 4) => { const a = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.04, 6, 24), OURO()); a.rotation.x = Math.PI / 2; a.position.copy(V(x, y, z)); g.add(a); cil(g, 0.015, 0.015, 6, cor("#2a2420"), x, y, z, 4);
  for (let k = 0; k < 8; k++) { const an = (k / 8) * 6.283, l = new THREE.Mesh(new THREE.SphereGeometry(0.05, 6, 4), new THREE.MeshBasicMaterial({ color: "#ffd070" })); l.position.copy(V(x + Math.cos(an) * 0.7, y + 0.08, z + Math.sin(an) * 0.7)); g.add(l); } (C.luzes ??= []).push([x, y - 0.3, z, "#ffbe68", f, 9]); };
/** tocha de parede */
const tocha = (g: THREE.Object3D, x: number, y: number, z: number, C: Cenario, f = 6) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.03, 0.6, 6), cor("#3a2a1a")); b.position.copy(V(x, y, z)); b.rotation.z = x > 0 ? 0.4 : -0.4; g.add(b);
  const ch = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffb050" })); ch.position.copy(V(x - Math.sign(x) * 0.12, y + 0.35, z)); ch.scale.y = 1.6; g.add(ch); (C.luzes ??= []).push([x - Math.sign(x) * 0.3, y + 0.5, z, "#ff9a40", f, 9]); };
/** telhado de duas águas (telha) sobre uma caixa w × d com altura h, inclinação baixa (estilo romano) */
const telhado = (grp: THREE.Object3D, w: number, d: number, h: number, k = 0.32, tex = "telha") => { const ab = d / 2 + 0.35, hr = d * k, inc = Math.atan2(hr, ab), lado = Math.hypot(ab, hr);
  for (const s of [1, -1]) { const geo = new THREE.BoxGeometry(w + 0.6, 0.18, lado); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (w + 0.6) / 3, uv.getY(i) * lado / 3); const t = new THREE.Mesh(geo, mt(tex)); t.position.set(0, h + hr / 2, s * ab / 2); t.rotation.x = s * inc; grp.add(t); }
  const emp = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, hr)]); for (const s of [1, -1]) { const e = new THREE.Mesh(new THREE.ShapeGeometry(emp), cor("#a8886a", { side: THREE.DoubleSide })); e.position.set(s * w / 2, h, 0); e.rotation.y = Math.PI / 2; grp.add(e); } };
/** casa romana medieval: tijolo ou reboco, telhado de telha, janelinhas em arco, porta, às vezes varanda de madeira */
const casaRomana = (g: THREE.Object3D, x: number, z: number, w: number, d: number, h: number, r: () => number, ry = 0) => {
  const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.y = ry; g.add(grp); const m = mt(r() < 0.45 ? "tijolo" : r() < 0.7 ? "reboco" : "travertino");
  const corpo = new THREE.Mesh(uvBox(new THREE.BoxGeometry(w, h, d), w, h, d, 2.5), m); corpo.position.y = h / 2; grp.add(corpo); telhado(grp, w, d, h, 0.26 + r() * 0.12);
  const esc = cor("#1a120c"), nj = Math.max(1, Math.floor(w / 1.7)), andares = Math.max(1, Math.floor(h / 2.6));
  for (let a = 0; a < andares; a++) for (let i = 0; i < nj; i++) { if (r() < 0.3) continue; const jx = -w / 2 + (i + 0.5) * (w / nj), jy = 1.5 + a * 2.6; if (a === 0 && Math.abs(jx) < 0.8) continue;
    const j = new THREE.Mesh(new THREE.PlaneGeometry(0.45, 0.75), r() < 0.12 ? new THREE.MeshBasicMaterial({ color: "#ffb860" }) : esc); j.position.set(jx, jy, d / 2 + 0.01); grp.add(j); const t = new THREE.Mesh(new THREE.CircleGeometry(0.225, 10, 0, Math.PI), j.material as THREE.Material); t.position.set(jx, jy + 0.375, d / 2 + 0.01); grp.add(t); }
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.0), cor(r() < 0.5 ? "#3a2414" : "#22160c")); p.position.set((r() - 0.5) * (w - 2) * 0.5, 1.0, d / 2 + 0.01); grp.add(p);
  if (r() < 0.3 && h > 4) { const vb = new THREE.Mesh(new THREE.BoxGeometry(w * 0.6, 0.12, 0.9), mt("tabua")); vb.position.set(0, 2.9, d / 2 + 0.45); grp.add(vb); for (let k = 0; k < 5; k++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.8, 0.06), mt("tabua")); pl.position.set(-w * 0.28 + k * w * 0.14, 3.3, d / 2 + 0.85); grp.add(pl); } }
  return grp; };
/** campanário romano: torre de tijolo com andares de janelas em arco, cornijas e telhadinho piramidal */
const campanario = (g: THREE.Object3D, x: number, z: number, h: number, w = 3) => { const m = mt("tijolo"); bloco(g, w, h, w, m, x, 0, z, 2.5); const nA = Math.floor((h - 6) / 3);
  for (let a = 0; a < nA; a++) { const y = 6 + a * 3; caixa(g, w + 0.3, 0.18, w + 0.3, mt("travertino"), x, y, z); for (let k = -1; k <= 1; k++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 1.2), cor("#120c08")); j.position.copy(V(x + k * 0.8, y + 1.2, z - w / 2 - 0.02)); j.rotation.y = Math.PI; g.add(j); } }
  const tp = new THREE.Mesh(new THREE.ConeGeometry(w * 0.78, 1.8, 4), mt("telha")); tp.rotation.y = Math.PI / 4; tp.position.copy(V(x, h + 0.9, z)); g.add(tp); };
/** basílica por fora: nave alta, naves laterais baixas, telhado de telha, fachada com janelas e pórtico de colunas, abside redonda */
const basilicaExt = (g: THREE.Object3D, x: number, z: number, comp: number, larg: number, ry = 0, s = 1) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.y = ry + Math.PI; grp.scale.setScalar(s); g.add(grp); const m = mt("tijolo"), hN = 13, hL = 7;
  const nave = new THREE.Mesh(uvBox(new THREE.BoxGeometry(larg * 0.5, hN, comp), larg * 0.5, hN, comp, 3), m); nave.position.set(0, hN / 2, 0); grp.add(nave); const t1 = new THREE.Group(); t1.rotation.y = Math.PI / 2; grp.add(t1); telhado(t1, comp, larg * 0.5, hN, 0.3);
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(uvBox(new THREE.BoxGeometry(larg * 0.25, hL, comp), larg * 0.25, hL, comp, 3), m); l.position.set(sx * larg * 0.375, hL / 2, 0); grp.add(l); const tl = new THREE.Mesh(new THREE.BoxGeometry(larg * 0.3, 0.18, comp + 0.4), mt("telha")); tl.position.set(sx * larg * 0.37, hL + 0.6, 0); tl.rotation.z = -sx * 0.22; grp.add(tl);
    for (let k = 0; k < Math.floor(comp / 4); k++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 1.4), cor("#120c08")); j.position.set(sx * (larg * 0.25 + 0.02), hN - 3, -comp / 2 + 2 + k * 4); j.rotation.y = sx * Math.PI / 2; grp.add(j); const jj = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.6), cor("#120c08")); jj.position.set(sx * (larg * 0.25 + 0.02), hN - 3, -comp / 2 + 2 + k * 4); jj.rotation.y = sx * Math.PI / 2; grp.add(jj); } }
  for (let k = -1; k <= 1; k++) { const j = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.4), cor("#140e0a")); j.position.set(k * 2.4, hN - 3.5, -comp / 2 - 0.02); j.rotation.y = Math.PI; grp.add(j); }
  const ab = new THREE.Mesh(new THREE.CylinderGeometry(larg * 0.22, larg * 0.22, hN - 3, 20, 1, false, -Math.PI / 2, Math.PI), m); ab.position.set(0, (hN - 3) / 2, comp / 2); grp.add(ab);
  const pt = new THREE.Mesh(new THREE.BoxGeometry(larg, 0.5, 4), mt("telha")); pt.position.set(0, 5.6, -comp / 2 - 2); grp.add(pt); for (let k = 0; k < 7; k++) { const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 5.4, 10), mt("marmore")); c0.position.set(-larg / 2 + 0.6 + k * (larg - 1.2) / 6, 2.7, -comp / 2 - 3.7); grp.add(c0); }
  const cz = new THREE.Group(); cz.position.set(0, hN + larg * 0.15 + 0.2, -comp / 2); grp.add(cz); const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.2, 1.4, 0.2), mt("travertino")); b1.position.y = 0.7; cz.add(b1); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.2, 0.2), mt("travertino")); b2.position.y = 1.0; cz.add(b2); return grp; };
/** ruína de templo: pódio, colunas em pé com pedaço de arquitrave, tambores caídos */
const ruinaTemplo = (g: THREE.Object3D, x: number, z: number, s: number, r: () => number, ry = 0) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.scale.setScalar(s); grp.rotation.y = ry; g.add(grp);
  const pod = new THREE.Mesh(uvBox(new THREE.BoxGeometry(10, 2.2, 6), 10, 2.2, 6, 3), mt("travertino")); pod.position.y = 1.1; grp.add(pod); const n = 3 + Math.floor(r() * 4), hs: number[] = [];
  for (let i = 0; i < n; i++) { const h = r() < 0.65 ? 9 : 3 + r() * 5; hs.push(h); const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.55, h, 16), mt("marmore")); c0.position.set(-4 + i * (8 / Math.max(1, n - 1)), 2.2 + h / 2, -2.2); grp.add(c0);
    if (h > 8) { const cp = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.6, 1.3), mt("marmore")); cp.position.set(c0.position.x, 2.2 + h + 0.3, -2.2); grp.add(cp); } }
  let k0 = -1; for (let i = 0; i < n; i++) { if (hs[i] > 8) { if (k0 >= 0 && i - k0 <= 2) { const xa = -4 + k0 * (8 / Math.max(1, n - 1)), xb = -4 + i * (8 / Math.max(1, n - 1)); const ar = new THREE.Mesh(uvBox(new THREE.BoxGeometry(xb - xa + 1.3, 1.3, 1.3), xb - xa + 1.3, 1.3, 1.3, 2), mt("travertino")); ar.position.set((xa + xb) / 2, 2.2 + 9 + 1.25, -2.2); grp.add(ar); } k0 = i; } }
  for (let i = 0; i < 4; i++) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 1.3 + r(), 14), mt("marmore")); d.rotation.z = Math.PI / 2; d.rotation.y = r() * 3; d.position.set(-6 + r() * 12, 0.5, 3.2 + r() * 2.5); grp.add(d); }
  return grp; };
/** arco do triunfo em ruína */
const arcoTriunfal = (g: THREE.Object3D, x: number, z: number, s = 1, ry = 0) => { const sh = new THREE.Shape(); sh.moveTo(-6, 0); sh.lineTo(6, 0); sh.lineTo(6, 14); sh.lineTo(-6, 14); sh.lineTo(-6, 0); sh.holes.push(furoRedondo(0, 0, 5, 9)); sh.holes.push(furoRedondo(-4.1, 0, 1.6, 4.8)); sh.holes.push(furoRedondo(4.1, 0, 1.6, 4.8));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 4, bevelEnabled: false }); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 3, uv.getY(i) / 3);
  const m = new THREE.Mesh(geo, mt("travertino")); const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.scale.setScalar(s); grp.rotation.y = ry; g.add(grp); m.position.z = -2; grp.add(m);
  for (const sx of [-1, 1]) for (const k of [-1, 1]) { const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.38, 9, 12), mt("marmore")); c0.position.set(sx * (k > 0 ? 5.3 : 2.9), 4.5, 2.4); grp.add(c0); }
  const at = new THREE.Mesh(new THREE.BoxGeometry(12.4, 0.5, 4.4), mt("marmore")); at.position.y = 10.2; grp.add(at); };
/** anfiteatro em ruína (pedaço do Coliseu): três andares de arcos numa curva */
const coliseu = (g: THREE.Object3D, x: number, z: number, raio: number, a0: number, a1: number) => { const n = Math.floor((a1 - a0) * raio / 4.4);
  for (let i = 0; i < n; i++) { const a = a0 + (i + 0.5) * (a1 - a0) / n, px = x + Math.cos(a) * raio, pz = z + Math.sin(a) * raio, hh = 3 - (i % 5 === 3 ? 1 : 0) - (i > n * 0.7 ? Math.floor((i - n * 0.7) / 2) : 0);
    for (let k = 0; k < Math.max(1, hh); k++) { const ar = arcadaR(g, px, pz, 1, 4.6, 6.5, -a - Math.PI / 2, "travertino", 2.4, false, 2.4); ar.position.y = k * 8.9; } } };
/** aqueduto em ruína */
const aqueduto = (g: THREE.Object3D, x0: number, x1: number, z: number, h: number) => { const n = Math.floor((x1 - x0) / 5); for (let i = 0; i < n; i++) { if (i % 7 === 5) continue; arcadaR(g, x0 + (i + 0.5) * 5, z, 1, 5, h, 0, "tijolo", 2.2, false, 2.2); } };
/** pinheiro-manso (guarda-chuva) e ciprestes: a silhueta da campanha romana */
const pinheiroManso = (g: THREE.Object3D, x: number, z: number, h: number, r: () => number) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); g.add(grp); const curva = (r() - 0.5) * 2;
  const pts = Array.from({ length: 7 }, (_, i) => { const k = i / 6; return new THREE.Vector3(curva * k * k, h * k, 0); }); grp.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 10, 0.22, 7), cor("#5a4234")));
  for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6 + r() * 1.2, 1), cor(["#2e4422", "#3a5228", "#34481f", "#40562a"][i % 4], { flatShading: true })); b.scale.y = 0.42; b.position.set(curva + (r() - 0.5) * 5, h + 0.2 + r() * 0.8, (r() - 0.5) * 4); grp.add(b); } };
const cruzMadeira = (g: THREE.Object3D, x: number, z: number, r: () => number, s = 1) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.z = (r() - 0.5) * 0.35; grp.rotation.y = (r() - 0.5) * 0.6; grp.scale.setScalar(s); g.add(grp); const m = cor(r() < 0.5 ? "#4a3a2a" : "#3a2e22");
  const a = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.5, 0.08), m); a.position.y = 0.75; grp.add(a); const b = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.09, 0.08), m); b.position.y = 1.15; b.rotation.z = (r() - 0.5) * 0.3; grp.add(b); };
const monte = (g: THREE.Object3D, x: number, z: number, r: () => number, tex = "terraCova") => { const o = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), mt(tex)); o.scale.set(0.7 + r() * 0.2, 0.28 + r() * 0.12, 1.1 + r() * 0.2); o.position.copy(V(x, 0, z)); o.rotation.y = r() * 0.4; g.add(o); };
/** cova aberta: buraco escuro, monte de terra ao lado, tábua */
const covaAberta = (g: THREE.Object3D, x: number, z: number, ry = 0) => { const h = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.2), cor("#0a0706")); h.rotation.x = -Math.PI / 2; h.rotation.z = ry; h.position.copy(V(x, 0.015, z)); g.add(h);
  for (const s of [-1, 1]) caixa(g, 0.12, 0.12, 2.3, mt("terraCova"), x + s * 0.56, 0, z, ry); monte(g, x + 1.5, z + 0.3, rnd(x * 7 + z), "terraCova"); const tb = caixa(g, 0.3, 0.05, 2.6, mt("tabua"), x - 1.1, 0.02, z - 0.2, ry + 0.3); void tb; };
/** sarcófago de mármore (tampa deslocada se aberto) */
const sarcofago = (g: THREE.Object3D, x: number, z: number, ry = 0, aberto = false, s = 1) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); grp.rotation.y = ry; grp.scale.setScalar(s); g.add(grp);
  const b = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.95, 0.95), mt("marmore")); b.position.y = 0.475; grp.add(b); for (let k = -4; k <= 4; k++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.5, 0.02), cor("#a8a090")); f.position.set(k * 0.2, 0.5, 0.48); f.rotation.z = Math.sin(k) * 0.4; grp.add(f); }
  const tp = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.22, 1.05), mt("travertino")); tp.position.set(aberto ? 0.6 : 0, aberto ? 0.62 : 1.06, aberto ? 0.55 : 0); tp.rotation.z = aberto ? -0.35 : 0; tp.rotation.y = aberto ? 0.25 : 0; grp.add(tp);
  if (aberto) { const esc = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 0.75), cor("#080506")); esc.rotation.x = -Math.PI / 2; esc.position.set(0, 0.955, 0); grp.add(esc); } return grp; };
const ponteRomana = (g: THREE.Object3D, x: number, z: number, n: number, vao: number, h: number, ruina = false) => { for (let i = 0; i < n; i++) { if (ruina && i === Math.floor(n * 0.6)) continue; const xx = x - (n * vao) / 2 + (i + 0.5) * vao; arcadaR(g, xx, z, 1, vao, h, 0, "travertino", 7, false, 1.8); } };
const barco = (g: THREE.Object3D, x: number, z: number, ry = 0) => { const grp = new THREE.Group(); grp.position.copy(V(x, -0.1, z)); grp.rotation.y = ry; g.add(grp); const m = mt("tabuaEsc");
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(4, 0.6, 0.1), m); l.position.set(0, 0.3, s * 0.6); l.rotation.x = s * 0.25; grp.add(l); } const f = new THREE.Mesh(new THREE.BoxGeometry(3.8, 0.1, 1.0), m); f.position.y = 0.05; grp.add(f); };
/** abeto feito por código (cones empilhados), com neve opcional */
const abeto = (g: THREE.Object3D, x: number, z: number, h: number, r: () => number, neve = false) => { const grp = new THREE.Group(); grp.position.copy(V(x, 0, z)); g.add(grp); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12 * h / 8, 0.2 * h / 8, h * 0.3, 6), cor("#3a2a1e")); tr.position.y = h * 0.15; grp.add(tr);
  const verde = ["#1e3a26", "#24402a", "#2a4a2e", "#1a3222"][Math.floor(r() * 4)]; for (let k = 0; k < 4; k++) { const rr = h * (0.3 - k * 0.06), c = new THREE.Mesh(new THREE.ConeGeometry(rr, h * 0.36, 9), cor(verde, { flatShading: true })); c.position.y = h * (0.3 + k * 0.17); c.rotation.y = r() * 3; grp.add(c);
    if (neve) { const n = new THREE.Mesh(new THREE.ConeGeometry(rr * 0.82, h * 0.16, 9), cor("#eef2f6", { flatShading: true })); n.position.y = h * (0.3 + k * 0.17) + h * 0.09; grp.add(n); } } };
/** montanhas ao longe (Apeninos/Alpes): terreno alto em vale */
const montes = (g: THREE.Object3D, z0: number, amp: number, sem: number, tex = "capimVerde") => terreno(g, -500, 500, z0, 700, tex, amp, sem, 0.05, 20, z0 + 150, "vale");

// ---------------- luzes (céus): Roma de inverno, nublados, crepúsculos sangrentos, noites, tempestade ----------------
type Luz = { ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; noite?: boolean; mar: string };
const L0 = (ceu: string, sol: [number, number, number], corSol: string, forca: number, amb: number, neb: [string, number, number], mar = "#2e4a52", extra: Partial<Luz> = {}): Luz => ({ ceu: ceu + "_puresky", sol, corSol, forca, amb, neblina: neb, mar, ...extra });
const LUZ: Record<string, Luz> = {
  nublado: L0("kloofendal_overcast", [-8, 20, 8], "#e8eef4", 1.1, 0.95, ["#a8b0b8", 40, 220], "#36505e"),
  cinza: L0("overcast_soil", [6, 20, 8], "#e0e4e8", 1.0, 0.95, ["#9aa2aa", 35, 200], "#34484e"),
  tempestade: L0("wasteland_clouds", [-10, 14, 10], "#d8d0c8", 1.3, 0.75, ["#6a6a70", 25, 170], "#28383e"),
  nevoa: L0("kloofendal_misty_morning", [-10, 10, 14], "#f0e8d8", 1.4, 0.95, ["#b8bcc0", 14, 120], "#4a6470"),
  misto: L0("kloofendal_28d_misty", [8, 16, 10], "#e8ecf0", 1.3, 1.0, ["#b0b8c0", 14, 110], "#3a5260"),
  noite: L0("qwantani_night", [10, 20, 5], "#7a8ac8", 0.6, 0.25, ["#0a0e1c", 22, 110], "#0c1424", { noite: true, exposicao: 1.15 }),
  lua: L0("qwantani_moonrise", [14, 12, 20], "#a8b8e8", 0.8, 0.35, ["#1a2034", 22, 130], "#141c30", { noite: true, exposicao: 1.2 }),
  crepusculo: L0("qwantani_dusk_2", [-18, 6, 10], "#ffb070", 2.2, 0.55, ["#a87868", 35, 200], "#2e3a58"),
  dusk1: L0("qwantani_dusk_1", [18, 5, 24], "#ffb070", 2.2, 0.55, ["#b08070", 35, 210], "#2e3a58"),
  sangue: L0("industrial_sunset", [16, 6, 20], "#ff7a4a", 2.2, 0.5, ["#904838", 30, 190], "#3a2a30"),
  sangue2: L0("industrial_sunset_02", [-16, 6, 20], "#ff6a3a", 2.2, 0.5, ["#8a4030", 30, 190], "#3a2a30"),
  belfast: L0("belfast_sunset", [18, 5, 30], "#ffa868", 2.2, 0.55, ["#b08070", 35, 210], "#33405a"),
  por: L0("qwantani_sunset", [-20, 4, 30], "#ff9a5a", 2.4, 0.55, ["#b88070", 35, 220], "#3a3a58"),
  entardecer: L0("evening_road_01", [-16, 6, 22], "#ffb070", 2.4, 0.55, ["#c09080", 40, 240], "#3a4a6a"),
  rosendal: L0("rosendal_park_sunset", [18, 5, 26], "#ffa868", 2.3, 0.55, ["#c09078", 40, 230], "#33405a"),
  kl1: L0("kloppenheim_01", [-12, 12, 12], "#ffe0b8", 2.2, 0.7, ["#b8b4ac", 45, 260]),
  kl2: L0("kloppenheim_02", [12, 10, 12], "#ffd8a8", 2.1, 0.68, ["#b8b0a8", 45, 250]),
  kl3: L0("kloppenheim_03", [-12, 10, 14], "#ffd8a0", 2.0, 0.66, ["#b8aca0", 45, 250]),
  kl5: L0("kloppenheim_05", [10, 14, 10], "#ffe8c8", 2.2, 0.72, ["#b8b8b8", 45, 260]),
  kl6: L0("kloppenheim_06", [-14, 10, 12], "#ffd8a8", 2.0, 0.7, ["#b8b0a8", 45, 250]),
  kl7: L0("kloppenheim_07", [14, 8, 16], "#ffc890", 2.0, 0.65, ["#b8a898", 45, 250]),
  kf48: L0("kloofendal_48d_partly_cloudy", [12, 22, 8], "#fff1dc", 2.8, 0.78, ["#c8d0da", 60, 320]),
  kf38: L0("kloofendal_38d_partly_cloudy", [-12, 20, 8], "#fff1dc", 2.8, 0.78, ["#c8d0da", 60, 320]),
  pernice: L0("pizzo_pernice", [12, 16, 10], "#fff0d8", 2.7, 0.78, ["#c0c8d4", 60, 330]),
  drakens: L0("drakensberg_solitary_mountain", [10, 14, 10], "#fff0dc", 2.6, 0.75, ["#b4c2d0", 60, 300]),
  colinas: L0("hilly_terrain_01", [12, 20, 10], "#fff4e0", 2.7, 0.8, ["#b8c8d8", 60, 320]),
  outono: L0("autumn_field", [14, 9, 12], "#ffd090", 2.5, 0.7, ["#c8b090", 50, 260]),
  campo: L0("farm_field", [-10, 18, 6], "#fff0d8", 2.7, 0.8, ["#bac8d4", 60, 320]),
  lama: L0("mud_road", [10, 16, 10], "#f0e8d8", 1.9, 0.8, ["#a8a8a0", 45, 240]),
  alvorada: L0("qwantani_dawn", [16, 4, 30], "#ffb890", 1.8, 0.6, ["#b8a0a0", 40, 230], "#3a4a6a"),
  manha: L0("qwantani_morning", [14, 12, 10], "#ffe8c8", 2.6, 0.8, ["#c8ccd4", 55, 300]),
  tardeLonga: L0("qwantani_late_afternoon", [-16, 10, 10], "#ffe0a8", 2.7, 0.7, ["#c8b898", 55, 290]),
  neve: L0("snow_field", [-10, 14, 10], "#f4f0ea", 2.0, 0.9, ["#d8dce4", 40, 260]),
  neve2: L0("snow_field_2", [12, 12, 10], "#f0ece4", 1.9, 0.9, ["#d0d6e0", 40, 240]),
  tumulos: L0("scythian_tombs", [-12, 14, 10], "#ffecd0", 2.5, 0.75, ["#c0c4c8", 55, 290]),
  rocha: L0("rocky_ridge", [-14, 16, 4], "#fff0d8", 2.6, 0.75, ["#b0c0d0", 55, 290]),
  aurora: L0("qwantani_sunrise", [16, 4, 30], "#ffb890", 1.9, 0.6, ["#b8a0a0", 40, 230], "#3a4a6a"),
  luaDia: L0("qwantani_moon_noon", [10, 22, 8], "#fff4e0", 2.6, 0.8, ["#c0c8d4", 60, 320]),
  verao: L0("syferfontein_0d_clear", [-14, 6, 20], "#ffc890", 2.4, 0.6, ["#c8b8a0", 50, 280]),
  verao2: L0("syferfontein_18d_clear", [12, 18, 10], "#fff0d8", 2.8, 0.8, ["#c8d0da", 60, 330]),
  limpo1: L0("syferfontein_1d_clear", [16, 4, 26], "#ffb880", 2.2, 0.55, ["#c0a890", 45, 260]),
  limpo6: L0("syferfontein_6d_clear", [-14, 8, 18], "#ffd0a0", 2.5, 0.65, ["#c8b8a8", 50, 280]),
  pedreira: L0("quarry_01", [12, 16, 10], "#fff0dc", 2.5, 0.75, ["#b8c0c8", 55, 300]),
  pedreira4: L0("quarry_04", [-12, 14, 10], "#ffecd0", 2.4, 0.72, ["#b8bcc0", 55, 300]),
  drack: L0("drackenstein_quarry", [10, 12, 14], "#ffe4c0", 2.4, 0.7, ["#c0b8b0", 55, 290]),
  pomar: L0("citrus_orchard", [-10, 18, 8], "#fff4e0", 2.7, 0.8, ["#c8d0d8", 60, 320]),
  pomarEst: L0("citrus_orchard_road", [12, 16, 10], "#fff0d8", 2.6, 0.78, ["#c4ccd6", 60, 320]),
  girassol: L0("sunflowers", [14, 14, 10], "#ffe8c0", 2.6, 0.75, ["#c8c4b8", 60, 310]),
  mesa1: L0("table_mountain_1", [-12, 16, 10], "#fff0dc", 2.6, 0.78, ["#b8c4d0", 60, 320]),
  mesa2: L0("table_mountain_2", [12, 12, 12], "#ffe8c8", 2.4, 0.72, ["#b8c0cc", 60, 300]),
  veld: L0("mpumalanga_veld", [-10, 14, 10], "#ffe8c8", 2.5, 0.75, ["#c0c4c0", 55, 300]),
  koppie: L0("rustig_koppie", [12, 10, 14], "#ffd8a8", 2.3, 0.68, ["#c0b4a4", 50, 280]),
  estradaSo: L0("lonely_road_afternoon", [-14, 12, 10], "#ffe4b8", 2.5, 0.72, ["#c8bca8", 55, 300]),
  naufragio: L0("aristea_wreck", [10, 14, 12], "#fff0dc", 2.4, 0.75, ["#a8b8c8", 50, 290], "#2e4a5a"),
  kf43: L0("kloofendal_43d_clear", [12, 22, 8], "#fff4e0", 2.8, 0.8, ["#c8d4e0", 60, 330]),
  qtarde: L0("qwantani_afternoon", [-12, 14, 10], "#fff0d4", 2.6, 0.78, ["#c4c8cc", 60, 310]),
  qmanha: L0("qwantani_mid_morning", [12, 16, 10], "#fff4e0", 2.6, 0.8, ["#c4ccd4", 60, 310]),
  qmeio: L0("qwantani_noon", [8, 24, 6], "#fff8e8", 2.8, 0.82, ["#c8d0d8", 60, 330]),
  qw: L0("qwantani", [-10, 18, 8], "#fff4e0", 2.7, 0.8, ["#c4ccd4", 60, 320]),
  luarA: L0("syferfontein_1d_clear", [14, 10, 20], "#8a9ad8", 0.7, 0.28, ["#0e1220", 20, 120], "#101828", { noite: true, exposicao: 0.55 }),
  luarB: L0("kloofendal_43d_clear", [-12, 14, 16], "#8494d0", 0.7, 0.28, ["#0c1020", 20, 120], "#101828", { noite: true, exposicao: 0.5 }),
  luarC: L0("qwantani_moon_noon", [10, 14, 16], "#9aaae0", 0.75, 0.3, ["#101424", 20, 120], "#121a2a", { noite: true, exposicao: 0.55 }),
  luarD: L0("table_mountain_2", [-14, 10, 18], "#8a98d0", 0.7, 0.28, ["#0e1220", 20, 120], "#101828", { noite: true, exposicao: 0.5 }),
  luarE: L0("rustig_koppie", [12, 12, 18], "#8a9ad8", 0.7, 0.28, ["#0e1222", 20, 120], "#101828", { noite: true, exposicao: 0.5 }),
  luarF: L0("mpumalanga_veld", [-10, 12, 18], "#8494d0", 0.7, 0.28, ["#0c1020", 20, 120], "#101828", { noite: true, exposicao: 0.5 }),
};
export const LUZES = Object.keys(LUZ);
export const ehNoite = (id: string) => !!LUZ[id.split("@")[1] ?? "nublado"]?.noite;

// ---------------- os cenários ----------------
export type Cenario = { grupo: THREE.Group; ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; interior?: boolean; luzes?: [number, number, number, string, number, number][] };
const CACHE = new Map<string, Promise<Cenario>>();
export const cenario = (id: string) => { let p = CACHE.get(id); if (!p) { p = construir(id); CACHE.set(id, p); } return p; };
export const liberar = (id: string) => { const p = CACHE.get(id); CACHE.delete(id); p?.then((C) => C.grupo.traverse((o: any) => { if (o.isMesh) { o.geometry?.dispose?.(); } })); };
/** cidade de Roma ao longe: casas de telha, basílicas, campanários, ruínas antigas, ciprestes e pinheiros-mansos */
const romaLonge = async (g: THREE.Object3D, r: () => number, zc: number, larg: number, ruinas = true) => {
  for (let i = 0; i < 70; i++) casaRomana(g, (r() - 0.5) * larg, zc + r() * 50, 4 + r() * 6, 4 + r() * 5, 3.5 + r() * 6, r, (r() - 0.5) * 0.5);
  for (let i = 0; i < 4; i++) basilicaExt(g, (r() - 0.5) * larg * 0.8, zc + 10 + r() * 40, 26 + r() * 12, 14 + r() * 6, (r() - 0.5) * 0.6 + (r() < 0.3 ? Math.PI / 2 : 0), 0.8);
  for (let i = 0; i < 6; i++) campanario(g, (r() - 0.5) * larg * 0.9, zc + 4 + r() * 46, 16 + r() * 10);
  if (ruinas) { coliseu(g, (r() - 0.5) * larg * 0.5, zc + 70, 26, Math.PI * (0.9 + r() * 0.2), Math.PI * (1.9 + r() * 0.3)); ruinaTemplo(g, (r() - 0.5) * larg * 0.6, zc + 20 + r() * 20, 1.2, r); arcoTriunfal(g, (r() - 0.5) * larg * 0.5, zc + 30 + r() * 20, 1.0, r() * 0.5); }
  for (let i = 0; i < 16; i++) cipreste(g, (r() - 0.5) * larg, zc + r() * 55, 6 + r() * 5); for (let i = 0; i < 8; i++) pinheiroManso(g, (r() - 0.5) * larg, zc + r() * 55, 7 + r() * 4, r); };
const construir = async (id: string): Promise<Cenario> => {
  const [tipoSem, nomeLuz = "nublado"] = id.split("@"), [tipo, sem0 = "1"] = tipoSem.split("."), sem = +sem0, r = rnd(sem * 7 + tipo.length * 131);
  const lz = LUZ[nomeLuz]; if (!lz) throw new Error("luz " + id);
  const g = new THREE.Group(), C: Cenario = { grupo: g, ...lz }, noite = !!lz.noite;
  const INT = (zf: number, lg: number, alt: number, tex: string, piso: string, rep = 0.35) => { C.interior = true; plano(g, -lg, lg, -14, zf, piso, 0, rep); const pm = mt(tex);
    const kk = tex === "afresco" ? 6.5 : 2.6; for (const sx of [-1, 1]) bloco(g, 0.5, alt, 40, pm, sx * lg, 0, zf - 20, kk); bloco(g, lg * 2, alt, 0.5, pm, 0, 0, zf, kk); bloco(g, lg * 2 + 1, 0.4, 40, pm, 0, alt, zf - 20); return pm; };
  const INTERIOR = (sol: [number, number, number], corSol: string, forca: number, amb: number, neb: [string, number, number]) => Object.assign(C, { sol, corSol, forca: forca * 0.8, amb: amb * 0.45, neblina: neb, exposicao: 0.95 });
  switch (tipo) {
    // ===================== INTERIORES =====================
    case "latrao": { // a Basílica de Latrão por dentro: duas colunatas com arcos redondos, clerestório, tesouras de madeira, abside de mosaico de ouro, cátedra
      const zf = 24 + r() * 4, lg = 9, xc = 4.6, alt = 14, inv = noite; INT(zf, lg, alt, "afresco", "cosmati", 0.5);
      for (const sx of [-1, 1]) { const n = 8, vao = 3.0; const a = arcadaR(g, sx * xc, zf - 4 - (n * vao) / 2, n, vao, 6.2, Math.PI / 2, "tijolo", 0.7, true, 5.5, 2.0); void a; }
      const zA = zf - 4.9; tesouras(g, xc + 0.6, alt - 3.5, -6, zf, 3.2); abside(g, 0, zA, 4.2, 6.5);
      { const sh = new THREE.Shape(); sh.moveTo(-xc, 0); sh.lineTo(xc, 0); sh.lineTo(xc, alt); sh.lineTo(-xc, alt); sh.lineTo(-xc, 0); sh.holes.push(furoRedondo(0, 0, 8.4, 10.6)); const gA = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.8, bevelEnabled: false }), mt("afresco")); gA.position.copy(V(0, 0, zA - 0.2)); g.add(gA); }
      for (let k = 0; k < 3; k++) caixa(g, 6 - k * 0.8, 0.28, 2.4 - k * 0.5, mt("marmore"), 0, k * 0.28, zA + 1.2 + k * 0.25); const cat = new THREE.Group(); cat.position.copy(V(0, 0.84, zA + 2.6)); g.add(cat);
      { const s0 = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.6, 0.9), mt("marmore")); s0.position.y = 0.3; cat.add(s0); const sp = new THREE.Mesh(new THREE.BoxGeometry(1.3, 2.2, 0.25), mt("marmore")); sp.position.set(0, 1.1, -0.4); cat.add(sp); const tp = new THREE.Mesh(new THREE.CircleGeometry(0.65, 20, 0, Math.PI), mt("marmore")); tp.position.set(0, 2.2, -0.27); tp.rotation.y = Math.PI; cat.add(tp); }
      for (const sx of [-1, 1]) { candelabro(g, sx * 2.3, zA - 0.6, C, 1.9); bandeira(g, sx * 3.4, zA - 1.8, 4.2, r() < 0.5 ? "papal" : "liso", r() < 0.5 ? "#7a1a22" : "#e8dcc0"); }
      for (let i = 0; i < 4; i++) policandelo(g, (r() - 0.5) * 2, 7.5 + r(), 2 + i * 5 + r(), C, inv ? 7 : 4);
      for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) { if (r() < 0.25) continue; tocha(g, sx * (lg - 0.4), 3.2, 2 + i * 5, C, inv ? 9 : 5); }
      for (let i = 0; i < 14; i++) vela3(g, (r() < 0.5 ? -1 : 1) * (1.6 + r() * 2.4), 0, zA - 1 - r() * 2, C, 1.2);
      if (r() < 0.6) tapeteChao(g, 0, zf - 10, 2.6, 12);
      INTERIOR([-3, 16, 20], inv ? "#c0c8ff" : "#fff0d4", inv ? 0.35 : 1.1, inv ? 0.18 : 0.3, inv ? ["#0c0a10", 16, 52] : ["#1c140e", 22, 64]); (C.luzes ??= []).push([0, 5, zA + 1.5, "#ffe0a0", inv ? 18 : 26, 12]); break; }
    case "saopedro": { // a antiga Basílica de São Pedro: nave enorme, colunas, baldaquino sobre o altar, velas por toda parte (coroação de Arnulfo)
      const zf = 30, lg = 12, xc = 6, alt = 18; INT(zf, lg, alt, "afresco", "marmore", 0.2);
      for (const sx of [-1, 1]) { arcadaR(g, sx * xc, zf - 16, 10, 3.2, 7.4, Math.PI / 2, "travertino", 0.8, true, 6.5, 2.4); arcadaR(g, sx * (xc + 3.2), zf - 16, 10, 3.2, 5.2, Math.PI / 2, "tijolo", 0.6, true, 1.2); }
      tesouras(g, xc + 0.8, alt - 4.5, -6, zf, 3.6); abside(g, 0, zf - 5.8, 5.4, 8);
      const bx = 0, bz = zf - 7; for (const [dx, dz] of [[-1.6, -1.4], [1.6, -1.4], [-1.6, 1.4], [1.6, 1.4]]) { const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 5.2, 12), new THREE.MeshStandardMaterial({ color: "#d8c8a0", roughness: 0.35, metalness: 0.3 })); c0.position.copy(V(bx + dx, 2.6 + 0.5, bz + dz)); g.add(c0); }
      caixa(g, 3.8, 0.4, 3.4, OURO(), bx, 5.6, bz); const pir = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1.6, 4), OURO()); pir.rotation.y = Math.PI / 4; pir.position.copy(V(bx, 6.8, bz)); g.add(pir); caixa(g, 2.6, 0.5, 1.4, mt("marmore"), bx, 0, bz); caixa(g, 2.6, 0.5, 1.4, mt("marmore"), bx, 0.5, bz); caixa(g, 2.8, 0.06, 1.6, cor("#f4efe2"), bx, 1.0, bz); cruzTopo(g, bx, 1.06, bz, 0.8);
      for (let i = 0; i < 6; i++) policandelo(g, (r() - 0.5) * 3, 8 + r() * 1.5, 1 + i * 4, C, 5); for (let i = 0; i < 24; i++) vela3(g, (r() < 0.5 ? -1 : 1) * (2.4 + r() * 3), 0, zf - 8 - r() * 4, C, 1.1);
      for (const sx of [-1, 1]) { candelabro(g, sx * 2.6, zf - 9, C, 2.0); bandeira(g, sx * 4.6, zf - 10, 5, "papal"); bandeira(g, sx * 4.6, zf - 13, 5, "franco"); }
      tapeteChao(g, 0, zf - 15, 3, 16); INTERIOR([-2, 18, 30], "#fff0d0", 1.2, 0.32, ["#1e160e", 26, 70]); (C.luzes ??= []).push([0, 8, zf - 7, "#ffe6b0", 34, 18]); break; }
    case "palacio": { // sala do palácio de Latrão: paredes de afresco, janelas em arco com luz, mesa, estante, braseiro
      const zf = 11 + r() * 2, lg = 5.5 + r() * 1.5; INT(zf, lg, 6.5, "afresco", r() < 0.5 ? "cosmati" : "marmore", 0.3);
      for (let i = 0; i < 2; i++) { const jx = (i ? 1 : -1) * (lg * 0.5); const j = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.0), new THREE.MeshBasicMaterial({ color: noite ? "#2a3a6a" : "#fff2d4" })); j.position.copy(V(jx, 3.6, zf - 0.27)); j.rotation.y = Math.PI; g.add(j); const t = new THREE.Mesh(new THREE.CircleGeometry(0.5, 14, 0, Math.PI), j.material as THREE.Material); t.position.copy(V(jx, 4.6, zf - 0.27)); t.rotation.y = Math.PI; g.add(t); (C.luzes ??= []).push([jx, 3.6, zf - 1.6, noite ? "#8090d0" : "#fff0d0", noite ? 3 : 9, 9]); }
      await nat(g, "wooden_bookshelf_worn", (r() < 0.5 ? -1 : 1) * (lg - 0.7), zf - 2.5, 1.3, Math.PI / 2 * (r() < 0.5 ? 1 : -1)); bandeira(g, 0, zf - 0.8, 4.2, "papal");
      braseiro(g, (r() < 0.5 ? -1 : 1) * (lg - 1.4), zf - 4.5, C, noite ? 14 : 8); for (let i = 0; i < 6; i++) vela3(g, (r() - 0.5) * lg * 1.4, 0.95, zf - 1.5 - r() * 2, C, 1.6); if (r() < 0.6) tapeteChao(g, 0, zf - 4, 3.4, 3);
      INTERIOR([6, 10, 30], "#ffeccc", noite ? 0.3 : 0.9, noite ? 0.15 : 0.3, ["#1a120a", 12, 34]); break; }
    case "quarto": { // quarto onde Formoso morre: cama, cortinas, velas, crucifixo, luz baixa
      const zf = 9.5, lg = 4.5 + r() * 1.5; INT(zf, lg, 5, r() < 0.5 ? "afresco" : "reboco", "tabua");
      await nat(g, r() < 0.5 ? "GothicCabinet_01" : "GothicCommode_01", (r() < 0.5 ? -1 : 1) * (lg - 0.8), zf - 1.2, 1.0, Math.PI);
      for (const sx of [-1, 1]) { const c0 = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 4.2), cor(r() < 0.5 ? "#5a1a1a" : "#3a2a4a", { side: THREE.DoubleSide })); c0.position.copy(V(sx * 2.4, 2.4, zf - 0.3)); g.add(c0); }
      cruzTopo(g, 0, 2.4, zf - 0.3, 1.0, cor("#3a2a1a")); for (let i = 0; i < 6; i++) vela3(g, (r() - 0.5) * lg * 1.4, r() < 0.5 ? 0.9 : 1.1, zf - 1 - r() * 3, C, 2.4);
      INTERIOR([-6, 8, 20], "#ffe0b8", 0.45, 0.18, ["#140c06", 10, 26]); break; }
    case "cripta": { // a cripta de São Pedro: abóbada baixa, nichos, sarcófagos, tochas, poeira
      const zf = 14 + r() * 3, lg = 4 + r(); INT(zf, lg, 4.2, "pedraEsc", "pedraEsc", 0.4);
      for (let z = 0; z < zf; z += 3.2) { const ab = new THREE.Mesh(new THREE.TorusGeometry(lg - 0.3, 0.3, 6, 18, Math.PI), mt("pedraEsc")); ab.position.copy(V(0, 3.0, z)); g.add(ab); }
      for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) { const n = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.7), cor("#080606")); n.position.copy(V(sx * (lg - 0.26), 1.0 + (i % 2) * 1.1, 2 + i * 3)); n.rotation.y = -sx * Math.PI / 2; g.add(n); }
      sarcofago(g, (r() - 0.5) * 2, zf - 3.2, (r() - 0.5) * 0.3, true); sarcofago(g, -lg + 1.4, zf - 7, Math.PI / 2, false, 0.9); if (r() < 0.6) sarcofago(g, lg - 1.4, zf - 9, Math.PI / 2, false, 0.9);
      for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) if (r() < 0.75) tocha(g, sx * (lg - 0.35), 2.2, 3 + i * 4, C, 7);
      for (let i = 0; i < 4; i++) await nat(g, "root_cluster_01", (r() < 0.5 ? -1 : 1) * (lg - 0.4), 3 + r() * 10, 0.6, r() * 6, 3.2);
      INTERIOR([0, 6, 10], "#c8b8a0", 0.25, 0.08, ["#06050a", 6, 22]); break; }
    case "prisao": { // a cela onde Estêvão VI morre: pedra, palha no chão, correntes, janelinha gradeada com luz da lua
      const zf = 6.5, lg = 3.2; INT(zf, lg, 4, "pedraEsc", "palhaChao", 0.5);
      const j = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.6), new THREE.MeshBasicMaterial({ color: "#a8b8e0" })); j.position.copy(V(0.8, 3.0, zf - 0.27)); j.rotation.y = Math.PI; g.add(j); for (let k = 0; k < 4; k++) caixa(g, 0.05, 0.62, 0.05, cor("#1a1a1e"), 0.5 + k * 0.2, 2.7, zf - 0.32);
      for (const sx of [-1, 1]) { cil(g, 0.03, 0.03, 0.9, cor("#3a3a3e", { metalness: 0.6 }), sx * (lg - 0.3), 1.3, zf - 2.5, 5); const an = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.025, 5, 10), cor("#3a3a3e", { metalness: 0.6 })); an.position.copy(V(sx * (lg - 0.3), 1.25, zf - 2.5)); g.add(an); }
      await nat(g, "folding_wooden_stool", -1.6, zf - 1.2, 1, 0.4); await nat(g, "street_rat", 1.2 + r(), zf - 1.5, 1.2, r() * 6); if (r() < 0.6) await nat(g, "wooden_candlestick", -2.2, zf - 0.8, 1, 0);
      (C.luzes ??= []).push([0.8, 2.6, zf - 1.5, "#9aaae0", 6, 8]); INTERIOR([2, 10, 30], "#a8b8e8", 0.6, 0.06, ["#040408", 5, 16]); break; }
    case "salaoSpoleto": { // corte dos duques de Spoleto: salão lombardo de pedra e vigas, estandartes vermelho e ouro, peles, braseiros, trono
      const zf = 14 + r() * 3, lg = 6 + r() * 2; INT(zf, lg, 7, "pedra", r() < 0.5 ? "tabua" : "pedra", 0.3);
      for (let z = 0; z < zf; z += 3.2) caixa(g, lg * 2, 0.4, 0.4, mt("madeiraV"), 0, 6.3, z);
      for (const sx of [-1, 1]) { for (let i = 0; i < 3; i++) cil(g, 0.32, 0.36, 6.3, mt("madeiraV"), sx * (lg - 2), 0, 2 + i * 4.4, 8); tapecaria(g, sx * 2.6, 3.8, zf - 0.27, "liso", sx < 0 ? "#a81e22" : "#e8c040", 1.3); braseiro(g, sx * 2.8, zf - 4 - r() * 3, C, 12); }
      for (let k = 0; k < 2; k++) caixa(g, 4 - k, 0.3, 2.2 - k * 0.6, mt("pedra"), 0, k * 0.3, zf - 1.6); const tr = new THREE.Group(); tr.position.copy(V(0, 0.6, zf - 1.3)); g.add(tr); const b0 = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.6, 0.9), mt("madeiraV")); b0.position.y = 0.3; tr.add(b0); const enc = new THREE.Mesh(new THREE.BoxGeometry(1.4, 2.4, 0.2), cor("#7a1a1a")); enc.position.set(0, 1.2, -0.38); tr.add(enc);
      for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), cor(["#6a5a4a", "#e8dcc8", "#4a3a2a"][i % 3], { side: THREE.DoubleSide })); p.rotation.x = -Math.PI / 2; p.rotation.z = r(); p.position.copy(V((r() - 0.5) * lg, 0.02, 3 + r() * 8)); g.add(p); }
      INTERIOR([-4, 10, 30], "#ffd8a8", 0.7, 0.22, ["#160c06", 14, 40]); break; }
    case "pliskaSalao": { // salão de Bóris I em Plisca: madeira, tapetes, peles, escudos redondos, estandartes verde e vermelho, lareira
      const zf = 12 + r() * 2, lg = 6; INT(zf, lg, 6, "madeiraV", "tabua", 0.3);
      for (const sx of [-1, 1]) { for (let i = 0; i < 3; i++) { const e = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), cor(["#b01e1e", "#2a6a3a", "#e8c040"][i])); e.position.copy(V(sx * (lg - 0.27), 2.6, 3 + i * 3)); e.rotation.y = -sx * Math.PI / 2; g.add(e); } tapecaria(g, sx * 2.4, 3.4, zf - 0.27, "bulgaro", undefined, 1.2); }
      fogueira(g, 0, zf - 4, C, 18); for (let i = 0; i < 4; i++) tapeteChao(g, (r() - 0.5) * 4, 3 + i * 2.2, 2.4, 1.8, 0.012 + i * 0.002);
      INTERIOR([-6, 10, 30], "#ffd8a8", 0.6, 0.25, ["#1a100a", 12, 36]); break; }
    case "cela": { // cela de monge: mesa, manuscrito, vela, janela por onde entra o clarão da tempestade
      const zf = 7, lg = 3.4; INT(zf, lg, 4.2, "reboco", "pedraEsc", 0.4); const j = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 1.4), new THREE.MeshBasicMaterial({ color: noite ? "#5a6aa0" : "#e8eef8" })); j.position.copy(V(1.4, 2.4, zf - 0.27)); j.rotation.y = Math.PI; g.add(j);
      await nat(g, "gothic_coffee_table", -0.8, zf - 1.6, 1.2, 0); cruzTopo(g, -1.6, 2.0, zf - 0.3, 0.9, cor("#3a2a1a")); for (let i = 0; i < 2; i++) vela3(g, -1.1 + i * 0.6, 0.55, zf - 1.6, C, 2.4);
      INTERIOR([4, 10, 30], noite ? "#8a9ad0" : "#e8eef8", 0.5, 0.12, ["#08080e", 8, 20]); break; }
    case "scriptorium": { // escritório do mosteiro: estantes, mesas, manuscritos, velas, janelas altas
      const zf = 11, lg = 5.5; INT(zf, lg, 6, r() < 0.5 ? "reboco" : "pedra", "tabua");
      for (let i = 0; i < 3; i++) { const bx = -lg + 1.6 + i * 1.6; await nat(g, "wooden_bookshelf_worn", bx, zf - 0.6, 1.3, Math.PI); for (let k = 0; k < 4; k++) for (let b = 0; b < 7; b++) if (r() < 0.8) caixa(g, 0.1, 0.26 + r() * 0.1, 0.26, cor(["#6a1a1a", "#3a2a1a", "#2a3a5a", "#5a4a2a", "#7a5a2a"][Math.floor(r() * 5)]), bx - 0.5 + b * 0.14, 0.42 + k * 0.48, zf - 0.6); }
      for (let i = 0; i < 2; i++) { const jx = lg - 1.4 - i * 2.2; const j = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.8), new THREE.MeshBasicMaterial({ color: "#fff6dc" })); j.position.copy(V(jx, 3.2, zf - 0.27)); j.rotation.y = Math.PI; g.add(j); (C.luzes ??= []).push([jx, 3.0, zf - 1.5, "#fff0d0", 8, 9]); }
      for (let i = 0; i < 4; i++) vela3(g, (r() - 0.5) * lg, 0.85, zf - 2 - r() * 4, C, 1.8); INTERIOR([8, 8, 20], "#ffeccc", 0.8, 0.3, ["#1a120a", 12, 30]); break; }
    case "capela": { // pequena igreja de Roma: padres ordenados por Formoso; abside pintada, altar, velas
      const zf = 12, lg = 4.5 + r(); INT(zf, lg, 7, r() < 0.5 ? "afresco" : "travertino", r() < 0.5 ? "cosmati" : "marmore", 0.3); abside(g, 0, zf - 2.9, 2.6, 4.2);
      bloco(g, 2.0, 1.0, 1.0, mt("marmore"), 0, 0, zf - 3.6, 1); caixa(g, 2.1, 0.08, 1.1, cor("#f4efe2"), 0, 1.0, zf - 3.6); for (const sx of [-1, 1]) candelabro(g, sx * 1.6, zf - 3.6, C, 1.5);
      for (let i = 0; i < 8; i++) vela3(g, (r() - 0.5) * lg * 1.5, 0, zf - 4.5 - r() * 4, C, 1.4); for (let i = 0; i < 3; i++) { const b = await nat(g, "painted_wooden_bench", (i % 2 ? 1 : -1) * 2.4, 2 + i * 2.2, 1.0, Math.PI / 2); void b; }
      INTERIOR([-2, 12, 30], "#fff0d0", 0.9, 0.24, ["#140e0a", 12, 36]); (C.luzes ??= []).push([0, 4, zf - 3, "#fff0d0", 12, 10]); break; }
    // ===================== EXTERIORES =====================
    case "roma": { // panorama de Roma no século IX: cidade pequena dentro das ruínas enormes da Roma antiga, Tibre, campanários
      terreno(g, -300, 300, -40, 60, noite ? "lama" : "capim", 2, sem, 0.1, 40, 6); const zc = 40 + r() * 20; await romaLonge(g, r, zc, 200); mar(g, -300, 300, zc - 14, zc - 6, lz.mar, sem, -0.3, 0.06);
      montes(g, zc + 90, 40 + r() * 30, sem + 3); for (let i = 0; i < 8; i++) pinheiroManso(g, (r() < 0.5 ? -1 : 1) * (12 + r() * 40), 6 + r() * 20, 6 + r() * 3, r); for (let i = 0; i < 8; i++) cipreste(g, (r() < 0.5 ? -1 : 1) * (10 + r() * 40), 4 + r() * 24, 5 + r() * 4); break; }
    case "ruinas": { // rua entre ruínas antigas (Fórum): colunas quebradas, arco, casas de tijolo encostadas, lama, gente pobre
      plano(g, -60, 60, -10, 90, r() < 0.5 ? "basalto" : "lama", 0, 0.2); const lado = r() < 0.5 ? -1 : 1;
      await ruinaTemplo(g, lado * (12 + r() * 4), 24 + r() * 8, 1.0, r, lado * 0.3); arcoTriunfal(g, -lado * (8 + r() * 6), 34 + r() * 10, 0.9, (r() - 0.5) * 0.4);
      for (let i = 0; i < 8; i++) casaRomana(g, (i % 2 ? 1 : -1) * (7 + r() * 6), 6 + i * 4, 4 + r() * 3, 3.5 + r() * 2, 4 + r() * 4, r, (i % 2 ? -1 : 1) * Math.PI / 2);
      for (let i = 0; i < 5; i++) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 1.2 + r(), 12), mt("marmore")); d.rotation.z = Math.PI / 2; d.rotation.y = r() * 3; d.position.copy(V((r() < 0.5 ? -1 : 1) * (3.5 + r() * 3), 0.45, 4 + r() * 18)); g.add(d); }
      for (let i = 0; i < 3; i++) campanario(g, (r() - 0.5) * 60, 50 + r() * 30, 18 + r() * 8); for (let i = 0; i < 6; i++) cipreste(g, (r() - 0.5) * 70, 30 + r() * 40, 6 + r() * 4); if (noite) for (let i = 0; i < 4; i++) tocha(g, (i % 2 ? 1 : -1) * 5, 2.6, 6 + i * 5, C, 8); break; }
    case "rua": { // rua estreita da Roma medieval: casas altas de tijolo, arco sobre a rua, tochas, lama
      plano(g, -40, 40, -10, 80, "lama", 0, 0.25); for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1; casaRomana(g, s * (5.2 + r() * 1.2), 2 + Math.floor(i / 2) * 6, 5 + r() * 2, 4.4, 5 + r() * 6, r, -s * Math.PI / 2); }
      if (r() < 0.7) arcadaR(g, 0, 22 + r() * 8, 1, 6, 5, 0, "tijolo", 1.2, false, 3); campanario(g, (r() - 0.5) * 10, 50 + r() * 20, 22); for (let i = 0; i < 6; i++) tocha(g, (i % 2 ? 1 : -1) * 3.7, 2.6, 4 + i * 4, C, noite ? 10 : 3); break; }
    case "tibre": { // a margem do Tibre: água escura, cais de madeira, juncos, ponte romana antiga, a cidade do outro lado
      terreno(g, -200, 200, -40, 12, "lama", 1, sem, 0.12, 14, 2); mar(g, -300, 300, 12, 70, lz.mar, sem, -0.35, 0.12); terreno(g, -300, 300, 70, 120, "lama", 2, sem + 1, 0.1, 10, 80);
      await nat(g, "modular_wooden_pier", (r() < 0.5 ? -1 : 1) * (11 + r() * 4), 15, 1.0, Math.PI / 2 * (r() < 0.5 ? 1 : 0)); for (let i = 0; i < 14; i++) juncos(g, (r() - 0.5) * 50, 10 + r() * 3, 8, r, 1.6);
      ponteRomana(g, (r() - 0.5) * 30, 40 + r() * 10, 5, 9, 7, r() < 0.5); if (r() < 0.6) barco(g, (r() - 0.5) * 10, 16 + r() * 3, r()); const zc = 84; for (let i = 0; i < 30; i++) casaRomana(g, (r() - 0.5) * 160, zc + r() * 30, 5 + r() * 5, 5, 4 + r() * 6, r); for (let i = 0; i < 3; i++) campanario(g, (r() - 0.5) * 120, zc + 6 + r() * 20, 18 + r() * 8);
      if (noite) for (let i = 0; i < 3; i++) tocha(g, (r() - 0.5) * 12, 1.8, 6 + r() * 4, C, 6); break; }
    case "cemiterio": { // cemitério dos estrangeiros: cruzes tortas, montes de terra, árvores mortas, neblina, portão de ferro
      terreno(g, -200, 200, -40, 200, "terraCova", 2 + r() * 2, sem, 0.12, 14, 10); for (let i = 0; i < 40; i++) { const x = (r() - 0.5) * 40, z = 4 + r() * 30; if (Math.abs(x) < 1.8 && z < 10) continue; monte(g, x, z, r); if (r() < 0.8) cruzMadeira(g, x, z + 1.1, r, 0.9 + r() * 0.4); }
      for (let i = 0; i < 6; i++) await nat(g, r() < 0.5 ? "dead_tree_trunk" : "dead_tree_trunk_02", (r() < 0.5 ? -1 : 1) * (6 + r() * 14), 10 + r() * 30, 0.9 + r() * 0.5, r() * 6); if (r() < 0.6) await nat(g, "large_iron_gate", (r() - 0.5) * 8, 30 + r() * 6, 1.3, 0);
      palicada(g, -30, 36, 30, 36, 1.4, r); for (let i = 0; i < 5; i++) cipreste(g, (r() - 0.5) * 60, 40 + r() * 20, 7 + r() * 4); C.neblina = noite ? ["#141824", 10, 70] : ["#8a8e94", 12, 80]; break; }
    case "cova": { // a sepultura de Formoso sendo aberta: cova, lanternas, lápide, a basílica escura ao fundo
      terreno(g, -200, 200, -40, 200, "terraCova", 1, sem, 0.12, 14, 10); covaAberta(g, 0, 7.6, 0); for (let i = 0; i < 12; i++) { const x = (r() < 0.5 ? -1 : 1) * (3 + r() * 10), z = 6 + r() * 16; lapide(g, x, z, r); }
      basilicaExt(g, (r() - 0.5) * 20, 44 + r() * 10, 34, 18, (r() - 0.5) * 0.3, 1); campanario(g, (r() < 0.5 ? -1 : 1) * (14 + r() * 8), 36, 24); for (let i = 0; i < 3; i++) await nat(g, "dead_tree_trunk_02", (r() < 0.5 ? -1 : 1) * (8 + r() * 10), 12 + r() * 14, 1, r() * 6);
      C.neblina = noite ? ["#10141e", 10, 70] : ["#8a8e94", 12, 80]; break; }
    case "latraoExt": { // praça diante da Basílica de Latrão: fachada, pórtico, palácio, gente, chão de basalto
      plano(g, -80, 80, -10, 120, r() < 0.5 ? "basalto" : "lama", 0, 0.18); basilicaExt(g, (r() - 0.5) * 4, 52 + r() * 6, 40, 24, 0, 1.2); campanario(g, (r() < 0.5 ? -1 : 1) * (20 + r() * 4), 30, 26);
      for (let i = 0; i < 6; i++) casaRomana(g, (i % 2 ? 1 : -1) * (22 + r() * 10), 10 + i * 5, 6, 5, 5 + r() * 5, r, (i % 2 ? -1 : 1) * Math.PI / 2); for (let i = 0; i < 6; i++) cipreste(g, (r() - 0.5) * 80, 30 + r() * 30, 7 + r() * 3);
      if (noite) for (let i = 0; i < 4; i++) tocha(g, -6 + i * 4, 2.6, 18, C, 10); break; }
    case "muralha": { // a muralha Aureliana de tijolo com uma porta e torres; o exército chega pelo campo
      terreno(g, -300, 300, -40, 22, "capimVerde", 1.5, sem, 0.1, 30, 6); const zm = 24 + r() * 6; muralha(g, -120, zm, -6, zm, 12, 3.6, "tijolo"); muralha(g, 6, zm, 120, zm, 12, 3.6, "tijolo"); for (let i = -4; i <= 4; i++) if (i !== 0) torreQ(g, i * 14, zm - 1, 6, 16, "tijolo");
      { const sh = new THREE.Shape(); sh.moveTo(-6, 0); sh.lineTo(6, 0); sh.lineTo(6, 16); sh.lineTo(-6, 16); sh.lineTo(-6, 0); sh.holes.push(furoRedondo(0, 0, 4.4, 8)); const geo = new THREE.ExtrudeGeometry(sh, { depth: 5, bevelEnabled: false }); const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 3, uv.getY(i) / 3); const m = new THREE.Mesh(geo, mt("travertino")); m.position.copy(V(0, 0, zm + 2.5)); g.add(m); for (const sx of [-1, 1]) { cil(g, 3.2, 3.2, 18, mt("tijolo"), sx * 8, 0, zm, 16); } for (let i = 0; i < 12; i++) casaRomana(g, (r() - 0.5) * 40, zm + 8 + r() * 20, 5, 5, 4 + r() * 5, r); }
      for (let i = 0; i < 10; i++) pinheiroManso(g, (r() < 0.5 ? -1 : 1) * (14 + r() * 50), 4 + r() * 16, 6 + r() * 3, r); for (let i = 0; i < 4; i++) campanario(g, (r() - 0.5) * 100, zm + 16 + r() * 20, 20); break; }
    case "spoleto": { // Spoleto: fortaleza de pedra no alto de uma colina dos Apeninos, casas abaixo, bosques
      terreno(g, -300, 300, -40, 40, "capimVerde", 3, sem, 0.1, 18, 6); const zc = 50 + r() * 10, alt = 14 + r() * 6; const pl = new THREE.Mesh(new THREE.SphereGeometry(60, 30, 14, 0, Math.PI * 2, 0, Math.PI / 2), mt("capimVerde", 18)); pl.scale.y = alt / 60; pl.position.copy(V(0, 0, zc + 20)); g.add(pl);
      const gC = new THREE.Group(); gC.position.y = alt - 1; g.add(gC); muralha(gC, -26, zc, 26, zc, 9, 3, "pedra"); for (let i = 0; i < 4; i++) torreQ(gC, -26 + i * 17.3, zc, 6, 16 + r() * 6, "pedra"); for (let i = 0; i < 18; i++) casaRomana(gC, (r() - 0.5) * 50, zc + 6 + r() * 20, 4 + r() * 4, 4, 4 + r() * 4, r);
      campanario(gC, (r() - 0.5) * 20, zc + 12, 24); bandeira(gC, -8, zc - 1, 14, "spoleto", undefined, 2.2); bandeira(gC, 9, zc - 1, 14, "spoleto", undefined, 2.2); montes(g, zc + 120, 70 + r() * 40, sem + 5);
      for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * 120, z = 14 + r() * 40; if (Math.abs(x) < 8 && z < 22) continue; carvalho(g, x, z, 0.9 + r() * 0.5, sem + i, nomeLuz === "outono"); } for (let i = 0; i < 6; i++) cipreste(g, (r() < 0.5 ? -1 : 1) * (8 + r() * 20), 6 + r() * 12, 6 + r() * 3); break; }
    case "alpes": { // passo dos Alpes no inverno: neve, pinheiros, rochas, o exército de Arnulfo descendo para a Itália
      terreno(g, -300, 300, -40, 60, "neve", 3, sem, 0.1, 14, 8); montes(g, 70, 120 + r() * 80, sem + 2, "neve"); for (let i = 0; i < 30; i++) { const x = (r() - 0.5) * 90, z = 6 + r() * 50; if (Math.abs(x) < 9 && z < 20) continue; abeto(g, x, z, 7 + r() * 6, r, true); }
      for (let i = 0; i < 10; i++) { const x = (r() < 0.5 ? -1 : 1) * (8 + r() * 30), z = 10 + r() * 30; await nat(g, "namaqualand_boulder_05", x, z, 0.8 + r() * 1.2, r() * 6, -0.2); } break; }
    case "acampamento": { // acampamento de Arnulfo: tendas, estandartes francos, fogueiras, cavalos, floresta ou campo
      terreno(g, -300, 300, -40, 80, noite ? "lama" : r() < 0.5 ? "capimVerde" : "grama", 1.5, sem, 0.1, 20, 6); for (let i = 0; i < 16; i++) { const x = (r() - 0.5) * 50, z = 12 + r() * 24; if (Math.abs(x) < 4 && z < 16) continue; tenda(g, x, z, r() * 0.6 - 0.3, ["#e8dcc0", "#c8b898", "#d8c8a8", "#a89878"][i % 4]); }
      for (let i = 0; i < 4; i++) bandeira(g, (r() - 0.5) * 30, 14 + r() * 10, 6, "franco", undefined, 1.4); for (let i = 0; i < 3; i++) fogueira(g, (r() < 0.5 ? -1 : 1) * (5 + r() * 8), 10 + r() * 8, C, noite ? 18 : 6);
      for (let i = 0; i < 26; i++) abeto(g, (r() - 0.5) * 140, 40 + r() * 30, 8 + r() * 6, r); montes(g, 110, 40 + r() * 40, sem + 4); break; }
    case "campanha": { // campo da Itália central (marcha, batalha, estrada): colinas, ciprestes, ruínas de túmulos romanos
      terreno(g, -300, 300, -40, 90, nomeLuz === "outono" ? "gramaSeca" : "capimVerde", 3, sem, 0.1, 20, 8); montes(g, 120, 60 + r() * 50, sem + 6);
      for (let i = 0; i < 18; i++) { const x = (r() - 0.5) * 120, z = 12 + r() * 60; if (Math.abs(x) < 10 && z < 24) continue; if (r() < 0.5) cipreste(g, x, z, 6 + r() * 4); else pinheiroManso(g, x, z, 6 + r() * 3, r); }
      if (r() < 0.6) aqueduto(g, -80, 80, 70 + r() * 20, 12); for (let i = 0; i < 2; i++) { const x = (r() < 0.5 ? -1 : 1) * (14 + r() * 20), z = 24 + r() * 20; bloco(g, 4, 4 + r() * 3, 4, mt("tijolo"), x, 0, z, 2.5); } break; }
    case "estrada": { // a via romana: lajes de basalto, marcos, ciprestes, túmulos em ruína dos dois lados
      terreno(g, -300, 300, -40, 120, "capim", 2, sem, 0.1, 14, 8); plano(g, -2.2, 2.2, -30, 200, "basalto", 0.03, 0.4); montes(g, 140, 50 + r() * 40, sem + 7);
      for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1, z = 8 + i * 7 + r() * 3; if (r() < 0.6) cipreste(g, s * (4 + r() * 2), z, 6 + r() * 4); else bloco(g, 2.5 + r() * 2, 2 + r() * 3, 2.5, mt(r() < 0.5 ? "tijolo" : "travertino"), s * (6 + r() * 3), 0, z, 2.5); }
      for (let i = 0; i < 4; i++) cil(g, 0.25, 0.25, 1.2, mt("travertino"), (i % 2 ? 1 : -1) * 2.8, 0, 10 + i * 16, 10); break; }
    case "pliska": { // Plisca, capital da Bulgária: paliçada, palácio de pedra, iurtas, estepe
      terreno(g, -300, 300, -40, 160, r() < 0.5 ? "gramaSeca" : "capim", 3, sem, 0.08, 20, 8); palicada(g, -60, 30, 60, 30, 3.5, r); const pz = 46 + r() * 8; bloco(g, 24, 10, 14, mt("pedra"), (r() - 0.5) * 10, 0, pz, 3); torreQ(g, -14, pz - 4, 5, 14, "pedra"); torreQ(g, 14, pz - 4, 5, 14, "pedra");
      for (let i = 0; i < 10; i++) { const x = (r() - 0.5) * 80, z = 34 + r() * 30; const y = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 2, 14), cor("#d8c8a8")); y.position.copy(V(x, 1, z)); g.add(y); const tp = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1.6, 14), cor("#a89878")); tp.position.copy(V(x, 2.8, z)); g.add(tp); }
      for (let i = 0; i < 3; i++) bandeira(g, -10 + i * 10, 28, 7, "bulgaro", undefined, 1.5); montes(g, 160, 30 + r() * 30, sem + 8, "gramaSeca"); break; }
    case "porto": { // Porto, a diocese no litoral perto de Roma: igreja pequena, cais, mar, barcos
      terreno(g, -200, 200, -40, 24, "areia", 1, sem, 0.12, 14, 4); mar(g, -300, 400, 24, 400, lz.mar, sem, -0.25, 0.18); espuma(g, -200, 200, 24.2); basilicaExt(g, (r() < 0.5 ? -1 : 1) * (14 + r() * 6), 30, 22, 12, Math.PI / 2 + (r() - 0.5) * 0.3, 0.8);
      await nat(g, "modular_wooden_pier", (r() - 0.5) * 6, 26, 1.4, 0); for (let i = 0; i < 3; i++) barco(g, (r() - 0.5) * 30, 30 + r() * 10, r()); campanario(g, (r() < 0.5 ? -1 : 1) * 18, 22, 18); for (let i = 0; i < 6; i++) casaRomana(g, (r() - 0.5) * 60, 12 + r() * 8, 4 + r() * 3, 4, 3 + r() * 3, r); break; }
    default: if (!(await lobo(tipo, g, C, r, sem, nomeLuz, noite, lz, INT, INTERIOR))) throw new Error("cenário " + id);
  }
  g.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return C;
};
void sombraTodos; void madeira; void cidadeLonge; void casaPlana; void portao; void palmeira; void pavilhao; void tendaS; void jarro; void fonte; void almofada; void aridos; void domo; void carvalho; void salao; void igreja; void cruzAlta; void cerca; void feno; void barraca; void pinheiro;


// =====================================================================================================================
// ---------------- "Werewolves": lugares novos (Irlanda, Inglaterra, Bretanha, Auvergne, Borgonha, Renânia, Gasconha) ----------------
// =====================================================================================================================
Object.assign(TEX, {
  musgoChao: () => pinta("musgoChao", 256, 256, (c, r) => { c.fillStyle = "#2a3220"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 5000, ["#34401f", "#1e2616", "#40482a", "#4a3a26", "#26301c", "#5a5236"], 5); for (let i = 0; i < 120; i++) { c.strokeStyle = `rgba(${90 + r() * 60},${70 + r() * 40},${30 + r() * 20},0.6)`; c.lineWidth = 1 + r() * 2; c.beginPath(); const x = r() * 256, y = r() * 256; c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 24, y + (r() - 0.5) * 24); c.stroke(); } }),
  folhas: () => pinta("folhas", 256, 256, (c, r) => { c.fillStyle = "#4a3018"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 1400; i++) { const t = r(); c.fillStyle = t < 0.3 ? "#8a4a1a" : t < 0.55 ? "#a86a22" : t < 0.75 ? "#6a3214" : t < 0.9 ? "#b8862e" : "#3a2410"; c.beginPath(); c.ellipse(r() * 256, r() * 256, 3 + r() * 5, 2 + r() * 3, r() * 6, 0, 7); c.fill(); } }),
  lajes: () => pinta("lajes", 256, 256, (c, r) => { c.fillStyle = "#3a3632"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 64) for (let x = 0; x < 256; x += 64) { const t = 80 + r() * 40; c.fillStyle = `rgb(${t},${t - 4},${t - 10})`; c.fillRect(x + 2 + r() * 4, y + 2 + r() * 4, 58 - r() * 6, 58 - r() * 6); } ruido(c, r, 256, 256, 2500, ["rgba(0,0,0,0.25)", "rgba(70,80,50,0.25)", "rgba(255,255,255,0.05)"], 3); }),
  painel: () => pinta("painel", 256, 256, (c, r) => { c.fillStyle = "#3a2214"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 128) for (let x = 0; x < 256; x += 64) { c.fillStyle = "#4a2c18"; c.fillRect(x + 8, y + 10, 48, 108); c.strokeStyle = "#24140a"; c.lineWidth = 3; c.strokeRect(x + 8, y + 10, 48, 108); c.strokeStyle = "rgba(255,210,150,0.12)"; c.strokeRect(x + 14, y + 16, 36, 96); } ruido(c, r, 256, 256, 1500, ["rgba(0,0,0,0.15)", "rgba(255,220,180,0.05)"], 2); }),
  reboco2: () => pinta("reboco2", 256, 256, (c, r) => { c.fillStyle = "#b4a68e"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 3500, ["rgba(0,0,0,0.12)", "rgba(120,100,70,0.2)", "rgba(255,250,230,0.1)", "rgba(60,70,50,0.12)"], 6); for (let i = 0; i < 8; i++) { c.strokeStyle = "rgba(60,50,40,0.35)"; c.beginPath(); let x = r() * 256, y = r() * 256; c.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (r() - 0.5) * 30; y += r() * 20; c.lineTo(x, y); } c.stroke(); } }),
  cinza: () => pinta("cinza", 256, 256, (c, r) => { c.fillStyle = "#2a2624"; c.fillRect(0, 0, 256, 256); ruido(c, r, 256, 256, 5000, ["#3a3430", "#1a1614", "#4a4440", "#24201c", "#5a3a2a"], 4); }),
  feno2: () => pinta("feno2", 256, 256, (c, r) => { c.fillStyle = "#8a7a40"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 2600; i++) { const t = 120 + r() * 90; c.strokeStyle = `rgba(${t},${t - 20},${t - 80},0.7)`; c.beginPath(); const x = r() * 256, y = r() * 256; c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 6, y - 6 - r() * 10); c.stroke(); } }),
  papelT: () => pinta("papelT", 256, 256, (c, r) => { c.fillStyle = "#e4d8bc"; c.fillRect(0, 0, 256, 256); c.fillStyle = "#1a1410"; c.font = "bold 22px serif"; c.fillText("A TRUE DISCOURSE", 22, 34); c.font = "13px serif"; for (let y = 60; y < 250; y += 12) c.fillRect(16, y, 220 - r() * 40, 3); c.strokeStyle = "#1a1410"; c.strokeRect(70, 110, 116, 80); ruido(c, r, 256, 256, 900, ["rgba(120,90,50,0.15)"], 4); }),
});
const neveChao = (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, sem: number) => terreno(g, x0, x1, z0, z1, "neve", 1.5, sem, 0.1, 12, 10);
/** casa de enxaimel do MegaKit (Quaternius): paredes, janelas, telhado, chaminé */
const TELH: Record<string, string> = { "4x6": "Roof_RoundTiles_4x6", "4x8": "Roof_RoundTiles_4x8", "4x4": "Roof_RoundTiles_4x4", "6x6": "Roof_RoundTiles_6x6", "6x8": "Roof_RoundTiles_6x8", "6x10": "Roof_RoundTiles_6x10", "8x8": "Roof_RoundTiles_8x8", "8x10": "Roof_RoundTiles_8x10" };
const casaMK = async (pai: THREE.Object3D, x: number, z: number, larg: 2 | 3 | 4, fundo: 2 | 3 | 4 | 5, andares: number, seed: number, ry = 0, ruina = false) => {
  const g = new THREE.Group(); g.position.copy(V(x, 0, z)); g.rotation.y = ry; pai.add(g); const r = rnd(seed * 97 + 13), W = larg * 2, D = fundo * 2, H = 3;
  const lado = async (n: number, f: number, px: (i: number) => [number, number], ry2: number, frente: boolean) => { for (let i = 0; i < n; i++) { const [xx, zz] = px(i); if (ruina && f > 0 && r() < 0.45) continue; const tij = f === 0, fam = tij ? "UnevenBrick" : "Plaster";
      let nome = `Wall_${fam}_Straight`, jan: string | null = null; if (frente && tij && i === Math.floor(n / 2)) nome = `Wall_${fam}_Door_Round`; else if ((frente || r() < 0.5) && (f > 0 || r() < 0.5)) { jan = r() < 0.5 ? "Wide_Round" : "Thin_Round"; nome = `Wall_${fam}_Window_${jan}`; }
      const o = (await peca(nome)).clone(); o.position.set(xx, f * H, zz); o.rotation.y = ry2; g.add(o); if (jan && !ruina) { const w = (await peca(`Window_${jan}1`)).clone(); w.position.set(xx, f * H, zz); w.rotation.y = ry2; g.add(w); } } };
  for (let f = 0; f < andares; f++) { await lado(larg, f, (i) => [-W / 2 + 1 + i * 2, D / 2], 0, true); await lado(larg, f, (i) => [W / 2 - 1 - i * 2, -D / 2], Math.PI, false); await lado(fundo, f, (i) => [W / 2, D / 2 - 1 - i * 2], Math.PI / 2, false); await lado(fundo, f, (i) => [-W / 2, -D / 2 + 1 + i * 2], -Math.PI / 2, false);
    for (const [cx, cz] of [[-W / 2, D / 2], [W / 2, D / 2], [W / 2, -D / 2], [-W / 2, -D / 2]]) { const k = (await peca(f === 0 ? "Corner_Exterior_Brick" : "Corner_Exterior_Wood")).clone(); k.position.set(cx, f * H, cz); k.rotation.y = Math.atan2(cx, cz) - Math.PI / 4; g.add(k); } }
  const topo = andares * H, tk = `${W}x${D}`; if (!ruina && TELH[tk]) { const t = (await peca(TELH[tk])).clone(); t.position.set(0, topo, 0); g.add(t); for (const s of [1, -1]) { const fr = (await peca(`Roof_Front_Brick${W}`)).clone(); fr.position.set(0, topo, s * D / 2); fr.rotation.y = s > 0 ? 0 : Math.PI; g.add(fr); } if (r() < 0.7) { const ch = (await peca("Prop_Chimney")).clone(); ch.position.set(W * 0.22, topo + 1, -D * 0.2); g.add(ch); } }
  if (ruina) { for (let i = 0; i < 6; i++) { const v = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 2 + r() * 3), cor("#1a1410")); v.position.set((r() - 0.5) * W, topo - 0.4 - r() * 1.5, (r() - 0.5) * D); v.rotation.set(r() * 0.8, r() * 3, r() * 0.8); g.add(v); } }
  return g; };
/** cabana de pau-a-pique com teto de palha (aldeias pobres) */
const cabana = (g: THREE.Object3D, x: number, z: number, r: () => number, ry = 0, neve = false) => { const h = new THREE.Group(); h.position.copy(V(x, 0, z)); h.rotation.y = ry; g.add(h); const w = 3 + r() * 2, d = 3 + r() * 1.5, a = 1.8 + r() * 0.5;
  const pm = mt(r() < 0.5 ? "reboco2" : "tabuaEsc"); const p = new THREE.Mesh(new THREE.BoxGeometry(w, a, d), pm); p.position.y = a / 2; h.add(p); const porta = new THREE.Mesh(new THREE.BoxGeometry(0.8, 1.4, 0.06), cor("#1a120a")); porta.position.set(0, 0.7, -d / 2 - 0.03); h.add(porta);
  const tt = new THREE.Mesh(new THREE.ConeGeometry(Math.max(w, d) * 0.82, 2.2 + r(), 4, 1), mt(neve ? "neve" : "palha")); tt.rotation.y = Math.PI / 4; tt.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d)); tt.position.y = a + 1.1; h.add(tt); return h; };
/** pelourinho/fogueira de execução: estaca, feixes de lenha, corrente */
const estaca = (g: THREE.Object3D, x: number, z: number, C: Cenario, acesa = false) => { cil(g, 0.12, 0.1, 4.2, cor("#3a2616"), x, 0, z, 8); const r = rnd(x * 13 + z);
  for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = 0.3 + r() * 1.1, o = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.2 + r() * 0.6, 5), cor(r() < 0.5 ? "#5a4026" : "#4a3018")); o.position.copy(V(x + Math.cos(a) * d, 0.25 + r() * 0.5, z + Math.sin(a) * d)); o.rotation.set(Math.PI / 2 - 0.4 + r() * 0.3, a, 0); g.add(o); }
  const cad = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.025, 5, 12), cor("#3a3a3a", { metalness: 0.7, roughness: 0.4 })); cad.rotation.x = Math.PI / 2; cad.position.copy(V(x, 2.2, z)); g.add(cad);
  if (acesa) (C.luzes ??= []).push([x, 1.2, z, "#ff6a20", 30, 18]); };
/** prensa de tipografia (gráfica de Londres, 1590) */
const prensa = (g: THREE.Object3D, x: number, z: number) => { const m = mt("tabuaEsc"); for (const sx of [-0.7, 0.7]) caixa(g, 0.22, 2.6, 0.22, m, x + sx, 0, z); caixa(g, 1.8, 0.25, 0.4, m, x, 2.4, z); caixa(g, 1.6, 0.25, 0.5, m, x, 1.6, z); caixa(g, 1.2, 0.12, 1.6, m, x, 0.9, z - 0.4); cil(g, 0.05, 0.05, 0.9, cor("#2a2a2a", { metalness: 0.6 }), x, 1.85, z, 6); caixa(g, 1.0, 0.06, 0.06, cor("#2a2a2a"), x + 0.4, 1.95, z - 0.3); };
const varal = (g: THREE.Object3D, x0: number, x1: number, y: number, z: number) => { cil(g, 0.01, 0.01, 0.01, cor("#000"), 0, 0, 0); const n = Math.floor(Math.abs(x1 - x0) / 0.6); for (let i = 0; i < n; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.56), new THREE.MeshStandardMaterial({ map: TEX.papelT(), side: THREE.DoubleSide, roughness: 0.9 })); p.position.copy(V(x0 + i * 0.6 + 0.3, y - 0.3, z)); p.rotation.y = Math.PI; g.add(p); } caixa(g, Math.abs(x1 - x0), 0.02, 0.02, cor("#6a5a40"), (x0 + x1) / 2, y, z); };
/** mastro com roda e figura de lobo (Bedburg, 1589) — sem nada explícito: a "cabeça" é uma silhueta escura contra o céu */
const mastroRoda = (g: THREE.Object3D, x: number, z: number) => { cil(g, 0.14, 0.12, 9, cor("#2a1e14"), x, 0, z, 8); const roda = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.08, 6, 20), cor("#3a2616")); roda.position.copy(V(x, 6.6, z)); g.add(roda);
  for (let k = 0; k < 8; k++) { const s = caixa(g, 0.06, 1.9, 0.06, cor("#3a2616"), x, 5.65, z); s.position.copy(V(x, 6.6, z)); s.rotation.z = (k / 8) * Math.PI; }
  const lobo = new THREE.Group(); lobo.position.copy(V(x, 7.55, z)); g.add(lobo); const mm = cor("#4a3a2a"); const c0 = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.4, 0.3), mm); lobo.add(c0); const cab = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.55, 5), mm); cab.rotation.z = -Math.PI / 2; cab.position.set(0.82, 0.12, 0); lobo.add(cab);
  for (const sx of [-0.45, 0.45]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.4, 0.1), mm); p.position.set(sx, -0.38, 0); lobo.add(p); } const cauda = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.1), mm); cauda.position.set(-0.8, 0.05, 0); cauda.rotation.z = -0.4; lobo.add(cauda);
  const sil = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 8), cor("#0e0a08")); sil.position.copy(V(x, 8.4, z)); g.add(sil); };
/** pedra oca do Bisclavret */
const pedraOca = async (g: THREE.Object3D, x: number, z: number) => { await nat(g, "namaqualand_boulder_05", x, z, 0.9, 1.2); const b = new THREE.Mesh(new THREE.SphereGeometry(0.45, 10, 8), cor("#0a0806")); b.scale.set(1, 0.6, 0.4); b.position.copy(V(x, 0.45, z - 0.9)); g.add(b); };
/** bosque denso do norte: abetos feitos por código, troncos mortos, samambaias, raízes, musgo */
const bosque = async (g: THREE.Object3D, r: () => number, n: number, zMin: number, zMax: number, livre = 5, neve = false) => {
  for (let i = 0; i < n; i++) { const z = zMin + r() * (zMax - zMin), x = (r() - 0.5) * (14 + z * 2.2); if (Math.abs(x) < livre && z < 18) continue; const q = r();
    if (q < 0.5) abeto(g, x, z, 7 + r() * 8, r, neve); else if (q < 0.62) await nat(g, r() < 0.5 ? "dead_tree_trunk" : "dead_quiver_trunk", x, z, 0.9 + r() * 0.6, r() * 6); else if (q < 0.72) carvalho(g, x, z, 0.8 + r() * 0.6, Math.floor(r() * 99));
    else if (q < 0.84) await nat(g, r() < 0.5 ? "pine_sapling_medium" : "fir_sapling", x, z, 1 + r() * 0.8, r() * 6); else if (q < 0.92) await nat(g, ["fern_02", "root_cluster_02", "single_root", "tree_stump_02", "bark_debris_01"][Math.floor(r() * 5)], x, z, 1 + r() * 0.8, r() * 6); else await nat(g, "rock_moss_set_02", x, z, 0.8 + r() * 0.6, r() * 6); } };
const tabuleiro = (g: THREE.Object3D, x: number, z: number, C: Cenario, w = 3) => { caixa(g, w, 0.1, 1.1, mt("tabuaEsc"), x, 0.78, z); for (const sx of [-1, 1]) for (const sz of [-1, 1]) caixa(g, 0.1, 0.78, 0.1, mt("tabuaEsc"), x + sx * (w / 2 - 0.15), 0, z + sz * 0.4); vela3(g, x - w * 0.3, 0.88, z, C, 2.2); vela3(g, x + w * 0.3, 0.88, z, C, 2.2); };

// ---------------- casarões Tudor (Medieval House Pack 01, OpenGameArt, CC0) com materiais pintados aqui ----------------
const CASAS = new Map<string, Promise<THREE.Object3D>>();
const casaGlb = (n: string) => { let p = CASAS.get(n); if (!p) { p = L.loadAsync(`assets/casas/${n}.glb`).then((g) => g.scene); CASAS.set(n, p); } return p; };
const REBOCOS = ["#d8ccb0", "#c8b48a", "#e0d6c0", "#b8a888", "#cfc0a0", "#bca07a", "#d4c4a4"], TELHAS = ["ardosia", "telha", "palha"];
const matCasa = (nome: string, v: number, noite: boolean) => { const b = nome.replace(/\.\d+$/, "").replace(/\d+$/, ""), k = b + v + noite; let m = MAT.get("casa" + k); if (m) return m;
  if (v < 0) { m = b.startsWith("Window") ? cor("#0a0806") : mt(b.startsWith("Plaster") || b.startsWith("DarkPlaster") ? "cinza" : "madeiraV", 1, { color: new THREE.Color("#3a3028") } as any); MAT.set("casa" + k, m); return m; }
  if (b.startsWith("DarkPlaster")) m = mt("reboco2", 1, { color: new THREE.Color(REBOCOS[(v + 3) % 7]).multiplyScalar(0.72) } as any);
  else if (b.startsWith("Plaster")) m = mt("reboco2", 1, { color: new THREE.Color(REBOCOS[v % 7]) } as any);
  else if (b.startsWith("Wood") || b.startsWith("Door")) m = mt("madeiraV", 1, { color: new THREE.Color(v % 3 === 0 ? "#6a4a32" : v % 3 === 1 ? "#3a2618" : "#2a1c14") } as any);
  else if (b.startsWith("RoofTiles")) m = mt(TELHAS[v % 3], 1, { color: new THREE.Color(TELHAS[v % 3] === "palha" ? "#c8b080" : "#ffffff") } as any);
  else if (b.startsWith("Stone")) m = mt("pedra", 1);
  else if (b.startsWith("Window")) m = noite && (v + b.length) % 3 !== 0 ? new THREE.MeshBasicMaterial({ color: "#ffb24a" }) : cor("#1a1e24", { roughness: 0.2, metalness: 0.3 });
  else m = cor("#3a3632", { metalness: 0.5, roughness: 0.6 });
  MAT.set("casa" + k, m); return m; };
/** casarão Tudor de 2–3 andares (16 modelos): n = 1..16; v = variação de cor */
const casaTudor = async (g: THREE.Object3D, x: number, z: number, n: number, ry = 0, s = 1, v = 0, noite = false) => { const nn = String(((n - 1) % 16) + 1).padStart(2, "0"); const o = (await casaGlb("mhp_house" + nn)).clone(true);
  o.traverse((m: any) => { if (m.isMesh) m.material = Array.isArray(m.material) ? m.material.map((q: any) => matCasa(q.name, v, noite)) : matCasa(m.material.name, v, noite); });
  const b = new THREE.Box3().setFromObject(o); o.position.set(-(b.min.x + b.max.x) / 2, -b.min.y - 2.0, -(b.min.z + b.max.z) / 2); const h = new THREE.Group(); h.add(o); h.position.copy(V(x, 0, z)); h.rotation.y = ry; h.scale.setScalar(s); g.add(h); return h; };
/** rua de casarões dos dois lados */
const ruaTudor = async (g: THREE.Object3D, r: () => number, z0: number, n: number, sem: number, noite: boolean, larg = 7) => { for (let i = 0; i < n; i++) { const lado = i % 2 ? 1 : -1, z = z0 + Math.floor(i / 2) * 10.5 + r() * 1.5;
  await casaTudor(g, lado * (larg + 4 + r()), z, 1 + Math.floor(r() * 16), lado * Math.PI / 2 + (r() - 0.5) * 0.1, 0.9 + r() * 0.15, sem + i, noite); } };

const lobo = async (tipo: string, g: THREE.Group, C: Cenario, r: () => number, sem: number, nomeLuz: string, noite: boolean, lz: { mar: string },
  INT: (zf: number, lg: number, alt: number, tex: string, piso: string, rep?: number) => THREE.Material, INTERIOR: (sol: [number, number, number], corSol: string, forca: number, amb: number, neb: [string, number, number]) => void): Promise<boolean> => {
  switch (tipo) {
    // ===================== INTERIORES =====================
    case "salaoSaxao": { // salão anglo-saxão (leis de Canuto): tábuas escuras, lareira no centro, mesa comprida, escudos e peles, fumaça
      const zf = 16 + r() * 4; INT(zf, 8, 6, "tabuaEsc", "palhaChao", 0.4); tesouras(g, 8, 6, -2, zf, 2.6); fogueira(g, (r() - 0.5) * 2, 9 + r() * 3, C, 22); tabuleiro(g, -4.5, 12, C, 5); tabuleiro(g, 4.5, 12, C, 5);
      for (let i = 0; i < 6; i++) { const sx = i % 2 ? 1 : -1, z = 4 + i * 2.4; const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.06, 16), cor(["#7a1e14", "#1e3a6a", "#c8a040"][i % 3])); sh.rotation.z = Math.PI / 2; sh.position.copy(V(sx * 7.6, 2.8, z)); g.add(sh); }
      tapecaria(g, 0, 3.4, zf - 0.3, "liso", "#6a1a14", 1.4, Math.PI); for (const sx of [-1, 1]) tocha(g, sx * 7.4, 2.2, zf - 4, C, 7); INTERIOR([-4, 10, 4], "#ffc890", 1.2, 0.7, ["#2a1a10", 8, 40]); break; }
    case "estudo": { // estúdio de Geraldo de Gales: pedra, mesa de escrita, livros, vela, janela com luar ou sol frio
      const zf = 8 + r() * 2; INT(zf, 5, 5, "pedra", "lajes", 0.5); await nat(g, "WoodenTable_01", (r() - 0.5) * 1.5, 7, 1.0, Math.PI); await nat(g, "wooden_bookshelf_worn", -3.6, zf - 0.6, 1.1, Math.PI); await nat(g, "wooden_stool_01", 0.8, 6, 1, 0);
      vela3(g, -0.3, 0.8, 7, C, 3); vela3(g, 0.5, 0.8, 7.2, C, 2.4); const jan = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.2), new THREE.MeshBasicMaterial({ color: noite ? "#3a4a7a" : "#c8d0d8" })); jan.position.copy(V(2.6, 2.4, zf - 0.26)); g.add(jan);
      (C.luzes ??= []).push([2.6, 2.6, zf - 1.2, noite ? "#7a8ac8" : "#d8e0f0", 6, 9]); INTERIOR([4, 8, 6], noite ? "#7a8ac8" : "#e0e8f0", 0.9, 0.5, ["#14100c", 6, 28]); break; }
    case "camara": { // câmara do castelo bretão: cama gótica, tapeçaria de arminho, lareira, janela estreita
      const zf = 9 + r() * 2; INT(zf, 6, 5.5, "pedra", "lajes", 0.5); await nat(g, "GothicBed_01", 3 + r(), zf - 1.6, 1.1, Math.PI); await nat(g, "vintage_cabinet_01", -4.6, zf - 0.6, 1, Math.PI);
      tapecaria(g, -1.5, 3.2, zf - 0.3, "arminho", undefined, 1.2, Math.PI); tapecaria(g, 1.5, 3.2, zf - 0.3, "arminho", undefined, 1.2, Math.PI); braseiro(g, -3, 6.5, C, 10); candelabro(g, 1.2, 6, C, 1.5); tapeteChao(g, 0, 5, 4, 3);
      INTERIOR([-3, 9, 5], "#ffd8a8", 1.0, 0.55, ["#1a120c", 7, 30]); break; }
    case "corteRei": { // salão do rei (Bretanha): trono, estandartes de leões/arminho, lustres, colunas, tapete
      const zf = 20 + r() * 4, lg = 8; INT(zf, lg, 9, "pedra", "lajes", 0.4); arcada(g, -5.2, zf - 20, 8, 2.6, 5.5, Math.PI / 2, "pedra", 0.6); arcada(g, 5.2, zf - 20, 8, 2.6, 5.5, Math.PI / 2, "pedra", 0.6);
      bloco(g, 4, 0.5, 2.5, mt("pedra"), 0, 0, zf - 2.2, 2); caixa(g, 1.3, 2.6, 0.3, cor("#5a1a14"), 0, 0.5, zf - 1.4); caixa(g, 1.5, 1.0, 1.0, cor("#3a2414"), 0, 0.5, zf - 1.9);
      tapecaria(g, -3, 4.5, zf - 0.3, "leoes", undefined, 1.6, Math.PI); tapecaria(g, 3, 4.5, zf - 0.3, "arminho", undefined, 1.6, Math.PI); tapeteChao(g, 0, zf / 2, 2.6, zf - 4);
      await nat(g, "Chandelier_01", -2.5, zf * 0.5, 1.6, 0, 5.5); await nat(g, "Chandelier_01", 2.5, zf * 0.7, 1.6, 0, 5.5); (C.luzes ??= []).push([-2.5, 5.2, zf * 0.5, "#ffc070", 10, 12], [2.5, 5.2, zf * 0.7, "#ffc070", 10, 12]);
      for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) tocha(g, sx * (lg - 0.4), 2.6, 4 + k * 6, C, 6); INTERIOR([6, 14, 4], "#ffe0b0", 1.3, 0.75, ["#20160e", 10, 50]); break; }
    case "corteImp": { // corte do imperador Oto IV: ouro, águias negras, lustre grande, colunas de mármore, trono alto
      const zf = 22 + r() * 4, lg = 9; INT(zf, lg, 11, "marmore", "piso", 0.5); for (const sx of [-1, 1]) for (let k = 0; k < 5; k++) { cil(g, 0.45, 0.45, 9, mt("marmore"), sx * 5.5, 0, 2 + k * 4, 14); cil(g, 0.6, 0.6, 0.5, OURO(), sx * 5.5, 9, 2 + k * 4, 14); }
      bloco(g, 5, 0.8, 3, mt("marmore"), 0, 0, zf - 2.5, 2); caixa(g, 1.6, 3.2, 0.3, OURO(), 0, 0.8, zf - 1.5); caixa(g, 1.6, 1.0, 1.0, cor("#6a1a24"), 0, 0.8, zf - 2.0);
      for (const sx of [-1, 1]) tapecaria(g, sx * 3.2, 5, zf - 0.3, "aguia", "#e8c040", 2, Math.PI); tapeteChao(g, 0, zf / 2, 3, zf - 4); await nat(g, "Chandelier_03", 0, zf * 0.55, 2.2, 0, 6.5); (C.luzes ??= []).push([0, 6.2, zf * 0.55, "#ffd080", 16, 16]);
      for (let k = 0; k < 4; k++) candelabro(g, (k % 2 ? 1 : -1) * 3.6, 4 + k * 4, C, 1.8); INTERIOR([8, 16, 4], "#fff0d0", 1.4, 0.8, ["#2a2014", 12, 60]); break; }
    case "medico": { // estudo de um médico grego (Paulo de Egina): arcos, rolos de pergaminho, lamparina a óleo, frascos, mosaico
      const zf = 10 + r() * 3; INT(zf, 6, 6, "reboco", "mosaico", 0.4); arcada(g, 0, zf - 0.4, 3, 2.6, 4, 0, "calcario", 0.4, true); await nat(g, "gallinera_table", -1, 6.5, 1.1, 0); await nat(g, "vintage_oil_lamp", -1.2, 6.5, 1.3, 0, 0.92);
      for (let i = 0; i < 6; i++) jarro(g, 2.5 + (r() - 0.5) * 2, zf - 1.5 - r() * 2, 0.6 + r() * 0.5, r() < 0.5 ? "#6a8a7a" : "#a8623a"); (C.luzes ??= []).push([-1.2, 1.5, 6.5, "#ffb860", 6, 8]);
      INTERIOR([-6, 14, 2], "#fff0d8", 1.5, 0.75, ["#2a2218", 10, 40]); break; }
    case "tribunal": { // tribunal do inquisidor (Poligny, 1521): pedra escura, mesa com pano negro, crucifixo, velas, banco do réu
      const zf = 11 + r() * 3; INT(zf, 7, 7, "pedraEsc", "lajes", 0.5); caixa(g, 5, 0.9, 1.4, cor("#141010"), 0, 0, zf - 3); for (let k = -2; k <= 2; k++) vela3(g, k * 0.9, 0.9, zf - 3, C, 2.2);
      const cr = new THREE.Group(); cr.position.copy(V(0, 3.4, zf - 0.3)); g.add(cr); const mc = cor("#2a1a10"); const a1 = new THREE.Mesh(new THREE.BoxGeometry(0.16, 2.2, 0.1), mc); cr.add(a1); const a2 = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.16, 0.1), mc); a2.position.y = 0.4; cr.add(a2);
      await nat(g, "painted_wooden_bench", 0, 6, 1, 0); for (const sx of [-1, 1]) tocha(g, sx * 6.6, 2.4, zf - 2, C, 6); INTERIOR([0, 12, -2], "#c8c0b8", 0.7, 0.4, ["#0c0a0a", 6, 30]); break; }
    case "masmorra": { // masmorra de interrogatório (Bedburg, 1589): abóbada baixa, correntes, braseiro, grade, palha
      const zf = 9 + r() * 2; INT(zf, 5, 4.2, "pedraEsc", "palhaChao", 0.5); for (let k = -3; k <= 3; k++) { const arco = new THREE.Mesh(new THREE.TorusGeometry(5, 0.25, 6, 20, Math.PI), mt("pedraEsc")); arco.position.copy(V(0, 0.2, 2 + (k + 3) * 1.4)); g.add(arco); }
      braseiro(g, 1.8, 6.5, C, 14); for (let i = 0; i < 4; i++) { const c0 = cil(g, 0.02, 0.02, 1.2, cor("#3a3a3a", { metalness: 0.7 }), -4.6, 1.8, 4 + i * 1.3, 4); void c0; } for (let i = 0; i < 9; i++) cil(g, 0.04, 0.04, 3, cor("#2a2a2a", { metalness: 0.6 }), -1.6 + i * 0.4, 0, zf - 0.6, 6);
      INTERIOR([-2, 6, 3], "#a8b0c8", 0.5, 0.3, ["#080606", 5, 22]); break; }
    case "grafica": { // gráfica de Londres (1590): prensa de madeira, folhas penduradas secando, tipos, janela de chumbo
      const zf = 10 + r() * 2; INT(zf, 6, 5, "painel", "tabua", 0.5); prensa(g, -1.5, 7.5); prensa(g, 2.5, zf - 1.5); for (let k = 0; k < 3; k++) varal(g, -5, 5, 3.6, 3 + k * 2.2); await nat(g, "WoodenTable_02", 3, 5.5, 1, 0); tabuleiro(g, -3.8, 5, C, 2);
      (C.luzes ??= []).push([4.5, 3, 4, "#e8ecf0", 8, 10]); INTERIOR([10, 10, 2], "#e8e4dc", 1.2, 0.7, ["#2a2420", 8, 34]); break; }
    case "parlamento": { // Parlamento (Paris/Bordeaux): painéis de carvalho, bancos, juízes de vermelho, tapeçaria de lírios, janelas altas
      const zf = 16 + r() * 3, lg = 8; INT(zf, lg, 8, "painel", "tabua", 0.4); bloco(g, 10, 1.0, 2.4, mt("tabuaEsc"), 0, 0, zf - 2, 2); caixa(g, 9, 1.1, 0.3, mt("painel"), 0, 1.0, zf - 3.1);
      for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) await nat(g, "painted_wooden_bench", sx * 4.5, 4 + k * 2.6, 1, sx * Math.PI / 2); tapecaria(g, 0, 5, zf - 0.3, "lirio", undefined, 2.2, Math.PI); tapecaria(g, -4.5, 5, zf - 0.3, "lirio", undefined, 1.6, Math.PI); tapecaria(g, 4.5, 5, zf - 0.3, "lirio", undefined, 1.6, Math.PI);
      for (const sx of [-1, 1]) { const j = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 3.4), new THREE.MeshBasicMaterial({ color: "#d8dce4" })); j.position.copy(V(sx * (lg - 0.27), 4.2, zf * 0.5)); j.rotation.y = -sx * Math.PI / 2; g.add(j); (C.luzes ??= []).push([sx * (lg - 1.5), 4.5, zf * 0.5, "#dfe6f0", 9, 12]); }
      INTERIOR([10, 14, 6], "#f0ece4", 1.3, 0.75, ["#241a12", 10, 50]); break; }
    case "celaMosteiro": { // cela do mosteiro franciscano (Bordeaux): parede caiada, catre de palha, janelinha com luar, cruz simples
      const zf = 7 + r(); INT(zf, 4, 4.5, "reboco2", "lajes", 0.5); caixa(g, 2.2, 0.4, 1.0, mt("feno2"), -2.4, 0, zf - 1); const j = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.9), new THREE.MeshBasicMaterial({ color: noite ? "#4a5a8a" : "#d8e0e8" })); j.position.copy(V(1, 3, zf - 0.26)); g.add(j);
      const cr = new THREE.Group(); cr.position.copy(V(-1, 2.6, zf - 0.28)); g.add(cr); const mc = cor("#3a2a1a"); cr.add(new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.8, 0.05), mc)); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.08, 0.05), mc); b2.position.y = 0.16; cr.add(b2);
      (C.luzes ??= []).push([1, 2.6, zf - 1.5, noite ? "#8090d0" : "#e8eef4", 6, 8]); INTERIOR([1, 6, 8], noite ? "#8a9ad8" : "#e8eef4", 0.8, 0.35, ["#0a0a0e", 5, 20]); break; }
    case "hospital": { // hospital de Saint-Germain (Paris, 1598): sala comprida, camas de madeira em fila, freiras, velas
      const zf = 22 + r() * 3; INT(zf, 7, 7, "reboco2", "lajes", 0.4); tesouras(g, 7, 7, -2, zf, 3); for (const sx of [-1, 1]) for (let k = 0; k < 5; k++) { caixa(g, 1.0, 0.5, 2.0, mt("tabuaEsc"), sx * 5.2, 0, 3 + k * 3.6); caixa(g, 0.9, 0.12, 1.8, cor("#d8d0c0"), sx * 5.2, 0.5, 3 + k * 3.6); vela3(g, sx * 4.2, 0, 4.5 + k * 3.6, C, 1.6); }
      INTERIOR([0, 14, 2], "#e8e0d0", 1.0, 0.6, ["#1a1612", 8, 50]); break; }
    // ===================== EXTERIORES =====================
    case "florestaIrl": { // floresta da Irlanda à noite: abetos, troncos mortos, samambaias, musgo, fogueira na clareira, neblina
      terreno(g, -200, 200, -40, 160, "musgoChao", 1.4 + r(), sem, 0.14, 10, 10); await bosque(g, r, 110, 6, 80, 5.5); fogueira(g, 0, 10, C, 20); montes(g, 150, 40, sem + 3, "musgoChao");
      for (let i = 0; i < 4; i++) await nat(g, "fern_02", (r() < 0.5 ? -1 : 1) * (3 + r() * 3), 7 + r() * 6, 1.2, r() * 6); C.neblina = noite ? ["#0c1018", 8, 60] : ["#7a8478", 10, 80]; break; }
    case "vilaNeve": { // aldeia na neve (lobos no inverno): cabanas de palha com neve, cercado de ovelhas, pegadas, abetos nevados
      neveChao(g, -200, 200, -40, 160, sem); for (let i = 0; i < 9; i++) { const x = (r() - 0.5) * 50, z = 16 + r() * 30; if (Math.abs(x) < 6) continue; cabana(g, x, z, r, r() * 6, true); } cerca(g, -5, 8, 5, 8); cerca(g, -5, 14, 5, 14); cerca(g, -5, 8, -5, 14); cerca(g, 5, 8, 5, 14);
      for (let i = 0; i < 30; i++) { const p = new THREE.Mesh(new THREE.CircleGeometry(0.07, 6), cor("#8a96a8")); p.rotation.x = -Math.PI / 2; p.position.copy(V(-8 + i * 0.5 + Math.sin(i) * 0.2, 0.03, 4 + i * 0.35 + (i % 2) * 0.2)); g.add(p); }
      for (let i = 0; i < 30; i++) { const x = (r() - 0.5) * 140, z = 30 + r() * 60; if (Math.abs(x) < 12) continue; abeto(g, x, z, 7 + r() * 7, r, true); } montes(g, 140, 50, sem + 2, "neve"); break; }
    case "parisPorta": { // Paris, 1439: muralha com a porta Saint-Antoine, torres redondas, casas de enxaimel, neve suja, lobos
      terreno(g, -200, 200, -40, 160, r() < 0.5 ? "neve" : "lama", 1, sem, 0.12, 12, 10); muralha(g, -60, 30, -5, 30, 10, 3, "calcario"); muralha(g, 5, 30, 60, 30, 10, 3, "calcario"); torreQ(g, -6.5, 30, 6, 16, "calcario"); torreQ(g, 6.5, 30, 6, 16, "calcario");
      for (let i = 0; i < 6; i++) await casaTudor(g, (i < 3 ? -1 : 1) * (11 + (i % 3) * 11), 16 + r() * 6, 1 + Math.floor(r() * 16), (r() - 0.5) * 0.3, 1, sem + i, noite); for (let i = 0; i < 5; i++) cabana(g, (r() - 0.5) * 60, 40 + r() * 10, r, r() * 6, nomeLuz.startsWith("neve"));
      tocha(g, -3.6, 4, 28.8, C, 9); tocha(g, 3.6, 4, 28.8, C, 9); break; }
    case "campoIngles": { // condados do oeste da Inglaterra (1281): colinas verdes, cercas de pedra, carvalhos, caçadores
      terreno(g, -300, 300, -40, 160, "capimVerde", 3, sem, 0.1, 18, 10); montes(g, 120, 50 + r() * 40, sem + 4); for (let i = 0; i < 4; i++) { const z = 14 + i * 10; muralha(g, -80, z, -8 - r() * 4, z + r() * 3, 1.0, 0.6, "pedra"); }
      for (let i = 0; i < 20; i++) { const x = (r() - 0.5) * 120, z = 16 + r() * 60; if (Math.abs(x) < 9) continue; carvalho(g, x, z, 0.8 + r() * 0.8, Math.floor(r() * 99)); } if (r() < 0.6) await igreja(g, 30 + r() * 10, 60, 14, 7, 0.4, true, false); break; }
    case "costaIrl": { // costa da Irlanda: falésias verdes, mar cinzento, ruínas de capela, cruz celta
      terreno(g, -200, 200, -40, 26, "capimVerde", 2, sem, 0.12, 14, 4); mar(g, -400, 400, 26, 500, lz.mar, sem, -6, 0.3); await nat(g, "coastal_cliff_01", (r() < 0.5 ? -1 : 1) * (40 + r() * 20), 60, 1, r() * 6, -8);
      await nat(g, "coast_rocks_01", 14 + r() * 8, 28, 1.2, r() * 6, -5); cruzAlta(g, (r() < 0.5 ? -1 : 1) * (6 + r() * 4), 14 + r() * 6, 1.3); for (let i = 0; i < 3; i++) bloco(g, 3 + r() * 3, 2 + r() * 2, 0.6, mt("pedra"), -12 + i * 4, 0, 20 + r() * 4, 2.5, r()); break; }
    case "castelo": { // castelo na Bretanha: forte de pedra (modular_fort_01), fosso seco, bosque, estandarte de arminho
      terreno(g, -300, 300, -40, 160, "grama", 2.5, sem, 0.1, 14, 10); await nat(g, "modular_fort_01", (r() < 0.5 ? -1 : 1) * (14 + r() * 10), 70 + r() * 15, 1.2, Math.PI + (r() - 0.5) * 0.8); await bosque(g, r, 40, 14, 70, 9);
      for (let i = 0; i < 3; i++) bandeira(g, -8 + i * 8, 26, 8, "arminho", undefined, 1.6); montes(g, 140, 40, sem + 5); await pedraOca(g, (r() < 0.5 ? -1 : 1) * (4 + r() * 2), 10 + r() * 2); break; }
    case "cacaReal": { // a caçada do rei: bosque de outono, folhas no chão, troncos, raios de sol entre as árvores
      terreno(g, -200, 200, -40, 160, "folhas", 1.6, sem, 0.14, 10, 10); for (let i = 0; i < 70; i++) { const z = 6 + r() * 70, x = (r() - 0.5) * (14 + z * 2); if (Math.abs(x) < 6 && z < 20) continue; if (r() < 0.65) carvalho(g, x, z, 0.9 + r() * 0.8, Math.floor(r() * 999), true); else await nat(g, r() < 0.5 ? "tree_stump_02" : "dead_tree_trunk_02", x, z, 1 + r() * 0.5, r() * 6); }
      montes(g, 140, 40, sem + 6, "folhas"); C.neblina = ["#b89a70", 14, 90]; break; }
    case "auvergne": { // a Auvergne: planalto vulcânico, morros arredondados, pedras negras, neve e lua, pastos ralos
      terreno(g, -300, 300, -40, 200, nomeLuz.startsWith("neve") ? "neve" : "gramaSeca", 3, sem, 0.08, 16, 10); await nat(g, "mountainside", (r() - 0.5) * 80, 150, 1.6 + r() * 0.6, r() * 6, -6);
      for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(16 + r() * 14, 20, 10, 0, 6.29, 0, Math.PI / 2), mt(i % 2 ? "pedraEsc" : nomeLuz.startsWith("neve") ? "neve" : "gramaSeca", 3)); m.scale.y = 0.5 + r() * 0.25; m.position.copy(V((i - 2.5) * 40 + (r() - 0.5) * 16, -2, 55 + r() * 45)); g.add(m); }
      for (let i = 0; i < 22; i++) { const x = (r() - 0.5) * 60, z = 8 + r() * 36; if (Math.abs(x) < 5 && z < 16) continue; await nat(g, ["namaqualand_boulder_02", "boulder_01", "rock_07", "rock_09"][Math.floor(r() * 4)], x, z, 0.8 + r() * 1.4, r() * 6); }
      for (let i = 0; i < 12; i++) abeto(g, (r() < 0.5 ? -1 : 1) * (10 + r() * 40), 20 + r() * 40, 6 + r() * 6, r, nomeLuz.startsWith("neve")); break; }
    case "clareira": { // clareira de lenhador: tocos cortados, toras empilhadas, machado na tora, cabana, bosque fechado em volta
      terreno(g, -200, 200, -40, 160, nomeLuz.startsWith("neve") ? "neve" : "musgoChao", 1.2, sem, 0.14, 10, 10); await bosque(g, r, 80, 16, 80, 8, nomeLuz.startsWith("neve"));
      for (let i = 0; i < 6; i++) await nat(g, "tree_stump_01", (r() - 0.5) * 14, 6 + r() * 10, 1 + r() * 0.4, r() * 6); for (let i = 0; i < 7; i++) { const o = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 3.4, 8), mt("tabuaEsc")); o.rotation.z = Math.PI / 2; o.position.copy(V(-5 + (i % 4) * 0.1, 0.24 + Math.floor(i / 4) * 0.42, 13 + (i % 4) * 0.46)); g.add(o); }
      cabana(g, 6 + r() * 3, 18, r, -0.4, nomeLuz.startsWith("neve")); break; }
    case "tumulos2": { // cemitério antigo à noite (os doentes que vagam entre os túmulos): sarcófagos de pedra, estelas, árvores secas
      terreno(g, -200, 200, -40, 160, "terraSeca", 1.4, sem, 0.12, 10, 10); for (let i = 0; i < 22; i++) { const x = (r() - 0.5) * 40, z = 6 + r() * 34; if (Math.abs(x) < 3 && z < 12) continue; if (r() < 0.5) sarcofago(g, x, z, r() * 0.6, r() < 0.2, 0.9); else caixa(g, 0.5, 1.2 + r() * 0.8, 0.18, mt("calcario"), x, 0, z, (r() - 0.5) * 0.4); }
      for (let i = 0; i < 6; i++) await nat(g, r() < 0.5 ? "dead_quiver_trunk" : "dead_tree_trunk", (r() - 0.5) * 50, 14 + r() * 30, 1 + r() * 0.5, r() * 6); montes(g, 140, 30, sem + 9, "terraSeca"); C.neblina = noite ? ["#101420", 8, 60] : ["#8a8480", 12, 80]; break; }
    case "montanhaB": { // montanhas da Borgonha (Poligny): pasto em encosta, rochas, pinheiros, ovelhas, tempestade
      terreno(g, -300, 300, -40, 200, "capim", 4, sem, 0.08, 16, 12); await nat(g, "namaqualand_cliff_01", (r() < 0.5 ? -1 : 1) * (30 + r() * 20), 70, 1.2, r() * 6, -2); await nat(g, "rock_face_02", (r() < 0.5 ? -1 : 1) * (12 + r() * 8), 30, 0.8, r() * 6);
      for (let i = 0; i < 40; i++) { const z = 12 + r() * 70, x = (r() - 0.5) * (20 + z * 2); if (Math.abs(x) < 7 && z < 24) continue; abeto(g, x, z, 7 + r() * 9, r); } for (let i = 0; i < 14; i++) { const x = (r() - 0.5) * 40, z = 8 + r() * 26; if (Math.abs(x) < 4 && z < 14) continue; await nat(g, r() < 0.5 ? "boulder_01" : "rock_moss_set_01", x, z, 0.7 + r() * 1.2, r() * 6); } cerca(g, -12, 16, -4, 18); montes(g, 160, 80, sem + 1); break; }
    case "praca": { // praça de execução (Dole/Poligny): estaca com lenha, casas de enxaimel, multidão, igreja ao fundo
      terreno(g, -200, 200, -40, 160, "lama", 0.6, sem, 0.14, 12, 10); plano(g, -14, 14, -6, 34, "lajes", 0.02, 0.25); estaca(g, (r() - 0.5) * 2, 12 + r() * 2, C, noite || r() < 0.5);
      await ruaTudor(g, r, 4, 8, sem, noite, 8); await igreja(g, (r() - 0.5) * 10, 40, 16, 8, 0, true, false); break; }
    case "dole": { // Dole e o Franco-Condado: rio, ponte de pedra, colina com igreja, aldeões com forcados e tochas
      terreno(g, -300, 300, -40, 160, "capim", 2, sem, 0.1, 14, 10); mar(g, -300, 300, 24, 34, "#2a3a44", sem, -0.4, 0.05); ponteRomana(g, (r() < 0.5 ? -1 : 1) * (30 + r() * 10), 29, 5, 6, 5);
      for (let i = 0; i < 9; i++) await casaTudor(g, (r() - 0.5) * 90, 44 + r() * 16, 1 + Math.floor(r() * 16), r() * 6, 1, sem + i, noite); await igreja(g, (r() - 0.5) * 20, 62, 18, 8, 0, true, false); montes(g, 140, 40, sem + 2); for (let i = 0; i < 10; i++) carvalho(g, (r() < 0.5 ? -1 : 1) * (8 + r() * 30), 10 + r() * 12, 0.8 + r() * 0.5, Math.floor(r() * 999)); break; }
    case "bedburg": { // Bedburg depois da guerra: casas queimadas, ruínas, lama, cinzas, fumaça, campo abandonado
      terreno(g, -200, 200, -40, 160, r() < 0.5 ? "cinza" : "lama", 1, sem, 0.12, 12, 10); for (let i = 0; i < 12; i++) { const sx = i % 2 ? 1 : -1, x = sx * (8 + r() * 26), z = 12 + r() * 34; await casaTudor(g, x, z, 1 + Math.floor(r() * 16), r() * 6, 1, r() < 0.75 ? -1 : sem + i, false); } for (let i = 0; i < 14; i++) { const v = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.22, 2 + r() * 3), cor("#16100c")); v.position.copy(V((r() - 0.5) * 24, 0.15, 8 + r() * 20)); v.rotation.set(0, r() * 3, 0); g.add(v); }
      for (let i = 0; i < 6; i++) await nat(g, "dead_tree_trunk_02", (r() - 0.5) * 60, 10 + r() * 40, 1 + r() * 0.4, r() * 6); cerca(g, -6, 9, -2, 10); fogueira(g, 8 + r() * 4, 16, C, 10); C.neblina = ["#3a3836", 16, 95]; break; }
    case "vale": { // o vale onde Stumpp disse ter deixado o cinto: riacho, pedras, juncos, homens com tochas procurando
      terreno(g, -300, 300, -40, 200, "musgoChao", 6, sem, 0.08, 10, 12, "lados"); mar(g, -2, 2, -40, 200, "#1a2430", sem, -0.3, 0.03); juncos(g, -2.4, 10, 14, r); juncos(g, 2.6, 16, 12, r);
      for (let i = 0; i < 12; i++) await nat(g, r() < 0.5 ? "rock_moss_set_01" : "boulder_01", (r() < 0.5 ? -1 : 1) * (3 + r() * 10), 6 + r() * 40, 0.5 + r() * 0.6, r() * 6); await bosque(g, r, 40, 20, 90, 12); break; }
    case "execucao": { // campo de execução fora de Bedburg: mastro com roda e a figura do lobo, multidão, céu escuro
      terreno(g, -300, 300, -40, 160, "lama", 1.5, sem, 0.1, 14, 10); mastroRoda(g, (r() - 0.5) * 2, 18 + r() * 4); for (let i = 0; i < 5; i++) await casaTudor(g, (r() - 0.5) * 90, 50 + r() * 12, 1 + Math.floor(r() * 16), r() * 6, 1, sem + i, noite); montes(g, 140, 30, sem + 3); break; }
    case "gasconha": { // Gasconha (1603): campos dourados, rebanho, pinheiros-bravos, casa de pedra, céu de verão
      terreno(g, -300, 300, -40, 160, "trigo", 1.6, sem, 0.1, 14, 10); for (let i = 0; i < 20; i++) { const x = (r() - 0.5) * 140, z = 30 + r() * 60; if (Math.abs(x) < 10) continue; await nat(g, r() < 0.5 ? "pine_sapling_medium" : "island_tree_02", x, z, 1.6 + r(), r() * 6); }
      cabana(g, (r() < 0.5 ? -1 : 1) * (12 + r() * 6), 26, r, r()); cerca(g, -14, 12, -6, 12); montes(g, 140, 30, sem + 4, "trigo"); break; }
    case "bordeaux": { // Bordeaux: cais do Garona, navios, casas de pedra, igreja grande ao fundo
      terreno(g, -200, 200, -40, 22, "lajes", 0.3, sem, 0.2, 12, 4); mar(g, -400, 400, 22, 400, "#3a4a50", sem, -0.3, 0.12); for (let i = 0; i < 3; i++) barco(g, (r() - 0.5) * 40, 28 + r() * 12, r() * 6);
      for (let i = 0; i < 6; i++) await casaTudor(g, (i < 3 ? -1 : 1) * (11 + (i % 3) * 10), 6 + r() * 4, 1 + Math.floor(r() * 16), Math.PI / 2 * (i < 3 ? 1 : -1), 1, sem + i, noite); break; }
    case "ruaTudor": { // rua de casarões Tudor (cidade alemã/francesa, séc. XVI): lama, lanternas, poço, neblina entre as casas
      terreno(g, -200, 200, -40, 160, r() < 0.5 ? "lama" : "lajes", 0.4, sem, 0.14, 12, 10); await ruaTudor(g, r, 2, 10, sem, noite, 6.5); for (let k = 0; k < 4; k++) tocha(g, (k % 2 ? 1 : -1) * 5.6, 3, 6 + k * 9, C, noite ? 9 : 3);
      if (r() < 0.6) await nat(g, "stone_fire_pit", (r() - 0.5) * 3, 20, 1, 0); C.neblina = noite ? ["#141826", 10, 70] : ["#9a9890", 14, 90]; break; }
    case "colinaLua": { // colina nua com uma árvore morta contra a lua (abertura e final)
      terreno(g, -300, 300, -40, 200, "gramaSeca", 3, sem, 0.08, 10, 14); await nat(g, "dead_tree_trunk", (r() - 0.5) * 6, 20 + r() * 6, 1.6, r() * 6); for (let i = 0; i < 20; i++) { const x = (r() - 0.5) * 160, z = 40 + r() * 60; abeto(g, x, z, 6 + r() * 8, r); } montes(g, 160, 40, sem + 7, "gramaSeca"); break; }
    default: return false;
  }
  return true;
};
