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
