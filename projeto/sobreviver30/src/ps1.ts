// Motor "PlayStation 1": cena 3D renderizada em 480x270, vértices que "tremem" (snap), texturas pixeladas (Nearest),
// névoa curta, cores reduzidas com pontilhado de Bayer, ampliação sem suavizar para 1920x1080, interface em pixel.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";

export const LW = 480, LH = 270, VW = 1920, VH = 1080;
export const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(LW, LH);
R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NoToneMapping;
const RT = new THREE.WebGLRenderTarget(LW, LH, { magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter, colorSpace: THREE.SRGBColorSpace });
// pós: cores em 5 bits por canal com pontilhado de Bayer 4x4
const POS = new THREE.ShaderMaterial({ uniforms: { tex: { value: RT.texture }, bits: { value: 32.0 } }, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }",
  fragmentShader: `uniform sampler2D tex; uniform float bits; varying vec2 vUv;
    float bayer(vec2 p){ int x = int(mod(p.x, 4.)), y = int(mod(p.y, 4.)); int i = x + y * 4; float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.); return m[i] / 16. - 0.5; }
    void main(){ vec3 c = texture2D(tex, vUv).rgb; c = pow(c, vec3(0.82)) * 1.12; c += bayer(gl_FragCoord.xy) / bits; c = floor(c * bits + 0.5) / bits; gl_FragColor = vec4(c, 1.); }` });
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), POS); const cenaPos = new THREE.Scene(); cenaPos.add(quad); const camPos = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
/** faz qualquer material "tremer" como no PS1 (vértices presos a uma grade da tela) */
export const ps1 = <T extends THREE.Material>(m: T): T => m; export const ps1Tremor = <T extends THREE.Material>(m: T): T => { m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <project_vertex>", `#include <project_vertex>
    vec2 grade = vec2(${LW / 2}.0, ${LH / 2}.0); gl_Position.xy = floor(gl_Position.xy / gl_Position.w * grade + 0.5) / grade * gl_Position.w;`); }; m.customProgramCacheKey = () => "ps1"; return m; };
// ---------------- texturas pixeladas ----------------
const rnd = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const TX = new Map<string, THREE.Texture>();
export const tex = (k: string, w: number, h: number, f: (c: CanvasRenderingContext2D, r: () => number) => void, rx = 1, ry = 1) => { const kk = k + rx + ry; let t = TX.get(kk); if (t) return t; const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")!, rnd(k.length * 77 + 3));
  t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.colorSpace = THREE.SRGBColorSpace; TX.set(kk, t); return t; };
const ruido = (c: CanvasRenderingContext2D, r: () => number, w: number, h: number, cores: string[], n: number, tam = 1) => { for (let i = 0; i < n; i++) { c.fillStyle = cores[Math.floor(r() * cores.length)]; c.fillRect(Math.floor(r() * w), Math.floor(r() * h), tam, tam); } };
export const T = {
  palha: (rx = 1, ry = 1) => tex("palha", 32, 32, (c, r) => { c.fillStyle = "#9a8040"; c.fillRect(0, 0, 32, 32); for (let i = 0; i < 90; i++) { c.fillStyle = r() < 0.5 ? "#7a6030" : "#b89a50"; c.fillRect(Math.floor(r() * 32), Math.floor(r() * 32), 1, 3 + Math.floor(r() * 4)); } }, rx, ry),
  taipa: (rx = 1, ry = 1) => tex("taipa", 32, 32, (c, r) => { c.fillStyle = "#a8957a"; c.fillRect(0, 0, 32, 32); ruido(c, r, 32, 32, ["#9a876c", "#b8a588", "#8a7860", "#c0ae90"], 220, 2); c.fillStyle = "#4a3420"; c.fillRect(0, 0, 32, 3); c.fillRect(0, 0, 3, 32); }, rx, ry),
  madeira: (rx = 1, ry = 1) => tex("madeira", 32, 32, (c, r) => { for (let y = 0; y < 32; y += 8) { c.fillStyle = r() < 0.5 ? "#5a4028" : "#6a4a30"; c.fillRect(0, y, 32, 8); c.fillStyle = "#3a2818"; c.fillRect(0, y, 32, 1); } ruido(c, r, 32, 32, ["#4a3420", "#7a5a38"], 80); }, rx, ry),
  pedra: (rx = 1, ry = 1) => tex("pedra", 32, 32, (c, r) => { c.fillStyle = "#6a6660"; c.fillRect(0, 0, 32, 32); for (let y = 0; y < 32; y += 8) for (let x = (y / 8) % 2 ? -8 : 0; x < 32; x += 16) { c.fillStyle = ["#7a766e", "#848078", "#6e6a62"][Math.floor(r() * 3)]; c.fillRect(x + 1, y + 1, 14, 6); } }, rx, ry),
  lama: (rx = 1, ry = 1) => tex("lama", 32, 32, (c, r) => { c.fillStyle = "#5a4630"; c.fillRect(0, 0, 32, 32); ruido(c, r, 32, 32, ["#4a3a28", "#6a5438", "#3e3020", "#76603e"], 300, 2); }, rx, ry),
  grama: (rx = 1, ry = 1) => tex("grama", 32, 32, (c, r) => { c.fillStyle = "#4a6a2a"; c.fillRect(0, 0, 32, 32); ruido(c, r, 32, 32, ["#3e5c22", "#5a7a34", "#6a8a3a", "#36501e"], 320, 2); }, rx, ry),
  trigo: (rx = 1, ry = 1) => tex("trigo", 32, 32, (c, r) => { c.fillStyle = "#c8a048"; c.fillRect(0, 0, 32, 32); for (let i = 0; i < 120; i++) { c.fillStyle = r() < 0.5 ? "#a8802e" : "#e0c060"; c.fillRect(Math.floor(r() * 32), Math.floor(r() * 32), 1, 3); } }, rx, ry),
  sulco: (rx = 1, ry = 1) => tex("sulco", 32, 32, (c, r) => { for (let x = 0; x < 32; x += 4) { c.fillStyle = (x / 4) % 2 ? "#5a4228" : "#6e5232"; c.fillRect(x, 0, 4, 32); } ruido(c, r, 32, 32, ["#4a3820", "#7a5e3a"], 80); }, rx, ry),
  agua: (rx = 1, ry = 1) => tex("agua", 32, 32, (c, r) => { c.fillStyle = "#2a5a6a"; c.fillRect(0, 0, 32, 32); for (let i = 0; i < 40; i++) { c.fillStyle = r() < 0.5 ? "#3a7a8a" : "#4a8a9a"; c.fillRect(Math.floor(r() * 32), Math.floor(r() * 32), 3 + Math.floor(r() * 4), 1); } }, rx, ry),
  chaoPedra: (rx = 1, ry = 1) => tex("chaoPedra", 32, 32, (c, r) => { c.fillStyle = "#5a5650"; c.fillRect(0, 0, 32, 32); for (let y = 0; y < 32; y += 16) for (let x = 0; x < 32; x += 16) { c.fillStyle = ["#6a6660", "#625e58", "#726e66"][Math.floor(r() * 3)]; c.fillRect(x + 1, y + 1, 14, 14); } }, rx, ry),
  junco: (rx = 1, ry = 1) => tex("junco", 32, 32, (c, r) => { c.fillStyle = "#7a6a40"; c.fillRect(0, 0, 32, 32); for (let i = 0; i < 70; i++) { c.fillStyle = r() < 0.5 ? "#5a4c2a" : "#9a8650"; const x = Math.floor(r() * 32), y = Math.floor(r() * 32); c.fillRect(x, y, 4, 1); } }, rx, ry),
  folhas: (rx = 1, ry = 1) => tex("folhas", 32, 32, (c, r) => { c.fillStyle = "#2e4a20"; c.fillRect(0, 0, 32, 32); ruido(c, r, 32, 32, ["#3a5a26", "#24401a", "#4a6a2e", "#1e3416"], 300, 3); }, rx, ry),
  doom: () => tex("doom", 64, 48, (c) => { c.fillStyle = "#c8b48a"; c.fillRect(0, 0, 64, 48); c.fillStyle = "#e8d8a0"; c.beginPath(); c.arc(32, 9, 7, 0, 7); c.fill(); c.fillStyle = "#8a2a1a"; c.fillRect(29, 6, 6, 12); c.fillStyle = "#f4e8c8"; c.fillRect(30, 4, 4, 3);
    for (let i = 0; i < 5; i++) { c.fillStyle = "#e8e0d0"; c.fillRect(4 + i * 5, 22 - (i % 2) * 2, 3, 6); c.fillStyle = "#c8a040"; c.fillRect(4 + i * 5, 20 - (i % 2) * 2, 3, 2); }
    c.fillStyle = "#6a1a10"; c.beginPath(); c.moveTo(40, 48); c.lineTo(44, 26); c.lineTo(58, 22); c.lineTo(64, 34); c.lineTo(64, 48); c.fill(); c.fillStyle = "#e86a1a"; c.fillRect(46, 34, 14, 8); c.fillStyle = "#f4f0e0"; for (let i = 0; i < 5; i++) c.fillRect(46 + i * 3, 33, 1, 2);
    c.fillStyle = "#2a2a2a"; for (let i = 0; i < 4; i++) { c.fillRect(34 + i * 2, 28 + (i % 2) * 3, 2, 4); } c.fillStyle = "#e0c8a0"; for (let i = 0; i < 4; i++) c.fillRect(37 + i * 3, 38, 2, 3); }),
};
// ---------------- material e formas ----------------
const MAT = new Map<string, THREE.Material>();
export const mat = (k: string, f: () => THREE.Material) => { let m = MAT.get(k); if (!m) { m = ps1(f()); MAT.set(k, m); } return m; };
export const mt = (t: THREE.Texture, cor = "#ffffff") => mat("t" + t.uuid + cor, () => new THREE.MeshLambertMaterial({ map: t, color: cor }));
export const cor = (c: string, emissiva = false) => mat("c" + c + emissiva, () => (emissiva ? new THREE.MeshBasicMaterial({ color: c }) : new THREE.MeshLambertMaterial({ color: c })));
export const caixa = (g: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y + h / 2, z); o.rotation.y = ry; g.add(o); return o; };
export const cil = (g: THREE.Object3D, r0: number, r1: number, h: number, m: THREE.Material, x: number, y: number, z: number, seg = 6) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, seg), m); o.position.set(x, y + h / 2, z); g.add(o); return o; };
export const chao = (g: THREE.Object3D, w: number, d: number, t: THREE.Texture, x = 0, z = 0, y = 0) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mt(t)); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); g.add(o); return o; };
/** telhado de duas águas (prisma) */
export const telhado = (g: THREE.Object3D, w: number, d: number, h: number, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const s = new THREE.Shape(); s.moveTo(-d / 2 - 0.3, 0); s.lineTo(d / 2 + 0.3, 0); s.lineTo(0, h); s.closePath();
  const o = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: w + 0.6, bevelEnabled: false }), m); o.geometry.translate(0, 0, -(w + 0.6) / 2); o.rotation.y = ry + Math.PI / 2; o.position.set(x, y, z); g.add(o); return o; };
export const arvore = (g: THREE.Object3D, x: number, z: number, h: number, tipo = 0) => { cil(g, 0.18 * h / 5, 0.12 * h / 5, h * 0.45, cor("#4a3420"), x, 0, z, 5); if (tipo === 0) { for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(h * (0.32 - k * 0.07), h * 0.4, 6), mt(T.folhas())); c.position.set(x, h * (0.45 + k * 0.17), z); g.add(c); } }
  else { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(h * 0.3, 0), mt(T.folhas())); c.position.set(x, h * 0.65, z); g.add(c); } };
// ---------------- modelos ----------------
const GL = new GLTFLoader(); export const BASES: Record<string, any> = {}; export const BICHOS: Record<string, THREE.Group> = {};
export const carregar = async () => { BASES.u1 = await GL.loadAsync("assets/anim/AnimationLibrary_Godot_Standard.glb"); BASES.u2 = await GL.loadAsync("assets/anim/ual2.glb");
  for (const n of ["Cow", "Pig", "Horse", "Sheep", "Dog"]) BICHOS[n] = await new FBXLoader().loadAsync(`assets/anim/${n}.fbx`); };
export const U2 = new Set(["Farm_Harvest", "Farm_PlantSeed", "Farm_Watering", "TreeChopping_Loop", "Walk_Carry_Loop", "Consume", "Idle_Lantern_Loop", "Yes", "Idle_No_Loop", "LayToIdle", "Zombie_Idle_Loop", "Zombie_Walk_Fwd_Loop", "Zombie_Scratch", "Idle_FoldArms_Loop", "OverhandThrow", "Hit_Knockback", "Chest_Open", "Idle_Rail_Call", "Melee_Hook"]);
/** visual de um camponês: túnica, calça/pele, capuz/chapéu/cabelo, barba, rosto pixelado */
export type Visual = { tunica: string; pele: string; cab?: "capuz" | "chapeu" | "cabelo" | "touca" | "careca" | "veu" | "mitra" | "coroa"; corCab?: string; barba?: string; avental?: string; esc?: number; olhos?: number; manto?: string };
const rosto = (v: Visual, k: string) => tex("rosto" + k, 16, 16, (c) => { c.fillStyle = v.pele; c.fillRect(0, 0, 16, 16); const o = v.olhos ?? 1; c.fillStyle = "#ffffff"; c.fillRect(3, 5, 4, 4 + o); c.fillRect(9, 5, 4, 4 + o); c.fillStyle = "#101010"; c.fillRect(4, 6, 2, 2 + o); c.fillRect(10, 6, 2, 2 + o);
  c.fillStyle = "#3a2a1a"; c.fillRect(3, 3, 4, 1); c.fillRect(9, 3, 4, 1); c.fillStyle = "#6a2a20"; c.fillRect(6, 12, 4, 1); if (v.barba) { c.fillStyle = v.barba; c.fillRect(2, 11, 12, 5); c.fillRect(1, 8, 2, 6); c.fillRect(13, 8, 2, 6); c.fillStyle = "#6a2a20"; c.fillRect(6, 12, 4, 1); } });
const ATORES = new Map<string, { obj: THREE.Object3D; mixer: THREE.AnimationMixer; clips: Map<string, THREE.AnimationClip>; acao?: THREE.AnimationAction }>();
export const ator = (chave: string, v: Visual, clip: string) => { const base = U2.has(clip) ? "u2" : "u1", k = chave + base; let a = ATORES.get(k); if (a) return a;
  const B = BASES[base], o = skClone(B.scene) as THREE.Object3D; o.scale.setScalar(v.esc ?? 1);
  o.traverse((m: any) => { if (m.isMesh) { m.material = m.material.name === "M_Joints" ? cor(v.pele) : cor(v.tunica); m.castShadow = false; } });
  let cab: THREE.Object3D | null = null; o.traverse((b: any) => { if (!cab && b.isBone && /head/i.test(b.name) && !/end|top/i.test(b.name)) cab = b; });
  const ac = new THREE.Group(); (cab ?? o).add(ac); ac.scale.setScalar(1 / (v.esc ?? 1));
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.2), mat("rosto" + JSON.stringify(v), () => new THREE.MeshBasicMaterial({ map: rosto(v, JSON.stringify(v)), transparent: false }))); face.position.set(0, 0.08, 0.115); ac.add(face);
  const cc = v.corCab ?? "#5a3a1a";
  if (v.cab === "capuz") { const h = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.36, 6, 1, true), cor(cc)); h.position.set(0, 0.2, -0.02); h.rotation.x = -0.2; ac.add(h); const ca = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.26, 0.12, 6), cor(cc)); ca.position.set(0, -0.08, 0); ac.add(ca); }
  else if (v.cab === "chapeu") { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.03, 8), cor(cc)); b.position.set(0, 0.2, 0); ac.add(b); const t = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.13, 0.12, 8), cor(cc)); t.position.set(0, 0.27, 0); ac.add(t); }
  else if (v.cab === "touca") { const t = new THREE.Mesh(new THREE.SphereGeometry(0.15, 6, 4, 0, 6.3, 0, 1.6), cor(cc)); t.position.set(0, 0.12, -0.01); ac.add(t); }
  else if (v.cab === "veu") { const t = new THREE.Mesh(new THREE.ConeGeometry(0.19, 0.38, 6, 1, true), cor(cc)); t.position.set(0, 0.05, -0.04); ac.add(t); }
  else if (v.cab === "mitra") { const t = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.3, 4), cor(cc)); t.position.set(0, 0.32, 0); ac.add(t); }
  else if (v.cab === "coroa") { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.08, 6, 1, true), cor("#e8c040", true)); t.position.set(0, 0.24, 0); ac.add(t); }
  else if (v.cab !== "careca") { const t = new THREE.Mesh(new THREE.SphereGeometry(0.135, 6, 4, 0, 6.3, 0, 1.4), cor(cc)); t.position.set(0, 0.11, -0.01); ac.add(t); }
  if (v.avental) { const ap = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.5), cor(v.avental)); ap.position.set(0, -0.75, 0.13); ac.add(ap); }
  a = { obj: o, mixer: new THREE.AnimationMixer(o), clips: new Map(B.animations.map((c: THREE.AnimationClip) => [c.name, c])) }; ATORES.set(k, a); return a; };
export const posa = (a: ReturnType<typeof ator>, clip: string, t: number) => { const c = a.clips.get(clip) ?? a.clips.get("Idle_Loop")!; if (a.acao?.getClip() !== c) { a.mixer.stopAllAction(); a.acao = a.mixer.clipAction(c); a.acao.play(); }
  a.acao!.time = /Loop$/.test(c.name) ? t % c.duration : Math.min(Math.max(0, t), c.duration - 0.01); a.mixer.update(0); };
const BINST = new Map<string, { obj: THREE.Object3D; mixer: THREE.AnimationMixer; clips: Map<string, THREE.AnimationClip>; acao?: THREE.AnimationAction }>();
export const bicho = (chave: string, tipo: string, corP?: string) => { let b = BINST.get(chave); if (b) return b; const m = skClone(BICHOS[tipo]) as THREE.Object3D;
  m.traverse((o: any) => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; const nm = ms.map((q: any) => cor(corP && q.color.getHSL({ h: 0, s: 0, l: 0 }).l < 0.65 && q.color.getHSL({ h: 0, s: 0, l: 0 }).l > 0.1 ? corP : "#" + q.color.getHexString())); o.material = nm.length === 1 ? nm[0] : nm; } });
  const e = ({ Cow: 0.0022, Pig: 0.0016, Horse: 0.0024, Sheep: 0.0019, Dog: 0.0013 } as Record<string, number>)[tipo]; m.scale.setScalar(e);
  b = { obj: m, mixer: new THREE.AnimationMixer(m), clips: new Map(BICHOS[tipo].animations.map((c: THREE.AnimationClip) => [c.name.replace(/^.*\|/, ""), c])) }; BINST.set(chave, b); return b; };
// ---------------- renderização final ----------------
export const tela = document.createElement("canvas"); tela.width = VW; tela.height = VH; document.body.appendChild(tela); export const g = tela.getContext("2d")!; g.imageSmoothingEnabled = false;
export const ui = document.createElement("canvas"); ui.width = LW; ui.height = LH; export const u = ui.getContext("2d")!; u.imageSmoothingEnabled = false;
export const desenha3D = (cena: THREE.Scene, cam: THREE.Camera) => { R.setRenderTarget(RT); R.render(cena, cam); R.setRenderTarget(null); R.render(cenaPos, camPos); g.imageSmoothingEnabled = false; g.drawImage(R.domElement, 0, 0, VW, VH); };
