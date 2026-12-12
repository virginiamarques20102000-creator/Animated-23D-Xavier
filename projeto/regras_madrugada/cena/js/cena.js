// Regras do turno da madrugada — POV. Posto de beira de estrada às 3h. ~58 s, 9:16, desenhado em 1440x2560. Unidade = metro.
// Planta: loja de conveniência x[-4.5,4.5] z[-5,3.5] (piso y=0, teto 3.0), vitrine e porta de vidro em z=3.5 olhando para +z;
// balcão do caixa em x[-4.3,-0.9] z[1.6,2.3]; o novato fica atrás dele (~(-2.6, 1.62, 1.0)). Lá fora: pátio, cobertura com as bombas,
// estrada em z[22,29]. Contrato: criarCena(canvas, tempo) -> { quadro(t) }, determinístico.
// Gerado por: build.sh (concatena src/*.js)
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { carregaMalha } from "./malha.js";

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const janela = (a, b, c, d, x) => smooth(a, b, x) * (1 - smooth(c, d, x));
const entre = (a, b, x) => x >= a && x < b;
const inOutExpo = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const n1 = (x) => { const i = Math.floor(x), f = x - i, h = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1; };
const ruido = (t, s) => n1(t * s) * 0.6 + n1(t * s * 2.13 + 7.1) * 0.3 + n1(t * s * 4.7 + 3.3) * 0.1;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const D = Math.PI / 180;
function canvasTex(w, h, desenhar, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData = { canvas: c }; return t;
}
const texBrilho = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.5)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const RUIDO_GLSL = `
  float hash3(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm3(vec3 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*noise3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s/.97; }`;

// ---------- linha do tempo (imagem, câmera e som usam os mesmos instantes) ----------
const T_3H = 0.6;                                   // relógio vira 03:00
const T_APAGA = [0.95, 1.17, 1.39, 1.61, 1.83, 2.1]; // luzes da cobertura apagam (da mais longe para a mais perto)
const T_BATE = 8.0;                                 // batidas no vidro: caminhoneiro na porta
const T_PISCA = 16.4, T_PISCA_FIM = 21.0;           // regra 3: luzes de dentro piscam
const PISCA = [[16.4, 16.62, 0], [16.95, 17.15, 1], [17.55, 17.72, 2], [18.2, 18.34, 3], [18.9, 19.05, 4], [19.55, 20.3, 5]];   // [acende, apaga, cena]
const T_MULHER = 22.9, T_CAM4 = 31.6, T_VIRA = 36.0, T_333 = 39.0, T_SINO = 40.6, T_REGRA7 = 48.2;
const T_ESCURO = 50.6, T_BOTE = 52.3, T_ZE = 52.72, T_LUZ_VOLTA = 55.8, T_FIM = 58.5;
const SUSTOS = [2.1, T_BATE, 18.9, T_MULHER, T_VIRA, T_SINO, T_BOTE];

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); scene.background = new THREE.Color("#020306");
  scene.fog = new THREE.FogExp2("#04060a", 0.035);
  const camera = new THREE.PerspectiveCamera(64, W / H, 0.03, 300); scene.add(camera);
  const std = (cor, rug = 0.75, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  const uTempo = { value: 0 };
  function uvMundo(geo, esc = 1) {
    const p = geo.attributes.position, n = geo.attributes.normal, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
      if (ay >= ax && ay >= az) uv.setXY(i, p.getX(i) / esc, p.getZ(i) / esc); else if (ax >= az) uv.setXY(i, p.getZ(i) / esc, p.getY(i) / esc); else uv.setXY(i, p.getX(i) / esc, p.getY(i) / esc); }
    uv.needsUpdate = true; return geo; }
  const bloco = (x0, x1, y0, y1, z0, z1, mat, esc = 1, pai = scene) => {
    const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); uvMundo(g, esc);
    const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  const caixa = (w, h, d, x, y, z, mat, pai = scene) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  const cil = (r1, r2, h, mat, seg = 16) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat); m.castShadow = m.receiveShadow = true; return m; };
  const placa = (w, h, tex, x, y, z, ry = 0, extra = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8, ...extra })); m.position.set(x, y, z); m.rotation.y = ry; scene.add(m); return m; };

  // ---------- texturas ----------
  const tl = new THREE.TextureLoader();
  const tex = async (n, srgb = true) => { const t = await tl.loadAsync(`assets/tex/${n}`); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
  const [tConcreto, tAsfalto, tPiso, tReboco] = await Promise.all(["concreto.jpg", "asfalto.jpg", "piso.jpg", "reboco.jpg"].map((n) => tex(n)));
  const rep = (t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
  // piso de loja: lajotas claras encardidas
  const tLajota = rep(canvasTex(512, 512, (g, w) => { const r = rng(3); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const v = 168 + r() * 18; g.fillStyle = `rgb(${v},${v - 2},${v - 10})`; g.fillRect(i * 128, j * 128, 128, 128); }
    g.strokeStyle = "rgba(60,56,48,0.8)"; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, w); g.stroke(); g.beginPath(); g.moveTo(0, i * 128); g.lineTo(w, i * 128); g.stroke(); }
    for (let i = 0; i < 40; i++) { const x = r() * w, y = r() * w, rr = 10 + r() * 60; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(70,60,40,0.25)"); gr.addColorStop(1, "rgba(70,60,40,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); } }));
  // produtos nas prateleiras: caixinhas coloridas (marcas inventadas, sem texto legível)
  const tProdutos = rep(canvasTex(1024, 256, (g, w, h) => { const r = rng(11); const cores = ["#c8302a", "#e8b42a", "#2a6ac8", "#3aa04a", "#f0f0e8", "#8a2ab0", "#e86a1a", "#1a1a1a", "#d84a8a", "#2ab0b0"];
    g.fillStyle = "#1a1612"; g.fillRect(0, 0, w, h); let x = 0; while (x < w) { const bw = 60 + r() * 70, bh = 110 + r() * 90, c = cores[Math.floor(r() * cores.length)], n = 1 + Math.floor(r() * 2), saco = r() < 0.5;
      for (let k = 0; k < n; k++) { const xi = x + k * (bw / n), wi = bw / n - 5; g.fillStyle = c;
        if (saco) { g.beginPath(); g.moveTo(xi, h - 26); g.lineTo(xi + 3, h - bh + 8); g.quadraticCurveTo(xi + wi / 2, h - bh - 6, xi + wi - 3, h - bh + 8); g.lineTo(xi + wi, h - 26); g.closePath(); g.fill(); } else g.fillRect(xi, h - bh, wi, bh - 26);
        g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.ellipse(xi + wi / 2, h - bh * 0.55, wi * 0.32, bh * 0.14, 0, 0, 7); g.fill(); g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(xi + wi - 6, h - bh + 10, 5, bh - 36); }
      x += bw + 6; } g.fillStyle = "#e8e4d0"; g.fillRect(0, h - 24, w, 20); g.fillStyle = "#c8302a"; for (let i = 0; i < w; i += 128) g.fillRect(i + 10, h - 22, 30, 16); }));
  const tCigarro = canvasTex(1024, 512, (g, w, h) => { const r = rng(17); g.fillStyle = "#14110e"; g.fillRect(0, 0, w, h);
    for (let j = 0; j < 6; j++) for (let i = 0; i < 16; i++) { const c = ["#d8d4c8", "#c8302a", "#2a3a8a", "#1a1a1a", "#d8b02a", "#3a7a3a"][Math.floor(r() * 6)]; g.fillStyle = c; g.fillRect(i * 64 + 6, j * 85 + 10, 52, 66); g.fillStyle = "rgba(255,255,255,0.4)"; g.fillRect(i * 64 + 12, j * 85 + 20, 40, 8); } });
  // placa do posto (nome inventado)
  const tPlacaPosto = canvasTex(1024, 256, (g, w, h) => { g.fillStyle = "#e8e4d8"; g.fillRect(0, 0, w, h); g.fillStyle = "#b01c1c"; g.fillRect(0, 0, w, 46); g.fillRect(0, h - 46, w, 46);
    g.fillStyle = "#1a1a1a"; g.font = "bold 118px sans-serif"; g.textAlign = "center"; g.fillText("POSTO PARADA 24H", w / 2, 170); });
  const tBanheiro = canvasTex(256, 128, (g, w, h) => { g.fillStyle = "#e8e4d8"; g.fillRect(0, 0, w, h); g.fillStyle = "#1a1a1a"; g.font = "bold 44px sans-serif"; g.textAlign = "center"; g.fillText("BANHEIRO", w / 2, 80); });
  const tFechado = canvasTex(512, 256, (g, w, h) => { g.fillStyle = "#c81c1c"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.font = "bold 74px sans-serif"; g.textAlign = "center"; g.fillText("ABERTO", w / 2, 110); g.font = "bold 50px sans-serif"; g.fillText("24 HORAS", w / 2, 190); });

  // ---------- materiais ----------
  const mParede = std("#bfc2b4", 0.9, 0, { map: tReboco });
  const mPiso = std("#ffffff", 0.55, 0, { map: tLajota });
  const mTeto = std("#cfcfc8", 0.95);
  const mConcreto = std("#8a8a84", 0.95, 0, { map: tConcreto });
  const mAsfalto = std("#3a3a3c", 0.95, 0, { map: tAsfalto });
  const mMetal = std("#8c9094", 0.4, 0.7);
  const mPreto = std("#141414", 0.7);
  const mVidro = new THREE.MeshPhysicalMaterial({ color: "#a8c0c0", roughness: 0.05, metalness: 0, transmission: 0, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 1.5 });
  const mBalcao = std("#6a4a32", 0.6);
  const mTampo = std("#2a2a2c", 0.35, 0.1);
  const mVermelho = std("#a81818", 0.5);

  // ---------- loja ----------
  bloco(-4.6, 4.6, -0.1, 0, -5.1, 3.6, mPiso, 2);
  bloco(-4.6, 4.6, 3.0, 3.1, -5.1, 3.6, mTeto, 2);
  bloco(-4.7, -4.5, 0, 3.0, -5.1, 3.6, mParede, 2); bloco(4.5, 4.7, 0, 3.0, -5.1, 3.6, mParede, 2);
  bloco(-4.6, 4.6, 0, 3.0, -5.2, -5.0, mParede, 2);
  // fachada: mureta, vidro, colunas, faixa de cima; porta de vidro em x[0.2,1.4]
  bloco(-4.6, 4.6, 2.55, 3.0, 3.45, 3.6, std("#e8e4d8", 0.7)); bloco(-4.6, 0.2, 0, 0.45, 3.45, 3.6, mParede); bloco(1.4, 4.6, 0, 0.45, 3.45, 3.6, mParede);
  for (const x of [-4.55, -2.5, 0.15, 1.45, 3.0, 4.55]) bloco(x - 0.05, x + 0.05, 0, 2.55, 3.45, 3.6, mMetal);
  for (const [a, b, y0] of [[-4.5, 0.1, 0.45], [1.5, 4.5, 0.45]]) { const m = bloco(a, b, y0, 2.55, 3.5, 3.52, mVidro); m.castShadow = false; m.renderOrder = 5; }
  const porta = new THREE.Group(); porta.position.set(0.2, 0, 3.53); scene.add(porta);
  { const v = bloco(0.05, 1.15, 0.05, 2.5, -0.01, 0.01, mVidro, 1, porta); v.castShadow = false; v.renderOrder = 5;
    for (const [a, b, c, d] of [[0, 0.05, 0, 2.55], [1.15, 1.2, 0, 2.55], [0, 1.2, 0, 0.05], [0, 1.2, 2.5, 2.55]]) bloco(a, b, c, d, -0.025, 0.025, mMetal, 1, porta);
    caixa(0.03, 0.5, 0.04, 1.02, 1.1, -0.05, mMetal, porta);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.21), new THREE.MeshStandardMaterial({ map: tFechado, roughness: 0.6, emissive: "#ff2a2a", emissiveIntensity: 0.0, side: THREE.DoubleSide })); pl.position.set(0.6, 1.55, -0.02); pl.rotation.y = Math.PI; porta.add(pl); }
  // relógio digital vermelho em cima da porta (lado de dentro)
  const relogioCv = document.createElement("canvas"); relogioCv.width = 512; relogioCv.height = 192;
  const tRelogio = new THREE.CanvasTexture(relogioCv); tRelogio.colorSpace = THREE.SRGBColorSpace;
  let relogioTxt = "";
  function desenhaRelogio(txt, brilho) {
    const k = txt + "|" + brilho.toFixed(2); if (k === relogioTxt) return; relogioTxt = k;
    const g = relogioCv.getContext("2d"); g.fillStyle = "#060404"; g.fillRect(0, 0, 512, 192); g.font = "bold 150px monospace"; g.textAlign = "center";
    g.fillStyle = "rgba(90,10,10,0.5)"; g.fillText("88:88", 256, 150); g.shadowColor = "#ff2010"; g.shadowBlur = 18 * brilho; g.fillStyle = `rgba(255,${40 + 20 * brilho},30,${brilho})`; g.fillText(txt, 256, 150); g.shadowBlur = 0;
    tRelogio.needsUpdate = true; }
  const relogio = new THREE.Group(); relogio.position.set(0.8, 2.76, 3.43); relogio.rotation.y = Math.PI; scene.add(relogio);
  { caixa(0.66, 0.28, 0.06, 0, 0, 0.0, mPreto, relogio); const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.225), new THREE.MeshBasicMaterial({ map: tRelogio, toneMapped: false })); tela.position.z = 0.032; relogio.add(tela); }
  // teto: luminárias fluorescentes (emissivas) e luzes
  const mTubo = std("#f4f8f0", 0.4, 0, { emissive: "#e8f4ff", emissiveIntensity: 2.2 });
  const tubos = [];
  for (const x of [-2.6, 0.9, 3.0]) for (const z of [-3.5, -1.0, 1.6]) { const g = new THREE.Group(); g.position.set(x, 2.97, z); scene.add(g); caixa(0.32, 0.05, 1.3, 0, 0, 0, std("#d8d8d0", 0.6), g); const t1 = caixa(0.22, 0.03, 1.2, 0, -0.035, 0, mTubo, g); t1.castShadow = false; tubos.push(g); }
  const luzesDentro = [[-2.2, 2.6, 1.2, 9], [1.6, 2.6, -0.8, 7], [2.4, 2.6, -3.6, 5]].map(([x, y, z, i]) => { const l = new THREE.PointLight("#e4eef0", i, 14, 1.6); l.position.set(x, y, z); l.userData.i0 = i; scene.add(l); return l; });
  luzesDentro[0].castShadow = true; luzesDentro[0].shadow.mapSize.set(1024, 1024); luzesDentro[0].shadow.bias = -0.002; luzesDentro[0].shadow.radius = 4;
  // balcão do caixa (frente para a porta), tampo escuro, caixa registradora, display de doces
  bloco(-4.3, -0.9, 0, 1.0, 1.6, 2.3, mBalcao); bloco(-4.35, -0.85, 1.0, 1.05, 1.55, 2.35, mTampo);
  bloco(-4.5, -4.3, 0, 1.0, 1.0, 2.3, mBalcao);
  { const caixaReg = new THREE.Group(); caixaReg.position.set(-3.6, 1.05, 1.85); scene.add(caixaReg); caixa(0.4, 0.14, 0.4, 0, 0.07, 0, std("#2a2a2a", 0.5), caixaReg); const tl2 = caixa(0.3, 0.2, 0.03, 0, 0.26, -0.1, std("#1a1a1a", 0.5), caixaReg); tl2.rotation.x = -0.35;
    const vis = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.15), new THREE.MeshBasicMaterial({ color: "#2a6a4a", toneMapped: false })); vis.position.set(0, 0.26, -0.08); vis.rotation.set(-0.35, Math.PI, 0); caixaReg.add(vis); }
  for (let i = 0; i < 3; i++) { const d = caixa(0.14, 0.06, 0.1, -3.95 + i * 0.16, 1.08, 2.15, std(["#c8302a", "#e8b42a", "#2a6ac8"][i], 0.6)); d.rotation.y = 0.2; }
  // campainha de balcão (o "ding")
  const sino = new THREE.Group(); sino.position.set(-2.0, 1.05, 2.12); scene.add(sino);
  { const b = new THREE.Mesh(new THREE.SphereGeometry(0.045, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), std("#d8d8d8", 0.2, 0.9)); sino.add(b); caixa(0.1, 0.012, 0.1, 0, -0.003, 0, std("#202020", 0.4), sino); const bt = cil(0.008, 0.008, 0.02, std("#d8d8d8", 0.2, 0.9), 8); bt.position.y = 0.052; sino.add(bt); sino.userData.bt = bt; }
  // atrás do caixa: estante de cigarros e prateleira
  bloco(-4.4, -0.9, 0, 2.4, -1.45, -1.25, std("#3a2a1e", 0.7));
  placa(3.3, 1.2, tCigarro, -2.65, 1.75, -1.24, 0);
  for (const y of [1.15, 1.75, 2.35]) bloco(-4.35, -0.95, y - 0.02, y, -1.25, -0.95, std("#5a4a3a", 0.7));
  // corredores com prateleiras de produtos
  for (const x of [0.5, 2.4]) { const g = new THREE.Group(); g.position.set(x, 0, -1.8); scene.add(g);
    caixa(0.55, 1.6, 4.6, 0, 0.8, 0, std("#d0d0c8", 0.6, 0.3), g);
    for (const s of [-1, 1]) for (const y of [0.25, 0.65, 1.05, 1.45]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(4.5, 0.36), new THREE.MeshStandardMaterial({ map: (() => { const t = tProdutos.clone(); t.repeat.set(3, 1); t.offset.x = x + y * 3 + s; t.needsUpdate = true; return t; })(), roughness: 0.6 })); p.position.set(s * 0.285, y + 0.16, 0); p.rotation.y = s * Math.PI / 2; g.add(p); } }
  // geladeiras de bebida na parede da direita (luz interna; uma falha)
  const geladeiras = [];
  for (let i = 0; i < 4; i++) { const z = 1.0 - i * 1.25; const g = new THREE.Group(); g.position.set(4.25, 0, z); scene.add(g); caixa(0.5, 2.2, 1.2, 0, 1.1, 0, std("#2a2a2a", 0.5, 0.3), g);
    const ins = new THREE.Mesh(new THREE.PlaneGeometry(1.08, 1.95), new THREE.MeshStandardMaterial({ map: tProdutos, roughness: 0.5, emissive: "#ffffff", emissiveMap: tProdutos, emissiveIntensity: 0.7 })); ins.position.set(-0.26, 1.12, 0); ins.rotation.y = -Math.PI / 2; g.add(ins);
    const vd = new THREE.Mesh(new THREE.PlaneGeometry(1.12, 2.0), mVidro); vd.position.set(-0.27, 1.12, 0); vd.rotation.y = -Math.PI / 2; vd.renderOrder = 5; g.add(vd); geladeiras.push(ins); }
  // porta do banheiro no fundo (com placa) e pegadas molhadas
  bloco(3.1, 4.1, 0, 2.15, -5.02, -4.98, std("#5a6a6a", 0.6)); placa(0.42, 0.21, tBanheiro, 3.6, 2.3, -4.96, 0);
  const portaBanheiro = new THREE.Group(); portaBanheiro.position.set(3.15, 0, -4.95); scene.add(portaBanheiro); bloco(0, 0.9, 0.02, 2.1, 0, 0.05, std("#7a8a8a", 0.55), 1, portaBanheiro); caixa(0.03, 0.03, 0.08, 0.8, 1.0, 0.07, mMetal, portaBanheiro);
  const mPoca = new THREE.MeshStandardMaterial({ color: "#20262a", roughness: 0.02, metalness: 0.2, transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const pegadas = []; { const r = rng(4); const pts = []; for (let i = 0; i < 16; i++) { const k = i / 15; pts.push([lerp(-2.4, 3.4, k) + (i % 2 ? 0.1 : -0.1), lerp(-0.2, -4.6, Math.sqrt(k))]); }
    for (const [x, z] of pts) { const m = new THREE.Mesh(new THREE.CircleGeometry(0.07, 14), mPoca.clone()); m.scale.set(0.8, 1.6, 1); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.003, z); scene.add(m); pegadas.push(m); } }
  const poca = new THREE.Mesh(new THREE.CircleGeometry(0.42, 28), mPoca.clone()); poca.rotation.x = -Math.PI / 2; poca.position.set(-2.0, 0.004, 2.85); scene.add(poca);
  // câmeras de segurança no teto (objetos)
  const camSeg = (x, y, z, ry) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; scene.add(g); caixa(0.08, 0.08, 0.18, 0, -0.06, 0.06, std("#e8e8e0", 0.5), g); const l = cil(0.02, 0.02, 0.02, mPreto, 10); l.rotation.x = Math.PI / 2; l.position.set(0, -0.06, 0.16); g.add(l); const led = new THREE.Mesh(new THREE.SphereGeometry(0.006, 6, 4), new THREE.MeshBasicMaterial({ color: "#ff2010" })); led.position.set(0.03, -0.04, 0.155); g.add(led); return g; };
  camSeg(-4.3, 2.95, -1.4, 0.6); camSeg(4.3, 2.95, 3.2, -2.4);
  // bilhete das regras, colado com fita no balcão (a letra corrida; a regra 7 aparece escrita em vermelho)
  const BIL = { w: 0.3, h: 0.42, x: -2.55, y: 1.053, z: 1.86 };
  const bilheteCv = document.createElement("canvas"); bilheteCv.width = 900; bilheteCv.height = 1260;
  const tBilhete = new THREE.CanvasTexture(bilheteCv); tBilhete.colorSpace = THREE.SRGBColorSpace; tBilhete.anisotropy = 16;
  const REGRAS = [["1. Se as luzes lá fora apagarem,", "NÃO olhe pra fora."], ["2. NÃO abra a porta.", "Ele imita vozes."], ["3. Se as luzes piscarem,", "NÃO se mexa."], ["4. Se pedirem a chave do", "banheiro: tá quebrado."], ["5. NUNCA olhe a câmera 4."], ["6. Às 3:33 não existe cliente.", "NÃO responda."]];
  const LINHA_Y = []; // y (em px do canvas) do começo de cada regra, para a câmera mirar
  let bilheteK = -1;
  function desenhaBilhete(k7) {
    const kk = Math.round(k7 * 40) / 40; if (kk === bilheteK) return; bilheteK = kk;
    const g = bilheteCv.getContext("2d"), w = 900, h = 1260, r = rng(21);
    g.fillStyle = "#ece4cc"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { g.fillStyle = "rgba(120,150,190,0.35)"; g.fillRect(0, 150 + i * 44, w, 2); }
    g.fillStyle = "rgba(200,80,80,0.35)"; g.fillRect(70, 0, 2, h);
    for (let i = 0; i < 18; i++) { const x = r() * w, y = r() * h, rr = 20 + r() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(120,90,40,0.22)"); gr.addColorStop(1, "rgba(120,90,40,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    const escreve = (txt, x, y, tam, cor, tremor = 1.5, inclin = -0.02) => { g.save(); g.translate(x, y); g.rotate(inclin); g.fillStyle = cor; g.font = `italic bold ${tam}px "Comic Sans MS", "Segoe Print", cursive, sans-serif`; let cx = 0;
      for (const ch of txt) { const j = rng(ch.charCodeAt(0) * 13 + Math.round(cx)); g.save(); g.translate(cx, (j() - 0.5) * tremor * 2); g.rotate((j() - 0.5) * 0.08); g.fillText(ch, 0, 0); g.restore(); cx += g.measureText(ch).width * 0.98; } g.restore(); };
    escreve("REGRAS DO TURNO", 120, 105, 70, "#1a1a3a", 2, -0.015);
    g.fillStyle = "#1a1a3a"; g.fillRect(120, 122, 560, 5);
    let y = 215; LINHA_Y.length = 0;
    for (const reg of REGRAS) { LINHA_Y.push(y - 30); for (const l of reg) { escreve(l, 95, y, 46, "#14142e", 1.6); y += 58; } y += 26; }
    escreve("— Anderson", 520, y + 10, 44, "#14142e", 1.4, -0.06); LINHA_Y.push(y + 110);
    if (k7 > 0) {   // regra 7 se escrevendo sozinha, em vermelho, letra de outra pessoa
      g.save(); g.beginPath(); g.rect(0, y + 70, 90 + 790 * k7, 260); g.clip();
      escreve("7. NÃO DEIXE O NOVATO", 85, y + 140, 54, "#9a0c0c", 4, 0.03); escreve("TERMINAR O TURNO.", 120, y + 215, 54, "#9a0c0c", 4, 0.02); g.restore();
      for (let i = 0; i < 6 * k7; i++) { const jx = 150 + i * 110, jy = y + 225; g.fillStyle = "rgba(140,10,10,0.8)"; g.fillRect(jx, jy, 5, 20 + (i * 37) % 60); } }
    tBilhete.needsUpdate = true; }
  desenhaBilhete(0);
  const bilhete = new THREE.Mesh(new THREE.PlaneGeometry(BIL.w, BIL.h), new THREE.MeshStandardMaterial({ map: tBilhete, roughness: 0.85 }));
  bilhete.rotation.set(-Math.PI / 2, 0, Math.PI + 0.06); bilhete.position.set(BIL.x, BIL.y, BIL.z); bilhete.receiveShadow = true; scene.add(bilhete);
  for (const [dx, dz] of [[-0.13, -0.19], [0.13, 0.19]]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.025), new THREE.MeshStandardMaterial({ color: "#e8e0b8", roughness: 0.3, transparent: true, opacity: 0.7 })); f.rotation.set(-Math.PI / 2, 0, 0.7); f.position.set(BIL.x + dx, BIL.y + 0.001, BIL.z + dz); scene.add(f); }
  // ponto do mundo para a regra k (0..6; 6 = assinatura/regra 7)
  const pontoRegra = (k) => { const v = (LINHA_Y[k] + 40) / 1260; const loc = V(0.02, (0.5 - v) * BIL.h, 0); return bilhete.localToWorld(loc); };

  // ---------- monitor das câmeras de segurança ----------
  const rtCCTV = new THREE.WebGLRenderTarget(400, 300, { type: THREE.HalfFloatType });
  const camCCTV = new THREE.PerspectiveCamera(78, 4 / 3, 0.05, 80); camCCTV.layers.enable(1); scene.add(camCCTV);
  const POSES_CCTV = { 1: [V(4.2, 4.2, 16.5), V(0, 0.8, 8.0)], 2: [V(4.0, 2.75, 2.8), V(0.4, 0.6, -3.5)], 3: [V(4.3, 2.85, -1.0), V(3.4, 0.8, -4.9)], 4: [V(-4.0, 2.78, -1.1), V(-2.45, 1.0, 1.2)] };
  const overlayCv = document.createElement("canvas"); overlayCv.width = 400; overlayCv.height = 300; const tOverlay = new THREE.CanvasTexture(overlayCv);
  let overlayTxt = "";
  function desenhaOverlay(cam, hora) { const k = cam + hora; if (k === overlayTxt) return; overlayTxt = k; const g = overlayCv.getContext("2d"); g.clearRect(0, 0, 400, 300); g.font = "bold 22px monospace"; g.fillStyle = "#e8f0e8"; g.fillText(`CAM ${cam}`, 14, 30); g.fillText(hora, 270, 30); g.fillStyle = "#ff2a1a"; g.beginPath(); g.arc(380, 280, 7, 0, 7); g.fill(); g.fillStyle = "#e8f0e8"; g.font = "bold 16px monospace"; g.fillText("REC", 330, 286); tOverlay.needsUpdate = true; }
  const uTela = { tCam: { value: rtCCTV.texture }, tOver: { value: tOverlay }, uT: uTempo, uLig: { value: 1 }, uGlitch: { value: 0 }, uGanho: { value: 1 } };
  const luzIR = new THREE.PointLight("#ffffff", 0, 9, 1.2); scene.add(luzIR);   // infravermelho: só acende enquanto a câmera de segurança grava
  const monitor = new THREE.Group(); monitor.position.set(-1.38, 1.05, 1.62); scene.add(monitor);
  { caixa(0.42, 0.34, 0.32, 0, 0.2, 0.06, std("#2a2a28", 0.6), monitor); caixa(0.12, 0.04, 0.12, 0, 0.02, 0.06, std("#2a2a28", 0.6), monitor);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.27), new THREE.ShaderMaterial({ uniforms: uTela, toneMapped: false,
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `uniform sampler2D tCam, tOver; uniform float uT, uLig, uGlitch, uGanho; varying vec2 vUv;
        float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
        void main(){ vec2 uv = vUv; float gl = uGlitch * step(0.7, h(vec2(floor(uv.y*40.), floor(uT*24.)))); uv.x += gl * (h(vec2(floor(uv.y*40.), uT)) - 0.5) * 0.2;
          vec2 q = uv - .5; uv = .5 + q * (1. - 0.08*dot(q,q));
          vec3 c = texture2D(tCam, uv).rgb; float l = dot(c, vec3(.3,.59,.11)) * uGanho; l = pow(l, 0.8) * 1.3;
          vec3 col = vec3(l) * vec3(0.82, 1.0, 0.86);
          col *= 0.86 + 0.14*sin(uv.y*620.); col += (h(uv*vec2(400.,300.) + floor(uT*30.)) - 0.5) * 0.12;
          col *= 1. - 0.25*smoothstep(0.0, 0.08, fract(uv.y*0.7 - uT*0.21)) * (1. - smoothstep(0.08, 0.16, fract(uv.y*0.7 - uT*0.21)));
          vec4 o = texture2D(tOver, vUv); col = mix(col, o.rgb, o.a);
          col *= smoothstep(0.75, 0.25, length(q)) * 0.5 + 0.5;
          gl_FragColor = vec4(col * uLig + vec3(0.01,0.012,0.01), 1.); }` }));
    tela.position.set(0, 0.21, 0.222); monitor.add(tela); monitor.lookAt(-2.6, 1.05, 0.95); monitor.rotateY(Math.PI); }
  // o monitor olha para o novato: a tela fica no +z local; vira para ele
  monitor.rotation.set(0, 0, 0); monitor.lookAt(-2.6, 1.05, 0.95);
  const luzMonitor = new THREE.PointLight("#9ad8a8", 0.0, 2.2, 2); luzMonitor.position.set(-1.6, 1.3, 1.4); scene.add(luzMonitor);

  // ---------- lado de fora: pátio, cobertura, bombas, placa, estrada ----------
  bloco(-30, 30, -0.12, -0.02, 3.6, 21.5, mConcreto, 3);
  bloco(-60, 60, -0.13, -0.03, 21.5, 29.5, mAsfalto, 4);
  bloco(-60, 60, -0.12, -0.02, 29.5, 60, std("#1a1e14", 1), 4);
  for (let i = -15; i < 15; i++) { const f = caixa(1.6, 0.005, 0.12, i * 4, -0.025, 25.5, std("#c8c0a0", 0.8)); f.receiveShadow = true; f.castShadow = false; }
  // cobertura
  bloco(-7.5, 7.5, 4.4, 5.0, 5.5, 15.5, std("#e8e4dc", 0.8));
  bloco(-7.55, 7.55, 4.4, 4.75, 5.45, 5.55, mVermelho); bloco(-7.55, 7.55, 4.4, 4.75, 15.45, 15.55, mVermelho); bloco(-7.55, -7.45, 4.4, 4.75, 5.5, 15.5, mVermelho); bloco(7.45, 7.55, 4.4, 4.75, 5.5, 15.5, mVermelho);
  for (const x of [-5, 5]) for (const z of [8.5, 12.5]) { const c = cil(0.2, 0.2, 4.4, std("#d8d4cc", 0.6), 12); c.position.set(x, 2.2, z); scene.add(c); }
  const mPainel = std("#ffffff", 0.4, 0, { emissive: "#eaf4ff", emissiveIntensity: 2.5 });
  const paineis = [];   // ordem de apagar: do fundo para a frente
  for (const z of [12.5, 8.3]) for (const x of [4, 0, -4]) { const p = caixa(1.6, 0.04, 0.9, x, 4.38, z, mPainel.clone()); p.castShadow = false; paineis.push(p); }
  const luzesFora = [[0, 4.2, 12.5], [0, 4.2, 8.3], [-4, 4.2, 10.4], [4, 4.2, 10.4]].map(([x, y, z]) => { const l = new THREE.SpotLight("#e8f2ff", 60, 18, 1.15, 0.6, 1.4); l.position.set(x, y, z); l.target.position.set(x, 0, z); scene.add(l, l.target); return l; });
  luzesFora[1].castShadow = true; luzesFora[1].shadow.mapSize.set(1024, 1024); luzesFora[1].shadow.bias = -0.001;
  // ilhas e bombas
  const mBomba = std("#e8e4d8", 0.5); const mBombaV = std("#b01c1c", 0.5);
  for (const z of [8.5, 12.5]) for (const x of [-2.2, 2.2]) { bloco(x - 1.1, x + 1.1, 0, 0.18, z - 0.45, z + 0.45, mConcreto);
    const g = new THREE.Group(); g.position.set(x, 0.18, z); scene.add(g); caixa(0.7, 1.7, 0.42, 0, 0.85, 0, mBomba, g); caixa(0.72, 0.3, 0.44, 0, 1.55, 0, mBombaV, g);
    const vis = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.22), new THREE.MeshBasicMaterial({ color: "#0a1a10" })); vis.position.set(0, 1.15, 0.215); g.add(vis);
    for (const s of [-1, 1]) { const m = cil(0.025, 0.025, 0.9, mPreto, 6); m.position.set(s * 0.38, 0.9, 0.1); m.rotation.z = s * 0.2; g.add(m); }
    sombras(g); }
  // placa alta perto da estrada
  { const g = new THREE.Group(); g.position.set(-9, 0, 19.5); scene.add(g); const p = cil(0.15, 0.15, 7, mMetal, 10); p.position.y = 3.5; g.add(p);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(4, 1), new THREE.MeshStandardMaterial({ map: tPlacaPosto, roughness: 0.6, emissive: "#ffffff", emissiveMap: tPlacaPosto, emissiveIntensity: 0.0 })); pl.position.set(0, 7.2, 0.0); pl.rotation.y = Math.PI; g.add(pl); g.userData.placa = pl; scene.userData.placaPosto = pl; }
  // poste de luz amarela do outro lado da estrada (onde o homem de branco aparece)
  const POSTE = V(7.3, 0, 18.7);
  { const p = cil(0.09, 0.12, 6.5, mMetal, 8); p.position.set(POSTE.x, 3.25, POSTE.z); scene.add(p); const b = caixa(1.2, 0.08, 0.1, POSTE.x - 0.55, 6.45, POSTE.z, mMetal); const lp = caixa(0.4, 0.06, 0.2, POSTE.x - 1.1, 6.4, POSTE.z, std("#ffd08a", 0.4, 0, { emissive: "#ffb050", emissiveIntensity: 3 })); lp.castShadow = false; }
  const luzPoste = new THREE.SpotLight("#ffb860", 40, 16, 0.55, 0.7, 1.5); luzPoste.position.set(POSTE.x - 1.1, 6.3, POSTE.z); luzPoste.target.position.set(POSTE.x - 1.0, 0, POSTE.z - 0.3); scene.add(luzPoste, luzPoste.target);
  // mato e árvores escuras além da estrada
  { const r = rng(41); const mArv = std("#0e140e", 1); for (let i = 0; i < 70; i++) { const x = -45 + r() * 90, z = 33 + r() * 22, h = 5 + r() * 7; const c = new THREE.Mesh(new THREE.ConeGeometry(1.2 + r() * 1.4, h, 7), mArv); c.position.set(x, h / 2, z); scene.add(c); }
    for (let i = 0; i < 26; i++) { const x = (r() < 0.5 ? -1 : 1) * (12 + r() * 30), z = 2 + r() * 18, h = 4 + r() * 6; const c = new THREE.Mesh(new THREE.ConeGeometry(1 + r(), h, 7), mArv); c.position.set(x, h / 2, z); scene.add(c); } }
  // céu escuro com nuvens pesadas
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: uTempo },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 vD; uniform float uT; ${RUIDO_GLSL}
      void main(){ float h = max(vD.y, 0.); vec3 c = mix(vec3(0.035,0.04,0.05), vec3(0.006,0.007,0.012), pow(h, 0.45));
        float nv = fbm3(vec3(vD.xz/(h+0.25)*1.6 + vec2(uT*0.01, 0.), 1.3)); c = mix(c, vec3(0.05,0.055,0.06), smoothstep(0.5, 0.8, nv)*0.6*smoothstep(0.02,0.3,h));
        gl_FragColor = vec4(c, 1.); }` }));
  scene.add(ceu);
  // ambiente
  const hemi = new THREE.HemisphereLight("#4a5a6a", "#0a0806", 0.12); scene.add(hemi);
  const luzLua = new THREE.DirectionalLight("#6a7ea8", 0.35); luzLua.position.set(-20, 30, 40); luzLua.target.position.set(0, 0, 8); scene.add(luzLua, luzLua.target);
  { const envCena = new THREE.Scene(); envCena.background = new THREE.Color("#121618"); const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(envCena, 0, 0.1, 50).texture; scene.environmentIntensity = 0.35; }
  // fumaça de charuto (sprites) e brilho do Zé
  const fumaca = []; { const mF = new THREE.SpriteMaterial({ map: texBrilho, color: "#c8c8c4", transparent: true, opacity: 0, depthWrite: false });
    for (let i = 0; i < 26; i++) { const s = new THREE.Sprite(mF.clone()); s.scale.setScalar(0.2); scene.add(s); fumaca.push(s); } }
  const luzZe = new THREE.PointLight("#ffd8a0", 0, 4.5, 1.8); scene.add(luzZe);
  // luz da loja vazando pela porta (ilumina quem está do lado de fora do vidro)
  const luzPorta = new THREE.SpotLight("#e4eef0", 18, 6, 0.75, 0.6, 1.2); luzPorta.position.set(0.6, 2.7, 2.6); luzPorta.target.position.set(0.8, 1.2, 4.6); scene.add(luzPorta, luzPorta.target);
  // ======================= FANTASMAS (bonecos articulados + captura de movimento CMU) =======================
  const NOMES = ["cam", "mol", "fre", "nov", "ze"];
  const G = {}; for (const p of NOMES) for (const n of ["cabeca", "queixo", "tronco", "braco", "antebraco", "coxa", "canela"]) G[p + "_" + n] = await carregaMalha(p + "_" + n);
  G.mol_cabelo = await carregaMalha("mol_cabelo");
  function espelhaX(g) { const h = g.clone(); h.scale(-1, 1, 1); const ix = h.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } h.index.needsUpdate = true; h.computeVertexNormals(); return h; }
  const GE = {}; const espelho = (n) => GE[n] || (GE[n] = espelhaX(G[n]));
  const texIris = canvasTex(128, 128, (g, w) => { g.fillStyle = "#010102"; g.fillRect(0, 0, w, w); const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, 5); gr.addColorStop(0, "#ffffff"); gr.addColorStop(0.45, "#dff6ff"); gr.addColorStop(1, "rgba(120,200,220,0)"); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, w / 2, 5, 0, 7); g.fill(); });
  const texIrisNormal = canvasTex(128, 128, (g, w) => { g.fillStyle = "#f2ede2"; g.fillRect(0, 0, w, w); g.fillStyle = "#3a2414"; g.beginPath(); g.arc(w / 2, w / 2, 26, 0, 7); g.fill(); g.fillStyle = "#06080a"; g.beginPath(); g.arc(w / 2, w / 2, 14, 0, 7); g.fill(); g.fillStyle = "#ffffff"; g.beginPath(); g.arc(w / 2 + 9, w / 2 - 9, 5, 0, 7); g.fill(); });
  const HING = V(0.0, 0.122, 0.005);
  const Q = () => new THREE.Quaternion(), YUP = V(0, 1, 0);
  const COR_FANT = new THREE.Color("#9fd2c6");   // verde-cinza doentio
  // material de fantasma: cor da pele desbotada e puxada para o ciano, borda brilhante (fresnel), some dos joelhos para baixo, ondas leves
  function fantasmagoriza(mat, u, cabeca = false) {
    mat.transparent = true; mat.depthWrite = true; mat.userData.chave = cabeca ? "cab" : "corpo";
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, u);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vFW;").replace("#include <project_vertex>", "#include <project_vertex>\nvFW = (modelMatrix * vec4(transformed, 1.)).xyz;");
      if (cabeca) sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float uDef, uT; varying vec3 vLoc;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvLoc = position;").replace("#include <begin_vertex>", `#include <begin_vertex>
        { float face = smoothstep(0.0, 0.07, transformed.z), lado = smoothstep(-0.03, 0.05, transformed.x);
          transformed.y -= uDef * 0.045 * lado * face * smoothstep(0.24, 0.07, transformed.y) * smoothstep(0.0, 0.06, transformed.y);
          transformed.x *= 1. - uDef * 0.22 * face * smoothstep(0.17, 0.12, transformed.y) * smoothstep(0.05, 0.11, transformed.y);
          transformed.z -= uDef * 0.012 * face * smoothstep(0.03, 0.0, abs(transformed.y - 0.135)) * step(0.02, abs(transformed.x));
          transformed += objectNormal * uDef * 0.0045 * sin(transformed.y * 95. + transformed.x * 70. + uT * 1.3) * face; }`);
      const escuro = cabeca ? `{ vec3 q = vLoc; float face = smoothstep(0.03, 0.08, q.z);
            float ojo = min(length((q.xy - vec2(0.034, 0.157)) * vec2(1., 1.25)), length((q.xy - vec2(-0.034, 0.166)) * vec2(1., 1.25)));
            float boc = smoothstep(0.022, 0.0, abs(q.y - 0.098)) * smoothstep(0.05, 0.03, abs(q.x));
            float rach = smoothstep(0.9, 1.0, sin(q.x * 160. + sin(q.y * 80.) * 4.)) * smoothstep(0.16, 0.06, q.y) * step(0.004, abs(q.x));
            float bochecha = smoothstep(0.03, 0.0, abs(q.y - 0.125)) * smoothstep(0.03, 0.05, abs(q.x));
            esc = face * clamp(0.92 * smoothstep(0.052, 0.02, ojo) + 0.55 * boc + 0.6 * rach + 0.45 * bochecha, 0., 0.95) * uDef; }` : "";
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vFW; uniform float uChao, uAlfa, uT, uPulso, uDef, uSolido; uniform vec3 uCor;" + (cabeca ? " varying vec3 vLoc;" : ""))
        .replace("#include <color_fragment>", `#include <color_fragment>
          float esc = 0.; ${escuro} diffuseColor.rgb *= 1. - esc;
          { float l = dot(diffuseColor.rgb, vec3(.3,.59,.11)); diffuseColor.rgb = mix(mix(vec3(l), diffuseColor.rgb, 0.22) * mix(vec3(1.), uCor, 0.5) * 0.82, mix(vec3(l), diffuseColor.rgb, 0.55) * mix(vec3(1.), uCor, 0.35), uSolido); }`)
        .replace("#include <opaque_fragment>", `{ vec3 Vw = normalize(vViewPosition); float fr = pow(1. - abs(dot(normalize(normal), Vw)), 2.2);
            float onda = 0.5 + 0.5*sin(vFW.y*26. - uT*4.5);
            outgoingLight = outgoingLight * (1. - 0.7*esc) + uCor * (0.035 + 0.6*fr + 0.04*onda) * (1. + 1.6*uPulso) * (1. - 0.85*esc) * (1. - 0.92*uSolido);
            float a = mix(uAlfa * (0.62 + 0.38*fr) * smoothstep(uChao, uChao + 0.55, vFW.y) * (0.9 + 0.1*onda), uAlfa, uSolido);
            diffuseColor.a = a; }
          #include <opaque_fragment>`);
    };
  }
  class Pessoa {
    constructor(nome, { escala = 1, fantasma = true, solido = 0, assustador = true, cor = COR_FANT, pai = scene } = {}) {
      this.u = { uChao: { value: -99 }, uAlfa: { value: 1 }, uT: uTempo, uPulso: { value: 0 }, uCor: { value: new THREE.Color(cor) }, uDef: { value: assustador ? 1 : 0 }, uSolido: { value: solido } };
      this.assustador = assustador;
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (fantasma) fantasmagoriza(mat, this.u);
      this.mat = mat; this.extras = []; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); pai.add(this.raiz);
      const mm = (geo, p) => { const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; p.add(m); return m; };
      this.quadril = new THREE.Group(); this.quadril.position.y = 0.9; this.raiz.add(this.quadril);
      this.torso = new THREE.Group(); this.quadril.add(this.torso); mm(G[nome + "_tronco"], this.torso);
      this.pesc = new THREE.Group(); this.pesc.position.set(0, 0.53, 0); this.torso.add(this.pesc);
      { const mc = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (fantasma) fantasmagoriza(mc, this.u, true); const c = new THREE.Mesh(G[nome + "_cabeca"], mc); c.receiveShadow = true; this.pesc.add(c); this.matCab = mc; }
      this.queixo = new THREE.Group(); this.queixo.position.copy(HING); this.pesc.add(this.queixo); const q = mm(G[nome + "_queixo"], this.queixo); q.position.copy(HING).negate();
      const ext = (m) => { m.transparent = true; this.extras.push(m); return m; };
      // olhos: brancos que brilham no escuro, pupila preta que procura
      this.olhos = [];
      const mo = ext(assustador ? new THREE.MeshStandardMaterial({ map: texIris, emissive: "#e8fbff", emissiveIntensity: 3.0, emissiveMap: texIris, roughness: 0.6 }) : new THREE.MeshStandardMaterial({ map: texIrisNormal, roughness: 0.2 }));
      const mPreto = ext(new THREE.MeshBasicMaterial({ color: "#000000" }));
      const mp = ext(assustador ? new THREE.MeshBasicMaterial({ color: "#06080a" }) : new THREE.MeshStandardMaterial({ color: { ze: "#6a3e2a", nov: "#b07458" }[nome] || "#a08070", roughness: 0.7 }));   // pálpebras escuras: o olho vira um buraco
      for (const s of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(0.034 * s, 0.166 - (s > 0 ? 0.009 : 0), 0.083); g.userData.esc = s > 0 ? 1.22 : 0.88; this.pesc.add(g);
        if (assustador) { const fundo = new THREE.Mesh(new THREE.SphereGeometry(0.028, 18, 12), mPreto); fundo.scale.set(1.15, 1.05, 0.5); fundo.position.set(0.034 * s, g.position.y - 0.002, 0.08); this.pesc.add(fundo);
        for (let k = 0; k < 2; k++) { const lg = new THREE.Mesh(new RoundedBoxGeometry(0.0045, 0.05 + 0.03 * k, 0.003, 1, 0.0015), mPreto); lg.position.set(0.034 * s + (k - 0.5) * 0.009 * s, g.position.y - 0.04 - 0.012 * k, 0.088 - 0.006 * k); lg.rotation.x = -0.35; this.pesc.add(lg); } }
        const o = new THREE.Mesh(new THREE.SphereGeometry(0.0185, 20, 14).rotateY(-Math.PI / 2), mo); const oo = new THREE.Group(); oo.add(o); g.add(oo);
        const pal = new THREE.Mesh(new THREE.SphereGeometry(0.0195, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), mp); const pg = new THREE.Group(); pg.add(pal); g.add(pg);
        const pi = new THREE.Mesh(new THREE.SphereGeometry(0.0196, 18, 8, 0, Math.PI * 2, Math.PI * 0.62, Math.PI * 0.38), mp); const pig = new THREE.Group(); pig.add(pi); g.add(pig);   // pálpebra de baixo (aperta no riso)
        this.olhos.push({ g, oo, pg, pig });
      }
      // sobrancelhas grossas (sobem no susto, descem e juntam na bronca)
      this.sobr = [];
      const ms = ext(new THREE.MeshStandardMaterial({ color: "#2a3038", roughness: 0.9 }));
      for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(0.036 * s, 0.193, 0.092); this.pesc.add(g);
        const b = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.009, 0.01, 2, 0.004), ms); b.rotation.x = -0.25; g.add(b); this.sobr.push({ g, s }); }
      // dentes: arcada de cima presa na cabeça, de baixo no queixo (aparecem quando a boca abre ou no sorriso)
      const md = ext(new THREE.MeshStandardMaterial({ color: assustador ? "#cfc4a0" : "#f2eee2", roughness: 0.35, emissive: assustador ? "#3a4038" : "#000000", emissiveIntensity: 0.5 }));
      const arcada = (y, pai, h, cima) => { const g = new THREE.Group(); for (let i = 0; i < 9; i++) { const a = (i - 4) * 0.19; const hh = h * (1.5 + 0.6 * ((i * 7) % 3) / 2); const d = new THREE.Mesh(assustador ? new THREE.ConeGeometry(0.0031, hh, 5) : new RoundedBoxGeometry(0.0046, h * 1.1, 0.0035, 1, 0.0012), md); d.position.set(Math.sin(a) * 0.022, y + (cima ? -0.3 : 0.3) * hh, 0.057 + Math.cos(a) * 0.022); d.rotation.set(cima ? Math.PI : 0, a, 0.15 * Math.sin(i * 2.7)); g.add(d); } pai.add(g); return g; };
      arcada(0.1013, this.pesc, 0.0064, true); const inf = arcada(0.0937, this.queixo, 0.0056, false); inf.position.copy(HING).negate();
      { const cav = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), mPreto); cav.scale.set(1.0, 0.75, 0.62); cav.position.set(0, 0.093, 0.047); this.pesc.add(cav); }
      const lingua = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 8), ext(new THREE.MeshStandardMaterial({ color: "#3a1418", roughness: 0.4 }))); lingua.scale.set(1.2, 0.45, 1.3); lingua.position.set(0, 0.09, 0.06); inf.add(lingua);
      this.bracos = []; this.pernas = [];
      for (const s of [1, -1]) {   // 1 = direito (o rosto olha +z, então a direita dele é -x)
        const omb = new THREE.Group(); omb.position.set(-0.18 * s, 0.46, 0); this.torso.add(omb);
        mm(G[nome + "_braco"], omb);
        const cot = new THREE.Group(); cot.position.y = -0.28; omb.add(cot);
        mm(s > 0 ? G[nome + "_antebraco"] : espelho(nome + "_antebraco"), cot);
        const mao = new THREE.Group(); mao.position.set(0, -0.33, 0.02); cot.add(mao);
        this.bracos.push({ omb, cot, mao, s });
        const qd = new THREE.Group(); qd.position.set(-0.09 * s, -0.04, 0); this.quadril.add(qd);
        mm(G[nome + "_coxa"], qd);
        const joe = new THREE.Group(); joe.position.y = -0.42; qd.add(joe); mm(G[nome + "_canela"], joe);
        this.pernas.push({ qd, joe, s });
      }
      this.luz = { intensity: 0 };
      this.nome = nome;
    }
    // pose procedural (base). Braço para frente = x negativo; joelho dobra = x positivo; cotovelo dobra = x negativo
    pose(p) {
      const z = (o, a) => o.rotation.set(a?.[0] || 0, a?.[1] || 0, a?.[2] || 0);
      this.quadril.position.set(0, 0.9 + (p.alt || 0), 0);
      z(this.quadril, p.quadril); z(this.torso, p.torso); z(this.pesc, p.cab);
      const bo = p.boca || 0, esp = p.espanto || 0, ri = p.riso || 0, br = p.bravo || 0;
      this.queixo.rotation.x = 0.68 * Math.pow(bo, 0.8) + 0.09 * ri + 1.0 * (p.grito || 0);
      const [bd, be] = this.bracos, [pd, pe] = this.pernas;
      z(bd.omb, p.ombD); z(be.omb, p.ombE); bd.cot.rotation.set(p.cotD || 0, 0, 0); be.cot.rotation.set(p.cotE || 0, 0, 0);
      z(pd.qd, p.quadD); z(pe.qd, p.quadE); pd.joe.rotation.x = p.joeD || 0; pe.joe.rotation.x = p.joeE || 0;
      const pis = p.pisca || 0;
      this.olhos.forEach((o) => { o.pg.rotation.x = lerp(-0.4 - 0.5 * esp + 0.18 * ri + 0.22 * br, 1.45, pis); o.pig.rotation.x = -0.25 * ri - 0.1 * br; o.g.scale.setScalar(o.g.userData.esc * (1 + 0.3 * esp - 0.08 * ri)); });
      this.sobr.forEach((b) => { b.g.position.y = 0.193 + 0.015 * esp + 0.006 * bo + 0.004 * ri - 0.008 * br; b.g.position.x = b.s * (0.036 - 0.005 * br); b.g.rotation.z = b.s * (0.34 * esp - 0.18 * ri + 0.08 * bo - 0.42 * br); });
      this._bo = bo;
    }
    // depois da captura: cabeça acompanha a fala
    acompanhaFala(t, sem) { const bo = this._bo || 0; if (bo > 0) { this.pesc.rotateX(-0.1 * bo); this.pesc.rotateZ(0.05 * bo * Math.sin(t * 7 + sem)); } }
    // vira a cabeça para o alvo por cima da captura (para encarar a câmera)
    encara(alvo, w) {
      this.raiz.updateMatrixWorld(true); const pq = this.torso.getWorldQuaternion(Q()).invert();
      const d = alvo.clone().sub(this.pesc.getWorldPosition(V(0, 0, 0))).normalize().applyQuaternion(pq);
      d.y = clamp(d.y, -0.6, 0.6); if (d.z < 0.2) d.z = 0.2; d.normalize();
      this.pesc.quaternion.slerp(Q().setFromUnitVectors(V(0, 0, 1), d), w);
    }
    tique(t, sem, k = 1) {
      const h = (c) => { const s = Math.sin(c * 127.1 + sem * 31.7) * 43758.5453; return s - Math.floor(s); };
      const x = (t + sem) * 2.1, c = Math.floor(x), f = x - c;
      if (h(c) > 0.6 && f < 0.16) { this.pesc.rotateZ((h(c + 7) - 0.5) * 1.1 * k); this.pesc.rotateX((h(c + 3) - 0.5) * 0.5 * k); this.pesc.rotateY((h(c + 5) - 0.5) * 0.5 * k); this.raiz.position.x += (h(c + 9) - 0.5) * 0.06 * k; }
    }
    olhar(alvoMundo, t, sem, peso = 1) {
      this.raiz.updateMatrixWorld(true);
      const sac = V(ruido(t + sem, 0.9) * 0.08, ruido(t + sem + 5, 0.8) * 0.05, 0);   // olhadinhas rápidas
      this.olhos.forEach((o) => { const l = o.g.worldToLocal(alvoMundo.clone()).normalize(); const d = V(0, 0, 1).lerp(l, 0.92 * peso).add(sac).normalize(); o.oo.quaternion.setFromUnitVectors(V(0, 0, 1), d); });
    }
    alfa(a, chao) { this.u.uAlfa.value = a; this.u.uChao.value = chao; this.raiz.visible = a > 0.005; this.extras.forEach((m) => { m.opacity = a; }); this.luz.intensity = 1.6 * a; }
  }
  const pisca = (t, sem) => { const k = (t + sem) % 3.3; return k < 0.14 ? Math.sin(k / 0.14 * Math.PI) : 0; };
  const misturaPose = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key], y = b[key]; if (Array.isArray(x) || Array.isArray(y)) { const xa = x || [0, 0, 0], ya = y || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => lerp(xa[i] || 0, ya[i] || 0, k)); } else o[key] = lerp(x || 0, y || 0, k); } return o; };
  const somaPose = (a, b) => { const o = { ...a }; for (const key in b) { const y = b[key]; if (Array.isArray(y)) { const x = o[key] || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => (x[i] || 0) + (y[i] || 0)); } else o[key] = (o[key] || 0) + y; } return o; };

  // ---------- captura de movimento: carrega e redireciona para o boneco ----------
  const MOC = {}; for (const n of ["conversa", "parado", "tchau", "bronca", "aponta", "exercicio", "achou", "risada", "surpreso", "fantasma", "dar_ombros"]) MOC[n] = await (await fetch(`assets/mocap/${n}.json`)).json();
    const qDe = (a) => new THREE.Quaternion(a[0], a[1], a[2], a[3]);
  const guinadaCache = {};
  function guinada(c, i0, i1) {   // direção média para onde a pessoa da captura olha nesse trecho (para tirar o giro do corpo)
    const k = `${c}|${i0}|${i1}`; if (guinadaCache[k] !== undefined) return guinadaCache[k];
    const M = MOC[c]; let s = 0, co = 0; for (let i = i0; i <= i1; i++) { const f = V(0, 0, 1).applyQuaternion(qDe(M.q_q[i])); s += f.x; co += f.z; }
    return (guinadaCache[k] = Math.atan2(s, co)); }
  function amostraMoc(c, tl, i0, i1) {
    const M = MOC[c], n = M.p.length, f = clamp(tl * 30, 0, n - 1.001), i = Math.floor(f), k = f - i, j = Math.min(n - 1, i + 1);
    const qs = (nome) => qDe(M[nome][i]).slerp(qDe(M[nome][j]), k);
    const vs = (nome) => V(...M[nome][i]).lerp(V(...M[nome][j]), k).normalize();
    const qy = Q().setFromAxisAngle(YUP, -guinada(c, i0, i1));
    const r = { y: lerp(M.p[i][1], M.p[j][1], k) / M.y_rep, qq: qy.clone().multiply(qs("q_q")), qt: qy.clone().multiply(qs("q_t")), qc: qy.clone().multiply(qs("q_c")) };
    for (const nm of ["bE", "bD", "aE", "aD", "cE", "cD", "kE", "kD"]) r[nm] = vs(nm).applyQuaternion(qy);
    return r;
  }
  const _m4 = new THREE.Matrix4();
  function quatMembro(U, F, perna) {   // U = direção do segmento de cima, F = de baixo (no referencial do pai)
    const Y = U.clone().negate(); let perp = F.clone().addScaledVector(U, -F.dot(U));
    perp.addScaledVector(V(0, 0, perna ? -1 : 1), 0.06); perp.addScaledVector(U, -perp.dot(U));
    if (perp.lengthSq() < 1e-6) perp = V(1, 0, 0).cross(U);
    perp.normalize(); const Z = perna ? perp.negate() : perp; const X = new THREE.Vector3().crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y).normalize();
    _m4.makeBasis(X, Y, Z); return { q: Q().setFromRotationMatrix(_m4), ang: Math.acos(clamp(U.dot(F), -1, 1)) };
  }
  // aplica a captura sobre a pose atual com peso w (0..1)
  function aplicaMoc(P, c, tl, w, i0, i1) {
    if (w <= 0.001) return; const s = amostraMoc(c, tl, i0, i1);
    const iq = s.qq.clone().invert(), it = s.qt.clone().invert();
    P.quadril.quaternion.slerp(s.qq, w); P.torso.quaternion.slerp(iq.clone().multiply(s.qt), w); P.pesc.quaternion.slerp(it.clone().multiply(s.qc), w);
    P.quadril.position.y = lerp(P.quadril.position.y, 0.9 * s.y + (P.quadril.position.y - 0.9), w);
    const membro = (alvo, pivo, U, F, perna, base) => { const r = quatMembro(U.applyQuaternion(base), F.applyQuaternion(base), perna); alvo.quaternion.slerp(r.q, w); pivo.rotation.x = lerp(pivo.rotation.x, perna ? r.ang : -r.ang, w); };
    membro(P.bracos[0].omb, P.bracos[0].cot, s.bD, s.aD, false, it); membro(P.bracos[1].omb, P.bracos[1].cot, s.bE, s.aE, false, it);
    membro(P.pernas[0].qd, P.pernas[0].joe, s.cD, s.kD, true, iq); membro(P.pernas[1].qd, P.pernas[1].joe, s.cE, s.kE, true, iq);
  }
  // roteiro de movimentos de cada fantasma: [ini, fim, clipe, trecho_ini, trecho_fim] (vai e volta dentro do trecho; mistura de 0,4 s nas emendas)
  function tocaRoteiro(P, lista, t) {
    let acum = 0;
    for (const [a, b, c, s0, s1] of lista) {
      const w = janela(a - 0.4, a, b, b + 0.4, t); if (w <= 0) continue;
      const L = s1 - s0, u = (t - a) % (2 * L), tl = s0 + (u < L ? u : 2 * L - u);
      const i0 = Math.floor(s0 * 30), i1 = Math.min(MOC[c].p.length - 1, Math.floor(s1 * 30));
      acum += w; aplicaMoc(P, c, Math.max(0, tl), acum === w ? w : w / acum, i0, i1);
    }
  }

  // ---------- elenco ----------
  // caminhoneiro, mulher do banheiro e frentista antigo: entidades de carne, pálidas, rosto deformado; o Zé e o novato: gente normal
  const cam = new Pessoa("cam", { escala: 1.09, solido: 1, cor: "#b8c2b6" });
  const mol = new Pessoa("mol", { escala: 1.04, solido: 1, cor: "#c8d0cc" });
  const fre = new Pessoa("fre", { escala: 1.0, solido: 1, cor: "#c0bcb0" });
  const ze = new Pessoa("ze", { escala: 1.02, fantasma: false, assustador: false });
  const nov = new Pessoa("nov", { escala: 1.0, fantasma: false, assustador: false });
  nov.raiz.traverse((o) => o.layers.set(1));   // o próprio novato: só aparece na câmera de segurança
  const ELENCO = { CAMINHONEIRO: cam, MAE: cam, MULHER: mol, FRENTISTA: fre, ZE: ze };
  const extraDe = (P, obj) => { obj.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.transparent = true; m.castShadow = false; P.extras.push(m.material); } }); return obj; };
  // cabelo comprido e molhado da mulher (pendurado na cabeça, balança um pouco)
  { const mc = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.18, metalness: 0.1, envMapIntensity: 1.6, transparent: true }); mol.extras.push(mc);
    const c = new THREE.Mesh(G.mol_cabelo, mc); c.castShadow = true; mol.pesc.add(c); mol.cabelo = c; }
  // crachás (texto em canvas) no peito
  const cracha = (P, nome, cor) => { const t = canvasTex(256, 96, (g, w, h) => { g.fillStyle = "#f2f0e8"; g.fillRect(0, 0, w, h); g.fillStyle = "#b01c1c"; g.fillRect(0, 0, w, 22); g.fillStyle = cor; g.font = "bold 40px sans-serif"; g.textAlign = "center"; g.fillText(nome, w / 2, 72); });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.085, 0.032), extraDe(P, new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ map: t, roughness: 0.5 }))).material); m.position.set(0.085, 0.4, 0.118); m.rotation.y = 0.25; P.torso.add(m); return m; };
  cracha(fre, "ANDERSON", "#1a1a1a"); cracha(nov, "NOVATO", "#1a1a1a");
  // charuto do Zé (na mão direita) com a brasa
  const brasa = new THREE.Mesh(new THREE.SphereGeometry(0.0075, 8, 6), new THREE.MeshBasicMaterial({ color: "#ff6a1a", toneMapped: false }));
  { const g = new THREE.Group(); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.0075, 0.0085, 0.13, 8), std("#5a3418", 0.8)); c.rotation.z = Math.PI / 2; g.add(c); brasa.position.x = 0.066; g.add(brasa); g.position.set(0.0, -0.06, 0.03); ze.bracos[0].mao.add(g); ze.charuto = g; }

  // ---------- poses base ----------
  const flutuando = (t, sem) => ({ alt: 0.03 * Math.sin(t * 1.3 + sem), ombD: [0.06 * Math.sin(t * 0.9 + sem), 0, 0.18 + 0.05 * Math.sin(t * 0.7 + sem)], ombE: [0.06 * Math.sin(t * 0.8 + sem + 1), 0, -0.18 - 0.05 * Math.sin(t * 0.6 + sem)], cotD: -0.3, cotE: -0.3,
    quadD: [-0.15, 0, 0.04], quadE: [-0.05, 0, -0.04], joeD: 0.35 + 0.1 * Math.sin(t * 1.1 + sem), joeE: 0.25 + 0.1 * Math.sin(t * 1.3 + sem),
    cab: [0.05 * Math.sin(t * 0.5 + sem), 0.1 * Math.sin(t * 0.31 + sem), 0.06 * Math.sin(t * 0.43 + sem)], torso: [0.02, 0.03 * Math.sin(t * 0.4 + sem), 0.03 * Math.sin(t * 0.37 + sem)] });
  const levantando = (t) => ({ ombD: [-2.9, 0, 0.25], ombE: [-2.9, 0, -0.25], cotD: -0.5 - 0.1 * Math.sin(t * 9), cotE: -0.5 - 0.1 * Math.sin(t * 9), torso: [-0.12, 0, 0], cab: [-0.4, 0, 0], alt: -0.08, quadD: [-0.5, 0, 0.1], quadE: [-0.5, 0, -0.1], joeD: 0.8, joeE: 0.8 });
  const falaAtual = (t) => { let q = null; for (const f of T.falas) if (t >= f.ini - 0.15 && t < f.ini + f.dur) q = f.quem; return q; };
  // ======================= CÂMERA (POV atrás do balcão, câmera na mão, respiração) =======================
  const cabeca = (p) => { p.raiz.updateMatrixWorld(true); return p.pesc.localToWorld(V(0, 0.16, 0.06)); };
  const ALVO = {
    relogio: () => V(0.8, 2.74, 3.4), fora: () => V(0.0, 1.0, 11.0), figura: () => V(0.3, 1.6, 9.0), estrada: () => V(6.2, 1.25, 18.2), porta: () => cabeca(cam),
    frente: () => V(-1.8, 1.45, 4.5), monitor: () => monitor.localToWorld(V(0, 0.21, 0.22)), tras: () => V(-2.5, 1.45, -1.2),
    cam: () => cabeca(cam), mol: () => cabeca(mol), fre: () => cabeca(fre), ze: () => cabeca(ze), poca: () => V(-2.0, 0.6, 2.9),
    r0: () => pontoRegra(0), r1: () => pontoRegra(1), r2: () => pontoRegra(2), r3: () => pontoRegra(3), r4: () => pontoRegra(4), r5: () => pontoRegra(5), r6: () => pontoRegra(6),
  };
  // [instante, alvo, duração do giro]: giros curtos = susto; longos = olhar devagar
  const OLHA = [[0, "relogio", 0.3], [0.85, "fora", 0.55], [1.75, "figura", 0.3], [2.85, "r0", 0.22], [6.35, "fora", 0.9], [7.2, "estrada", 0.7],
    [7.98, "porta", 0.13], [11.85, "r1", 0.28], [13.25, "cam", 0.3], [15.55, "r2", 0.2], [16.3, "frente", 0.22], [18.88, "cam", 0.08], [19.5, "frente", 0.2],
    [21.15, "r3", 0.3], [22.75, "poca", 0.5], [23.25, "mol", 0.8], [30.6, "frente", 0.9], [31.65, "r4", 0.22], [32.95, "monitor", 0.35],
    [36.0, "tras", 0.2], [36.8, "monitor", 0.28], [38.9, "relogio", 0.3], [39.45, "r5", 0.22], [40.55, "fre", 0.14], [48.2, "r6", 0.6],
    [50.9, "monitor", 0.4], [52.28, "tras", 0.16], [52.72, "ze", 0.12], [56.2, "monitor", 0.45], [60, "monitor", 0.4]];
  // trajeto do olho: parado atrás do balcão; se debruça para ler o bilhete e chega perto do monitor
  const LE = [-2.56, 1.33, 1.42], EM_PE = [-2.5, 1.6, 1.08], MON = [-1.98, 1.46, 1.22];
  const CAMK = [[0, -2.5, 1.62, 1.05], [2.6, -2.5, 1.62, 1.08], [3.05, ...LE], [6.3, ...LE], [6.95, ...EM_PE], [11.7, -2.47, 1.6, 1.12], [12.05, ...LE], [13.15, ...LE], [13.55, ...EM_PE],
    [15.5, ...EM_PE], [15.75, ...LE], [16.25, ...LE], [16.5, ...EM_PE], [21.05, ...EM_PE], [21.35, ...LE], [22.7, ...LE], [23.6, ...EM_PE], [31.55, ...EM_PE], [31.8, ...LE], [32.8, ...LE],
    [33.3, ...MON], [35.95, ...MON], [36.15, -2.2, 1.55, 1.1], [36.7, -2.2, 1.55, 1.1], [37.0, ...MON], [38.7, ...MON], [39.05, ...EM_PE], [39.35, ...LE], [40.4, ...LE], [40.7, -2.52, 1.58, 0.98],
    [48.0, -2.5, 1.58, 1.02], [48.6, ...LE], [50.4, -2.56, 1.28, 1.5], [50.95, -2.3, 1.52, 1.12], [52.2, -2.3, 1.52, 1.12], [52.45, -2.35, 1.45, 1.35], [55.9, -2.35, 1.5, 1.3], [56.6, ...MON], [60, ...MON]];
  const CAM_T = CAMK.map((k) => k[0]);
  const tang = [1, 2, 3].map((c) => { const y = CAMK.map((k) => k[c]), n = y.length, d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (CAM_T[i + 1] - CAM_T[i]));
    for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
    m[0] = d[0]; m[n - 1] = d[n - 2];
    for (let i = 0; i < n - 1; i++) { if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; } const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b; if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; } }
    return m; });
  function trajeto(t) {
    t = clamp(t, 0, CAM_T[CAM_T.length - 1]); let i = 0; while (i < CAM_T.length - 2 && CAM_T[i + 1] <= t) i++;
    const h = CAM_T[i + 1] - CAM_T[i], u = (t - CAM_T[i]) / h, u2 = u * u, u3 = u2 * u;
    const f = (c) => { const y0 = CAMK[i][c + 1], y1 = CAMK[i + 1][c + 1], m0 = tang[c][i], m1 = tang[c][i + 1]; return (2 * u3 - 3 * u2 + 1) * y0 + (u3 - 2 * u2 + u) * h * m0 + (-2 * u3 + 3 * u2) * y1 + (u3 - u2) * h * m1; };
    return V(f(0), f(1), f(2));
  }
  // fôlego: sobe a cada susto; prende a respiração quando as luzes piscam (regra 3: não se mexa)
  const prende = (t) => janela(16.3, 16.5, 20.9, 21.3, t);
  const ofego = (t) => { let o = 0.3; for (const s of SUSTOS) if (t > s) o += 1.0 * Math.exp(-(t - s) / 4.0); o += 0.4 * janela(31.6, 33, 38.5, 40, t) + 0.5 * janela(48, 50, 55.8, 57.5, t); return Math.min(1.6, o) * (1 - 0.8 * prende(t)); };
  const susto = (t) => { let k = 0; for (const s of SUSTOS) if (t > s) k += Math.exp(-(t - s) * 3.4); return k; };
  const leitura = (t) => { const p = trajeto(t); return clamp((1.6 - p.y) / 0.27); };   // 1 = debruçado no bilhete
  function dirCam(t, p) {
    let i = 0; while (i < OLHA.length - 2 && OLHA[i + 1][0] <= t) i++;
    const a = ALVO[OLHA[i][1]]().sub(p).normalize(); if (i === 0) return a;
    const prev = ALVO[OLHA[i - 1][1]]().sub(p).normalize();
    const k = inOutExpo(clamp((t - OLHA[i][0]) / OLHA[i][2])); return prev.clone().lerp(a, k).normalize();
  }
  function poseCamera(t) {
    const p = trajeto(t), of = ofego(t), su = susto(t), le = leitura(t), pr = prende(t);
    const fr = 0.3 + 0.8 * clamp(of - 0.3);
    const resp = Math.sin(t * Math.PI * 2 * fr);
    const eb = bocaDe("EU", t);
    const s = (0.55 + 0.9 * of + 3.0 * su + 0.8 * eb) * (1 - 0.75 * pr);
    p.y += resp * (0.006 + 0.012 * of);
    const off = V(ruido(t, 0.7) * 0.018 + ruido(t + 9, 13) * 0.005 * s, ruido(t + 3, 0.6) * 0.014 + ruido(t + 5, 14) * 0.005 * s, ruido(t + 21, 0.5) * 0.012);
    const dir = dirCam(t, p).applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.045 * (1 - 0.6 * le) + ruido(t + 11, 9) * 0.011 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.035 * (1 - 0.6 * le) + ruido(t + 13, 8.5) * 0.01 * s + resp * 0.007 * of);
    const roll = ruido(t + 7, 0.35) * 0.06 + ruido(t + 17, 7) * 0.018 * s;
    const quemFala = falaAtual(t), zoomFala = quemFala && quemFala !== "EU" ? 1 : 0;
    const perto = janela(32.9, 33.4, 35.9, 36.0, t) + janela(36.75, 37.1, 38.7, 38.9, t) + janela(50.9, 51.4, 52.2, 52.3, t) + smooth(56.2, 56.8, t);
    const fov = 70 - 30 * (1 - smooth(0.65, 1.15, t)) - 7 * su - 6 * zoomFala * (1 - su) - 22 * le - 18 * perto - 3 * eb + 10 * janela(52.25, 52.3, 52.6, 52.75, t) - 28 * janela(7.25, 7.6, 7.85, 8.0, t);
    return { p: p.add(off), dir, fov, roll, of, su };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.03, 300);

  // ======================= VISUAL "DESENHO 3D" (estudo do vídeo de referência) =======================
  // Referência: cel-shading em 2 faixas (luz chapada + sombra), quase sem brilho especular, sombra projetada macia,
  // sujeira/manchas escuras pintadas nas superfícies, contorno marrom-escuro (feito no pós, pela profundidade),
  // lente olho-de-peixe forte, paleta quente e levemente dessaturada, pretos levantados, vinheta e grão.
  const TOON_FUNC = `
    float toonNL(float d){ return smoothstep(0.0, 0.07, d) * 0.74 + smoothstep(0.40, 0.47, d) * 0.26; }
    float tHash(vec3 p){ p = fract(p*0.3183099 + .1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
    float tNoise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.-2.*f);
      return mix(mix(mix(tHash(i), tHash(i+vec3(1,0,0)), f.x), mix(tHash(i+vec3(0,1,0)), tHash(i+vec3(1,1,0)), f.x), f.y),
                 mix(mix(tHash(i+vec3(0,0,1)), tHash(i+vec3(1,0,1)), f.x), mix(tHash(i+vec3(0,1,1)), tHash(i+vec3(1,1,1)), f.x), f.y), f.z); }`;
  const LUZ_TOON = THREE.ShaderChunk.lights_physical_pars_fragment.replace(
    "vec3 irradiance = dotNL * directLight.color;", "vec3 irradiance = toonNL( dot( geometryNormal, directLight.direction ) ) * directLight.color;");
  function toonifica(mat) {
    if (!mat || !mat.isMeshStandardMaterial || mat.userData.toon) return;
    mat.userData.toon = true;
    const prev = mat.onBeforeCompile && mat.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile ? mat.onBeforeCompile : null;
    const suja = mat.userData.suja ?? 1;
    mat.onBeforeCompile = (sh, r) => {
      if (prev) prev.call(mat, sh, r);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vToonO;")
        .replace("#include <begin_vertex>", "#include <begin_vertex>\nvToonO = position;");
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vToonO; ${TOON_FUNC}`)
        .replace("#include <lights_physical_pars_fragment>", LUZ_TOON)
        .replace("#include <color_fragment>", `#include <color_fragment>
          { float gm = tNoise(vToonO*2.3)*0.55 + tNoise(vToonO*7.9 + 3.1)*0.3 + tNoise(vToonO*23.)*0.15;
            diffuseColor.rgb *= 1. - ${(0.2 * suja).toFixed(3)}*smoothstep(0.52, 0.82, gm); }`)
        .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
          reflectedLight.directSpecular *= 0.12; reflectedLight.indirectSpecular *= 0.3;`);
    };
    mat.customProgramCacheKey = () => "toon|" + suja + "|" + (mat.userData.chave || "") + "|" + (prev ? prev.toString() : "");
    mat.needsUpdate = true;
  }
  scene.traverse((o) => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(toonifica); });
  // luz quente de cabine (âmbar da referência), sem brilho

  // ======================= PÓS: profundidade de campo, bloom, tone mapping, lente =======================
  const RW = Math.round(W * PR), RH = Math.round(H * PR);
  const rtCena = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, samples: 2 });
  rtCena.depthTexture = new THREE.DepthTexture(RW, RH); rtCena.depthTexture.type = THREE.FloatType;
  const rtDof = new THREE.WebGLRenderTarget(Math.round(RW / 2), Math.round(RH / 2), { type: THREE.HalfFloatType });
  const COC_GLSL = `uniform sampler2D tProf; uniform float uNear, uFar, uFoco, uK, uKPerto, uCocMax;
    float distDe(vec2 uv){ float d = texture2D(tProf, uv).x; return (uNear*uFar)/(uFar - d*(uFar-uNear)); }
    float cocDe(float z){ float c = 1. - uFoco/z; c = c>0. ? c*uK : -c*uK*uKPerto; return min(c, uCocMax); }`;
  const uDof = { tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, uNear: { value: 0.05 }, uFar: { value: 6000 }, uFoco: { value: 10 }, uK: { value: 0.0 }, uKPerto: { value: 0.25 }, uCocMax: { value: 0.0035 }, uAsp: { value: W / H }, uRes: { value: new THREE.Vector2(RW / 2, RH / 2) } };
  const quadDof = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uDof, depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D tCor; uniform float uAsp; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ float zc = distDe(vUv); float cc = cocDe(zc);
        vec3 s = texture2D(tCor, vUv).rgb; float w = 1.; float px = 1./uRes.x;
        for(int i=1;i<40;i++){ float fi=float(i); float r = sqrt(fi/39.)*uCocMax; float a = fi*2.39996;
          vec2 o = vec2(cos(a), sin(a)*uAsp)*r; vec2 u = vUv + o;
          float zs = distDe(u); float cs = cocDe(zs); if(zs > zc) cs = min(cs, cc*1.2+0.0006);
          float wi = clamp((cs - r)/(px*2.) + 1., 0., 1.);
          vec3 c = texture2D(tCor, u).rgb; c = min(c, vec3(40.)); s += c*wi; w += wi; }
        gl_FragColor = vec4(s/w, cc); }` }));
  const cenaDof = new THREE.Scene(); cenaDof.add(quadDof); const camOrto = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const composer = new EffectComposer(renderer); composer.setPixelRatio(PR); composer.setSize(W, H);
  const combina = new ShaderPass(new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, tDof: { value: rtDof.texture }, uNear: uDof.uNear, uFar: uDof.uFar, uFoco: uDof.uFoco, uK: uDof.uK, uKPerto: uDof.uKPerto, uCocMax: uDof.uCocMax, uRes: { value: new THREE.Vector2(RW, RH) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tCor, tDof; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      float invZ(vec2 uv){ return 1./distDe(uv); }
      void main(){ vec3 a = texture2D(tCor, vUv).rgb; vec4 b = texture2D(tDof, vUv); float c = max(cocDe(distDe(vUv)), b.a);
        float k = smoothstep(0.7/uRes.x, 2.6/uRes.x, c); vec3 col = mix(a, b.rgb, k);
        // contorno de tinta: laplaciano de 1/z (zero em qualquer plano; acende em silhuetas e quinas)
        float d0 = texture2D(tProf, vUv).x;
        if (d0 < 0.99999) {
          vec2 px = vec2(uRes.x/380.) / uRes; float z0 = invZ(vUv); float e = 0.;
          for (int i = 0; i < 4; i++) { vec2 o = (i==0? vec2(1.,0.) : i==1? vec2(0.,1.) : i==2? vec2(0.7,0.7) : vec2(0.7,-0.7)) * px;
            float zp = invZ(vUv + o), zm = invZ(vUv - o);
            float sil = max(abs(zp - z0), abs(zm - z0)) / z0;                  // degrau (silhueta)
            float qui = abs(zp + zm - 2.*z0) / z0;                              // dobra (quina)
            e = max(e, max(smoothstep(0.035, 0.09, sil), smoothstep(0.006, 0.018, qui))); }
          float dist = 1./z0; e *= 1. - smoothstep(220., 900., dist);            // longe, o traço some na névoa
          e *= 1. - k*0.3;
          col = mix(col, col*0.12 + vec3(0.06, 0.038, 0.026), e);
        }
        gl_FragColor = vec4(col, 1.); }` }));
  composer.addPass(combina);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.03, 0.3, 0.97); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.0008 }, uRes: { value: new THREE.Vector2(RW, RH) }, uBranco: { value: 0 }, uPreto: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uBranco,uPreto; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente olho-de-peixe (barril) como na referência; a câmera renderiza mais aberta para compensar o zoom do centro
        { vec2 q = (uv - .5) * vec2(0.5625, 1.) * 2.; float r2 = dot(q, q); q *= (1. + 0.12*r2) / (1. + 0.12*1.3164); uv = q / vec2(0.5625, 1.) * .5 + .5; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        { vec2 px = 1./uRes; vec3 m = texture2D(tDiffuse, uv).rgb;   // nitidez (unsharp) para o quadro não parecer embaçado
          vec3 v = (texture2D(tDiffuse, uv+vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv-vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv+vec2(0.,px.y)).rgb + texture2D(tDiffuse, uv-vec2(0.,px.y)).rgb)*0.25;
          c += (m - v) * 0.85; c = max(c, 0.); }
        // gradação de terror: fria, dessaturada, pretos azulados, vinheta forte; o susto dá um tranco de aberração cromática
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 0.72);
        c = c*vec3(0.93, 1.02, 0.97) + vec3(0.004, 0.012, 0.012)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.18);
        vec2 q=vUv-.5; q.x*=0.62; c*=mix(1., smoothstep(.78,.12,length(q)), .62);
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);
  const SEM = { cam: 1.3, mol: 2.9, fre: 4.1, ze: 5.7, nov: 7.3 };
  const parado = (t, sem, k = 1) => ({ ombD: [0.03 * Math.sin(t * 0.7 + sem), 0, 0.1], ombE: [0.03 * Math.sin(t * 0.6 + sem), 0, -0.1], cotD: -0.12, cotE: -0.12, torso: [0.02 + 0.015 * Math.sin(t * 1.1 + sem) * k, 0, 0], cab: [0.04, 0, 0] });
  // luzes de dentro: ligadas, piscam na regra 3, apagam no fim (até o Zé ir embora)
  function luzDentro(t) {
    if (t >= T_PISCA && t < T_PISCA_FIM) { for (const [a, b] of PISCA) if (t >= a && t < b) return n1(t * 60) > -0.6 ? 1 : 0.3; return 0.0; }
    if (t >= T_ESCURO - 0.5 && t < T_ESCURO) return n1(t * 40) > 0.1 ? 1 : 0.15;
    if (t >= T_BOTE && t < T_ZE) return n1(t * 70) > -0.3 ? 0.9 : 0.05;   // as luzes estouram no bote
    if (t >= T_ESCURO && t < T_LUZ_VOLTA) return 0;
    if (t >= T_LUZ_VOLTA && t < T_LUZ_VOLTA + 0.35) return n1(t * 50) > -0.2 ? 1 : 0.2;
    return 1 - 0.06 * (n1(t * 9) > 0.85 ? 1 : 0);
  }
  const cenaPisca = (t) => { for (const [a, b, c] of PISCA) if (t >= a - 0.25 && t < b + 0.25) return c; return -1; };
  const relogioHora = (t) => { if (t < T_3H) return [2, 59]; if (t >= T_LUZ_VOLTA) return [5, 0]; if (t >= T_333) return [3, 33]; return [3, Math.floor(lerp(0, 32.99, (t - T_3H) / (T_333 - T_3H)))]; };
  const dd = (n) => String(n).padStart(2, "0");
  function cctvCam(t) { if (t >= 31.55) return 4; return [1, 2, 3][Math.floor(t / 2.6) % 3]; }
  const monitorLig = (t) => (t >= 38.85 && t < 50.85) || t >= 58.15 ? 0.04 : 1;
  const monitorGlitch = (t) => Math.max(janela(31.4, 31.5, 31.65, 31.8, t), janela(36.9, 37.0, 37.1, 37.25, t), janela(38.6, 38.7, 38.8, 38.9, t), janela(50.8, 50.9, 51.0, 51.15, t), janela(57.9, 58.0, 58.1, 58.15, t), 0.25 * janela(52.2, 52.3, 52.7, 52.8, t));
  // coloca e posa uma pessoa (a = visível 0..1)
  function poe(P, a, pos, rotY, chao = -99) { P.alfa(a, chao); if (a <= 0) return false; P.raiz.position.copy(pos); P.raiz.rotation.set(0, rotY, 0); return true; }
  function posePessoas(t, camPos, camDir) {
    const cp = V(camPos.x, 0, camPos.z);
    // ---- caminhoneiro ----
    { const P = cam, sem = SEM.cam; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem), olho = camPos, enc = 0.7, mov = null; const ps = cenaPisca(t);
      if (t < 3.0) { a = 1; pos = V(0.3, 0, 9.0); ry = viraPara(pos, cp); mov = "parado"; }
      else if (t >= T_BATE - 0.05 && t < T_PISCA) { a = 1; pos = V(0.85, 0, 3.95); ry = Math.PI - 0.05;
        const bate = t < 9.2 ? Math.abs(Math.sin((t - T_BATE) * Math.PI * 4.2)) : 0;
        p = { ...p, ombD: [-1.75 + 0.18 * bate, 0, 0.15], cotD: -0.55 - 0.25 * bate, ombE: [-0.1, 0, -0.12], cab: [0.08, 0, 0.32 * smooth(12.6, 13.4, t)] };
        p.riso = 1; p.boca = bocaDe("CAMINHONEIRO", t) + bocaDe("MAE", t) * 1.25; p.grito = 0.55 * janela(13.5, 13.7, 15.5, 15.9, t); }
      else if (ps >= 0 && ps <= 4) { a = 1; const L = [[0.85, 3.95], [0.7, 3.0], [-0.6, 2.85], [-1.9, 2.7], [-2.45, 2.55]][ps]; pos = V(L[0], 0, L[1]); ry = viraPara(pos, cp);
        p.riso = 1; p.espanto = ps >= 3 ? 1 : 0.3; p.grito = ps === 4 ? 1 : 0; if (ps === 4) p = { ...p, torso: [0.95, 0, 0], quadril: [0.15, 0, 0], ombD: [-1.3, 0, 0.3], ombE: [-1.3, 0, -0.3], cotD: -0.3, cotE: -0.3, cab: [-0.8, 0, 0.25] }; }
      else if (t >= T_ESCURO + 0.3 && t < T_ZE + 0.7) { a = t < T_ZE ? 1 : 1 - smooth(T_ZE, T_ZE + 0.7, t); const av = smooth(T_BOTE, T_BOTE + 0.4, t) - 0.9 * smooth(T_ZE, T_ZE + 0.6, t); pos = V(-3.0, 0, -0.25 + 1.1 * av); ry = viraPara(pos, cp); p.grito = smooth(T_BOTE, T_BOTE + 0.15, t); p.espanto = 1; mov = "fantasma"; }
      if (poe(P, a, pos, ry)) { P.pose(p); if (mov) tocaRoteiro(P, [[-10, 100, mov, mov === "fantasma" ? 17.0 : 0.5, mov === "fantasma" ? 19.6 : 9.5]], t); P.encara(olho, enc); P.acompanhaFala(t, sem); P.tique(t, sem, 0.8); P.olhar(olho, t, sem); } }
    // ---- mulher do banheiro ----
    { const P = mol, sem = SEM.mol; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem, 0.4), mov = null;
      if (t >= T_MULHER && t < 30.95) { a = 1 - smooth(30.3, 30.95, t); pos = V(-2.0 + 1.2 * smooth(29.6, 30.9, t), 0, 2.85); ry = viraPara(pos, cp) + 0.6 * smooth(29.6, 30.4, t);
        p.cab = [0.25 - 0.15 * smooth(28.2, 28.8, t), 0, 0.38 + 0.25 * smooth(28.2, 28.8, t)]; p.boca = bocaDe("MULHER", t) * 0.7;
        p.ombD = [-0.15, 0, 0.06]; p.ombE = [0.05, 0, -0.06]; }
      else if (t >= 32.6 && t < 35.97) { a = 1; pos = V(-2.5, 0, 0.3 + 0.35 * smooth(33.5, 35.9, t)); ry = 0; p.cab = [0.35, 0, 0.5]; p.torso = [0.25 * smooth(34, 35.9, t), 0, 0]; p.ombD = [-0.4 * smooth(34.5, 35.9, t), 0, 0.1]; p.cotD = -0.3; }
      else if (t >= T_ESCURO + 0.3 && t < T_ZE + 0.7) { a = t < T_ZE ? 1 : 1 - smooth(T_ZE, T_ZE + 0.7, t); const av = smooth(T_BOTE, T_BOTE + 0.4, t) - 0.9 * smooth(T_ZE, T_ZE + 0.6, t); pos = V(-2.4, 0, -0.4 + 0.75 * av); ry = viraPara(pos, cp); p.grito = smooth(T_BOTE, T_BOTE + 0.15, t); p.espanto = 1; p.cab = [0.1, 0, 0.3]; mov = "fantasma"; }
      if (poe(P, a, pos, ry)) { P.pose(p); if (mov) tocaRoteiro(P, [[-10, 100, mov, 17.0, 19.6]], t); if (t < 31) P.encara(camPos, 0.35); P.acompanhaFala(t, sem); P.tique(t, sem, 1.2); P.olhar(camPos, t, sem);
        mol.cabelo.rotation.x = 0.03 * Math.sin(t * 0.9) - 0.05 * p.torso[0]; } }
    // ---- frentista antigo (Anderson) ----
    { const P = fre, sem = SEM.fre; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem), mov = null;
      if (t >= T_SINO - 0.05 && t < T_ESCURO) { a = 1; pos = V(-2.45, 0, 2.62); ry = viraPara(pos, cp);
        const toca = janela(T_SINO - 0.05, T_SINO, T_SINO + 0.3, T_SINO + 0.6, t);
        p = { ...p, ombD: [-0.75 - 0.25 * toca, 0.25 * toca, 0.2], cotD: -0.55 + 0.1 * toca, ombE: [-0.7, 0, -0.15], cotE: -0.6, torso: [0.18, 0, 0], cab: [-0.1, 0, 0.1 * Math.sin(t * 0.4)] };
        p.boca = bocaDe("FRENTISTA", t); p.riso = 0.5 + 0.5 * smooth(45.2, 45.6, t); p.bravo = 0.3; }
      else if (t >= T_ESCURO + 0.3 && t < T_ZE + 0.7) { a = t < T_ZE ? 1 : 1 - smooth(T_ZE, T_ZE + 0.7, t); const av = smooth(T_BOTE, T_BOTE + 0.4, t) - 0.9 * smooth(T_ZE, T_ZE + 0.6, t); pos = V(-1.85, 0, -0.25 + 1.1 * av); ry = viraPara(pos, cp); p.grito = smooth(T_BOTE, T_BOTE + 0.15, t); p.espanto = 1; mov = "fantasma"; }
      if (poe(P, a, pos, ry)) { P.pose(p); if (mov) tocaRoteiro(P, [[-10, 100, mov, 17.0, 19.6]], t); P.encara(camPos, 0.75); P.acompanhaFala(t, sem); P.tique(t, sem, 0.7); P.olhar(camPos, t, sem); } }
    // ---- Zé Pilintra (protetor) ----
    { const P = ze, sem = SEM.ze; let a = 0, pos = V(0, 0, 0), ry = 0, p = parado(t, sem, 0.5), olho = camPos, enc = 0;
      const charuto = (k) => ({ ombD: [-1.2 * k, 0.3 * k, 0.15], cotD: -1.9 * k - 0.1 });
      if (t >= 6.3 && t < 7.98) { a = 1; pos = V(6.2, 0, 18.2); ry = viraPara(pos, cp); p = { ...p, ombE: [0.05, 0, -0.05], cotE: -0.2, ...charuto(0.2) }; enc = 0.6; }
      else if (cenaPisca(t) === 5) { a = 1; pos = V(-2.2, 0, 2.75); ry = 0.1; p = { ...p, ...charuto(0.15), cab: [0.0, -0.25, 0] }; olho = V(0.7, 1.6, 6); }
      else if (t >= T_ZE && t < T_LUZ_VOLTA) { a = 1; pos = V(-2.4, 0, 0.32); ry = Math.PI;
        const vira = janela(53.3, 53.7, 55.3, 55.6, t); p = { ...p, ...charuto(0.6 * (1 - vira) + 0.15), cab: [0, 0, 0], torso: [0, -0.5 * vira, 0], ombE: [-0.2, 0, -0.2] }; p.boca = bocaDe("ZE", t); p.riso = 0.35 * vira; enc = 0.95 * vira; }
      else if (t >= T_LUZ_VOLTA + 0.4) { a = 1; pos = V(camPos.x + 0.25, 0, camPos.z - 0.75); ry = 0.15;   // na câmera 4, atrás do novato
        const tira = janela(56.9, 57.2, 57.7, 58.0, t); p = { ...p, ombD: [-1.25, 0, 0.35], cotD: -0.45, ombE: [-2.3 * tira - 0.1, 0, -0.35 * tira], cotE: -1.7 * tira - 0.1, cab: [0.05 - 0.25 * tira, 0, 0] }; p.riso = 0.6; olho = camCCTV.position; enc = 0.7; }
      if (poe(P, a, pos, ry)) { P.pose(p); P.encara(olho, enc); P.acompanhaFala(t, sem); P.olhar(olho, t, sem, 0.8);
        P.u.uPulso.value = 0; } }
    // ---- o novato (só na câmera de segurança): acompanha a câmera; no monitor, levanta a cabeça e encara a câmera sozinho ----
    { const P = nov, sem = SEM.nov; const pos = V(camPos.x, 0, camPos.z - 0.04), yaw = Math.atan2(camDir.x, camDir.z);
      poe(P, 1, pos, yaw); const p = parado(t, sem, 0.3); const olhaCima = janela(37.1, 37.6, 38.6, 38.85, t);
      p.cab = [0.55 * clamp(-camDir.y * 1.5) - 0.2, 0, 0]; p.ombD = [-0.5, 0, 0.1]; p.cotD = -0.4; p.ombE = [-0.5, 0, -0.1]; p.cotE = -0.4; p.riso = olhaCima;
      P.pose(p); P.encara(camCCTV.position, olhaCima); P.olhar(camCCTV.position, t, sem, olhaCima); }
  }

  function quadro(t) {
    uTempo.value = t;
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); posePessoas(t, camera.position, c0.dir); }
    const cm = poseCamera(t); aplicaCamera(cm, camera); aplicaCamera(poseCamera(Math.max(0, t - 1 / 120)), camAnt);
    posePessoas(t, camera.position, cm.dir);
    // ---- luzes ----
    const kd = luzDentro(t);
    luzesDentro.forEach((l) => { l.intensity = l.userData.i0 * kd; }); mTubo.emissiveIntensity = 2.2 * kd;
    geladeiras.forEach((g, i) => { g.material.emissiveIntensity = 0.7 * kd * (i === 2 ? (n1(t * 7) > -0.3 ? 1 : 0.15) : 1); });
    hemi.intensity = 0.05 + 0.1 * kd; luzPorta.intensity = 18 * kd;
    paineis.forEach((p, i) => { const off = T_APAGA[i]; let k = t < off ? 1 : 0; if (i === 5 && t > 1.75 && t < off) k = n1(t * 38) > 0 ? 1 : 0.1; p.material.emissiveIntensity = 2.5 * k; });
    const kf = (i) => (t < T_APAGA[i] ? 1 : 0);
    luzesFora[0].intensity = 60 * Math.max(kf(0), kf(1), kf(2)); luzesFora[1].intensity = 60 * (t < 1.75 ? 1 : t < T_APAGA[5] ? (n1(t * 38) > 0 ? 1 : 0.1) : 0);
    luzesFora[2].intensity = 40 * kf(4); luzesFora[3].intensity = 40 * kf(3);
    scene.userData.placaPosto.material.emissiveIntensity = t < T_APAGA[5] + 0.1 ? 0.9 : 0;
    // ---- relógio ----
    { const [h, m] = relogioHora(t); const pisc = t >= T_3H - 0.05 && t < T_3H + 0.3 ? (Math.floor(t * 12) % 2) : 1; desenhaRelogio(`${dd(h)}${Math.floor(t * 2) % 2 ? ":" : " "}${dd(m)}`, 0.6 + 0.4 * pisc); }
    // ---- bilhete: a regra 7 se escreve sozinha ----
    desenhaBilhete(smooth(T_REGRA7 + 0.4, T_REGRA7 + 1.9, t));
    // ---- poça e pegadas ----
    poca.material.opacity = 0.75 * smooth(T_MULHER, T_MULHER + 3, t);
    pegadas.forEach((m, i) => { m.material.opacity = 0.7 * smooth(32.5 + i * 0.12, 32.8 + i * 0.12, t); });
    // ---- campainha ----
    sino.userData.bt.position.y = 0.052 - 0.008 * janela(T_SINO - 0.03, T_SINO, T_SINO + 0.05, T_SINO + 0.12, t);
    porta.position.z = 3.53 + 0.004 * (t > T_BATE && t < 9.2 ? Math.sin((t - T_BATE) * 80) * Math.abs(Math.sin((t - T_BATE) * Math.PI * 4.2)) : 0);
    // ---- Zé: brasa, fumaça e o clarão quente quando aparece ----
    { const vis = ze.raiz.visible; brasa.material.color.setRGB(1, 0.35 + 0.15 * n1(t * 3), 0.08).multiplyScalar(1.4 + 0.6 * n1(t * 2.1));
      ze.raiz.updateMatrixWorld(true); const tip = brasa.getWorldPosition(V(0, 0, 0));
      fumaca.forEach((s, i) => { const age = ((t * 0.55 + i / fumaca.length) % 1); s.position.set(tip.x + 0.12 * age * Math.sin(i * 2.3 + t * 0.7), tip.y + 0.75 * age, tip.z + 0.1 * age * Math.cos(i * 1.7)); s.scale.setScalar(0.04 + 0.4 * age); s.material.opacity = vis ? 0.16 * Math.sin(Math.PI * age) : 0; });
      const k = t >= T_ZE && t < T_LUZ_VOLTA ? 1.2 + 4 * Math.exp(-(t - T_ZE) * 5) : 0; luzZe.intensity = k; luzZe.position.set(-2.3, 1.95, 0.75); }
    // ---- câmera de segurança e monitor ----
    { const c = cctvCam(t), [pp, aa] = POSES_CCTV[c]; camCCTV.position.copy(pp); camCCTV.lookAt(aa); camCCTV.updateMatrixWorld();
      const [h, m] = relogioHora(t); const sec = Math.floor((t * 7.3) % 60); desenhaOverlay(c, `${dd(h)}:${dd(m)}:${dd(sec)}`);
      uTela.uLig.value = monitorLig(t); uTela.uGlitch.value = monitorGlitch(t); luzMonitor.intensity = 0.6 * monitorLig(t) * (kd < 0.5 ? 1.6 : 0.6); }
    renderer.toneMappingExposure = 1.1;
    luzIR.position.copy(camCCTV.position); luzIR.intensity = 7 * (1 - kd); uTela.uGanho.value = 1 + 1.5 * (1 - kd);
    renderer.shadowMap.autoUpdate = true; renderer.setRenderTarget(rtCCTV); renderer.render(scene, camCCTV); luzIR.intensity = 0;
    renderer.shadowMap.autoUpdate = false;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.0008 + 0.004 * susto(t);
    final.uniforms.uBranco.value = 0.35 * Math.exp(-Math.max(0, t - T_ZE) * 9) * (t >= T_ZE ? 1 : 0);
    final.uniforms.uPreto.value = Math.max(1 - smooth(0.0, 0.25, t), smooth(T_FIM - 0.3, T_FIM - 0.02, t));
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera); renderer.shadowMap.autoUpdate = true;
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far; renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
