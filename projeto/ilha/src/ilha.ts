// "30 DIAS NUMA ILHA DESERTA" — Short 9:16 de 20 s, tudo em 3D (three.js): ilha, mar, palmeiras, abrigo, fogueira, tempestade
// e 4 personagens originais (manequim da Universal Animation Library, Quaternius, CC0) com cores, acessórios e olhos esbugalhados.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";
import TEMPOS from "../som/tempos.json";

const W = 1080, H = 1920, DUR = 20;
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H); R.setPixelRatio(1);
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.outputColorSpace = THREE.SRGBColorSpace;
const cv3 = R.domElement; const tela = document.createElement("canvas"); tela.width = W; tela.height = H; document.body.appendChild(tela); const g = tela.getContext("2d")!;
const cena = new THREE.Scene(); const cam = new THREE.PerspectiveCamera(50, W / H, 0.1, 2000);
const rnd = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a: number, b: number, k: number) => a + (b - a) * k, ease = (k: number) => k * k * (3 - 2 * k);
const L = new GLTFLoader();
// ---------------- céus ----------------
const CEUS: Record<string, THREE.Texture> = {};
const ceu = async (n: string) => { const t = await new HDRLoader().loadAsync(`assets/hdr/${n}_puresky.hdr`); t.mapping = THREE.EquirectangularReflectionMapping; CEUS[n] = t; };
// ---------------- texturas pintadas ----------------
const pinta = (w: number, h: number, f: (c: CanvasRenderingContext2D, r: () => number) => void, rep = 1) => { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")!, rnd(7)); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.colorSpace = THREE.SRGBColorSpace; return t; };
const areia = pinta(256, 256, (c, r) => { c.fillStyle = "#e8d2a0"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 6000; i++) { const t = 190 + r() * 50; c.fillStyle = `rgba(${t},${t - 25},${t - 70},0.5)`; c.fillRect(r() * 256, r() * 256, 2, 2); } }, 30);
const casca = pinta(64, 256, (c, r) => { c.fillStyle = "#8a6a44"; c.fillRect(0, 0, 64, 256); for (let y = 0; y < 256; y += 10) { c.fillStyle = "#6a4c30"; c.fillRect(0, y, 64, 3 + r() * 2); } });
// ---------------- mar animado ----------------
const marGeo = new THREE.PlaneGeometry(1600, 1600, 180, 180); marGeo.rotateX(-Math.PI / 2); const marPos = marGeo.attributes.position as THREE.BufferAttribute; const marBase = Float32Array.from(marPos.array as Float32Array);
const marMat = new THREE.MeshPhysicalMaterial({ color: "#1b7a92", roughness: 0.12, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.1, transparent: true, opacity: 0.94 });
const mar = new THREE.Mesh(marGeo, marMat); mar.position.y = -0.25; mar.receiveShadow = true; cena.add(mar);
const ondas = (t: number) => { for (let i = 0; i < marPos.count; i++) { const x = marBase[i * 3], z = marBase[i * 3 + 2]; marPos.setY(i, Math.sin(x * 0.08 + t * 1.6) * 0.18 + Math.cos(z * 0.11 + t * 1.2) * 0.14 + Math.sin((x + z) * 0.03 + t) * 0.25); } marPos.needsUpdate = true; marGeo.computeVertexNormals(); };
// ---------------- ilha ----------------
const ilha = new THREE.Group(); cena.add(ilha);
{ const geo = new THREE.CircleGeometry(38, 96, 0, Math.PI * 2); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position as THREE.BufferAttribute, r = rnd(3);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z) / 38; p.setY(i, (1 - d * d) * 2.2 + Math.sin(x * 0.3) * Math.cos(z * 0.25) * 0.25 * (1 - d) - 0.6 + r() * 0.03); } geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: areia, roughness: 0.95 })); m.receiveShadow = true; ilha.add(m);
  const esp = new THREE.Mesh(new THREE.RingGeometry(37, 40, 96), new THREE.MeshBasicMaterial({ color: "#e8f4f4", transparent: true, opacity: 0.5 })); esp.rotation.x = -Math.PI / 2; esp.position.y = -0.05; ilha.add(esp); }
const alturaIlha = (x: number, z: number) => { const d = Math.hypot(x, z) / 38; return d > 1 ? -0.6 : (1 - d * d) * 2.2 + Math.sin(x * 0.3) * Math.cos(z * 0.25) * 0.25 * (1 - d) - 0.6; };
/** palmeira: tronco curvo em segmentos + folhas em leque */
const palmeira = (x: number, z: number, h: number, seed: number) => { const r = rnd(seed), grp = new THREE.Group(); grp.position.set(x, alturaIlha(x, z), z); grp.rotation.y = r() * 6.28; ilha.add(grp); const curva = 0.6 + r() * 0.8; let px = 0, py = 0;
  const mt = new THREE.MeshStandardMaterial({ map: casca, roughness: 0.9 }); for (let i = 0; i < 10; i++) { const k = i / 10, s = new THREE.Mesh(new THREE.CylinderGeometry(0.22 - k * 0.08, 0.26 - k * 0.08, h / 10 + 0.05, 8), mt); const nx = curva * k * k * 2; s.position.set((px + nx) / 2, py + h / 20, 0); s.rotation.z = -Math.atan2(nx - px, h / 10) ; grp.add(s); px = nx; py += h / 10; s.castShadow = true; }
  const fm = new THREE.MeshStandardMaterial({ color: "#3f8a2c", side: THREE.DoubleSide, roughness: 0.8 }); for (let i = 0; i < 9; i++) { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(1.6, 0.5, 3.6, -0.2); sh.quadraticCurveTo(1.6, -0.25, 0, 0); const f = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.02, bevelEnabled: false }), fm);
    f.position.set(px, py, 0); f.rotation.set(0.35 + r() * 0.3, (i / 9) * 6.28, -0.3 - r() * 0.4, "YXZ"); f.castShadow = true; grp.add(f); }
  for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), new THREE.MeshStandardMaterial({ color: "#5a3a1a" })); c.position.set(px + Math.cos(i * 2) * 0.25, py - 0.25, Math.sin(i * 2) * 0.25); grp.add(c); } return grp; };
const nat = async (n: string, x: number, z: number, s: number, ry = 0) => { const o = (await L.loadAsync(`assets/ph/${n}/1k/${n}_1k.gltf`)).scene; o.position.set(x, alturaIlha(x, z) - 0.2, z); o.scale.setScalar(s); o.rotation.y = ry; o.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); ilha.add(o); return o; };
// abrigo (galhos + teto de folhas) — pode "voar" na tempestade
const abrigo = new THREE.Group(); { const mt = new THREE.MeshStandardMaterial({ color: "#7a5a36" }); for (const [x, z] of [[-1.4, -1], [1.4, -1], [-1.4, 1], [1.4, 1]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 2.2, 6), mt); p.position.set(x, 1.1, z); p.castShadow = true; abrigo.add(p); }
  const teto = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.18, 2.6), new THREE.MeshStandardMaterial({ color: "#5c8a32" })); teto.position.y = 2.25; teto.rotation.z = 0.12; teto.castShadow = true; teto.name = "teto"; abrigo.add(teto); }
abrigo.position.set(-3, alturaIlha(-3, 2), 2); ilha.add(abrigo); const teto = abrigo.getObjectByName("teto")!;
// fogueira
const fogo = new THREE.Group(); { for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.9, 6), new THREE.MeshStandardMaterial({ color: "#4a2e18" })); l.rotation.set(Math.PI / 2, (i / 5) * Math.PI, 0); l.position.y = 0.1; fogo.add(l); } }
fogo.position.set(2.5, alturaIlha(2.5, 3), 3); ilha.add(fogo); const luzFogo = new THREE.PointLight("#ff8a30", 0, 14, 1.6); luzFogo.position.set(2.5, 1.2 + alturaIlha(2.5, 3), 3); cena.add(luzFogo);
const chamas: THREE.Sprite[] = []; { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d")!; const gr = x.createRadialGradient(32, 40, 2, 32, 36, 30); gr.addColorStop(0, "rgba(255,240,170,1)"); gr.addColorStop(0.4, "rgba(255,140,40,0.9)"); gr.addColorStop(1, "rgba(200,40,10,0)"); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); fogo.add(s); chamas.push(s); } }
// jangada e baú do prêmio
const jangada = new THREE.Group(); for (let i = 0; i < 7; i++) { const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 4, 8), new THREE.MeshStandardMaterial({ color: "#8a6440" })); tr.rotation.z = Math.PI / 2; tr.position.set(0, 0, i * 0.38 - 1.1); tr.castShadow = true; jangada.add(tr); } jangada.position.set(6, 0, 34); cena.add(jangada);
const bau = new THREE.Group(); { const m = new THREE.MeshStandardMaterial({ color: "#6a3a18", roughness: 0.7 }), o = new THREE.MeshStandardMaterial({ color: "#e8b830", metalness: 0.9, roughness: 0.25 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.8, 0.9), m); b.position.y = 0.4; bau.add(b); const tp = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 1.4, 12, 1, false, 0, Math.PI), m); tp.rotation.z = Math.PI / 2; tp.position.y = 0.8; bau.add(tp);
  for (const x of [-0.5, 0.5]) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.85, 0.95), o); f.position.set(x, 0.42, 0); bau.add(f); } const ouro = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 8), new THREE.MeshBasicMaterial({ color: "#ffd860" })); ouro.scale.set(1.2, 0.35, 0.8); ouro.position.y = 0.95; bau.add(ouro); bau.traverse((q: any) => { if (q.isMesh) q.castShadow = true; }); }
bau.position.set(0, alturaIlha(0, -6), -6); ilha.add(bau); const luzBau = new THREE.PointLight("#ffd060", 0, 10, 1.5); luzBau.position.set(0, alturaIlha(0, -6) + 1.6, -6); cena.add(luzBau);
// luzes
const sol = new THREE.DirectionalLight("#fff2d8", 3); sol.position.set(30, 50, 20); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); const sc = sol.shadow.camera as THREE.OrthographicCamera; sc.left = sc.bottom = -30; sc.right = sc.top = 30; sc.far = 200; cena.add(sol); cena.add(sol.target);
const amb = new THREE.HemisphereLight("#cfe8ff", "#d8b880", 0.6); cena.add(amb);
// chuva
const chuva = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: "#a8b8d0", transparent: true, opacity: 0 })); { const n = 2500, p = new Float32Array(n * 6), r = rnd(11); for (let i = 0; i < n; i++) { const x = (r() - 0.5) * 60, y = r() * 30, z = (r() - 0.5) * 60; p.set([x, y, z, x + 0.15, y - 1.2, z], i * 6); } chuva.geometry.setAttribute("position", new THREE.BufferAttribute(p, 3)); } cena.add(chuva);

// ---------------- personagens ----------------
type Pers = { nome: string; corpo: string; junta: string; esc: number; obj?: THREE.Object3D; mixer?: THREE.AnimationMixer; acao?: THREE.AnimationAction; clips?: Map<string, THREE.AnimationClip>; olhos?: THREE.Object3D[] };
const P: Pers[] = [{ nome: "RELÂMPAGO", corpo: "#f2c418", junta: "#1e4ab8", esc: 1.0 }, { nome: "MANO ZÉ", corpo: "#f4f0e8", junta: "#2a8a3a", esc: 0.98 }, { nome: "BRUTÃO", corpo: "#8a3a1e", junta: "#2a2a2a", esc: 1.18 }, { nome: "PROFESSOR", corpo: "#5a3a8a", junta: "#e8e0d0", esc: 0.94 }];
let BASE: any = null;
const montaPersonagens = async () => { BASE = await L.loadAsync("assets/anim/AnimationLibrary_Godot_Standard.glb"); const clips = new Map(BASE.animations.map((c: THREE.AnimationClip) => [c.name, c]));
  P.forEach((p, i) => { const o = skClone(BASE.scene); o.scale.setScalar(p.esc); o.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.material = new THREE.MeshToonMaterial({ color: m.material.name === "M_Joints" ? p.junta : p.corpo }); } });
    let cab: THREE.Object3D | null = null; o.traverse((b: any) => { if (!cab && b.isBone && /head/i.test(b.name) && !/end|top/i.test(b.name)) cab = b; });
    const ac = new THREE.Group(); (cab ?? o).add(ac); const k = 1 / p.esc; ac.scale.setScalar(k * 1);
    // olhos esbugalhados (globo branco + pupila)
    const olhos: THREE.Object3D[] = []; for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.055, 14, 10), new THREE.MeshBasicMaterial({ color: "#ffffff" })); e.scale.set(1, 1.2, 0.7); e.position.set(sx * 0.045, 0.1, 0.1); const pu = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), new THREE.MeshBasicMaterial({ color: "#111111" })); pu.position.set(0, 0, 0.045); e.add(pu); ac.add(e); olhos.push(e); }
    const boca = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 12, Math.PI), new THREE.MeshBasicMaterial({ color: "#2a1010" })); boca.rotation.z = Math.PI; boca.position.set(0, 0.02, 0.12); ac.add(boca);
    if (i === 0) { const capa = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.12, 4), new THREE.MeshToonMaterial({ color: "#ffd830" })); for (const sx of [-1, 1]) { const r0 = capa.clone(); r0.position.set(sx * 0.1, 0.2, 0); r0.rotation.z = -sx * 0.9; ac.add(r0); } }
    if (i === 1) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.025, 8, 20), new THREE.MeshToonMaterial({ color: "#2a8a3a" })); b.rotation.x = Math.PI / 2; b.position.set(0, 0.16, 0); ac.add(b); }
    if (i === 2) { const bb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), new THREE.MeshToonMaterial({ color: "#3a2210" })); bb.scale.set(1.1, 0.9, 0.6); bb.position.set(0, -0.02, 0.07); ac.add(bb); }
    if (i === 3) { for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.007, 6, 16), new THREE.MeshBasicMaterial({ color: "#111" })); l.position.set(sx * 0.045, 0.1, 0.15); ac.add(l); } }
    cena.add(o); p.obj = o; p.mixer = new THREE.AnimationMixer(o); p.clips = clips as any; p.olhos = olhos; }); };
const pose = (p: Pers, clip: string, t: number, x: number, z: number, giro: number, y?: number) => { const c = p.clips!.get(clip) ?? p.clips!.get("Idle_Loop")!; if (p.acao?.getClip() !== c) { p.mixer!.stopAllAction(); p.acao = p.mixer!.clipAction(c); p.acao.play(); }
  p.acao!.time = c.name.endsWith("Loop") ? t % c.duration : Math.min(t, c.duration - 0.01); p.mixer!.update(0); p.obj!.position.set(x, y ?? alturaIlha(x, z), z); p.obj!.rotation.y = giro; p.obj!.visible = true; };
const esconde = () => P.forEach((p) => p.obj && (p.obj.visible = false));

// ---------------- 2D por cima (texto estilo desafio) ----------------
const texto = (txt: string, x: number, y: number, tam: number, k: number, cor = "#ffe23a", rot = 0) => { if (k <= 0) return; const s = k < 0.25 ? 1.6 - (k / 0.25) * 0.6 : 1; g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); g.globalAlpha = clamp(k * 5);
  g.font = `900 ${tam}px "DejaVu Sans", sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.lineWidth = tam * 0.2; g.strokeStyle = "#000"; g.strokeText(txt, 0, 0); g.fillStyle = cor; g.fillText(txt, 0, 0); g.restore(); };
const selo = (txt: string, k: number) => { if (k <= 0) return; const s = k < 0.2 ? 2.2 - (k / 0.2) * 1.2 : 1; g.save(); g.translate(W / 2, H * 0.16); g.rotate(-0.06); g.scale(s, s); g.globalAlpha = clamp(k * 6);
  g.fillStyle = "#e8241a"; g.strokeStyle = "#fff"; g.lineWidth = 10; const w = 520, h = 150; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 26); g.fill(); g.stroke(); g.font = '900 104px "DejaVu Sans", sans-serif'; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#fff"; g.fillText(txt, 0, 6); g.restore(); };
const legenda = (t: number) => { const f = (TEMPOS as [number, number, string][]).find((x) => t >= x[0] && t <= x[1] + 0.15); if (!f) return; const pal = f[2].split(" "), u = clamp((t - f[0]) / Math.max(0.3, f[1] - f[0])), n = Math.max(1, Math.ceil(u * pal.length));
  const lin: string[] = []; let cur = ""; g.font = '900 64px "DejaVu Sans", sans-serif'; for (const w0 of pal.slice(0, n)) { const tt = cur ? cur + " " + w0 : w0; if (g.measureText(tt.toUpperCase()).width > W * 0.84 && cur) { lin.push(cur); cur = w0; } else cur = tt; } lin.push(cur);
  lin.forEach((l, i) => { g.save(); g.font = '900 64px "DejaVu Sans", sans-serif'; g.textAlign = "center"; g.lineJoin = "round"; g.lineWidth = 14; g.strokeStyle = "#000"; const y = H * 0.74 + i * 80; g.strokeText(l.toUpperCase(), W / 2, y); g.fillStyle = i === lin.length - 1 ? "#ffffff" : "#ffffff"; g.fillText(l.toUpperCase(), W / 2, y); g.restore(); }); };
const flash = (t: number, t0: number, cor = "255,255,255") => { const k = 1 - clamp((t - t0) / 0.25); if (k > 0 && t >= t0) { g.fillStyle = `rgba(${cor},${k * 0.8})`; g.fillRect(0, 0, W, H); } };

// ---------------- os planos ----------------
const camAnda = (a: number[], b: number[], k: number, alvo: number[], alvo2?: number[]) => { const e = ease(clamp(k)); cam.position.set(lerp(a[0], b[0], e), lerp(a[1], b[1], e), lerp(a[2], b[2], e)); const t2 = alvo2 ?? alvo; cam.lookAt(lerp(alvo[0], t2[0], e), lerp(alvo[1], t2[1], e), lerp(alvo[2], t2[2], e)); };
const tremor = (k: number) => { cam.position.x += (Math.random() - 0.5) * k; cam.position.y += (Math.random() - 0.5) * k; };
const ambiente = (n: string, solCor: string, solI: number, ambI: number, exp: number) => { cena.background = CEUS[n]; cena.environment = CEUS[n]; sol.color.set(solCor); sol.intensity = solI; amb.intensity = ambI; R.toneMappingExposure = exp; };
const quadro = (t: number) => {
  ondas(t); esconde(); chuva.material.opacity = 0; luzFogo.intensity = 0; luzBau.intensity = 0; fogo.visible = false; teto.position.set(0, 2.25, 0); teto.rotation.set(0, 0, 0.12); jangada.visible = false;
  const y0 = (x: number, z: number) => alturaIlha(x, z);
  if (t < 2.7) { // 1: drone do mar até a ilha
    ambiente("qwantani_dawn", "#ffc890", 2.2, 0.5, 0.9); const k = t / 2.7; camAnda([0, 40, 120], [0, 14, 48], k, [0, 0, 0]); jangada.visible = true; jangada.position.set(6, Math.sin(t * 2) * 0.15, 34);
    P.forEach((p, i) => pose(p, "Idle_Loop", t + i, 5 + (i - 1.5) * 0.9, 34 + (i % 2) * 0.4, Math.PI, 0.25)); }
  else if (t < 3.8) { // 2: "30 dias" — contra-plongée na praia
    ambiente("syferfontein_18d_clear", "#fff2d8", 3, 0.6, 1); const u = t - 2.7; camAnda([0, 0.6, 22], [0, 0.9, 19], u / 1.1, [0, 3, 10]); P.forEach((p, i) => pose(p, "Idle_Loop", t + i * 0.7, (i - 1.5) * 1.6, 17, 0)); tremor(u < 0.3 ? 0.15 : 0); }
  else if (t < 6.3) { // 3: apresentação (travelling pela fila)
    ambiente("syferfontein_18d_clear", "#fff2d8", 3, 0.6, 1); const u = (t - 3.8) / 2.5; const xs = [-3.3, -1.1, 1.1, 3.3]; const xc = lerp(-3.6, 3.6, ease(u)); camAnda([xc, 1.9, 23.2], [xc, 1.9, 23.2], 1, [xc * 0.92, 1.3, 17]);
    const clipsP = ["Sprint_Loop", "Dance_Loop", "Punch_Jab", "Idle_Talking_Loop"]; P.forEach((p, i) => pose(p, i === 0 ? "Idle_Loop" : clipsP[i], t + i, xs[i], 17, 0)); }
  else if (t < 8.2) { // 4: dia 1 — construindo
    ambiente("syferfontein_18d_clear", "#fff2d8", 3.2, 0.6, 1); const u = t - 6.3; camAnda([2.5, 2.4, 12], [0.5, 2.1, 10.5], u / 1.9, [-1, 1.3, 3.6]);
    pose(P[3], "Fixing_Kneeling", 0.6 + (u % 1.6), -2.2, 3.2, 2.6); pose(P[2], "PickUp_Table", Math.min(u, 1.4), -0.6, 4.4, -2.2); pose(P[1], "Interact", u % 1.2, -4.2, 3.8, 1.4);
    const a = u * 6; pose(P[0], "Sprint_Loop", t * 1.4, 2 + Math.cos(a) * 3, 4 + Math.sin(a) * 2, -a); }
  else if (t < 10.2) { // 5: dia 7 — noite, fome
    ambiente("qwantani_night", "#8aa0e0", 0.35, 0.08, 0.55); const u = t - 8.2; fogo.visible = true; luzFogo.intensity = 7 + Math.sin(t * 20) * 1.5; chamas.forEach((s, i) => { const ph = (t * 1.3 + i / chamas.length) % 1; s.position.set(Math.sin(i * 3 + t * 5) * 0.15, 0.2 + ph * 1.1, Math.cos(i * 2) * 0.12); s.scale.setScalar(0.9 * (1 - ph) + 0.2); });
    camAnda([2.5, 2.4, 11], [2.5, 2.0, 9.6], u / 2, [2.5, 1.2, 3]); const pos = [[1, 4.2, 2.4], [2.5, 4.8, 3.1], [4, 4.2, -2.4], [3.6, 2, -1.6]]; P.forEach((p, i) => pose(p, i === 1 ? "Hit_Chest" : "Sitting_Idle_Loop", i === 1 ? (u % 1.2) : t + i, pos[i][0], pos[i][1], pos[i][2] + Math.PI, i === 1 ? undefined : y0(pos[i][0], pos[i][1]) - 0.45)); }
  else if (t < 13.3) { // 6: dia 15 — tempestade destrói o acampamento
    ambiente("wasteland_clouds", "#a8b0c0", 1.2, 0.3, 0.75); const u = t - 10.2; chuva.material.opacity = 0.3; (chuva.position as THREE.Vector3).set(cam.position.x, 0, cam.position.z - 10); chuva.position.y = -((t * 22) % 30) + 5;
    camAnda([-7, 2.8, 12], [-4, 2.4, 10], u / 3.1, [-2, 1.4, 2]); tremor(0.06); const voa = clamp((u - 1.1) / 1.4); teto.position.set(voa * 6, 2.25 + voa * 5, -voa * 3); teto.rotation.set(voa * 4, voa * 2, 0.12 + voa * 5);
    P.forEach((p, i) => { const k2 = clamp((u - 1.3) / 1.8); pose(p, u < 1.3 ? "Idle_Loop" : "Sprint_Loop", t * 1.2 + i, -3 + (i - 1.5) * 1.3 + k2 * 6, 3 + (i % 2) - k2 * 2, u < 1.3 ? 0.6 : 1.8); }); }
  else if (t < 15.7) { // 7: dia 30 — o baú do prêmio no pôr do sol
    ambiente("qwantani_sunset", "#ffa060", 2.6, 0.45, 0.95); const u = t - 13.3; luzBau.intensity = 14 + Math.sin(t * 6) * 3; camAnda([0, 2.4, 10.5], [0, 2.0, 6], u / 2.4, [0, 1.3, -4]);
    P.forEach((p, i) => pose(p, u < 2.0 ? "Walk_Loop" : "Idle_Loop", t + i * 0.3, (i - 1.5) * 1.3, 3 - clamp(u / 2.0) * 6, Math.PI)); }
  else { // 8: quem ganha? — cada um faz a sua pose, câmera gira
    ambiente("syferfontein_18d_clear", "#fff2d8", 3, 0.6, 1); const u = t - 15.7, a = u * 0.35; camAnda([Math.sin(a) * 8, 2.2, 15 + Math.cos(a) * 8], [Math.sin(a) * 8, 2.2, 15 + Math.cos(a) * 8], 1, [0, 1.3, 15]);
    const cl = ["Sprint_Loop", "Dance_Loop", "Punch_Cross", "Spell_Simple_Shoot"]; P.forEach((p, i) => pose(p, i === 0 ? "Jump_Loop" : cl[i], t * 1.1 + i, (i - 1.5) * 1.5, 15, 0, i === 0 ? y0(0, 15) + Math.abs(Math.sin(t * 5)) * 0.6 : undefined)); }
  R.render(cena, cam);
  // ---- 2D ----
  g.drawImage(cv3, 0, 0);
  const vg = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.45)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
  if (t >= 8.2 && t < 10.2) { g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = "rgb(70,90,170)"; g.fillRect(0, 0, W, H); g.restore(); const gl = g.createRadialGradient(W * 0.5, H * 0.45, 0, W * 0.5, H * 0.45, W * 0.6); gl.addColorStop(0, "rgba(255,140,50,0.25)"); gl.addColorStop(1, "rgba(255,140,50,0)"); g.fillStyle = gl; g.fillRect(0, 0, W, H); }
  if (t >= 10.2 && t < 13.3) { g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = "rgb(120,130,150)"; g.fillRect(0, 0, W, H); g.restore(); }
  if (t >= 10.2 && t < 13.3) { const rl = [11.0, 12.1].find((x) => t >= x && t < x + 0.15); if (rl) { g.fillStyle = "rgba(230,240,255,0.65)"; g.fillRect(0, 0, W, H); } }
  if (t < 2.7) { texto("4 CARAS", W / 2, H * 0.2, 150, (t - 0.25) / 1.5); texto("1 ILHA DESERTA", W / 2, H * 0.29, 100, (t - 1.4) / 1.2, "#ffffff"); }
  if (t >= 2.7 && t < 3.8) { texto("30", W / 2, H * 0.24, 420, (t - 2.75) / 1, "#ffe23a"); texto("DIAS", W / 2, H * 0.36, 180, (t - 2.85) / 1, "#ffffff"); }
  if (t >= 3.8 && t < 6.3) { const ts = [3.9, 4.7, 5.25, 5.8]; P.forEach((p, i) => { const k = (t - ts[i]) / 0.8; if (k <= 0) return; const v = p.obj!.position.clone(); v.y += 2.15 * p.esc; v.project(cam); if (v.z > 1) return; texto(p.nome, (v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H, 64, k, ["#ffe23a", "#5aff7a", "#ff6a3a", "#c89aff"][i]); }); }
  if (t >= 6.3 && t < 8.2) selo("DIA 1", (t - 6.35) / 1.5); if (t >= 8.2 && t < 10.2) selo("DIA 7", (t - 8.25) / 1.5); if (t >= 10.2 && t < 13.3) selo("DIA 15", (t - 10.25) / 1.5); if (t >= 13.3 && t < 15.7) selo("DIA 30", (t - 13.35) / 1.5);
  if (t >= 13.3 && t < 15.7) texto("PRÊMIO", W / 2, H * 0.3, 120, (t - 14.2) / 1, "#ffd830");
  if (t >= 15.7) { texto("QUEM GANHA?", W / 2, H * 0.22, 130, (t - 15.75) / 1, "#ffe23a"); texto("COMENTA AÍ ↓", W / 2, H * 0.31, 86, (t - 16.8) / 1, "#ffffff"); }
  legenda(t);
  for (const c of [2.7, 3.8, 6.3, 8.2, 10.2, 13.3, 15.7]) flash(t, c);
  if (t > DUR - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - DUR + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); }
};
(window as any).iniciar = async () => { await Promise.all(["qwantani_dawn", "syferfontein_18d_clear", "qwantani_night", "wasteland_clouds", "qwantani_sunset"].map(ceu)); await montaPersonagens();
  const r = rnd(5); for (const [x, z, h] of [[-10, -4, 7], [-12, 2, 8.5], [9, -8, 7.5], [11, 0, 9], [-6, -12, 6.5], [7, 10, 6], [-14, 10, 7], [14, 8, 8]] as number[][]) palmeira(x, z, h, Math.floor(r() * 999) + 1);
  await nat("coast_rocks_01", -22, 18, 1.2, 1); await nat("boulder_01", 15, 14, 1.4, 2); await nat("namaqualand_boulder_02", -16, -10, 1.6, 0.5); for (let i = 0; i < 6; i++) await nat(["shrub_01", "shrub_02", "shrub_03"][i % 3], (r() - 0.5) * 40, (r() - 0.5) * 30 - 5, 1.4, r() * 6);
  return true; };
(window as any).quadro = (t: number) => { quadro(t); return tela.toDataURL("image/jpeg", 0.92); };
