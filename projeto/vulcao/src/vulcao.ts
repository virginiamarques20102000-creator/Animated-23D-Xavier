// Cenários 3D de dentro de um vulcão ("30 dias dentro de um vulcão"). Paredes, falésias e pedras são fotogrametria do
// Poly Haven (CC0) escurecidas para parecer basalto; lava feita por código (textura de crosta + brilho próprio).
// Toda lava tem userData.lava = 1: a placa grava também uma máscara da lava, que o vídeo anima (lava que corre e pulsa).
// O id de um cenário é "tipo.semente@luz"; a semente muda o arranjo, a luz muda o céu. Nenhum id se repete no filme.
// Coordenadas do motor 2.5D: x direita, y cima, z para longe da câmera (no three: z = -z).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";

const L = new GLTFLoader();
const NAT = new Map<string, Promise<{ o: THREE.Object3D; tam: THREE.Vector3; base: number }>>();
/** modelo do Poly Haven com o tamanho medido (caixa) */
const natureza = (n: string) => { let p = NAT.get(n); if (!p) { p = L.loadAsync(`assets/ph/${n}/1k/${n}_1k.gltf`).then((g) => { const o = g.scene; o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), tam = b.getSize(new THREE.Vector3());
  const c = b.getCenter(new THREE.Vector3()); const w = new THREE.Group(); o.position.set(-c.x, -b.min.y, -c.z); w.add(o); o.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return { o: w, tam, base: b.min.y }; }); NAT.set(n, p); } return p; };
const HDR = new Map<string, Promise<THREE.Texture>>();
export const ceu = (n: string) => { let p = HDR.get(n); if (!p) { p = new HDRLoader().loadAsync(`assets/hdr/${n}.hdr`).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; }); HDR.set(n, p); } return p; };
export const rnd = (s: number) => { s = Math.floor(Math.abs(s) * 9301 + 49297) % 2147483647 || 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); };
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, -z);

// tinta de basalto: escurece e esfria a cor da fotogrametria (mantém a textura e o relevo)
const TINTA = new Map<string, THREE.Material>();
const tingir = (m: THREE.MeshStandardMaterial, cor: string) => { const k = m.uuid + cor; let t = TINTA.get(k) as THREE.MeshStandardMaterial; if (!t) { t = m.clone(); t.color = new THREE.Color(cor); t.roughness = 0.95; TINTA.set(k, t); } return t; };
type OpR = { ry?: number; y?: number; eixo?: "h" | "w" | "d"; cor?: string; rx?: number; rz?: number; esticaY?: number; frente?: boolean; ladoX?: number };
/** coloca um modelo com o tamanho pedido em metros (altura, largura ou fundo) */
const rocha = async (g: THREE.Object3D, n: string, x: number, z: number, alvo: number, op: OpR = {}) => { const { o, tam } = await natureza(n); const c = o.clone(true);
  const ref = op.eixo === "w" ? tam.x : op.eixo === "d" ? tam.z : tam.y, s = alvo / Math.max(0.01, ref); c.scale.set(s, s * (op.esticaY ?? 1), s); c.position.copy(V(x + (op.ladoX ? op.ladoX * tam.z * s / 2 : 0), op.y ?? 0, z + (op.frente ? tam.z * s / 2 : 0))); c.rotation.set(op.rx ?? 0, op.ry ?? 0, op.rz ?? 0);
  const cor = op.cor ?? "#6e645c"; c.traverse((m: any) => { if (m.isMesh) m.material = tingir(m.material, cor); }); g.add(c); return c; };

// ---------------- texturas pintadas ----------------
const TX = new Map<string, THREE.Texture>();
const pinta = (k: string, w: number, h: number, f: (c: CanvasRenderingContext2D, r: () => number) => void) => {
  let t = TX.get(k); if (t) return t; const cv = document.createElement("canvas"); cv.width = w; cv.height = h; const c = cv.getContext("2d")!; f(c, rnd(k.length * 31 + k.charCodeAt(0)));
  t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; TX.set(k, t); return t; };
/** lava: placas de crosta escura (Voronoi, sem emenda) separadas por rachaduras incandescentes; crosta = quanto da superfície está fria */
const texLava = (k: string, crosta: number) => pinta("lava" + k + crosta, 1024, 1024, (c, r) => {
  const N = 1024, G = 9, cel = N / G, pts: [number, number][][] = [];
  for (let i = 0; i < G * G; i++) { const q: [number, number][] = []; const n = 1 + (r() < 0.5 ? 1 : 0); for (let j = 0; j < n; j++) q.push([((i % G) + r()) * cel, (Math.floor(i / G) + r()) * cel]); pts.push(q); }
  const img = c.createImageData(N, N), d = img.data, ruido = (x: number, y: number) => Math.sin(x * 0.031 + Math.sin(y * 0.017) * 3) * Math.cos(y * 0.027 + Math.sin(x * 0.013) * 2.5);
  const lim = 0.08 + (1 - crosta) * 0.6;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const cx = Math.floor(x / cel), cy = Math.floor(y / cel); let f1 = 1e9, f2 = 1e9;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const gx = (cx + dx + G) % G, gy = (cy + dy + G) % G, ox = (cx + dx < 0 ? -N : cx + dx >= G ? N : 0), oy = (cy + dy < 0 ? -N : cy + dy >= G ? N : 0);
      for (const [px, py] of pts[gy * G + gx]) { const dd = Math.hypot(px + ox - x, py + oy - y); if (dd < f1) { f2 = f1; f1 = dd; } else if (dd < f2) f2 = dd; } }
    const e = (f2 - f1) / cel, n = ruido(x, y), quente = Math.max(0, 1 - e / (lim * (0.8 + 0.4 * n))), q2 = quente * quente;
    const crR = 34 + 22 * n + 30 * Math.max(0, 0.3 - e), i = (y * N + x) * 4;
    d[i] = Math.min(255, crR * 0.9 + q2 * 225 + quente * 20); d[i + 1] = Math.min(255, crR * 0.4 + q2 * q2 * 95 + quente * 8); d[i + 2] = Math.min(255, crR * 0.32 + q2 * q2 * q2 * 30); d[i + 3] = 255; }
  c.putImageData(img, 0, 0); });
/** chão de basalto/cinza vulcânica */
const texChao = (k: string, tons: [number, number, number]) => pinta("chao" + k, 512, 512, (c, r) => { c.fillStyle = `rgb(${tons[0]},${tons[1]},${tons[2]})`; c.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 12000; i++) { const d = (r() - 0.5) * 34; c.fillStyle = `rgba(${tons[0] + d | 0},${tons[1] + d | 0},${tons[2] + d | 0},0.8)`; const s = 1 + r() * 4; c.fillRect(r() * 512, r() * 512, s, s); }
  for (let i = 0; i < 70; i++) { c.strokeStyle = `rgba(8,6,6,${0.2 + r() * 0.4})`; c.lineWidth = 1 + r() * 2; c.beginPath(); let x = r() * 512, y = r() * 512; c.moveTo(x, y); for (let j = 0; j < 6; j++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; c.lineTo(x, y); } c.stroke(); }
  for (let i = 0; i < 400; i++) { c.fillStyle = `rgba(${150 + r() * 60 | 0},${130 + r() * 40 | 0},${110 + r() * 30 | 0},0.18)`; c.beginPath(); c.arc(r() * 512, r() * 512, 1 + r() * 3, 0, 7); c.fill(); } });
const texTerra = () => pinta("terra", 512, 512, (c, r) => { c.fillStyle = "#4a3a2a"; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 14000; i++) { const d = (r() - 0.5) * 40; c.fillStyle = `rgba(${74 + d | 0},${58 + d | 0},${40 + d | 0},0.85)`; c.fillRect(r() * 512, r() * 512, 2 + r() * 3, 2 + r() * 3); }
  for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${70 + r() * 40 | 0},${90 + r() * 50 | 0},${40 + r() * 20 | 0},0.5)`; c.fillRect(r() * 512, r() * 512, 1.5, 3 + r() * 5); } });
const MAT = new Map<string, THREE.Material>();
const matChao = (k: string, tons: [number, number, number], rep: number) => { const id = k + rep; let m = MAT.get(id); if (!m) { const t = texChao(k, tons).clone(); t.needsUpdate = true; t.repeat.set(rep, rep); m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.97 }); MAT.set(id, m); } return m; };
const matLava = (k: string, crosta0: number, rep: number, brilho = 1) => { const crosta = Math.round(crosta0 * 10) / 10, id = "lava" + k + rep + brilho; let m = MAT.get(id); if (!m) { const t = texLava(k, crosta).clone(); t.needsUpdate = true; t.repeat.set(rep, rep);
  m = new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(brilho, brilho, brilho), toneMapped: false }); MAT.set(id, m); } return m; };

// ---------------- chão, lava, paredes ----------------
/** terreno ondulado de basalto; plano perto de (xc, zc) onde os bonecos pisam; y0 = altura base */
const terreno = (g: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, mat: THREE.Material, amp: number, seed: number, xc = 0, zc = 10, raio = 6, y0 = 0, borda?: (x: number, z: number) => number) => {
  const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 140, 140); geo.rotateX(-Math.PI / 2); const r = rnd(seed), f = [r() * 6, r() * 6, r() * 6, r() * 6];
  const pos = geo.attributes.position as THREE.BufferAttribute, uv = geo.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i) + (x0 + x1) / 2, z = -pos.getZ(i) + (z0 + z1) / 2, d = Math.hypot((x - xc) / 1.3, z - zc), k = THREE.MathUtils.smoothstep(d, raio, raio * 2.4);
    let h = y0 + amp * k * (0.5 * Math.sin(x * 0.21 + f[0]) * Math.cos(z * 0.17 + f[1]) + 0.3 * Math.sin(x * 0.53 + z * 0.41 + f[2]) + 0.2 * Math.sin(x * 1.3 - z * 1.1 + f[3]) + 0.4) + 0.05 * Math.sin(x * 3.1 + z * 2.3) * Math.sin(z * 2.7);
    if (borda) h += borda(x, z); pos.setY(i, h); uv.setXY(i, x * 0.1, z * 0.1); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat); m.position.copy(V((x0 + x1) / 2, 0, (z0 + z1) / 2)); m.receiveShadow = true; g.add(m); return m; };
/** superfície de lava (levemente ondulada), com brilho próprio; registra luz laranja logo acima */
const lava = (g: THREE.Object3D, C: Cenario, x0: number, x1: number, z0: number, z1: number, y: number, seed: number, crosta = 1, rep = 0.05, luz = 1) => {
  const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 80, 80); geo.rotateX(-Math.PI / 2); const pos = geo.attributes.position as THREE.BufferAttribute, uv = geo.attributes.uv as THREE.BufferAttribute, r = rnd(seed), f = r() * 6;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i) + (x0 + x1) / 2, z = -pos.getZ(i) + (z0 + z1) / 2; pos.setY(i, 0.12 * Math.sin(x * 0.4 + f) * Math.cos(z * 0.33)); uv.setXY(i, x * rep, z * rep); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, matLava(String(seed % 3), crosta, 1, 1.0)); m.position.copy(V((x0 + x1) / 2, y, (z0 + z1) / 2)); m.userData.lava = 1; g.add(m);
  const nx = Math.min(3, Math.max(1, Math.round((x1 - x0) / 30))), nz = Math.min(2, Math.max(1, Math.round((z1 - z0) / 30)));
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) (C.luzes ??= []).push([x0 + (i + 0.5) * (x1 - x0) / nx, y + 1.6, z0 + (j + 0.5) * (z1 - z0) / nz, "#ff3a14", 60 * luz, 26]);
  return m; };
/** lava escorrendo por uma parede (cascata): faixa vertical brilhante */
const cascata = (g: THREE.Object3D, C: Cenario, x: number, z: number, y0: number, h: number, w: number, seed: number) => { const geo = new THREE.PlaneGeometry(w, h, 6, 20); const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) pos.setX(i, pos.getX(i) * (0.6 + 0.4 * Math.sin(pos.getY(i) * 0.7 + seed)) + Math.sin(pos.getY(i) * 0.4 + seed) * 0.6);
  const m = new THREE.Mesh(geo, matLava("c" + (seed % 2), 0.3, 1, 1.1)); m.position.copy(V(x, y0 + h / 2, z)); m.userData.lava = 1; g.add(m); (C.luzes ??= []).push([x, y0 + h * 0.3, z - 1.5, "#ff3a14", 45, 20]); return m; };
const FACES = ["rock_face_01", "rock_face_02", "mountainside", "namaqualand_cliff_01", "namaqualand_cliff_02", "coastal_cliff_01"];
const PEDRAS = ["moon_rock_01", "moon_rock_02", "moon_rock_03", "moon_rock_04", "moon_rock_05", "moon_rock_06", "moon_rock_07", "rock_07", "rock_09", "stone_01", "namaqualand_boulder_05", "namaqualand_boulder_06"];
const BLOCOS = ["boulder_01", "namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_boulder_04", "moon_rock_02", "moon_rock_04"];
const COR_ROCHA = ["#5e5650", "#544c48", "#665a52", "#4c4642", "#6a5e56"];
/** pedras soltas espalhadas numa área (evita o corredor dos bonecos |x - xl| < livre) */
const pedregulho = async (g: THREE.Object3D, r: () => number, n: number, x0: number, x1: number, z0: number, z1: number, tam: [number, number], livre = 0, xl = 0, y = 0) => {
  for (let i = 0; i < n; i++) { const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0); if (livre && Math.abs(x - xl) < livre && z < 14) continue;
    await rocha(g, PEDRAS[Math.floor(r() * PEDRAS.length)], x, z, tam[0] + r() * (tam[1] - tam[0]), { ry: r() * 6, y: y - 0.05, cor: COR_ROCHA[Math.floor(r() * COR_ROCHA.length)], eixo: "w" }); } };
/** parede de falésia: várias faces de rocha lado a lado, altas, de frente para a câmera */
const paredao = async (g: THREE.Object3D, r: () => number, x0: number, x1: number, z: number, alt: number, y = 0, ry = 0, cor = "#5a524c") => {
  const n = Math.max(2, Math.round((x1 - x0) / (alt * 0.9))); for (let i = 0; i < n; i++) { const x = x0 + (i + 0.5) * (x1 - x0) / n + (r() - 0.5) * alt * 0.3, f = FACES[Math.floor(r() * FACES.length)];
    await rocha(g, f, x, z + (r() - 0.5) * alt * 0.25, alt * (0.85 + r() * 0.4), { frente: true, ry: ry + (r() - 0.5) * 0.3, y: y - 1, cor, esticaY: 1 + r() * 0.4 }); } };
/** anel de paredes da cratera em volta de (xc, zc) */
const anel = async (g: THREE.Object3D, r: () => number, xc: number, zc: number, R: number, alt: number, n: number, y = 0, cor = "#5a524c") => {
  for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + r() * 0.1, x = xc + Math.sin(a) * R, z = zc + Math.cos(a) * R; const f = FACES[Math.floor(r() * FACES.length)];
    await rocha(g, f, x, z, alt * (0.8 + r() * 0.5), { ry: -a + Math.PI + (r() - 0.5) * 0.3, y: y - 2, cor, eixo: "h", esticaY: 1.1 + r() * 0.5 }); } };
/** buraco escuro na parede (entrada de abrigo/caverna) */
const buraco = (g: THREE.Object3D, x: number, y: number, z: number, w: number, h: number) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.quadraticCurveTo(-w * 0.55, h * 0.8, 0, h); s.quadraticCurveTo(w * 0.55, h * 0.8, w / 2, 0); s.closePath();
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: "#070505" })); m.position.copy(V(x, y, z)); g.add(m);
  const s2 = new THREE.Shape(); s2.moveTo(-w * 0.62, 0); s2.quadraticCurveTo(-w * 0.68, h * 0.9, 0, h * 1.14); s2.quadraticCurveTo(w * 0.68, h * 0.9, w * 0.62, 0); s2.closePath();
  const aro = new THREE.Mesh(new THREE.ShapeGeometry(s2), new THREE.MeshBasicMaterial({ color: "#1a1412", transparent: true, opacity: 0.7 })); aro.position.copy(V(x, y, z + 0.02)); g.add(aro); };
/** árvores pequenas e retorcidas num canteiro de terra */
const arvore = async (g: THREE.Object3D, r: () => number, x: number, z: number, h: number) => { const n = ["island_tree_02", "island_tree_03", "tree_small_02", "island_tree_01"][Math.floor(r() * 4)];
  const o = await rocha(g, n, x, z, h, { ry: r() * 6, cor: "#9a9488" }); return o; };

// ---------------- luzes (céus vistos da boca da cratera) ----------------
type Luz = { ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; noite?: boolean };
const L0 = (ceu: string, sol: [number, number, number], corSol: string, forca: number, amb: number, neb: [string, number, number], extra: Partial<Luz> = {}): Luz => ({ ceu: ceu + "_puresky", sol, corSol, forca, amb, neblina: neb, ...extra });
const LUZ: Record<string, Luz> = {
  brasa: L0("industrial_sunset", [16, 18, 20], "#ff9a5a", 1.6, 0.35, ["#4a2418", 30, 190]),
  brasa2: L0("industrial_sunset_02", [-16, 18, 20], "#ff8a4a", 1.6, 0.35, ["#46201a", 30, 190]),
  cinza: L0("wasteland_clouds", [-10, 20, 10], "#d8c0a8", 1.2, 0.4, ["#3a2c28", 25, 170]),
  fumaca: L0("overcast_soil", [6, 22, 8], "#d0b8a0", 1.0, 0.38, ["#3e302a", 22, 160]),
  poente: L0("qwantani_sunset", [-20, 10, 30], "#ff9a5a", 2.0, 0.4, ["#5a3426", 35, 220]),
  belfast: L0("belfast_sunset", [18, 10, 30], "#ffa060", 1.8, 0.4, ["#523020", 35, 210]),
  crepusculo: L0("qwantani_dusk_2", [-18, 8, 10], "#ff9a60", 1.6, 0.36, ["#3a2a2a", 30, 190]),
  noite: L0("qwantani_night", [10, 20, 5], "#7a6ab0", 0.4, 0.16, ["#120a0c", 20, 130], { noite: true, exposicao: 1.1 }),
  lua: L0("qwantani_moonrise", [14, 14, 20], "#a89ad0", 0.6, 0.2, ["#1a1216", 22, 140], { noite: true, exposicao: 1.1 }),
  nublado: L0("kloofendal_overcast", [-8, 20, 8], "#d8d4cc", 1.0, 0.42, ["#3a3230", 30, 200]),
  rocha: L0("rocky_ridge", [-14, 18, 4], "#ffd8b0", 1.8, 0.42, ["#4a3a30", 40, 240]),
  tumulos: L0("scythian_tombs", [-12, 16, 10], "#ffc8a0", 1.8, 0.42, ["#4a3428", 40, 240]),
  madrugada: L0("qwantani_dawn", [16, 6, 30], "#ffa880", 1.4, 0.36, ["#3e2a2a", 35, 220]),
  estrada: L0("evening_road_01", [-16, 8, 22], "#ffa060", 1.8, 0.38, ["#4a3026", 35, 220]),
  kl2: L0("kloppenheim_02", [12, 12, 12], "#ffc8a0", 1.6, 0.4, ["#40302a", 35, 220]),
  kl6: L0("kloppenheim_06", [-14, 12, 12], "#ffc090", 1.6, 0.4, ["#40302a", 35, 220]),
};
export const LUZES = Object.keys(LUZ);
/** céu visto de dentro da cratera: fumaça escura, brilho alaranjado da lava embaixo das nuvens */
export const ceuFumaca = (nome: string) => pinta("ceu" + nome, 1024, 512, (c, r) => { const noite = !!LUZ[nome]?.noite, gr = c.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, noite ? "#07060a" : "#1c1416"); gr.addColorStop(0.55, noite ? "#1a0e0e" : "#3e2420"); gr.addColorStop(0.85, noite ? "#4a1c10" : "#7a3a22"); gr.addColorStop(1, noite ? "#6a2a12" : "#a8522a"); c.fillStyle = gr; c.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 700; i++) { const y = r() * 512, a = 0.05 + r() * 0.1, rad = 30 + r() * 120; const g2 = c.createRadialGradient(0, 0, 0, 0, 0, rad); const cl = r() < 0.5 ? "20,14,14" : y > 300 ? "150,70,40" : "70,50,46";
    g2.addColorStop(0, `rgba(${cl},${a})`); g2.addColorStop(1, `rgba(${cl},0)`); c.save(); c.translate(r() * 1024, y); c.scale(1.8, 0.7); c.fillStyle = g2; c.fillRect(-rad, -rad, rad * 2, rad * 2); c.restore(); } });
export const ehNoite = (id: string) => !!LUZ[id.split("@")[1] ?? "brasa"]?.noite;

// ---------------- os cenários ----------------
export type Cenario = { grupo: THREE.Group; ceu: string; sol: [number, number, number]; corSol: string; forca: number; amb: number; neblina?: [string, number, number]; exposicao?: number; interior?: boolean; luzes?: [number, number, number, string, number, number][] };
const CACHE = new Map<string, Promise<Cenario>>();
export const cenario = (id: string) => { let p = CACHE.get(id); if (!p) { p = construir(id); CACHE.set(id, p); } return p; };
export const liberar = (id: string) => { const p = CACHE.get(id); CACHE.delete(id); p?.then((C) => C.grupo.traverse((o: any) => { if (o.isMesh && !o.userData.compartilhado) o.geometry?.dispose?.(); })); };
const BASALTO: [number, number, number] = [58, 52, 50], CINZA: [number, number, number] = [74, 68, 64], QUEIMADO: [number, number, number] = [48, 40, 38];

const construir = async (id: string): Promise<Cenario> => {
  const [tipoSem, nomeLuz = "brasa"] = id.split("@"), [tipo, sem0 = "1"] = tipoSem.split("."), sem = +sem0, r = rnd(sem * 7 + tipo.length * 131);
  const lz = LUZ[nomeLuz]; if (!lz) throw new Error("luz " + id);
  const g = new THREE.Group(), C: Cenario = { grupo: g, ...lz, luzes: [] };
  const chao = (tons = BASALTO) => matChao(tipo + (sem % 4), tons, 1);
  switch (tipo) {
    case "cratera": { // vista do alto: a cratera inteira, lago de lava no meio, paredes em anel, ilhas de crosta
      C.neblina = ["#3a2420", 120, 520];
      terreno(g, -260, 260, -120, 380, chao(QUEIMADO), 9, sem, 0, 120, 70, -1);
      lava(g, C, -70, 70, 60, 190, -0.6, sem, 0.7, 0.03, 1.4);
      for (let i = 0; i < 9; i++) await rocha(g, BLOCOS[i % BLOCOS.length], -55 + r() * 110, 70 + r() * 110, 4 + r() * 7, { eixo: "w", ry: r() * 6, y: -0.8, cor: "#3e3834" });
      await anel(g, r, 0, 125, 120, 85, 22, 0, "#4e4642"); await anel(g, r, 0, 125, 165, 120, 20, 10, "#5a504a");
      // a borda onde o sobrevivente está (primeiro plano)
      terreno(g, -30, 30, -10, 40, chao(), 2.5, sem + 1, 0, 14, 6, 0, (x, z) => -Math.max(0, z - 24) * 0.9);
      await pedregulho(g, r, 26, -24, 24, 4, 26, [0.4, 1.8], 2.2); break; }
    case "borda": { // beirada de rocha; lá embaixo o lago de lava; paredes ao fundo; fumaça
      const zl = 15 + r() * 3; terreno(g, -40, 40, -6, zl + 2, chao(), 1.2, sem, 0, 9, 4.5, 0, (x, z) => -Math.max(0, z - (zl - 3)) * 1.6);
      lava(g, C, -120, 120, zl - 2, 140, -5.5, sem, 0.55 + r() * 0.3, 0.06, 1.3);
      for (let i = 0; i < 10; i++) await rocha(g, BLOCOS[i % BLOCOS.length], -60 + r() * 120, zl + 8 + r() * 70, 3 + r() * 6, { eixo: "w", ry: r() * 6, y: -6.2, cor: "#3a3430" });
      await paredao(g, r, -150, 150, 130 + r() * 20, 70, -6, 0, "#4e4642"); await paredao(g, r, -200, 200, 175, 110, 0, 0, "#5a504a");
      await rocha(g, FACES[Math.floor(r() * 3)], -22 - r() * 6, 30, 30, { ry: 0.9, cor: "#4e4642", y: -6 }); await rocha(g, FACES[Math.floor(r() * 3)], 26 + r() * 6, 40, 34, { ry: -0.9, cor: "#4e4642", y: -6 });
      await pedregulho(g, r, 30, -14, 14, 1, zl - 2, [0.25, 1.4], 1.8); break; }
    case "lagoa": { // na beira da lava, câmera baixa: lava borbulhando bem perto
      const zl = 10 + r() * 2; terreno(g, -30, 30, -6, zl + 1.5, chao(CINZA), 0.6, sem, 0, 7, 3, 0, (x, z) => -Math.max(0, z - (zl - 1.5)) * 0.9);
      lava(g, C, -90, 90, zl - 1.5, 110, -0.9, sem, 0.35 + r() * 0.25, 0.09, 1.6);
      for (let i = 0; i < 8; i++) await rocha(g, BLOCOS[i % BLOCOS.length], -40 + r() * 80, zl + 4 + r() * 40, 1.5 + r() * 4, { eixo: "w", ry: r() * 6, y: -1.2, cor: "#36302c" });
      await paredao(g, r, -120, 120, 90 + r() * 20, 60, -2, 0, "#4e4642"); await pedregulho(g, r, 22, -10, 10, 0, zl - 1, [0.2, 1.0], 1.6); break; }
    case "abrigo": { // parede do vulcão com uma abertura escura (o futuro abrigo); entulho na frente; lava ao longe à direita
      const zp = 14 + r() * 2; terreno(g, -40, 40, -6, zp + 6, chao(), 0.5, sem, 0, 9, 5);
      for (const [dx, s] of [[-7, 1], [-2.2, 0.85], [2.6, 0.9], [7.5, 1.1]] as [number, number][]) await rocha(g, FACES[Math.floor(r() * 3)], dx * 1.3 + (r() - 0.5), zp + 0.2 + r() * 0.5, 12 * s, { frente: true, ry: (r() - 0.5) * 0.2, cor: "#5a524c", y: -0.5 });
      buraco(g, 0.2, -0.05, zp - 0.15, 2.8, 2.5); await rocha(g, "namaqualand_boulder_03", -2.0, zp - 0.6, 1.6, { ry: 1, cor: "#5a524c" }); await rocha(g, "namaqualand_boulder_04", 2.3, zp - 0.5, 1.9, { ry: 2, cor: "#5a524c" });
      await paredao(g, r, -120, 120, zp + 40, 60, 0, 0, "#4e4642");
      lava(g, C, 12, 90, zp - 8, zp + 30, -1.4, sem, 0.6, 0.06, 1.0); await pedregulho(g, r, 26, -16, 16, 2, zp - 1, [0.25, 1.5], 1.6, 0.2); break; }
    case "ponte": { // garganta com rio de lava correndo para longe; a ponte natural de pedra atravessa a garganta (o vão do meio é desenhado no 2D)
      const zb = 16.5, lg = 7.5; void r(); terreno(g, -lg, lg, -10, 160, chao(QUEIMADO), 0.4, sem, 0, 10, 2, -9);
      lava(g, C, -lg, lg, -10, 200, -8.2, sem, 0.25 + r() * 0.2, 0.08, 1.8);
      for (const s of [-1, 1]) { for (let k = 0; k < 7; k++) await rocha(g, FACES[Math.floor(r() * FACES.length)], s * (lg + 4 + r() * 3), -4 + k * 24 + r() * 8, 22 + r() * 10, { ladoX: s, ry: -s * (Math.PI / 2) + (r() - 0.5) * 0.3, y: -10, cor: "#4e4642" });
        // cabeceiras da ponte: blocos que avançam sobre o vão
        await rocha(g, BLOCOS[Math.floor(r() * BLOCOS.length)], s * (lg - 1.6), zb, 4.5, { eixo: "w", ry: r() * 6, y: -2.6, cor: "#4a423e" }); }
      await paredao(g, r, -80, 80, 170, 70, -9, 0, "#4e4642"); break; }
    case "corredor": { // corredor entre paredões, rachaduras de lava no chão dos lados (a fuga)
      const lg = 5 + r() * 2; terreno(g, -40, 40, -10, 120, chao(), 0.4, sem, 0, 10, 3);
      for (const s of [-1, 1]) for (let k = 0; k < 9; k++) await rocha(g, FACES[Math.floor(r() * FACES.length)], s * (lg + 3 + r() * 2), -6 + k * 13 + r() * 5, 16 + r() * 10, { ladoX: s, ry: -s * (Math.PI / 2) + (r() - 0.5) * 0.3, y: -0.5, cor: "#544c46" });
      for (let k = 0; k < 6; k++) { const s = k % 2 ? 1 : -1; lava(g, C, s * (lg - 1.2) - 0.5, s * (lg - 1.2) + 0.5, 4 + k * 9, 9 + k * 9, -0.05, sem + k, 0.2, 0.25, 0.5); }
      await paredao(g, r, -60, 60, 130, 60, 0, 0, "#4e4642"); await pedregulho(g, r, 40, -lg, lg, -2, 60, [0.2, 0.9], 1.4); break; }
    case "fundo": { // fundo da cratera, escuro: onde ele acorda sem nada; rochas, brilho de lava distante, poucas árvores secas
      terreno(g, -50, 50, -8, 90, chao(CINZA), 0.9, sem, 0, 8, 4);
      lava(g, C, -100, 100, 46, 140, -1.5, sem, 0.8, 0.05, 0.9);
      await paredao(g, r, -120, 120, 70 + r() * 10, 55, 0, 0, "#4e4642");
      for (let i = 0; i < 2; i++) await rocha(g, ["dead_quiver_trunk", "dead_tree_trunk_02"][i], (i ? 6 : -5) + r() * 2, 12 + r() * 6, i ? 3.6 : 2.8, { ry: r() * 6, cor: "#5a4a40" });
      await pedregulho(g, r, 30, -18, 18, 1, 40, [0.3, 2.2], 1.8); break; }
    default: throw new Error("cenário " + tipo);
  }
  return C;
};
