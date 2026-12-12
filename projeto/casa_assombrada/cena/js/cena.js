// Casa assombrada — POV à noite, só com a lanterna. 94 s, 9:16, desenhado em 1440x2560. Unidade = metro.
// Planta: quintal em z>0 (chão y=-0.36), varanda e porta em z=0; hall x[-3,3] z[0,-7]; cozinha z[-7,-14]; porão x[3,8] z[-8.4,-14] em y=-3,
// janela do porão na parede x=8 dando para o quintal lateral. Contrato: criarCena(canvas, tempo) -> { quadro(t) }, determinístico.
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
const expoOut = (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k));
const inOutExpo = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const n1 = (x) => { const i = Math.floor(x), f = x - i, h = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1; };
const ruido = (t, s) => n1(t * s) * 0.6 + n1(t * s * 2.13 + 7.1) * 0.3 + n1(t * s * 4.7 + 3.3) * 0.1;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const D = Math.PI / 180;
function canvasTex(w, h, desenhar, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const texBrilho = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.5)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const RUIDO_GLSL = `
  float hash3(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm3(vec3 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*noise3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s/.97; }
  float fbm2(vec2 p){ return fbm3(vec3(p, 0.37)); }`;

// ---------- linha do tempo (imagem, câmera e som usam os mesmos instantes) ----------
const T_ABRE = 5.6;      // porta range e abre sozinha
const T_BATE = 8.0;      // porta bate atrás dele
const T_CIDA = 20.6;     // vira e dá de cara com a Dona Cida
const T_PANELA = 42.4;   // panela cai do fogão
const T_JUVE = 44.5;     // Juvenal aparece atrás da mesa
const T_PORAO = 56.3;    // porta do porão abre sozinha
const T_MRB = 63.5;      // maromba no porão
const T_VEND = 77.4;     // vendedor surge na janela de fora
const CHAO_FORA = -0.36, CHAO_PORAO = -3.0;
const T_FIM = 93.35;   // ela pula na cara
const SUSTOS = [T_BATE, T_CIDA, T_PANELA, T_JUVE, T_VEND, T_FIM];

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); scene.background = new THREE.Color("#04060b");
  scene.fog = new THREE.FogExp2("#05070d", 0.055);
  const camera = new THREE.PerspectiveCamera(64, W / H, 0.03, 300); scene.add(camera);
  const std = (cor, rug = 0.75, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  const uTempo = { value: 0 };
  // UV pelo tamanho real (1 repetição a cada "esc" metros), para a textura não esticar
  function uvMundo(geo, esc = 1) {
    const p = geo.attributes.position, n = geo.attributes.normal, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
      if (ay >= ax && ay >= az) uv.setXY(i, p.getX(i) / esc, p.getZ(i) / esc); else if (ax >= az) uv.setXY(i, p.getZ(i) / esc, p.getY(i) / esc); else uv.setXY(i, p.getX(i) / esc, p.getY(i) / esc); }
    uv.needsUpdate = true; return geo; }
  // caixa entre dois cantos (x0..x1, y0..y1, z0..z1), UV em metros; mat pode ser lista de 6 (+x,-x,+y,-y,+z,-z)
  const bloco = (x0, x1, y0, y1, z0, z1, mat, esc = 1, pai = scene) => {
    const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); uvMundo(g, esc);
    const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  const caixa = (w, h, d, x, y, z, mat, pai = scene) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  const cil = (r1, r2, h, mat, seg = 16) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat); m.castShadow = m.receiveShadow = true; return m; };
  // parede com vãos: ao longo de x (em z = c) ou de z (em x = c); vaos = [[a0, a1, y0, y1], ...]
  function parede(eixo, c, esp, a0, a1, y0, y1, vaos, mat, esc = 1) {
    const V2 = [...vaos].sort((p, q) => p[0] - q[0]); let cur = a0; const peca = (a, b, ya, yb) => { if (b - a < 1e-3 || yb - ya < 1e-3) return;
      if (eixo === "x") bloco(a, b, ya, yb, c - esp / 2, c + esp / 2, mat, esc); else bloco(c - esp / 2, c + esp / 2, ya, yb, a, b, mat, esc); };
    for (const [h0, h1, hy0, hy1] of V2) { peca(cur, h0, y0, y1); peca(h0, h1, y0, hy0); peca(h0, h1, hy1, y1); cur = h1; }
    peca(cur, a1, y0, y1);
  }

  // ---------- texturas ----------
  const tl = new THREE.TextureLoader();
  const tex = async (n, srgb = true) => { const t = await tl.loadAsync(`assets/tex/${n}`); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
  const [tMadeira, tConcreto, tAzulejo, tGrama, tTelha, tReboco] = await Promise.all(["madeira.jpg", "concreto.jpg", "azulejo.jpg", "grama.jpg", "telha.jpg", "reboco.jpg"].map((n) => tex(n)));
  const rep = (t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
  // papel de parede velho: listras e flores desbotadas, manchas de infiltração, pedaços descascados
  const tPapel = rep(canvasTex(1024, 1024, (g, w) => { const r = rng(5); g.fillStyle = "#5d6650"; g.fillRect(0, 0, w, w);
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "rgba(40,48,36,0.5)" : "rgba(120,124,96,0.25)"; g.fillRect(i * w / 8, 0, w / 16, w); }
    g.fillStyle = "rgba(150,140,100,0.35)"; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const x = i * w / 8 + w / 32 + (j % 2) * w / 16, y = j * w / 8 + w / 16;
      for (let k = 0; k < 5; k++) { g.beginPath(); g.ellipse(x + Math.cos(k * 1.256) * 12, y + Math.sin(k * 1.256) * 12, 9, 5, k * 1.256, 0, 7); g.fill(); } }
    for (let i = 0; i < 14; i++) { const x = r() * w, y = r() * w * 0.5, rr = 60 + r() * 160; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(60,44,20,0.55)"); gr.addColorStop(0.7, "rgba(70,52,26,0.25)"); gr.addColorStop(1, "rgba(70,52,26,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 3); }
    for (let i = 0; i < 9; i++) { g.fillStyle = "rgba(170,160,140,0.85)"; g.beginPath(); let x = r() * w, y = r() * w; g.moveTo(x, y); for (let k = 0; k < 9; k++) g.lineTo(x + (r() - 0.5) * 140, y + (r() - 0.5) * 110); g.fill(); }
    for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(20,16,10,${r() * 0.12})`; g.fillRect(r() * w, r() * w, 2, 2); } }));
  // tábuas da fachada, tinta branca descascando
  const tTabua = rep(canvasTex(1024, 1024, (g, w) => { const r = rng(8); const n = 8, s = w / n;
    for (let i = 0; i < n; i++) { const v = 150 + r() * 30; g.fillStyle = `rgb(${v},${v - 4},${v - 14})`; g.fillRect(0, i * s, w, s); g.fillStyle = "rgba(20,14,8,0.8)"; g.fillRect(0, i * s + s - 6, w, 6);
      for (let k = 0; k < 30; k++) { g.fillStyle = `rgba(80,60,40,${0.2 + r() * 0.5})`; g.fillRect(r() * w, i * s + r() * s, 20 + r() * 120, 2 + r() * 8); } }
    for (let i = 0; i < 6; i++) { const x = r() * w; const gr = g.createLinearGradient(0, 0, 0, w); gr.addColorStop(0, "rgba(40,30,20,0.6)"); gr.addColorStop(1, "rgba(40,30,20,0)"); g.fillStyle = gr; g.fillRect(x, 0, 14 + r() * 30, w); } }));
  const quadroTex = (desenho) => canvasTex(256, 320, (g, w, h) => { g.fillStyle = "#1c140e"; g.fillRect(0, 0, w, h); desenho(g, w, h);
    const gr = g.createRadialGradient(w / 2, h / 2, 40, w / 2, h / 2, 200); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,0.7)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const retrato = (pele, roupa, cabelo, olhosVazios) => quadroTex((g, w, h) => { g.fillStyle = "#2c3a30"; g.fillRect(0, 0, w, h); g.fillStyle = roupa; g.beginPath(); g.ellipse(w / 2, h, 110, 110, 0, Math.PI, 0); g.fill();
    g.fillStyle = pele; g.beginPath(); g.ellipse(w / 2, 140, 52, 66, 0, 0, 7); g.fill(); g.fillStyle = cabelo; g.beginPath(); g.ellipse(w / 2, 100, 58, 40, 0, Math.PI, 0); g.fill();
    g.fillStyle = olhosVazios ? "#000" : "#2a1a10"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(w / 2 + s * 20, 136, olhosVazios ? 10 : 6, olhosVazios ? 12 : 5, 0, 0, 7); g.fill(); }
    g.strokeStyle = "#5a2a20"; g.lineWidth = 4; g.beginPath(); g.arc(w / 2, 168, 14, 0.2, Math.PI - 0.2); g.stroke(); });

  // ---------- materiais ----------
  const mPapel = new THREE.MeshStandardMaterial({ map: tPapel, roughness: 0.9 });
  const mCozinha = new THREE.MeshStandardMaterial({ map: tAzulejo, color: "#9aa69a", roughness: 0.5 });
  const mPiso = new THREE.MeshStandardMaterial({ map: tMadeira, color: "#8a7262", roughness: 0.8 });
  const mTeto = new THREE.MeshStandardMaterial({ map: tReboco, color: "#7d776a", roughness: 0.95 });
  const mFachada = new THREE.MeshStandardMaterial({ map: tTabua, color: "#a8a49a", roughness: 0.9 });
  const mConcreto = new THREE.MeshStandardMaterial({ map: tConcreto, color: "#8a8680", roughness: 0.95 });
  const mTelha = new THREE.MeshStandardMaterial({ map: tTelha, color: "#4a4038", roughness: 0.9 });
  const mGrama = new THREE.MeshStandardMaterial({ map: tGrama, color: "#6a7660", roughness: 1 });
  const mMadEsc = new THREE.MeshStandardMaterial({ map: tMadeira, color: "#5a4030", roughness: 0.75 });
  const mMadVelha = new THREE.MeshStandardMaterial({ map: tMadeira, color: "#7a6a5a", roughness: 0.9 });
  const mFerro = std("#2a2624", 0.5, 0.7), mPreto = std("#0c0a09", 0.9);

  // ---------- casa: pisos, paredes, tetos ----------
  bloco(-3, 3, -0.2, 0, -14, 0, mPiso, 1.6);                                  // piso do hall e da cozinha
  bloco(3, 8, -0.2, 0, -14, -9.4, mConcreto, 2);                              // laje sobre o porão
  bloco(3, 8, CHAO_PORAO - 0.2, CHAO_PORAO, -14, -8.4, mConcreto, 2);          // piso do porão
  bloco(-3, 3, 3.2, 3.4, -14, -6.8, mTeto, 2); bloco(-1.9, 3, 3.2, 3.4, -6.8, 0, mTeto, 2); bloco(-3, -1.9, 3.2, 3.4, -2.0, 0, mTeto, 2);   // teto (vão da escada)
  bloco(3, 8, 3.2, 3.4, -9.4, -8.4, mConcreto, 2);                            // teto da caixa da escada do porão
  // fachada (z = 0): porta, janelas do térreo e de cima
  const mFrente = [mFachada, mFachada, mFachada, mFachada, mFachada, mPapel];
  parede("x", -0.1, 0.2, -3, 8, CHAO_FORA, 6.4, [[-0.55, 0.55, 0, 2.2], [-2.4, -1.4, 0.9, 2.2], [1.4, 2.4, 0.9, 2.2], [4.6, 6.4, 0.9, 2.2], [-2.1, -1.1, 3.9, 5.3], [1.1, 2.1, 3.9, 5.3], [4.9, 6.1, 3.9, 5.3]], mFrente, 2.4);
  const mFundo = [mFachada, mFachada, mFachada, mFachada, mCozinha, mFachada];
  parede("x", -13.9, 0.2, -3, 3, CHAO_FORA, 6.4, [[-1.2, 0.2, 1.1, 2.1], [-2.1, -1.1, 3.9, 5.3]], mFundo, 2.4);
  parede("x", -13.9, 0.2, 3, 8, CHAO_PORAO - 0.2, 6.4, [[4.9, 6.1, 3.9, 5.3]], [mFachada, mFachada, mFachada, mFachada, mConcreto, mFachada], 2.4);
  parede("z", -2.9, 0.2, -14, 0, CHAO_FORA, 6.4, [[-12, -10.8, 1.1, 2.1]], [mPapel, mFachada, mFachada, mFachada, mFachada, mFachada], 2.4);
  parede("z", 7.9, 0.2, -8.4, 0, CHAO_FORA, 6.4, [[-5.6, -4.4, 3.7, 4.9], [-3, -1.6, 0.9, 2.2]], [mFachada, mFachada, mFachada, mFachada, mFachada, mFachada], 2.4);
  parede("z", 7.9, 0.2, -14, -8.4, CHAO_PORAO - 0.2, 6.4, [[-11.6, -10.4, -0.55, 0.15], [-12.4, -11.2, 3.7, 4.9]], [mFachada, mConcreto, mFachada, mFachada, mFachada, mFachada], 2.4);
  // paredes de dentro
  parede("z", 3.1, 0.2, -7, 0, 0, 3.2, [], mPapel, 2.4);                                                  // hall, lado direito
  parede("z", 3.1, 0.2, -14, -7, CHAO_PORAO - 0.2, 3.2, [[-9.35, -8.45, 0, 2.1]], [mConcreto, mCozinha, mCozinha, mCozinha, mCozinha, mCozinha], 2.4);   // cozinha | porão (porta do porão)
  parede("x", -7, 0.2, -3, 3, 0, 3.2, [[-0.6, 0.6, 0, 2.2]], [mPapel, mPapel, mPapel, mPapel, mPapel, mCozinha], 2.4);   // hall | cozinha
  parede("x", -8.4, 0.2, 3.2, 7.8, CHAO_PORAO, 3.2, [], mConcreto, 2);                                    // caixa da escada do porão
  parede("x", -9.4, 0.2, 3.2, 7.8, 0, 3.2, [], mConcreto, 2);
  bloco(-3, 8, 6.4, 6.6, -14, 0, mTeto, 2);                                                               // forro do sótão
  // quarto de cima por trás das janelas (escuro, para não ver através)
  for (const [x0, x1, z0, z1] of [[-2.8, 2.8, -13.7, -0.25], [3.2, 7.7, -13.7, -0.25]]) { bloco(x0, x1, 3.4, 3.42, z0, z1, mMadVelha, 1.6); }
  bloco(3.2, 7.7, 0, 3.2, -8.3, -0.3, mPreto); // cômodo lateral fechado (nunca entra)
  // telhado de duas águas (cumeeira ao longo de x)
  { const L = Math.hypot(7.4, 2.4); for (const s of [1, -1]) { const g = new THREE.BoxGeometry(11.8, 0.12, L); uvMundo(g, 2); const m = new THREE.Mesh(g, mTelha);
      m.position.set(2.5, 6.4 + 1.2, -7 + s * 3.7); m.rotation.x = s * Math.atan2(2.4, 7.4); m.castShadow = m.receiveShadow = true; scene.add(m); }
    bloco(5.6, 6.3, 6.6, 9.4, -10.5, -9.8, mConcreto, 1); }
  // varanda: piso, degraus, colunas, cobertura
  bloco(-2.6, 2.6, CHAO_FORA, 0, 0, 2.2, mMadVelha, 1.2);
  bloco(-1.2, 1.2, CHAO_FORA, -0.18, 2.2, 2.55, mMadVelha, 1.2);
  for (const x of [-2.45, 2.45]) bloco(x - 0.08, x + 0.08, 0, 2.8, 1.95, 2.11, mFachada, 1.5);
  { const m = bloco(-2.8, 2.8, 2.8, 2.9, 0, 2.4, mMadEsc, 1.5); m.rotation.x = -0.12; m.position.y += 0.05; }
  // portas e janelas
  const portaFrente = new THREE.Group(); portaFrente.position.set(-0.55, 0, -0.1); scene.add(portaFrente);
  bloco(0, 1.1, 0, 2.2, -0.04, 0.04, mMadEsc, 1.2, portaFrente);
  for (const [y0, y1] of [[0.25, 0.95], [1.2, 1.95]]) for (const x of [0.12, 0.6]) bloco(x, x + 0.38, y0, y1, 0.04, 0.06, mMadEsc, 1, portaFrente);
  { const m = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), std("#b08a3a", 0.35, 0.9)); m.position.set(0.98, 1.0, 0.08); portaFrente.add(m); const m2 = m.clone(); m2.position.z = -0.08; portaFrente.add(m2); }
  const portaPorao = new THREE.Group(); portaPorao.position.set(3.1, 0, -8.45); scene.add(portaPorao);
  bloco(-0.03, 0.03, 0, 2.1, -0.9, 0, mMadVelha, 1.2, portaPorao);
  { const m = new THREE.Mesh(new THREE.SphereGeometry(0.03, 10, 8), mFerro); m.position.set(-0.06, 1.0, -0.8); portaPorao.add(m); }
  const batente = (eixo, c, a0, a1, y0, y1) => { const f = 0.08; if (eixo === "x") { bloco(a0 - f, a0, y0, y1, c - 0.13, c + 0.13, mMadEsc); bloco(a1, a1 + f, y0, y1, c - 0.13, c + 0.13, mMadEsc); bloco(a0 - f, a1 + f, y1, y1 + f, c - 0.13, c + 0.13, mMadEsc); if (y0 > 0.1) bloco(a0 - f, a1 + f, y0 - f, y0, c - 0.16, c + 0.16, mMadEsc); }
    else { bloco(c - 0.13, c + 0.13, y0, y1, a0 - f, a0, mMadEsc); bloco(c - 0.13, c + 0.13, y0, y1, a1, a1 + f, mMadEsc); bloco(c - 0.13, c + 0.13, y1, y1 + f, a0 - f, a1 + f, mMadEsc); if (y0 > -1) bloco(c - 0.16, c + 0.16, y0 - f, y0, a0 - f, a1 + f, mMadEsc); } };
  batente("x", -0.1, -0.55, 0.55, 0, 2.2); batente("x", -7, -0.6, 0.6, 0, 2.2); batente("z", 3.1, -9.35, -8.45, 0, 2.1);
  for (const [a0, a1, y0, y1] of [[-2.4, -1.4, 0.9, 2.2], [1.4, 2.4, 0.9, 2.2], [4.6, 6.4, 0.9, 2.2], [-2.1, -1.1, 3.9, 5.3], [1.1, 2.1, 3.9, 5.3], [4.9, 6.1, 3.9, 5.3]]) batente("x", -0.1, a0, a1, y0, y1);
  batente("x", -13.9, -1.2, 0.2, 1.1, 2.1); batente("z", 7.9, -5.6, -4.4, 3.7, 4.9); batente("z", 7.9, -11.6, -10.4, -0.55, 0.15); batente("z", 7.9, -3, -1.6, 0.9, 2.2); batente("z", 7.9, -12.4, -11.2, 3.7, 4.9);
  // tábuas pregadas nas janelas do térreo da frente (de fora) — uma janela tem vidro quebrado
  { const r = rng(12); for (const [a0, a1] of [[4.6, 6.4], [1.4, 2.4]]) for (let i = 0; i < 4; i++) { const m = caixa(a1 - a0 + 0.3, 0.16, 0.03, (a0 + a1) / 2, 1.05 + i * 0.32, 0.05, mMadVelha); m.rotation.z = (r() - 0.5) * 0.3; }
    for (const [a0, a1] of [[-3, -1.6]]) for (let i = 0; i < 3; i++) { const m = caixa(0.03, 0.16, a1 - a0 + 0.3, 8.05, 1.1 + i * 0.4, (a0 + a1) / 2, mMadVelha); m.rotation.x = (r() - 0.5) * 0.3; } }
  const mVidro = new THREE.MeshStandardMaterial({ color: "#1a2430", roughness: 0.1, metalness: 0.4, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false });
  const vidroQuebrado = (w, h) => { const s = new THREE.Shape(); s.moveTo(-w / 2, -h / 2); s.lineTo(w / 2, -h / 2); s.lineTo(w / 2, h * 0.1); s.lineTo(w * 0.1, -h * 0.05); s.lineTo(w * 0.2, h * 0.3); s.lineTo(-w * 0.15, h * 0.05); s.lineTo(-w / 2, h * 0.25); s.closePath(); return new THREE.Mesh(new THREE.ShapeGeometry(s), mVidro); };
  for (const [x, y, z, ry, w, h] of [[-1.9, 1.55, -0.1, 0, 1, 1.3], [-1.6, 4.6, -0.1, 0, 1, 1.4], [1.6, 4.6, -0.1, 0, 1, 1.4], [5.5, 4.6, -0.1, 0, 1.2, 1.4], [-0.5, 1.6, -13.9, 0, 1.4, 1.0], [7.9, 4.3, -5, Math.PI / 2, 1.2, 1.2]]) { const m = vidroQuebrado(w, h); m.position.set(x, y, z); m.rotation.y = ry; scene.add(m); }
  // cortina rasgada na janela da cozinha
  const cortina = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.3, 10, 14), new THREE.MeshStandardMaterial({ color: "#8a8270", roughness: 1, side: THREE.DoubleSide, transparent: true, opacity: 0.85, alphaMap: canvasTex(128, 128, (g, w) => { g.fillStyle = "#fff"; g.fillRect(0, 0, w, w); const r = rng(3); g.fillStyle = "#000"; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(r() * w, w); g.lineTo(r() * w, w * (0.4 + r() * 0.5)); g.lineTo(r() * w, w); g.fill(); } g.beginPath(); g.ellipse(w * 0.6, w * 0.4, 14, 20, 0.4, 0, 7); g.fill(); }, false) }));
  cortina.position.set(-0.9, 1.55, -13.72); scene.add(cortina); const cortinaBase = cortina.geometry.attributes.position.array.slice();

  // ---------- hall: escada, retratos, lustre, relógio, móveis cobertos ----------
  for (let i = 0; i < 15; i++) { const y = (i + 1) * 3.2 / 15, z = -2.0 - i * 0.31; bloco(-2.8, -1.9, 0, y, z - 0.31, z, mMadEsc, 1); bloco(-2.82, -1.88, y, y + 0.03, z - 0.33, z + 0.01, mMadVelha, 1); }
  { const pts = []; for (let i = 0; i <= 15; i++) pts.push(V(-1.92, 0.95 + i * 3.2 / 15, -2.0 - i * 0.31));
    for (let i = 0; i < 15; i += 1) { if (i === 9) continue; const b = cil(0.018, 0.018, 0.95, mMadEsc, 6); b.position.set(-1.92, i * 3.2 / 15 + 0.48 + 0.1, -2.15 - i * 0.31); scene.add(b); }
    const c = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.03, 6), mMadEsc); c.castShadow = true; scene.add(c);
    const quebr = cil(0.018, 0.018, 0.6, mMadEsc, 6); quebr.position.set(-1.8, 0.05, -4.9); quebr.rotation.set(1.3, 0.4, 0.2); scene.add(quebr); }
  const molduras = [];
  const RETR = [retrato("#d8a882", "#5a2a3a", "#8a8a88", false), retrato("#c88a62", "#2a3a5a", "#1a1210", true), retrato("#e0b090", "#3a3a2a", "#c0b8a8", false)];
  RETR.forEach((tx, i) => { const g = new THREE.Group(); g.position.set(2.98, 1.75, -1.8 - i * 1.6); g.rotation.y = -Math.PI / 2 + (i === 1 ? 0 : 0); g.rotation.z = i === 1 ? 0.12 : 0; scene.add(g);
    caixa(0.62, 0.76, 0.05, 0, 0, 0, std("#4a3218", 0.5, 0.3), g); const q = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.64), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.6 })); q.position.z = 0.03; g.add(q); molduras.push(g); });
  const lustre = new THREE.Group(); lustre.position.set(0, 3.2, -3.5); scene.add(lustre);
  { const corr = cil(0.008, 0.008, 0.7, mFerro, 5); corr.position.y = -0.35; lustre.add(corr); const anel = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.02, 6, 24), mFerro); anel.rotation.x = Math.PI / 2; anel.position.y = -0.75; lustre.add(anel);
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; const v = cil(0.018, 0.018, 0.1 + (i % 3) * 0.04, std("#d8d0b8", 0.8), 8); v.position.set(Math.cos(a) * 0.32, -0.7, Math.sin(a) * 0.32); lustre.add(v);
      const b = cil(0.006, 0.006, 0.34, mFerro, 4); b.position.set(Math.cos(a) * 0.16, -0.58, Math.sin(a) * 0.16); b.rotation.set(Math.sin(a) * 1.1, 0, -Math.cos(a) * 1.1); lustre.add(b); } sombras(lustre); }
  // teias de aranha nos cantos
  const mTeia = new THREE.MeshBasicMaterial({ map: canvasTex(256, 256, (g, w) => { g.strokeStyle = "rgba(230,230,220,0.55)"; g.lineWidth = 1.2; for (let i = 0; i < 9; i++) { const a = i / 8 * Math.PI / 2; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * w, Math.sin(a) * w); g.stroke(); }
    for (let k = 1; k < 9; k++) { g.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 8 * Math.PI / 2, r = k * w / 9 * (0.9 + 0.15 * Math.sin(i * 3 + k)); i ? g.lineTo(Math.cos(a) * r, Math.sin(a) * r) : g.moveTo(Math.cos(a) * r, Math.sin(a) * r); } g.stroke(); } }), transparent: true, side: THREE.DoubleSide, depthWrite: false, fog: true });
  for (const [x, y, z, ry, s] of [[2.9, 3.1, -0.3, -Math.PI / 4, 1], [-2.8, 3.1, -6.8, Math.PI / 4 + Math.PI / 2, 1.2], [2.9, 3.1, -6.8, -Math.PI * 0.75, 1], [2.9, 3.1, -13.8, -Math.PI * 0.75, 0.9], [7.7, -0.3, -13.8, -Math.PI * 0.75, 1.3], [-2.8, 3.1, -13.8, Math.PI * 0.75, 1], [0.5, 2.2, -6.88, 0, 0.5]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.9 * s, 0.9 * s), mTeia); m.geometry.translate(0.45 * s, -0.45 * s, 0); m.position.set(x, y, z); m.rotation.set(0, ry, Math.PI / 2 * 0); scene.add(m); }
  // relógio de pêndulo parado
  const relogio = new THREE.Group(); relogio.position.set(2.7, 0, -6.4); relogio.rotation.y = -Math.PI / 2; scene.add(relogio);
  { caixa(0.5, 2.0, 0.3, 0, 1.0, 0, mMadEsc, relogio); const mostr = new THREE.Mesh(new THREE.CircleGeometry(0.17, 24), new THREE.MeshStandardMaterial({ roughness: 0.6, map: canvasTex(256, 256, (g, w) => { g.fillStyle = "#d8ccb0"; g.beginPath(); g.arc(w / 2, w / 2, w / 2, 0, 7); g.fill(); g.fillStyle = "#1a1410"; g.font = "bold 30px serif"; g.textAlign = "center"; g.textBaseline = "middle"; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"][i - 1], w / 2 + Math.sin(a) * 100, w / 2 - Math.cos(a) * 100); } g.strokeStyle = "#1a1410"; g.lineWidth = 6; g.beginPath(); g.moveTo(w / 2, w / 2); g.lineTo(w / 2, w / 2 - 80); g.stroke(); g.beginPath(); g.moveTo(w / 2, w / 2); g.lineTo(w / 2 + 50, w / 2 + 20); g.stroke(); }) }));
    mostr.position.set(0, 1.72, 0.152); relogio.add(mostr); }
  const pendulo = new THREE.Group(); pendulo.position.set(0, 1.45, 0.16); relogio.add(pendulo); { const h = cil(0.006, 0.006, 0.6, std("#b08a3a", 0.3, 0.9), 4); h.position.y = -0.3; pendulo.add(h); const d = cil(0.07, 0.07, 0.015, std("#b08a3a", 0.3, 0.9), 18); d.rotation.x = Math.PI / 2; d.position.y = -0.62; pendulo.add(d); }
  // móveis cobertos com lençol
  const lencol = (w, h, d, x, z, ry) => { const g = new RoundedBoxGeometry(w, h, d, 4, 0.12); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < h / 2 - 0.05) { p.setX(i, p.getX(i) * (1 + 0.08 * (0.5 - y / h))); p.setZ(i, p.getZ(i) * (1 + 0.08 * (0.5 - y / h))); } p.setY(i, y + 0.02 * Math.sin(p.getX(i) * 13) * Math.cos(p.getZ(i) * 11)); } g.computeVertexNormals();
    const m = new THREE.Mesh(g, std("#b8b2a2", 0.95)); m.position.set(x, h / 2, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  lencol(0.9, 1.0, 0.8, 2.2, -2.4, 0.3); lencol(1.6, 0.8, 0.7, 2.4, -4.6, -0.1); lencol(0.5, 0.6, 0.5, -1.4, -1.0, 0.5);
  // tapete puído
  { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 4.2).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ roughness: 1, map: canvasTex(256, 512, (g, w, h) => { g.fillStyle = "#4a1c1c"; g.fillRect(0, 0, w, h); g.strokeStyle = "#8a6a3a"; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28); g.strokeStyle = "#2a3a4a"; g.lineWidth = 5; g.strokeRect(34, 34, w - 68, h - 68); const r = rng(4); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(20,10,5,${r() * 0.4})`; g.fillRect(r() * w, r() * h, 3 + r() * 9, 2 + r() * 6); } }) }));
    m.position.set(0.1, 0.004, -3.5); m.receiveShadow = true; scene.add(m); }
  // celular dele, esquecido no alto da escada: a tela acende e vibra
  const celular = new THREE.Group(); celular.position.set(-2.45, 3.22, -6.55); scene.add(celular);
  caixa(0.075, 0.009, 0.15, 0, 0.005, 0, mPreto, celular);
  const telaCel = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.14).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#9fd4ff", toneMapped: false })); telaCel.position.y = 0.011; celular.add(telaCel);
  const luzCel = new THREE.PointLight("#8fc8ff", 0, 2.5, 1.6); luzCel.position.set(-2.45, 3.35, -6.5); scene.add(luzCel);

  // ---------- cozinha: fogão, panela, mesa com marmita, geladeira, pia ----------
  const fogao = new THREE.Group(); fogao.position.set(-2.55, 0, -9.6); scene.add(fogao);
  caixa(0.6, 0.85, 0.75, 0, 0.425, 0, std("#c8c0a8", 0.5, 0.2), fogao); caixa(0.62, 0.03, 0.77, 0, 0.865, 0, mFerro, fogao);
  for (const [a, b] of [[-0.15, -0.18], [-0.15, 0.18], [0.12, -0.18], [0.12, 0.18]]) { const q = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.01, 4, 14), mFerro); q.rotation.x = Math.PI / 2; q.position.set(a, 0.885, b); fogao.add(q); }
  caixa(0.04, 0.5, 0.75, -0.3, 1.1, 0, std("#b8b098", 0.6), fogao);
  const panela = new THREE.Group(); scene.add(panela);
  { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.11, 0.14, 20, 1, true), std("#8a8682", 0.35, 0.8, { side: THREE.DoubleSide })); c.position.y = 0.07; panela.add(c);
    const f = new THREE.Mesh(new THREE.CircleGeometry(0.11, 20).rotateX(-Math.PI / 2), std("#6a6662", 0.4, 0.8)); f.position.y = 0.002; panela.add(f);
    const cabo = caixa(0.24, 0.02, 0.03, 0.22, 0.12, 0, mPreto, panela); sombras(panela); }
  const tampa = new THREE.Mesh(new THREE.CylinderGeometry(0.125, 0.125, 0.012, 20), std("#8a8682", 0.3, 0.85)); tampa.castShadow = true; scene.add(tampa);
  // panelas penduradas
  for (let i = 0; i < 3; i++) { const g = new THREE.Group(); g.position.set(-2.82, 1.9, -10.8 - i * 0.35); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.1 - i * 0.015, 0.09 - i * 0.015, 0.03, 16), std("#5a4a3a", 0.4, 0.7)); p.rotation.z = Math.PI / 2; p.position.set(0.03, -0.18, 0); g.add(p); const c = caixa(0.02, 0.2, 0.02, 0.03, -0.05, 0, mPreto, g); scene.add(sombras(g)); }
  // mesa com a marmita do Juvenal
  const mesa = new THREE.Group(); mesa.position.set(0.6, 0, -11.6); scene.add(mesa);
  caixa(1.4, 0.05, 0.8, 0, 0.78, 0, mMadEsc, mesa); for (const [a, b] of [[-0.62, -0.33], [0.62, -0.33], [-0.62, 0.33], [0.62, 0.33]]) caixa(0.05, 0.76, 0.05, a, 0.38, b, mMadEsc, mesa);
  { const tl2 = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.9, 8, 8), std("#d8d0b8", 0.95, 0, { side: THREE.DoubleSide })); tl2.rotation.x = -Math.PI / 2; tl2.position.set(0.1, 0.81, 0.05); tl2.rotation.z = 0.2; mesa.add(tl2); }
  const marmita = new THREE.Group(); marmita.position.set(-0.1, 0.805, 0.1); mesa.add(marmita);
  { const mAl = std("#c8c8c4", 0.25, 0.9); const c = new THREE.Mesh(new RoundedBoxGeometry(0.22, 0.07, 0.16, 3, 0.02), mAl); c.position.y = 0.035; marmita.add(c);
    const t2 = new THREE.Mesh(new RoundedBoxGeometry(0.23, 0.02, 0.17, 3, 0.008), mAl); t2.position.set(0.04, 0.085, -0.05); t2.rotation.set(-0.5, 0.2, 0); marmita.add(t2);
    const comida = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.01, 0.13), std("#c89a4a", 0.9)); comida.position.y = 0.066; marmita.add(comida);
    const garfo = caixa(0.15, 0.005, 0.012, 0.18, 0.003, 0.1, mAl, marmita); garfo.rotation.y = 0.4; sombras(marmita); }
  const cadeira = (x, z, ry, caida) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; caixa(0.42, 0.04, 0.42, 0, 0.45, 0, mMadEsc, g); for (const [a, b] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) caixa(0.035, 0.45, 0.035, a, 0.225, b, mMadEsc, g); caixa(0.42, 0.5, 0.03, 0, 0.72, -0.2, mMadEsc, g);
    if (caida) { g.rotation.z = Math.PI / 2; g.position.y = 0.22; } scene.add(g); return g; };
  cadeira(0.2, -11.0, Math.PI, false); cadeira(1.6, -11.2, -1.2, true); cadeira(0.6, -12.3, 0.2, false);
  { const g = new THREE.Group(); g.position.set(2.4, 0, -13.3); scene.add(g); const m = new THREE.Mesh(new RoundedBoxGeometry(0.75, 1.75, 0.7, 4, 0.1), std("#d8d2c0", 0.5)); m.position.y = 0.875; g.add(m); caixa(0.04, 0.4, 0.05, -0.3, 1.2, 0.36, mFerro, g); caixa(0.76, 0.015, 0.02, 0, 1.25, 0.355, mPreto, g); sombras(g); }
  caixa(1.8, 0.9, 0.6, -0.5, 0.45, -13.5, mMadEsc); caixa(1.84, 0.04, 0.64, -0.5, 0.92, -13.5, std("#8a8a84", 0.3, 0.6));
  // pratos sujos e garrafas na pia
  for (let i = 0; i < 4; i++) { const p = cil(0.11, 0.09, 0.02, std("#e0dcd0", 0.3), 18); p.position.set(-1.0 + i * 0.05, 0.95 + i * 0.022, -13.45); p.rotation.z = 0.05 * i; scene.add(p); }
  for (let i = 0; i < 3; i++) { const b = cil(0.035, 0.035, 0.26, new THREE.MeshStandardMaterial({ color: ["#2a4a2a", "#4a2a14", "#1a2a3a"][i], roughness: 0.1, metalness: 0.2, transparent: true, opacity: 0.8 }), 10); b.position.set(0.1 + i * 0.1, 1.07, -13.55); scene.add(b); }

  // ---------- escada do porão e porão: supino, anilhas, canos, lâmpada ----------
  for (let i = 0; i < 14; i++) { const x = 3.2 + i * 0.243, y = -(i + 1) * 3 / 14; bloco(x, x + 0.243, CHAO_PORAO, y, -9.35, -8.5, mMadVelha, 1); }
  { const pts = [V(3.3, 0.95, -9.35), V(6.6, -2.05, -9.35)]; const c = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(...pts), 8, 0.025, 6), mFerro); scene.add(c);
    for (let i = 0; i < 6; i++) { const b = cil(0.015, 0.015, 0.95, mFerro, 5); b.position.set(3.4 + i * 0.6, -i * 0.6 * 3 / 3.4 + 0.47 - 0.1, -9.35); scene.add(b); } }
  const supino = new THREE.Group(); supino.position.set(5.0, CHAO_PORAO, -12.7); scene.add(supino);
  { caixa(0.32, 0.08, 1.2, 0, 0.45, 0.1, std("#2a1414", 0.7), supino); caixa(0.08, 0.42, 0.08, 0, 0.21, 0.5, mFerro, supino); caixa(0.08, 0.42, 0.08, 0, 0.21, -0.35, mFerro, supino);
    for (const s of [-1, 1]) caixa(0.05, 1.1, 0.05, s * 0.55, 0.55, -0.4, mFerro, supino);
    const barra = cil(0.016, 0.016, 1.9, std("#a8a8a8", 0.25, 0.9), 10); barra.rotation.z = Math.PI / 2; barra.position.set(0, 1.08, -0.4); supino.add(barra);
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const a = cil(0.22 - k * 0.04, 0.22 - k * 0.04, 0.04, std("#141414", 0.6, 0.3), 24); a.rotation.z = Math.PI / 2; a.position.set(s * (0.66 + k * 0.05), 1.08, -0.4); supino.add(a); }
    sombras(supino); }
  for (let i = 0; i < 4; i++) { const a = cil(0.18, 0.18, 0.04, std("#161616", 0.6, 0.3), 22); a.position.set(6.7 + (i % 2) * 0.1, CHAO_PORAO + 0.02 + i * 0.04, -13.3); scene.add(a); }
  for (let i = 0; i < 3; i++) { const g = new THREE.Group(); const b = cil(0.015, 0.015, 0.3, mFerro, 6); b.rotation.z = Math.PI / 2; g.add(b); for (const s of [-1, 1]) { const p = cil(0.06, 0.06, 0.07, std("#1a1a1a", 0.5, 0.4), 8); p.rotation.z = Math.PI / 2; p.position.x = s * 0.13; g.add(p); } g.position.set(3.8 + i * 0.4, CHAO_PORAO + 0.06, -13.4); g.rotation.y = i * 0.5; scene.add(sombras(g)); }
  for (const z of [-10, -12.5]) { const c = cil(0.05, 0.05, 4.8, std("#5a4a3a", 0.5, 0.6), 10); c.rotation.z = Math.PI / 2; c.position.set(5.5, -0.35, z); scene.add(c); }
  for (const [x, z, s] of [[3.6, -10.2, 0.6], [3.7, -10.9, 0.5], [3.5, -13.4, 0.7], [7.3, -13.3, 0.55]]) { const m = caixa(s, s * 0.8, s, x, CHAO_PORAO + s * 0.4, z, std("#6a5238", 0.9)); m.rotation.y = x * 2; }
  const lampada = new THREE.Group(); lampada.position.set(5.4, -0.2, -11.2); scene.add(lampada);
  { const f = cil(0.004, 0.004, 0.6, mPreto, 4); f.position.y = -0.3; lampada.add(f); const b = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 10), std("#d8d0b8", 0.3, 0, { emissive: "#ffc070", emissiveIntensity: 0 })); b.position.y = -0.64; lampada.add(b); lampada.userData.bulbo = b; }
  // poço da janela do porão (lado de fora)
  bloco(8.0, 9.0, CHAO_FORA - 0.32, CHAO_FORA - 0.3, -11.6, -10.4, mConcreto, 1);
  bloco(8.0, 9.0, CHAO_FORA - 0.32, CHAO_FORA + 0.02, -11.68, -11.6, mConcreto, 1); bloco(8.0, 9.0, CHAO_FORA - 0.32, CHAO_FORA + 0.02, -10.4, -10.32, mConcreto, 1); bloco(9.0, 9.08, CHAO_FORA - 0.32, CHAO_FORA + 0.02, -11.68, -10.32, mConcreto, 1);

  // ---------- quintal: chão com buracos (casa e poço), árvores secas, cerca, caminho, lua, céu ----------
  { const s = new THREE.Shape(); s.moveTo(-60, -60); s.lineTo(60, -60); s.lineTo(60, 60); s.lineTo(-60, 60); s.closePath();
    const h1 = new THREE.Path(); h1.moveTo(-3, 0); h1.lineTo(-3, 14); h1.lineTo(8, 14); h1.lineTo(8, 0); h1.closePath();
    const h2 = new THREE.Path(); h2.moveTo(8.02, 10.4); h2.lineTo(8.02, 11.6); h2.lineTo(9.0, 11.6); h2.lineTo(9.0, 10.4); h2.closePath(); s.holes.push(h1, h2);
    const g = new THREE.ShapeGeometry(s); g.rotateX(-Math.PI / 2); const p = g.attributes.position; const uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 3, p.getZ(i) / 3);
    const chao = new THREE.Mesh(g, mGrama); chao.position.y = CHAO_FORA; chao.receiveShadow = true; scene.add(chao); }
  const mCasca = std("#2e2620", 0.95);
  function arvore(x, z, h, seed) { const r = rng(seed); const g = new THREE.Group(); g.position.set(x, CHAO_FORA, z); scene.add(g);
    const galho = (pai, comp, raio, nivel) => { const m = cil(raio * 0.6, raio, comp, mCasca, 7); m.position.y = comp / 2; const o = new THREE.Group(); o.add(m); pai.add(o);
      if (nivel < 4) { const n = nivel === 0 ? 4 : 2 + Math.floor(r() * 2); for (let i = 0; i < n; i++) { const f = new THREE.Group(); f.position.y = comp * (0.55 + r() * 0.4); f.rotation.set((r() - 0.5) * 1.6, r() * 6.28, (r() - 0.5) * 1.6); o.add(f); galho(f, comp * (0.5 + r() * 0.25), raio * 0.55, nivel + 1); } }
      return o; };
    galho(g, h * 0.45, 0.16 * h / 5, 0); return sombras(g); }
  arvore(-6.5, 5.5, 6, 3); arvore(6.0, 7.5, 5, 7); arvore(-9, -4, 7, 11); arvore(14, -9, 6, 19); arvore(15.5, 1, 5.5, 23); arvore(-4, 13, 5, 29);
  // balanço velho na árvore da esquerda (balança sozinho)
  const balanco = new THREE.Group(); balanco.position.set(-5.6, CHAO_FORA + 3.0, 5.3); scene.add(balanco);
  { for (const s of [-1, 1]) { const c = cil(0.006, 0.006, 2.4, std("#6a5a40", 1), 4); c.position.set(s * 0.25, -1.2, 0); balanco.add(c); } caixa(0.6, 0.03, 0.2, 0, -2.4, 0, mMadVelha, balanco); }
  { const r = rng(31); for (let i = -20; i <= 20; i++) { if (Math.abs(i) < 2) continue; const x = i * 0.6, m = caixa(0.09, 0.9 + r() * 0.2, 0.03, x, CHAO_FORA + 0.45, 11.5 + (r() - 0.5) * 0.1, mMadVelha); m.rotation.z = (r() - 0.5) * 0.25; if (r() < 0.12) { m.rotation.z = 1.2; m.position.y = CHAO_FORA + 0.1; } }
    caixa(24, 0.08, 0.04, 0, CHAO_FORA + 0.7, 11.47, mMadVelha);
    for (let i = 0; i < 9; i++) { const m = cil(0.25 + r() * 0.1, 0.27, 0.05, std("#5a5a56", 0.95), 9); m.position.set(0.25 + (r() - 0.5) * 0.3, CHAO_FORA + 0.02, 10.5 - i * 0.95); m.receiveShadow = true; scene.add(m); } }
  // lápide torta no canto do quintal (piada: "aqui jaz o celular de alguém")
  { const g = new THREE.Group(); g.position.set(10.5, CHAO_FORA, -6.5); g.rotation.set(0.12, -1.1, 0.08); scene.add(g); const m = new THREE.Mesh(new RoundedBoxGeometry(0.55, 0.8, 0.12, 3, 0.06), new THREE.MeshStandardMaterial({ color: "#7a7a74", roughness: 0.95, map: canvasTex(256, 384, (c, w, h) => { c.fillStyle = "#8a8a84"; c.fillRect(0, 0, w, h); c.fillStyle = "#2a2a28"; c.font = "bold 48px serif"; c.textAlign = "center"; c.fillText("R.I.P.", w / 2, 110); c.font = "26px serif"; c.fillText("1961 — 1994", w / 2, 170); const r = rng(2); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(40,50,30,${r() * 0.3})`; c.fillRect(r() * w, r() * h, 4, 4); } }) })); m.position.y = 0.35; g.add(m); sombras(g); }
  // céu: degradê azul-noite, estrelas, nuvens finas
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: uTempo },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 vD; uniform float uT; ${RUIDO_GLSL}
      void main(){ float h = max(vD.y, 0.); vec3 c = mix(vec3(0.05,0.07,0.12), vec3(0.008,0.01,0.025), pow(h, 0.5));
        vec3 q = floor(vD*420.); float s = hash3(q); c += vec3(0.75,0.8,1.0) * step(0.9975, s) * smoothstep(0.05, 0.3, h) * (0.6+0.4*sin(uT*3.+s*90.));
        float nv = fbm3(vec3(vD.xz/(h+0.25)*2.2 + vec2(uT*0.015, 0.), 1.3)); c = mix(c, vec3(0.09,0.1,0.14), smoothstep(0.55, 0.8, nv)*0.55*smoothstep(0.02,0.25,h));
        gl_FragColor = vec4(c, 1.); }` }));
  scene.add(ceu);
  const DIR_LUA = V(-0.32, 0.4, -0.86).normalize();
  const lua = new THREE.Mesh(new THREE.CircleGeometry(7, 48), new THREE.MeshBasicMaterial({ fog: false, toneMapped: false, map: canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, "#f4f0e0"); gr.addColorStop(0.9, "#d8d4c4"); gr.addColorStop(1, "#b8b4a4"); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, w / 2, w / 2, 0, 7); g.fill(); const r = rng(6); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(120,118,108,${0.15 + r() * 0.25})`; g.beginPath(); g.arc(30 + r() * (w - 60), 30 + r() * (w - 60), 6 + r() * 26, 0, 7); g.fill(); } }) }));
  lua.position.copy(DIR_LUA).multiplyScalar(150); lua.lookAt(0, 0, 0); scene.add(lua);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: texBrilho, color: "#7a8cb8", transparent: true, opacity: 0.55, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); halo.position.copy(lua.position); halo.scale.setScalar(55); scene.add(halo);

  // ---------- luzes: lua fria, ambiente quase nulo, lanterna na mão ----------
  const hemi = new THREE.HemisphereLight("#3a4a6a", "#0a0806", 0.35); scene.add(hemi);
  const luzLua = new THREE.DirectionalLight("#8aa2d8", 1.1); luzLua.position.copy(DIR_LUA).multiplyScalar(30).add(V(2.5, 0, -6)); luzLua.target.position.set(2.5, 0, -6);
  luzLua.castShadow = true; luzLua.shadow.mapSize.set(2048, 2048); Object.assign(luzLua.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 70 }); luzLua.shadow.bias = -0.0006; luzLua.shadow.normalBias = 0.02; scene.add(luzLua, luzLua.target);
  const texCookie = canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, "#fff"); gr.addColorStop(0.3, "#f2f2f2"); gr.addColorStop(0.42, "#9a9a9a"); gr.addColorStop(0.5, "#c8c8c8"); gr.addColorStop(0.62, "#555"); gr.addColorStop(1, "#000"); g.fillStyle = gr; g.fillRect(0, 0, w, w);
    const r = rng(9); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.12})`; g.beginPath(); g.arc(r() * w, r() * w, 4 + r() * 20, 0, 7); g.fill(); } });
  const lanterna = new THREE.SpotLight("#fff2dc", 55, 22, 0.46, 0.55, 1.5); lanterna.map = texCookie;
  lanterna.castShadow = true; lanterna.shadow.mapSize.set(2048, 2048); lanterna.shadow.bias = -0.0005; lanterna.shadow.camera.near = 0.15; lanterna.shadow.camera.far = 22; lanterna.shadow.normalBias = 0.02;
  scene.add(lanterna, lanterna.target);
  const luzRebote = new THREE.PointLight("#c8b8a0", 0.6, 4, 2); scene.add(luzRebote);   // luz que rebate da parede iluminada pela lanterna
  { const envCena = new THREE.Scene(); envCena.background = new THREE.Color("#0c1018"); const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(envCena, 0, 0.1, 50).texture; scene.environmentIntensity = 0.3; }
  // poeira suspensa: só brilha dentro do cone da lanterna
  const NP = 2600, poeira = (() => { const r = rng(77), pos = new Float32Array(NP * 3), fase = new Float32Array(NP); for (let i = 0; i < NP; i++) { pos[i * 3] = r() * 7; pos[i * 3 + 1] = r() * 4; pos[i * 3 + 2] = r() * 7; fase[i] = r() * 100; }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("fase", new THREE.BufferAttribute(fase, 1));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uCam: { value: V(0, 0, 0) }, uLuz: { value: V(0, 0, 0) }, uDir: { value: V(0, 0, -1) }, uT: uTempo, uPR: { value: PR * 1.333 }, uK: { value: 1 } },
      vertexShader: `attribute float fase; uniform vec3 uCam, uLuz, uDir; uniform float uT, uPR, uK; varying float vB;
        void main(){ vec3 caixa = vec3(7., 4., 7.); vec3 p = position + vec3(sin(uT*0.13+fase)*0.3, sin(uT*0.09+fase*1.7)*0.25 - uT*0.012, cos(uT*0.11+fase)*0.3);
          p = mod(p - uCam + caixa*0.5, caixa) - caixa*0.5 + uCam;
          vec3 d = p - uLuz; float dist = length(d); float co = dot(d/dist, uDir); vB = smoothstep(0.9, 0.97, co) * (1./(1.+dist*dist*0.12)) * uK * (0.5+0.5*sin(fase*7.+uT*0.7));
          vec4 mv = modelViewMatrix*vec4(p,1.); gl_Position = projectionMatrix*mv; gl_PointSize = uPR * 5.5 / max(0.2, -mv.z); }`,
      fragmentShader: `varying float vB; void main(){ vec2 q = gl_PointCoord - .5; float a = smoothstep(.5, .0, length(q)); gl_FragColor = vec4(vec3(1.,0.94,0.82)*vB*a*0.9, 1.); }` });
    const pt = new THREE.Points(g, m); pt.frustumCulled = false; scene.add(pt); return pt; })();
  const luzBulbo = new THREE.PointLight("#ffb860", 0, 7, 1.5); luzBulbo.position.set(5.4, -0.9, -11.2); scene.add(luzBulbo);
  // ======================= FANTASMAS (bonecos articulados + captura de movimento CMU) =======================
  const NOMES = ["cida", "vend", "juve", "mrb"];
  const G = {}; for (const p of NOMES) for (const n of ["cabeca", "queixo", "tronco", "braco", "antebraco", "coxa", "canela"]) G[p + "_" + n] = await carregaMalha(p + "_" + n);
  function espelhaX(g) { const h = g.clone(); h.scale(-1, 1, 1); const ix = h.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } h.index.needsUpdate = true; h.computeVertexNormals(); return h; }
  const GE = {}; const espelho = (n) => GE[n] || (GE[n] = espelhaX(G[n]));
  const texIris = canvasTex(128, 128, (g, w) => { g.fillStyle = "#010102"; g.fillRect(0, 0, w, w); const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, 5); gr.addColorStop(0, "#ffffff"); gr.addColorStop(0.45, "#dff6ff"); gr.addColorStop(1, "rgba(120,200,220,0)"); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, w / 2, 5, 0, 7); g.fill(); });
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
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vFW; uniform float uChao, uAlfa, uT, uPulso, uDef; uniform vec3 uCor;" + (cabeca ? " varying vec3 vLoc;" : ""))
        .replace("#include <color_fragment>", `#include <color_fragment>
          float esc = 0.; ${escuro} diffuseColor.rgb *= 1. - esc;
          { float l = dot(diffuseColor.rgb, vec3(.3,.59,.11)); diffuseColor.rgb = mix(vec3(l), diffuseColor.rgb, 0.22) * mix(vec3(1.), uCor, 0.5) * 0.82; }`)
        .replace("#include <opaque_fragment>", `{ vec3 Vw = normalize(vViewPosition); float fr = pow(1. - abs(dot(normalize(normal), Vw)), 2.2);
            float onda = 0.5 + 0.5*sin(vFW.y*26. - uT*4.5);
            outgoingLight = outgoingLight * (1. - 0.7*esc) + uCor * (0.035 + 0.6*fr + 0.04*onda) * (1. + 1.6*uPulso) * (1. - 0.85*esc);
            float a = uAlfa * (0.62 + 0.38*fr) * smoothstep(uChao, uChao + 0.55, vFW.y) * (0.9 + 0.1*onda);
            diffuseColor.a = a; }
          #include <opaque_fragment>`);
    };
  }
  class Pessoa {
    constructor(nome, { escala = 1, fantasma = true, pai = scene } = {}) {
      this.u = { uChao: { value: 0 }, uAlfa: { value: 1 }, uT: uTempo, uPulso: { value: 0 }, uCor: { value: COR_FANT.clone() }, uDef: { value: 1 } };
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
      const mo = ext(new THREE.MeshStandardMaterial({ map: texIris, emissive: "#e8fbff", emissiveIntensity: 3.0, emissiveMap: texIris, roughness: 0.6 }));
      const mPreto = ext(new THREE.MeshBasicMaterial({ color: "#000000" }));
      const mp = ext(new THREE.MeshBasicMaterial({ color: "#06080a" }));   // pálpebras escuras: o olho vira um buraco
      for (const s of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(0.034 * s, 0.166 - (s > 0 ? 0.009 : 0), 0.083); g.userData.esc = s > 0 ? 1.22 : 0.88; this.pesc.add(g);
        const fundo = new THREE.Mesh(new THREE.SphereGeometry(0.028, 18, 12), mPreto); fundo.scale.set(1.15, 1.05, 0.5); fundo.position.set(0.034 * s, g.position.y - 0.002, 0.08); this.pesc.add(fundo);
        for (let k = 0; k < 2; k++) { const lg = new THREE.Mesh(new RoundedBoxGeometry(0.0045, 0.05 + 0.03 * k, 0.003, 1, 0.0015), mPreto); lg.position.set(0.034 * s + (k - 0.5) * 0.009 * s, g.position.y - 0.04 - 0.012 * k, 0.088 - 0.006 * k); lg.rotation.x = -0.35; this.pesc.add(lg); }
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
      const md = ext(new THREE.MeshStandardMaterial({ color: "#cfc4a0", roughness: 0.35, emissive: "#3a4038", emissiveIntensity: 0.5 }));
      const arcada = (y, pai, h, cima) => { const g = new THREE.Group(); for (let i = 0; i < 9; i++) { const a = (i - 4) * 0.19; const hh = h * (1.5 + 0.6 * ((i * 7) % 3) / 2); const d = new THREE.Mesh(new THREE.ConeGeometry(0.0031, hh, 5), md); d.position.set(Math.sin(a) * 0.022, y + (cima ? -0.3 : 0.3) * hh, 0.057 + Math.cos(a) * 0.022); d.rotation.set(cima ? Math.PI : 0, a, 0.15 * Math.sin(i * 2.7)); g.add(d); } pai.add(g); return g; };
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
      this.luz = new THREE.PointLight("#7fdcff", 0, 3.2, 1.7); this.luz.position.set(0, 1.3, 0.25); this.raiz.add(this.luz);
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
  const cida = new Pessoa("cida");
  const juve = new Pessoa("juve", { escala: 0.96 });
  const mrb = new Pessoa("mrb", { escala: 1.06 });
  const vend = new Pessoa("vend");
  const ELENCO = { CIDA: cida, VENDEDOR: vend, JUVENAL: juve, MAROMBA: mrb };
  // acessórios (também meio transparentes)
  const extraDe = (P, obj) => { obj.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.transparent = true; m.castShadow = false; P.extras.push(m.material); } }); return obj; };
  function isopor(w, h, d, texto) { const g = new THREE.Group();
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, 0.03), new THREE.MeshStandardMaterial({ color: "#d8f4ff", roughness: 0.95, map: canvasTex(512, 256, (c, W2, H2) => { c.fillStyle = "#f4f3ee"; c.fillRect(0, 0, W2, H2); c.fillStyle = "#d8262a"; c.font = "bold 92px sans-serif"; c.textAlign = "center"; c.fillText(texto[0], W2 / 2, 120); c.fillStyle = "#1c5fc4"; c.font = "bold 50px sans-serif"; c.fillText(texto[1], W2 / 2, 200); }) }));
    g.add(corpo); const tampa2 = new THREE.Mesh(new RoundedBoxGeometry(w + 0.02, 0.05, d + 0.02, 2, 0.02), std("#5aaaf0", 0.6)); tampa2.position.y = h / 2; g.add(tampa2); return g; }
  const isoporV = extraDe(vend, isopor(0.46, 0.32, 0.3, ["PICOLÉ", "MATE • COCO"])); isoporV.position.set(-0.3, -0.25, 0.0); isoporV.rotation.y = Math.PI / 2; vend.torso.add(isoporV);
  { const alca = extraDe(vend, new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 5), std("#1c1c1c", 0.8))); alca.position.set(-0.07, 0.24, 0.03); alca.rotation.z = -0.62; vend.torso.add(alca); }
  const picole = extraDe(vend, new THREE.Group()); { const p = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.1, 0.022, 3, 0.012), std("#ff6f9a", 0.35, 0, { emissive: "#ff4f7a", emissiveIntensity: 0.3 })); p.position.y = 0.07; picole.add(p); const pa = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.07, 0.004), std("#e8d0a0", 0.8)); picole.add(pa); extraDe(vend, picole); }
  vend.bracos[0].mao.add(picole); picole.position.set(0, -0.06, 0.04); picole.rotation.x = Math.PI;
  const colher = extraDe(juve, new THREE.Group()); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.16, 6), std("#c8c8c4", 0.25, 0.9)); c.position.y = -0.04; colher.add(c); const p = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 6), std("#c8c8c4", 0.25, 0.9)); p.scale.set(1, 0.3, 1.4); p.position.y = -0.12; colher.add(p); extraDe(juve, colher); }
  juve.bracos[1].mao.add(colher);
  // gotas de suor do maromba (fantasma suado, piada)
  const suor = []; for (let i = 0; i < 4; i++) { const g = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshStandardMaterial({ color: "#d8f2ff", roughness: 0.05, transparent: true, emissive: "#6fd0ff", emissiveIntensity: 0.5 })); mrb.extras.push(g.material); g.scale.y = 1.5; mrb.pesc.add(g); g.visible = false; suor.push(g); }

  // ---------- poses base ----------
  const flutuando = (t, sem) => ({ alt: 0.03 * Math.sin(t * 1.3 + sem), ombD: [0.06 * Math.sin(t * 0.9 + sem), 0, 0.18 + 0.05 * Math.sin(t * 0.7 + sem)], ombE: [0.06 * Math.sin(t * 0.8 + sem + 1), 0, -0.18 - 0.05 * Math.sin(t * 0.6 + sem)], cotD: -0.3, cotE: -0.3,
    quadD: [-0.15, 0, 0.04], quadE: [-0.05, 0, -0.04], joeD: 0.35 + 0.1 * Math.sin(t * 1.1 + sem), joeE: 0.25 + 0.1 * Math.sin(t * 1.3 + sem),
    cab: [0.05 * Math.sin(t * 0.5 + sem), 0.1 * Math.sin(t * 0.31 + sem), 0.06 * Math.sin(t * 0.43 + sem)], torso: [0.02, 0.03 * Math.sin(t * 0.4 + sem), 0.03 * Math.sin(t * 0.37 + sem)] });
  const levantando = (t) => ({ ombD: [-2.9, 0, 0.25], ombE: [-2.9, 0, -0.25], cotD: -0.5 - 0.1 * Math.sin(t * 9), cotE: -0.5 - 0.1 * Math.sin(t * 9), torso: [-0.12, 0, 0], cab: [-0.4, 0, 0], alt: -0.08, quadD: [-0.5, 0, 0.1], quadE: [-0.5, 0, -0.1], joeD: 0.8, joeE: 0.8 });
  const falaAtual = (t) => { let q = null; for (const f of T.falas) if (t >= f.ini - 0.15 && t < f.ini + f.dur) q = f.quem; return q; };
  // ======================= CÂMERA (POV na mão, lanterna, respiração ofegante) =======================
  const cabeca = (p) => { p.raiz.updateMatrixWorld(true); return p.pesc.localToWorld(V(0, 0.15, 0.05)); };
  const ALVO = {
    casa: () => V(0.5, 3.4, 0), janelaCima: () => V(-1.6, 4.5, 0), arvore: () => V(-5.6, 1.4, 5.3), porta: () => V(0, 1.25, 0), lustre: () => V(0, 2.5, -3.5), retratos: () => V(2.9, 1.7, -3.4),
    portaDentro: () => V(0, 1.35, 0), macaneta: () => V(0.42, 1.0, 0), escada: () => V(-2.35, 2.4, -5.6), relogio: () => V(2.6, 1.6, -6.4), cozinhaPorta: () => V(0, 1.3, -7),
    panela: () => V(-2.0, 0.25, -9.2), marmita: () => V(0.5, 0.85, -11.5), portaPorao: () => V(3.1, 1.15, -8.9), degraus: () => V(5.6, -1.9, -8.9), escuroPorao: () => V(6.0, -1.6, -12.2),
    janela: () => V(8.0, -0.2, -11.0), ceu: () => V(9.5, 6.5, -11.4), longe: () => V(18, 1.0, 3.0), janelaCida: () => V(7.9, 4.35, -5.0),
    cida: () => cabeca(cida), juve: () => cabeca(juve), mrb: () => cabeca(mrb), vend: () => cabeca(vend),
  };
  // [instante, alvo, duração do giro]: giros curtos = chicote de susto; longos = procurando no escuro
  const OLHA = [[0, "casa", 0.5], [1.5, "janelaCima", 0.55], [3.5, "arvore", 0.5], [4.5, "porta", 0.5], [6.9, "lustre", 0.6], [7.55, "retratos", 0.4],
    [8.04, "portaDentro", 0.2], [9.3, "macaneta", 0.3], [12.2, "escada", 0.45], [13.9, "retratos", 0.6], [15.1, "lustre", 0.6], [16.15, "relogio", 0.45], [17.5, "escada", 0.75], [19.0, "retratos", 0.8],
    [20.56, "cida", 0.2], [37.0, "cozinhaPorta", 0.4], [38.5, "cida", 0.35], [40.0, "cozinhaPorta", 0.5], [42.45, "panela", 0.17], [43.5, "marmita", 0.6], [44.45, "juve", 0.18],
    [56.1, "portaPorao", 0.3], [57.9, "juve", 0.35], [59.0, "portaPorao", 0.4], [60.3, "degraus", 0.5], [62.4, "escuroPorao", 0.45], [63.45, "mrb", 0.25],
    [72.3, "janela", 0.35], [73.7, "mrb", 0.3], [74.7, "janela", 0.45], [77.37, "vend", 0.1], [77.95, "ceu", 0.22], [78.55, "vend", 0.3],
    [83.9, "longe", 0.45], [89.3, "janelaCida", 0.55], [95, "janelaCida", 0.5]];
  // trajeto do olho (x, y, z no mundo)
  const CAMK = [[0, 0.3, 1.26, 9.6], [1.0, 0.3, 1.26, 9.2], [4.6, 0.15, 1.26, 3.4], [5.4, 0.05, 1.5, 2.55], [6.4, 0.0, 1.62, 1.3], [7.0, 0.0, 1.62, 0.9], [7.9, 0.0, 1.62, -1.4], [8.3, 0.0, 1.57, -1.15],
    [9.6, 0.05, 1.6, -0.55], [12.0, 0.05, 1.6, -0.5], [13.0, 0.0, 1.62, -1.3], [16.0, 0.0, 1.62, -3.3], [20.4, 0.0, 1.6, -3.55], [21.5, 0.12, 1.52, -4.55], [24.0, 0.1, 1.6, -4.4], [40.0, 0.0, 1.62, -4.6],
    [42.2, 0.1, 1.62, -7.6], [42.7, 0.18, 1.55, -7.95], [44.3, 0.2, 1.6, -8.4], [44.9, 0.05, 1.52, -8.0], [47.6, 0.2, 1.6, -9.85], [58.6, 0.3, 1.6, -9.95],
    [59.6, 2.35, 1.62, -8.95], [60.4, 3.35, 1.62, -8.9], [63.2, 6.3, -1.4, -8.9], [63.8, 6.6, -1.4, -9.2], [74.2, 6.7, -1.4, -9.6], [75.2, 7.3, -1.36, -10.8], [76.3, 7.55, -0.3, -11.0],
    [77.25, 8.6, -0.15, -11.0], [77.45, 8.68, -0.12, -11.0], [78.0, 8.35, -0.32, -11.15], [79.6, 8.62, -0.1, -11.0], [81.5, 9.15, 1.18, -10.8], [83.8, 9.35, 1.25, -10.55], [86.0, 11.2, 1.26, -7.6],
    [88.6, 11.5, 1.26, -4.9], [89.6, 11.35, 1.26, -4.7], [95, 11.2, 1.26, -4.55]];
  // interpolação cúbica monótona (não passa do ponto nas paradas)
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
  // fôlego: sobe depois de cada susto e na corrida final
  const ofego = (t) => { let o = 0.25; for (const s of SUSTOS) if (t > s) o += 1.1 * Math.exp(-(t - s) / 4.5); o += 0.5 * janela(60.3, 61, 63, 64, t) + 1.0 * smooth(83.8, 85, t) * (1 - 0.3 * smooth(90, 94, t)); return Math.min(1.6, o); };
  const susto = (t) => { let k = 0; for (const s of SUSTOS) if (t > s) k += Math.exp(-(t - s) * 3.2); return k; };
  function dirCam(t, p) {
    let i = 0; while (i < OLHA.length - 2 && OLHA[i + 1][0] <= t) i++;
    const a = ALVO[OLHA[i][1]]().sub(p).normalize(); if (i === 0) return a;
    const prev = ALVO[OLHA[i - 1][1]]().sub(p).normalize();
    const k = inOutExpo(clamp((t - OLHA[i][0]) / OLHA[i][2])); return prev.clone().lerp(a, k).normalize();
  }
  function poseCamera(t) {
    const p = trajeto(t), v = trajeto(t + 0.05).sub(trajeto(t - 0.05)).setY(0).length() / 0.1;   // velocidade no chão
    const of = ofego(t), su = susto(t), anda = clamp(v / 1.1);
    const fr = 0.28 + 0.75 * clamp(of - 0.25);                     // respirações por segundo
    const resp = Math.sin(t * Math.PI * 2 * fr), passo = Math.sin(t * Math.PI * 2 * (1.6 + 1.0 * clamp(v / 3 - 0.3)));
    const eb = bocaDe("EU", t);
    const s = 0.5 + 0.9 * of + 3.0 * su + 1.0 * eb;
    p.y += resp * (0.006 + 0.012 * of) + Math.abs(passo) * 0.035 * anda - 0.017 * anda;
    p.x += Math.sin(t * Math.PI * (1.6 + clamp(v / 3 - 0.3))) * 0.02 * anda;
    const off = V(ruido(t, 0.7) * 0.02 + ruido(t + 9, 13) * 0.006 * s, ruido(t + 3, 0.6) * 0.018 + ruido(t + 5, 14) * 0.006 * s, ruido(t + 21, 0.5) * 0.015);
    const dir = dirCam(t, p).applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.055 + ruido(t + 11, 9) * 0.012 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.04 + ruido(t + 13, 8.5) * 0.011 * s + resp * 0.008 * of);
    const roll = ruido(t + 7, 0.35) * 0.07 + ruido(t + 17, 7) * 0.02 * s + passo * 0.018 * anda + 0.5 * janela(77.6, 77.8, 78.6, 79.4, t) * Math.sin(t * 2.3);
    const quemFala = falaAtual(t), zoomFala = quemFala && quemFala !== "EU" ? 1 : 0;
    const fov = 70 - 7 * su - 5 * zoomFala * (1 - su) - 3 * eb;
    return { p: p.add(off), dir, fov, roll, of, su };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.03, 300);
  // lanterna: liga com um clique no começo, falha nos sustos e quando a Dona Cida aparece
  const lanternaK = (t) => { if (t < 0.45) return 0; let k = 1; const falha = (a, b, fq) => { if (t > a && t < b) k *= n1(t * fq) > -0.1 ? 1 : 0.08; };
    falha(8.0, 8.5, 37); falha(20.3, 21.0, 41); falha(30.6, 31.3, 23); falha(42.7, 43.0, 33); falha(62.6, 63.5, 29); falha(77.38, 77.9, 45); falha(63.0, 63.14, 200); falha(T_FIM, T_FIM + 0.4, 38); return k; };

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
        c = c*vec3(0.9, 0.98, 1.08) + vec3(0.006, 0.012, 0.024)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.18);
        vec2 q=vUv-.5; q.x*=0.62; c*=mix(1., smoothstep(.78,.12,length(q)), .62);
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);   // rotation.y para o boneco (que olha +z) encarar um ponto
  const angMix = (a, b, k) => { let d = b - a; d = Math.atan2(Math.sin(d), Math.cos(d)); return a + d * k; };
  const SEM = { cida: 1.3, vend: 2.9, juve: 4.1, mrb: 5.7 };
  // roteiro de movimentos (captura CMU) de cada fantasma
  const MOV = {
    cida: [[16.0, 24.8, "fantasma", 16.0, 29.0], [24.8, 30.4, "risada", 9.0, 13.0], [30.4, 35.8, "parado", 0.5, 9.5], [35.8, 37.4, "risada", 2.0, 5.0], [37.4, 39.6, "aponta", 1.1, 3.0], [39.6, 44, "parado", 0.5, 9.5], [88.6, 95, "tchau", 0.1, 2.3]],
    juve: [[44.3, 50.1, "bronca", 3.2, 5.8], [50.1, 53.9, "bronca", 0.3, 3.0], [53.9, 56.4, "risada", 0.6, 3.6], [56.4, 59.4, "aponta", 1.1, 3.0], [59.4, 62, "parado", 0.5, 9.5]],
    mrb: [[62.8, 69.0, "exercicio", 8.6, 13.3], [69.0, 71.8, "dar_ombros", 0.1, 2.3], [71.8, 73.6, "aponta", 1.1, 3.0]],
    vend: [[77.3, 79.4, "fantasma", 17.0, 19.6], [79.4, 82.3, "risada", 9.0, 13.0], [82.3, 85.0, "dar_ombros", 0.1, 2.3], [85.0, 88, "tchau", 0.1, 2.3]],
  };
  function posePessoas(t, camPos, camDir) {
    const fala = falaAtual(t);
    // ---- Dona Cida ----
    { const P = cida, sem = SEM.cida; let base, a = 0, alvoRot = camPos, flut = 0.22;
      let grito = 0, cabBaixa = 0;
      if (t < 10) { base = V(-1.6, 3.42 - 0.2, -0.75); a = 0.75 * janela(1.75, 2.75, 3.15, 3.5, t);
        if (t > 8.17 && t < 8.28) { base = V(0.12, -0.12, -0.15); a = 1; flut = 0.05; grito = 1; } }
      else if (t < 20.5) { base = V(-1.85, 0, -5.3); a = 0.45 * janela(17.3, 18.8, 19.0, 19.35, t); cabBaixa = 0.5; flut = 0.05; }
      else if (t < 60) { base = V(0.15, 0, lerp(-2.45, -2.95, smooth(24, 28, t))); a = smooth(20.48, 20.56, t) * (1 - smooth(41.2, 42.2, t)); if (t < 21) a *= 0.55 + 0.45 * (n1(t * 40) > -0.2 ? 1 : 0); }
      else if (t < T_FIM) { base = V(7.45, 3.42 - 0.38, -5.0); a = smooth(88.4, 90.2, t); }
      else { base = camPos.clone().addScaledVector(camDir, 0.6 - 0.25 * smooth(T_FIM, T_FIM + 0.3, t)).add(V(0, -1.6, 0)); a = 1; flut = 0; grito = 1; }
      P.alfa(a, t > T_FIM ? base.y - 1 : base.y + 0.15);
      if (a > 0) { let p = flutuando(t, sem); const boca = bocaDe("CIDA", t);
        p.boca = boca; p.pisca = pisca(t, sem); p.riso = 0.5 * janela(27.5, 28.2, 29.6, 30.4, t) + 0.6 * janela(32, 32.6, 34.6, 35.4, t) + 0.6 * smooth(89, 90, t); p.espanto = 0.35 * janela(20.5, 20.7, 22, 23, t) + grito; p.grito = grito + 0.7 * janela(20.5, 20.58, 20.9, 21.3, t);
        P.pose(p); tocaRoteiro(P, MOV.cida, t); P.encara(camPos, grito ? 1 : 0.6); if (cabBaixa) P.pesc.rotateX(cabBaixa); P.acompanhaFala(t, sem); P.tique(t, sem, grito ? 0.3 : 1);
        const r = P.raiz; r.position.copy(base); r.position.y += flut + 0.04 * Math.sin(t * 1.2 + sem); r.position.x += 0.05 * Math.sin(t * 0.4);
        r.rotation.y = viraPara(r.position, alvoRot); P.olhar(camPos, t, sem); } }
    // ---- Juvenal (cozinha, atrás da mesa) ----
    { const P = juve, sem = SEM.juve, base = V(0.7, 0, -12.25); const a = (0.5 * smooth(43.3, 44.38, t) + 0.5 * smooth(44.38, 44.46, t)) * (1 - smooth(60.8, 61.6, t));
      P.alfa(a, 0.15);
      if (a > 0) { let p = flutuando(t, sem); p.boca = bocaDe("JUVENAL", t); p.pisca = pisca(t, sem); p.bravo = 0.95 * janela(44.4, 44.8, 49.6, 50.4, t) + 0.55 * janela(50.1, 50.6, 53.4, 54, t); p.riso = 0.4 * janela(54, 54.6, 56, 56.6, t); p.grito = janela(44.4, 44.46, 44.7, 45.0, t); p.espanto = p.grito;
        P.pose(p); tocaRoteiro(P, MOV.juve, t); P.encara(janela(56.3, 56.8, 59.2, 59.8, t) > 0.5 ? V(3.1, 1, -8.9) : camPos, 0.55); if (t < 44.42) P.pesc.rotateX(0.8); P.acompanhaFala(t, sem); P.tique(t, sem);
        const r = P.raiz; r.position.copy(base); r.position.y += 0.2 + 0.04 * Math.sin(t * 1.1 + sem); r.position.z += 2.6 * janela(44.4, 44.56, 45.2, 46.9, t);   // avança através da mesa
        r.rotation.y = angMix(viraPara(r.position, camPos), viraPara(r.position, V(3.1, 0, -8.9)), janela(56.3, 56.8, 59.2, 59.8, t)); P.olhar(janela(56.3, 56.8, 59.2, 59.8, t) > 0.5 ? V(3.1, 1, -8.9) : camPos, t, sem); } }
    // ---- Maromba (porão) ----
    { const P = mrb, sem = SEM.mrb; const flash = t > 63.02 && t < 63.12; const a = flash ? 1 : smooth(63.2, 64.6, t) * (1 - smooth(76.6, 77.2, t));
      P.alfa(a, CHAO_PORAO + 0.12);
      if (a > 0) { let p = flutuando(t, sem); p.boca = bocaDe("MAROMBA", t); p.pisca = pisca(t, sem); p.riso = 0.7 * janela(63, 63.5, 68.6, 69.2, t) + 0.5 * janela(71.6, 72.2, 74, 74.6, t); p.espanto = 0.3 * janela(69, 69.3, 71, 71.6, t) + (flash ? 1 : 0); if (flash) p.grito = 1;
        const lev = smooth(74.6, 75.4, t); if (lev > 0) p = misturaPose(p, levantando(t), lev);
        P.pose(p); tocaRoteiro(P, MOV.mrb, t); P.encara(camPos, flash ? 1 : 0.5 * (1 - lev)); P.acompanhaFala(t, sem); P.tique(t, sem, 1 - lev);
        const r = P.raiz; const anda = smooth(73.8, 75.2, t); r.position.set(lerp(5.5, 7.05, anda), CHAO_PORAO + 0.06 + 0.02 * Math.sin(t * 1.4), lerp(-11.5, -11.15, anda)); if (flash) r.position.set(6.25, CHAO_PORAO + 0.02, -10.0);
        r.rotation.y = angMix(viraPara(r.position, camPos), Math.PI / 2, lev); P.olhar(camPos, t, sem);
        suor.forEach((g, i) => { const k = ((t * 0.5 + i * 0.27) % 1); g.position.set((i % 2 ? 1 : -1) * (0.04 + 0.02 * i), 0.22 - 0.12 * k, 0.07); }); } }
    // ---- Vendedor (surge do lado de fora da janela do porão) ----
    { const P = vend, sem = SEM.vend; const a = smooth(77.33, 77.38, t) * (1 - smooth(86.6, 87.6, t));
      P.alfa(a, CHAO_FORA + 0.15);
      if (a > 0) { let p = flutuando(t, sem); p.boca = bocaDe("VENDEDOR", t); p.pisca = pisca(t, sem); p.espanto = janela(77.3, 77.4, 78.6, 79.2, t); p.grito = p.espanto; p.riso = 0.8 * janela(79.2, 79.8, 82, 82.6, t) + 0.4 * smooth(85, 86, t);
        P.pose(p); tocaRoteiro(P, MOV.vend, t); P.encara(camPos, 0.75); P.acompanhaFala(t, sem); P.tique(t, sem, 1 - p.espanto);
        const r = P.raiz; const bote = janela(77.3, 77.45, 78.4, 79.4, t); r.position.set(9.85 - 0.62 * bote, CHAO_FORA + 0.08 + 0.03 * Math.sin(t * 1.3), -11.05);
        r.rotation.y = viraPara(r.position, camPos); P.olhar(camPos, t, sem); } }
    for (const P of [cida, juve, mrb, vend]) P.u.uPulso.value = 0.8 * susto(t);
  }

  const panelaPos = V(-2.43, 0.885, -9.42);
  function quadro(t) {
    uTempo.value = t;
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); posePessoas(t, camera.position, c0.dir); }
    const cm = poseCamera(t); aplicaCamera(cm, camera); aplicaCamera(poseCamera(Math.max(0, t - 1 / 120)), camAnt);
    posePessoas(t, camera.position, cm.dir);
    // ---- lanterna (na mão direita, um pouco atrasada em relação ao olhar) ----
    { const cl = poseCamera(Math.max(0, t - 0.08)); const dir = cl.dir.clone().lerp(cm.dir, 0.4).normalize();
      const dirX = new THREE.Vector3().crossVectors(dir, V(0, 1, 0)).normalize();
      const pos = camera.position.clone().addScaledVector(dirX, 0.2).add(V(0, -0.16, 0)).addScaledVector(dir, 0.1);
      const k = lanternaK(t) * (0.92 + 0.08 * n1(t * 2.3)) * (1 - 0.6 * janela(9.3, 9.7, 11.8, 12.4, t) - 0.65 * janela(74.9, 75.4, 77.1, 77.3, t));
      hemi.intensity = (t < 7.2 || t > 77.3) ? 0.55 : 0.3;
      lanterna.position.copy(pos); lanterna.target.position.copy(pos).addScaledVector(dir.clone().add(V(0, -0.04, 0)), 5); lanterna.target.updateMatrixWorld(); lanterna.intensity = 55 * k;
      luzRebote.position.copy(pos).addScaledVector(dir, 1.3); luzRebote.intensity = 0.7 * k;
      const u = poeira.material.uniforms; u.uCam.value.copy(camera.position); u.uLuz.value.copy(pos); u.uDir.value.copy(dir); u.uK.value = k; }
    // ---- porta da frente: range e abre sozinha; bate com força ----
    { let ang = 1.45 * inOutExpo(clamp((t - T_ABRE) / 1.3)) - 0.06 * Math.sin(clamp((t - T_ABRE) / 1.3) * 18) * janela(T_ABRE, T_ABRE + 0.2, T_ABRE + 1, T_ABRE + 1.3, t);
      if (t > T_BATE) { const k = (t - T_BATE) / 0.13; ang = k < 1 ? 1.45 * (1 - k * k) : 0.05 * Math.exp(-(t - T_BATE - 0.13) * 9) * Math.abs(Math.sin((t - T_BATE) * 40)); }
      portaFrente.rotation.y = ang; }
    // ---- objetos que se mexem sozinhos ----
    lustre.rotation.z = 0.035 * Math.sin(t * 1.7) + (t > T_BATE ? 0.14 * Math.exp(-(t - T_BATE) * 0.5) * Math.sin((t - T_BATE) * 2.4) : 0); lustre.rotation.x = 0.02 * Math.sin(t * 1.3 + 1);
    pendulo.rotation.z = t > 16.1 ? 0.22 * Math.sin((t - 16.1) * 3.6) * smooth(16.1, 17.5, t) : 0;
    molduras[1].rotation.z = 0.12 + (t > T_BATE ? 0.22 * smooth(T_BATE, T_BATE + 0.2, t) + 0.05 * Math.exp(-(t - T_BATE) * 3) * Math.sin((t - T_BATE) * 25) : 0);
    balanco.rotation.x = 0.28 * Math.sin(t * 1.35) + 0.05 * Math.sin(t * 2.9);
    { const p = cortina.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = cortinaBase[i * 3], y = cortinaBase[i * 3 + 1], h = (0.65 - y) / 1.3; p.setZ(i, h * (0.08 + 0.06 * Math.sin(t * 1.7 + x * 5 + y * 3) + 0.05 * ruido(t + x, 0.8))); } p.needsUpdate = true; cortina.geometry.computeVertexNormals(); }
    // celular tocando lá em cima da escada
    { const on = t > 12.1 && t < 15.2; telaCel.material.color.set(on ? "#a8dcff" : "#05080c"); luzCel.intensity = on ? 1.6 + 0.4 * Math.sin(t * 9) : 0; celular.position.x = -2.45 + (on && Math.floor(t * 4) % 2 === 0 ? 0.003 * Math.sin(t * 160) : 0); }
    // panela cai do fogão e a tampa roda no chão
    { const k = clamp((t - T_PANELA) / 0.38); const pr = panelaPos.clone();
      if (t > T_PANELA) { const kq = Math.min(1, k); pr.x += 0.5 * kq; pr.z += 0.2 * kq; pr.y = lerp(0.885, 0.11, kq * kq); if (k >= 1) { const b = t - T_PANELA - 0.38; pr.y = 0.11 + 0.1 * Math.abs(Math.sin(b * 11)) * Math.exp(-b * 6); pr.x += 0.12 * (1 - Math.exp(-b * 4)); } }
      panela.position.copy(pr); panela.rotation.set(0, 0.3, t > T_PANELA ? 1.45 * smooth(T_PANELA, T_PANELA + 0.4, t) : 0);
      const tp = panelaPos.clone().add(V(0, 0.15, 0)); if (t > T_PANELA) { const kt = clamp((t - T_PANELA) / 0.3); tp.x += 0.85 * kt; tp.z += 0.35 * kt; tp.y = lerp(1.03, 0.008, kt * kt); }
      tampa.position.copy(tp); const bt = Math.max(0, t - T_PANELA - 0.3), wob = 0.5 * Math.exp(-bt * 1.6); tampa.rotation.set(t > T_PANELA + 0.3 ? wob * Math.sin(bt * (8 + bt * 14)) : (t > T_PANELA ? 1.2 * clamp((t - T_PANELA) / 0.3) : 0), bt * 3, t > T_PANELA + 0.3 ? wob * Math.cos(bt * (8 + bt * 14)) : 0); }
    portaPorao.rotation.y = -1.25 * smooth(T_PORAO, T_PORAO + 1.8, t) - 0.04 * Math.sin((t - T_PORAO) * 6) * janela(T_PORAO, T_PORAO + 0.3, T_PORAO + 1.4, T_PORAO + 1.8, t);
    // lâmpada pelada do porão acende falhando quando o maromba aparece
    { const on = t > 63.3 && t < 77 ? (n1(t * 17) > (t < 64.2 ? 0.2 : -0.75) ? 1 : 0.1) : 0; lampada.userData.bulbo.material.emissiveIntensity = 2.5 * on; luzBulbo.intensity = 4.5 * on; lampada.rotation.z = 0.12 * Math.sin(t * 1.9); lampada.rotation.x = 0.08 * Math.sin(t * 1.4); }
    renderer.toneMappingExposure = 1.15;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.0008 + 0.004 * susto(t);
    final.uniforms.uBranco.value = 0;
    final.uniforms.uPreto.value = Math.max(1 - smooth(0.0, 0.5, t) * 0.75 - 0.25 * smooth(0.45, 0.6, t), t > T_FIM + 0.4 ? 1 : 0);
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far; renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
