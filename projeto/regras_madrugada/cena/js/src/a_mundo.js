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
