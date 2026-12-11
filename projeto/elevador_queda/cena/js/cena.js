// Elevador caindo — POV dentro da cabine. 65,5 s, 9:16, desenhado em 1440x2560. Unidade = metro. A porta fica para -z.
// Contrato: criarCena(canvas, tempo) -> { quadro(t) } ; cada quadro é determinístico (nada depende do relógio).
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

// ---------- linha do tempo da queda (usada pela imagem e pela câmera) ----------
const T_TRANCO1 = 7.45;     // primeiro tranco: o elevador despenca um pouco e fica tremendo
const T_QUEDA = 30.3;       // segunda queda: queda livre
const T_FREIO = 33.75;      // freio de segurança morde o trilho
const T_PORTA = 56.6;       // bombeiro abre a porta no térreo
const CAB = { w: 1.7, d: 1.6, h: 2.35 };   // cabine por dentro; chão em y=0, centro em x=0,z=0; porta em z=-d/2
// andar mostrado no painel
function andarDe(t) {
  if (t < 1.6) return "12"; if (t < T_TRANCO1) return String(12 - Math.floor((t - 1.6) / 1.9));
  if (t < 8.6) return String(9 - Math.floor((t - T_TRANCO1) / 0.4));
  if (t < T_QUEDA) return (Math.floor(t * 2.5) % 5 === 0) ? "E" : "6";
  if (t < T_FREIO) return String(Math.max(1, 6 - Math.floor((t - T_QUEDA) / 0.6)));
  if (t < T_PORTA + 0.4) return (Math.floor(t * 1.6) % 2) ? "--" : "";
  return "T";
}

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); scene.background = new THREE.Color("#140f0c");
  const camera = new THREE.PerspectiveCamera(64, W / H, 0.03, 200); scene.add(camera);
  const std = (cor, rug = 0.6, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  const uTempo = { value: 0 };
  const caixa = (w, h, d, x, y, z, mat, pai = scene) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
  const cil = (r1, r2, h, mat, seg = 16) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat); m.castShadow = m.receiveShadow = true; return m; };

  // ---------- texturas desenhadas ----------
  const texAco = canvasTex(512, 512, (g, w) => { g.fillStyle = "#b9b4aa"; g.fillRect(0, 0, w, w); const r = rng(3);
    for (let i = 0; i < 900; i++) { const x = r() * w; g.fillStyle = `rgba(${r() < 0.5 ? "255,255,255" : "60,50,40"},${0.04 + r() * 0.06})`; g.fillRect(x, 0, 1 + r() * 2, w); }
    for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(70,55,40,${0.05 + r() * 0.08})`; g.beginPath(); g.ellipse(r() * w, r() * w, 8 + r() * 30, 6 + r() * 20, r() * 3, 0, 7); g.fill(); } });   // aço escovado com dedadas
  const texPiso = canvasTex(512, 512, (g, w) => { const r = rng(9); const n = 4, s = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const c = (i + j) % 2 ? [58, 52, 48] : [150, 140, 126]; g.fillStyle = `rgb(${c})`; g.fillRect(i * s, j * s, s, s);
      for (let k = 0; k < 140; k++) { const v = r() * 40 - 20; g.fillStyle = `rgba(${c[0] + v},${c[1] + v},${c[2] + v},0.6)`; g.fillRect(i * s + r() * s, j * s + r() * s, 2 + r() * 4, 2 + r() * 4); } }
    g.strokeStyle = "rgba(20,15,10,0.7)"; g.lineWidth = 3; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, w); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); } });
  texPiso.repeat.set(1.2, 1.2); texPiso.wrapS = texPiso.wrapT = THREE.RepeatWrapping;
  const texMarmore = canvasTex(1024, 1024, (g, w) => { g.fillStyle = "#e9e1d2"; g.fillRect(0, 0, w, w); const r = rng(17);
    for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(120,100,80,${0.08 + r() * 0.15})`; g.lineWidth = 1 + r() * 3; g.beginPath(); let x = r() * w, y = r() * w; g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 160; y += r() * 120; g.lineTo(x, y); } g.stroke(); }
    g.strokeStyle = "rgba(90,70,50,0.5)"; g.lineWidth = 4; for (let i = 0; i <= 2; i++) { g.beginPath(); g.moveTo(i * w / 2, 0); g.lineTo(i * w / 2, w); g.stroke(); g.beginPath(); g.moveTo(0, i * w / 2); g.lineTo(w, i * w / 2); g.stroke(); } });
  texMarmore.wrapS = texMarmore.wrapT = THREE.RepeatWrapping; texMarmore.repeat.set(3, 3);

  // ---------- cabine ----------
  const cabine = new THREE.Group(); scene.add(cabine);
  const mAco = new THREE.MeshStandardMaterial({ map: texAco, roughness: 0.45, metalness: 0.35, color: "#ffffff" });
  const mAcoEsc = std("#6c665e", 0.5, 0.4), mBorr = std("#1d1a18", 0.9);
  const { w: CW, d: CD, h: CH } = CAB;
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(CW, CD).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: texPiso, roughness: 0.7 })); piso.receiveShadow = true; cabine.add(piso);
  // paredes (fundo, laterais, frente com vão da porta) em painéis com frisos
  const painel = (w, h, x, y, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mAco); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; cabine.add(m);
    const fr = new THREE.Mesh(new THREE.BoxGeometry(0.012, h, 0.012), mAcoEsc); fr.position.copy(m.position); fr.rotation.y = ry; cabine.add(fr); return m; };
  for (let i = 0; i < 3; i++) { painel(CW / 3, CH, -CW / 2 + CW / 6 + i * CW / 3, CH / 2, CD / 2, Math.PI); painel(CD / 3, CH, -CW / 2, CH / 2, -CD / 2 + CD / 6 + i * CD / 3, Math.PI / 2); painel(CD / 3, CH, CW / 2, CH / 2, -CD / 2 + CD / 6 + i * CD / 3, -Math.PI / 2); }
  const PORTA_W = 0.9;
  painel((CW - PORTA_W) / 2, CH, -CW / 2 + (CW - PORTA_W) / 4, CH / 2, -CD / 2, 0); painel((CW - PORTA_W) / 2, CH, CW / 2 - (CW - PORTA_W) / 4, CH / 2, -CD / 2, 0);
  painel(PORTA_W, CH - 2.1, 0, 2.1 + (CH - 2.1) / 2, -CD / 2, 0);
  // rodapé e corrimão
  for (const [w, x, z, ry] of [[CW, 0, CD / 2 - 0.01, 0], [CD, -CW / 2 + 0.01, 0, Math.PI / 2], [CD, CW / 2 - 0.01, 0, Math.PI / 2]]) {
    caixa(w, 0.1, 0.02, x, 0.05, z, mBorr, cabine).rotation.y = ry;
    const c = cil(0.02, 0.02, w - 0.1, std("#d8d2c6", 0.25, 0.8)); c.rotation.z = Math.PI / 2; const h = new THREE.Group(); h.add(c); h.position.set(x + (z === 0 ? Math.sign(x) * -0.06 : 0), 0.92, z - (z !== 0 ? 0.06 : 0)); h.rotation.y = ry; cabine.add(h); }
  // teto: forro com luminária e grade de ventilação
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(CW, CD).rotateX(Math.PI / 2), std("#8a847a", 0.8)); teto.position.y = CH; cabine.add(teto);
  const matLuz = new THREE.MeshStandardMaterial({ color: "#fff4dc", emissive: "#ffe9c4", emissiveIntensity: 2.2 });
  const luminaria = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.02, 0.5), matLuz); luminaria.position.set(0, CH - 0.012, 0.05); cabine.add(luminaria);
  const grade = new THREE.Group(); grade.position.set(0.45, CH - 0.006, -0.5); cabine.add(grade);
  caixa(0.34, 0.01, 0.22, 0, 0, 0, std("#3a3630", 0.6, 0.3), grade); for (let i = 0; i < 7; i++) caixa(0.3, 0.012, 0.012, 0, -0.008, -0.09 + i * 0.03, std("#151210", 0.9), grade);
  // painel de botões (parede da frente, à direita da porta) com visor de andar
  const botoeira = new THREE.Group(); botoeira.position.set(PORTA_W / 2 + 0.14, 0, -CD / 2 + 0.012); cabine.add(botoeira);
  caixa(0.2, 0.62, 0.012, 0, 1.25, 0, std("#2a2622", 0.35, 0.6), botoeira);
  const botoes = []; for (let i = 0; i < 13; i++) { const b = cil(0.022, 0.022, 0.012, std("#d8d0c0", 0.3, 0.7)); b.rotation.x = Math.PI / 2; b.position.set(i % 2 ? 0.045 : -0.045, 1.04 + Math.floor(i / 2) * 0.06, 0.012); botoeira.add(b); botoes.push(b); }
  const sino = cil(0.03, 0.03, 0.014, std("#f2c21a", 0.35, 0, { emissive: "#ff9a00", emissiveIntensity: 0 })); sino.rotation.x = Math.PI / 2; sino.position.set(0, 0.99, 0.012); botoeira.add(sino);
  const visorCv = document.createElement("canvas"); visorCv.width = 256; visorCv.height = 128; const visorTex = new THREE.CanvasTexture(visorCv); visorTex.colorSpace = THREE.SRGBColorSpace;
  let visorUlt = null;
  const desenhaVisor = (txt, seta) => { const k = txt + seta; if (k === visorUlt) return; visorUlt = k; const g = visorCv.getContext("2d"); g.fillStyle = "#120806"; g.fillRect(0, 0, 256, 128);
    g.fillStyle = "#ff3a1a"; g.font = "bold 92px monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 150, 68);
    if (seta) { g.beginPath(); g.moveTo(40, 40); g.lineTo(76, 40); g.lineTo(58, 92); g.closePath(); g.fill(); } visorTex.needsUpdate = true; };
  const visor = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.085), new THREE.MeshBasicMaterial({ map: visorTex, toneMapped: false })); visor.position.set(0, 1.47, 0.008); botoeira.add(visor);
  // porta (duas folhas que correm)
  const folhas = [-1, 1].map((s) => { const f = new THREE.Mesh(new THREE.BoxGeometry(PORTA_W / 2, 2.1, 0.03), mAco); f.position.set(s * PORTA_W / 4, 1.05, -CD / 2 - 0.02); f.castShadow = f.receiveShadow = true; cabine.add(f); return f; });
  // placa de capacidade (detalhe)
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.12), new THREE.MeshStandardMaterial({ map: canvasTex(256, 140, (g) => { g.fillStyle = "#d9d2c2"; g.fillRect(0, 0, 256, 140); g.fillStyle = "#222"; g.font = "bold 26px sans-serif"; g.textAlign = "center"; g.fillText("CAPACIDADE", 128, 40); g.font = "bold 40px sans-serif"; g.fillText("8 PESSOAS", 128, 86); g.font = "22px sans-serif"; g.fillText("600 kg", 128, 120); }), roughness: 0.6 }));
  placa.position.set(-CW / 2 + 0.005, 1.6, -0.2); placa.rotation.y = Math.PI / 2; cabine.add(placa);

  // ---------- poço (atrás da porta) e saguão do térreo ----------
  const fora = new THREE.Group(); scene.add(fora);
  const pare = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), std("#5a524a", 0.95)); pare.position.set(0, 2, -CD / 2 - 0.25); fora.add(pare);
  const saguao = new THREE.Group(); saguao.visible = false; scene.add(saguao);
  { const ch = new THREE.Mesh(new THREE.PlaneGeometry(12, 10).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: texMarmore, roughness: 0.35 })); ch.position.set(0, 0, -CD / 2 - 5); ch.receiveShadow = true; saguao.add(ch);
    const pf = new THREE.Mesh(new THREE.PlaneGeometry(12, 4), std("#c9b79a", 0.9)); pf.position.set(0, 2, -CD / 2 - 6); saguao.add(pf);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std("#b8a688", 0.9)); pl.rotation.y = Math.PI / 2; pl.position.set(-3, 2, -CD / 2 - 5); saguao.add(pl);
    const vaso = new THREE.Group(); const v = cil(0.22, 0.16, 0.45, std("#7a3a22", 0.7)); v.position.y = 0.225; vaso.add(v);
    for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.18, 10, 8), std(i % 2 ? "#3f8a3a" : "#2f6e30", 0.8)); f.scale.set(0.5, 1.4, 0.3); f.position.set(Math.sin(i * 1.7) * 0.15, 0.75 + (i % 3) * 0.15, Math.cos(i * 1.7) * 0.15); f.rotation.set(Math.sin(i) * 0.6, i, Math.cos(i) * 0.6); vaso.add(f); }
    vaso.position.set(-1.6, 0, -CD / 2 - 2.6); saguao.add(sombras(vaso));
    const balcao = caixa(1.8, 1.05, 0.6, 1.8, 0.525, -CD / 2 - 3.4, std("#6a4026", 0.6), saguao);
    const fita = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.12), std("#ffd23a", 0.6, 0, { side: THREE.DoubleSide })); fita.position.set(1.2, 0.95, -CD / 2 - 1.3); fita.rotation.y = 0.3; saguao.add(fita); }

  // ---------- luzes ----------
  const hemi = new THREE.HemisphereLight("#ffe6c8", "#6a5444", 0.55); scene.add(hemi);
  const luzTeto = new THREE.SpotLight("#ffe2b8", 26, 7, 1.25, 0.8, 1.6); luzTeto.position.set(0, CH - 0.05, 0.05); luzTeto.target.position.set(0, 0, 0.05);
  luzTeto.castShadow = true; luzTeto.shadow.mapSize.set(2048, 2048); luzTeto.shadow.bias = -0.0004; luzTeto.shadow.radius = 5; luzTeto.shadow.camera.near = 0.1; scene.add(luzTeto, luzTeto.target);
  const luzPreenche = new THREE.PointLight("#ffd9a8", 2.2, 5, 1.6); luzPreenche.position.set(0.3, 1.9, 0.7); scene.add(luzPreenche);
  const luzEmerg = new THREE.PointLight("#ff5a2a", 0, 5, 1.4); luzEmerg.position.set(-0.6, CH - 0.15, -0.6); scene.add(luzEmerg);
  const luzFaisca = new THREE.PointLight("#ffb040", 0, 4, 1.4); luzFaisca.position.set(0, 0.2, -CD / 2 - 0.1); scene.add(luzFaisca);
  const luzSaguao = new THREE.DirectionalLight("#fff1d8", 0); luzSaguao.position.set(1.5, 3.5, -6); luzSaguao.target.position.set(0, 0.8, 0); luzSaguao.castShadow = true; luzSaguao.shadow.mapSize.set(2048, 2048);
  Object.assign(luzSaguao.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 14 }); luzSaguao.shadow.bias = -0.0005; scene.add(luzSaguao, luzSaguao.target);
  { const envCena = new THREE.Scene(); envCena.background = new THREE.Color("#7a6a58"); const l = new THREE.Mesh(new THREE.BoxGeometry(1, 0.1, 1), new THREE.MeshBasicMaterial({ color: "#fff0d8" })); l.position.y = 2; envCena.add(l);
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(envCena, 0, 0.1, 50).texture; scene.environmentIntensity = 0.4; }
  // faíscas do freio (aparecem pela fresta da porta)
  const NF = 90, faiscas = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.012, 0.06), new THREE.MeshBasicMaterial({ color: "#ffcf6a", transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), NF);
  faiscas.frustumCulled = false; faiscas.visible = false; scene.add(faiscas);
  const dadosF = (() => { const r = rng(41); return Array.from({ length: NF }, () => ({ x: (r() - 0.5) * 0.9, v: 2 + r() * 4, a: (r() - 0.5) * 2, f: r() })); })();
  // ======================= PESSOAS (bonecos articulados) =======================
  const NOMES = ["cida", "vend", "juve", "mrb", "bomb"];
  const G = {}; for (const p of NOMES) for (const n of ["cabeca", "queixo", "tronco", "braco", "antebraco", "coxa", "canela"]) G[p + "_" + n] = await carregaMalha(p + "_" + n);
  function espelhaX(g) { const h = g.clone(); h.scale(-1, 1, 1); const ix = h.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } h.index.needsUpdate = true; h.computeVertexNormals(); return h; }
  const GE = {}; const espelho = (n) => GE[n] || (GE[n] = espelhaX(G[n]));
  const texIris = (cor) => canvasTex(128, 128, (g, w) => { g.fillStyle = "#f7f3ea"; g.fillRect(0, 0, w, w); g.fillStyle = "#120c08"; g.beginPath(); g.arc(w / 2, w / 2, 30, 0, 7); g.fill(); g.fillStyle = "#ffffff"; g.beginPath(); g.arc(w / 2 + 10, w / 2 - 10, 7, 0, 7); g.fill(); });   // olho de desenho: branco grande, pupila preta
  const HING = V(0.0, 0.122, 0.005);
  class Pessoa {
    constructor(nome, { iris = "#4a3420", escala = 1, tinta = null, pai = scene } = {}) {
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8 }); if (tinta) mat.color.set(tinta);
      this.mat = mat; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); pai.add(this.raiz);
      const mm = (geo, p) => { const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
      this.quadril = new THREE.Group(); this.quadril.position.y = 0.9; this.raiz.add(this.quadril);
      this.torso = new THREE.Group(); this.quadril.add(this.torso); mm(G[nome + "_tronco"], this.torso);
      this.pesc = new THREE.Group(); this.pesc.position.set(0, 0.53, 0); this.torso.add(this.pesc);
      mm(G[nome + "_cabeca"], this.pesc);
      this.queixo = new THREE.Group(); this.queixo.position.copy(HING); this.pesc.add(this.queixo); const q = mm(G[nome + "_queixo"], this.queixo); q.position.copy(HING).negate();
      this.olhos = [];
      const mo = new THREE.MeshPhysicalMaterial({ map: texIris(iris), roughness: 0.1, clearcoat: 1 }), mp = new THREE.MeshStandardMaterial({ color: mat.color.clone().multiply(new THREE.Color({ cida: "#c98a63", vend: "#9a6242", juve: "#d9a582", mrb: "#c08458", bomb: "#a86a46" }[nome])), roughness: 0.6 });
      for (const s of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(0.034 * s, 0.166, 0.083); this.pesc.add(g);
        const o = new THREE.Mesh(new THREE.SphereGeometry(0.0185, 20, 14).rotateY(-Math.PI / 2), mo); const oo = new THREE.Group(); oo.add(o); g.add(oo);
        const pal = new THREE.Mesh(new THREE.SphereGeometry(0.0195, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), mp); const pg = new THREE.Group(); pg.add(pal); g.add(pg);
        this.olhos.push({ g, oo, pg });
      }
      // sobrancelhas grossas de desenho (sobem no susto, mexem quando fala)
      this.sobr = [];
      const ms = new THREE.MeshStandardMaterial({ color: "#2a1a10", roughness: 0.9 });
      for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(0.036 * s, 0.193, 0.092); this.pesc.add(g);
        const b = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.009, 0.01, 2, 0.004), ms); b.rotation.x = -0.25; g.add(b); this.sobr.push({ g, s }); }
      this.bracos = []; this.pernas = [];
      for (const s of [1, -1]) {   // 1 = direito (x negativo do boneco é a esquerda dele; o rosto olha +z, então a direita dele é -x)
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
      this.nome = nome;
    }
    // pose: ângulos em radianos. Convenção: braço/perna para frente = x negativo; joelho dobra = x positivo; cotovelo dobra = x negativo
    pose(p) {
      const z = (o, a) => o.rotation.set(a?.[0] || 0, a?.[1] || 0, a?.[2] || 0);
      this.quadril.position.y = 0.9 + (p.alt || 0);
      z(this.quadril, p.quadril); z(this.torso, p.torso); z(this.pesc, p.cab);
      const bo = p.boca || 0; this.queixo.rotation.x = 0.58 * Math.pow(bo, 0.8);
      const esp = p.espanto || 0, ri = p.riso || 0;
      const [bd, be] = this.bracos, [pd, pe] = this.pernas;
      z(bd.omb, p.ombD); z(be.omb, p.ombE); bd.cot.rotation.set(p.cotD || 0, 0, 0); be.cot.rotation.set(p.cotE || 0, 0, 0);
      z(pd.qd, p.quadD); z(pe.qd, p.quadE); pd.joe.rotation.x = p.joeD || 0; pe.joe.rotation.x = p.joeE || 0;
      const pis = p.pisca || 0;
      this.olhos.forEach((o) => { o.pg.rotation.x = lerp(-0.4 - 0.5 * esp + 0.18 * ri, 1.45, pis); o.g.scale.setScalar(1 + 0.28 * esp - 0.1 * ri); });
      this.sobr.forEach((b) => { b.g.position.y = 0.193 + 0.014 * esp + 0.007 * bo + 0.004 * ri; b.g.rotation.z = b.s * (0.32 * esp - 0.18 * ri + 0.1 * bo); });
      if (bo > 0) { this.pesc.rotation.x += -0.12 * bo; this.pesc.rotation.z += 0.05 * bo * Math.sin(bo * 9); }   // cabeça acompanha a fala
    }
    olhar(alvoMundo, peso = 1) {
      this.raiz.updateMatrixWorld(true);
      this.olhos.forEach((o) => { const l = o.g.worldToLocal(alvoMundo.clone()).normalize(); const d = V(0, 0, 1).lerp(l, 0.9 * peso).normalize(); o.oo.quaternion.setFromUnitVectors(V(0, 0, 1), d); });
    }
  }
  const pisca = (t, sem) => { const f = (t * 0.31 + sem * 0.17) % 1; const k = (t + sem) % 3.7; return k < 0.14 ? Math.sin(k / 0.14 * Math.PI) : 0; };
  function andar(fase, amp = 1) {
    const s = Math.sin(fase), c = Math.cos(fase);
    return { alt: -0.02 * Math.abs(c) * amp, torso: [0.05, 0.08 * s * amp, 0], cab: [0, -0.06 * s * amp, 0],
      quadD: [-0.42 * s * amp, 0, 0], quadE: [0.42 * s * amp, 0, 0], joeD: (0.15 + 0.6 * Math.max(0, -Math.cos(fase - 0.6))) * amp, joeE: (0.15 + 0.6 * Math.max(0, Math.cos(fase - 0.6))) * amp,
      ombD: [0.35 * s * amp, 0, 0.08], ombE: [-0.35 * s * amp, 0, -0.08], cotD: -0.25 - 0.15 * amp, cotE: -0.25 - 0.15 * amp };
  }
  function correr(fase, amp = 1) {
    const s = Math.sin(fase), c = Math.cos(fase);
    return { alt: -0.06 + 0.07 * Math.abs(c) * amp, torso: [0.32, 0.14 * s, 0], cab: [-0.25, -0.12 * s, 0],
      quadD: [-0.95 * s * amp - 0.15, 0, 0], quadE: [0.95 * s * amp - 0.15, 0, 0], joeD: 0.35 + 1.2 * Math.max(0, -Math.cos(fase - 0.9)), joeE: 0.35 + 1.2 * Math.max(0, Math.cos(fase - 0.9)),
      ombD: [0.9 * s * amp, 0, 0.18], ombE: [-0.9 * s * amp, 0, -0.18], cotD: -1.45, cotE: -1.45 };
  }
  const misturaPose = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key], y = b[key]; if (Array.isArray(x) || Array.isArray(y)) { const xa = x || [0, 0, 0], ya = y || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => lerp(xa[i] || 0, ya[i] || 0, k)); } else o[key] = lerp(x || 0, y || 0, k); } return o; };
  const somaPose = (a, b) => { const o = { ...a }; for (const key in b) { const y = b[key]; if (Array.isArray(y)) { const x = o[key] || [0, 0, 0]; o[key] = [0, 1, 2].map((i) => (x[i] || 0) + (y[i] || 0)); } else o[key] = (o[key] || 0) + y; } return o; };

  // ---------- elenco ----------
  const cida = new Pessoa("cida", { iris: "#5a3a22" });
  const vend = new Pessoa("vend", { iris: "#2a1a10" });
  const juve = new Pessoa("juve", { iris: "#3a2a1a", escala: 0.96 });
  const mrb = new Pessoa("mrb", { iris: "#2a1a10", escala: 1.06 });
  const bomb = new Pessoa("bomb", { iris: "#2a1a10", escala: 1.03 });
  const ELENCO = { CIDA: cida, VENDEDOR: vend, JUVENAL: juve, MAROMBA: mrb, BOMBEIRO: bomb };
  // lugar de cada um na cabine (todos de frente para a porta, -z)
  const LUGAR = { cida: V(-0.34, 0, 0.04), vend: V(-0.5, 0, 0.42), juve: V(0.3, 0, -0.42), mrb: V(-0.42, 0, -0.42), bomb: V(-0.12, 0, -CD / 2 - 0.5) };
  // acessórios
  const balde = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.2, 18, 1, true), std("#ffd23a", 0.5, 0, { side: THREE.DoubleSide })); b.position.y = -0.12; balde.add(b);
    const fu = new THREE.Mesh(new THREE.CircleGeometry(0.09, 16).rotateX(-Math.PI / 2), std("#e0b82a", 0.5)); fu.position.y = -0.22; balde.add(fu);
    const p = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.006, 4, 16, Math.PI), std("#888", 0.4, 0.7)); balde.add(p);
    const pa = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.2, 0.01), std("#e8352e", 0.5)); pa.position.set(0.03, -0.02, 0); pa.rotation.z = 0.3; balde.add(pa); sombras(balde); }
  cida.bracos[1].mao.add(balde);
  function isopor(w, h, d, texto) { const g = new THREE.Group();
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, 0.03), new THREE.MeshStandardMaterial({ color: "#f2f1ec", roughness: 0.95, map: canvasTex(512, 256, (c, W2, H2) => { c.fillStyle = "#f4f3ee"; c.fillRect(0, 0, W2, H2); c.fillStyle = "#d8262a"; c.font = "bold 92px sans-serif"; c.textAlign = "center"; c.fillText(texto[0], W2 / 2, 120); c.fillStyle = "#1c5fc4"; c.font = "bold 50px sans-serif"; c.fillText(texto[1], W2 / 2, 200); }) }));
    g.add(corpo); const tampa = new THREE.Mesh(new RoundedBoxGeometry(w + 0.02, 0.05, d + 0.02, 2, 0.02), std("#2a7ad6", 0.6)); tampa.position.y = h / 2; g.add(tampa); return sombras(g); }
  const isoporV = isopor(0.46, 0.32, 0.3, ["PICOLÉ", "MATE • COCO"]); isoporV.position.set(-0.3, -0.25, 0.0); isoporV.rotation.y = Math.PI / 2; vend.torso.add(isoporV);
  { const alca = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 5), std("#1c1c1c", 0.8)); alca.position.set(-0.07, 0.24, 0.03); alca.rotation.z = -0.62; vend.torso.add(alca); }
  const picole = new THREE.Group(); { const p = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.1, 0.022, 3, 0.012), std("#ff5f8a", 0.35)); p.position.y = 0.07; picole.add(p); const pa = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.07, 0.004), std("#e8d0a0", 0.8)); picole.add(pa); }
  vend.bracos[0].mao.add(picole); picole.position.set(0, -0.06, 0.04); picole.rotation.x = Math.PI;
  const caixaFer = new THREE.Group(); { caixa(0.36, 0.16, 0.18, 0, -0.16, 0, std("#c8201e", 0.45, 0.2), caixaFer); caixa(0.37, 0.02, 0.19, 0, -0.08, 0, std("#8a1412", 0.5), caixaFer);
    const al = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.008, 6, 14, Math.PI), std("#222", 0.5, 0.6)); al.position.y = -0.07; caixaFer.add(al); }
  juve.bracos[1].mao.add(caixaFer); caixaFer.rotation.y = Math.PI / 2;
  const coqueteleira = new THREE.Group(); { const c = cil(0.04, 0.036, 0.17, std("#1a1a1a", 0.4)); coqueteleira.add(c); const t = cil(0.043, 0.043, 0.04, std("#b8f03a", 0.4)); t.position.y = 0.1; coqueteleira.add(t); coqueteleira.position.set(0, -0.08, 0.03); }
  mrb.bracos[1].mao.add(coqueteleira);
  const peDeCabra = new THREE.Group(); { const b = cil(0.012, 0.012, 0.75, std("#2a2a2a", 0.4, 0.8), 8); b.position.y = -0.05; peDeCabra.add(b); const g = cil(0.012, 0.012, 0.1, std("#2a2a2a", 0.4, 0.8), 8); g.rotation.z = 1.2; g.position.set(0.04, -0.43, 0); peDeCabra.add(g); }
  bomb.bracos[0].mao.add(peDeCabra); peDeCabra.rotation.x = 0.6;
  // gotas de suor do maromba
  const suor = []; for (let i = 0; i < 4; i++) { const g = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshPhysicalMaterial({ color: "#d8f2ff", roughness: 0.05, transmission: 0, clearcoat: 1 })); g.scale.y = 1.5; mrb.pesc.add(g); suor.push(g); }

  // ---------- poses ----------
  const ociosa = (t, sem) => ({ ombD: [0.05 * Math.sin(t * 0.9 + sem), 0, 0.12], ombE: [0.04 * Math.sin(t * 0.8 + sem + 1), 0, -0.12], cotD: -0.25, cotE: -0.25,
    cab: [0.04 * Math.sin(t * 0.5 + sem), 0.12 * Math.sin(t * 0.31 + sem), 0], torso: [0, 0.03 * Math.sin(t * 0.4 + sem), 0], alt: 0.004 * Math.sin(t * 1.9 + sem) });
  const falando = (t, sem, lado = 1) => { const a = lado > 0 ? ["ombD", "cotD"] : ["ombE", "cotE"]; return { [a[0]]: [-0.95 - 0.35 * Math.sin(t * 5.3 + sem), 0.2 * Math.sin(t * 3 + sem), 0.35 * lado], [a[1]]: -1.2 + 0.4 * Math.sin(t * 8.1 + sem),
    cab: [-0.06 + 0.07 * Math.sin(t * 6.2 + sem), 0.12 * Math.sin(t * 2.3 + sem), 0.06 * Math.sin(t * 3.7 + sem)], torso: [-0.04, 0.08 * Math.sin(t * 2 + sem), 0] }; };
  const panico = (t, sem) => ({ ombD: [-2.6 + 0.35 * Math.sin(t * 13 + sem), 0, 0.45], ombE: [-2.6 - 0.35 * Math.sin(t * 13 + sem), 0, -0.45], cotD: -0.5, cotE: -0.5, torso: [-0.12, 0.1 * Math.sin(t * 7), 0], cab: [-0.25, 0.25 * Math.sin(t * 9 + sem), 0], espanto: 1 });
  const flutua = (t, sem) => ({ alt: 0.13 + 0.03 * Math.sin(t * 6 + sem), ombD: [-2.0 + 0.4 * Math.sin(t * 9 + sem), 0, 1.3], ombE: [-2.0 - 0.4 * Math.sin(t * 9 + sem), 0, -1.3], cotD: -0.3, cotE: -0.3,
    quadD: [-0.7, 0, 0.2], quadE: [-0.4, 0, -0.2], joeD: 1.1, joeE: 0.8, torso: [-0.15, 0, 0.1 * Math.sin(t * 3 + sem)], cab: [-0.3, 0, 0.15 * Math.sin(t * 5 + sem)], espanto: 1 });
  const sentado = (t, sem) => ({ alt: -0.66, quadD: [-1.5, 0, 0.18], quadE: [-1.45, 0, -0.2], joeD: 0.35, joeE: 0.6, torso: [-0.28, 0, 0], ombD: [0.55, 0, 0.4], ombE: [0.55, 0, -0.4], cotD: 0, cotE: 0, cab: [0.15, 0.1 * Math.sin(t * 0.7 + sem), 0] });
  const flexiona = (t) => ({ ombD: [-1.45, 0, 0.75], ombE: [-1.45, 0, -0.75], cotD: -2.25 - 0.15 * Math.sin(t * 4), cotE: -2.25 - 0.15 * Math.sin(t * 4 + 1), torso: [0.05, 0.12 * Math.sin(t * 1.3), 0], cab: [-0.1, 0, 0] });
  const tranco = (t) => Math.exp(-Math.max(0, t - T_TRANCO1) * 4) * (t > T_TRANCO1) + Math.exp(-Math.max(0, t - T_FREIO) * 3) * (t > T_FREIO) * 1.6;
  const naQueda = (t) => janela(T_QUEDA, T_QUEDA + 0.35, T_FREIO - 0.05, T_FREIO + 0.05, t);
  const noChao = (t, levanta) => smooth(T_FREIO, T_FREIO + 0.35, t) * (1 - smooth(levanta, levanta + 0.8, t));
  // quem fala agora (para todos olharem)
  const falaAtual = (t) => { let q = null; for (const f of T.falas) if (t >= f.ini - 0.15 && t < f.ini + f.dur) q = f.quem; return q; };

  // ======================= CÂMERA (POV de quem está no fundo da cabine, à direita) =======================
  const cabeca = (p) => { p.raiz.updateMatrixWorld(true); return p.pesc.localToWorld(V(0, 0.15, 0.05)); };
  const ALVO = {
    porta: () => V(0, 1.2, -CD / 2), visor: () => V(PORTA_W / 2 + 0.14, 1.47, -CD / 2), sino: () => V(PORTA_W / 2 + 0.14, 1.0, -CD / 2), teto: () => V(0.1, CH, -0.1), grade: () => V(0.45, CH, -0.5),
    cida: () => cabeca(cida), vend: () => cabeca(vend), juve: () => cabeca(juve), mrb: () => cabeca(mrb), bomb: () => cabeca(bomb), fresta: () => V(0, 0.4, -CD / 2), chao: () => V(-0.1, 0, -0.2),
  };
  // [instante, alvo]: a câmera chicoteia para o alvo novo em ~0,3 s (pans grandes, câmera na mão)
  const OLHA = [[0, "porta"], [0.6, "mrb"], [4.5, "mrb"], [5.8, "visor"], [7.5, "teto"], [7.9, "cida"], [10.5, "visor"], [11.9, "teto"], [13.4, "juve"], [15.6, "teto"], [16.9, "juve"],
    [20.25, "mrb"], [23.25, "juve"], [27.9, "vend"], [30.35, "teto"], [31.2, "visor"], [32.4, "cida"], [33.1, "mrb"], [33.8, "fresta"], [34.4, "juve"], [39.4, "porta"], [40.6, "fresta"], [41.8, "juve"],
    [43.9, "sino"], [45.3, "juve"], [47.7, "mrb"], [49.6, "teto"], [50.9, "juve"], [52.8, "grade"], [54.4, "juve"], [56.4, "porta"], [57.3, "bomb"], [60.9, "bomb"], [62.6, "cida"], [63.6, "vend"], [65.5, "vend"]];
  const P_CAM = V(0.5, 1.64, 0.5);
  function posCam(t) {
    const p = P_CAM.clone();
    p.y -= 0.1 * Math.exp(-Math.max(0, t - T_TRANCO1) * 3) * (t > T_TRANCO1) * Math.min(1, (t - T_TRANCO1) * 12);
    p.y += 0.1 * naQueda(t);
    const chao = noChao(t, 39.2); p.y = lerp(p.y, 0.86, chao); p.x = lerp(p.x, 0.45, chao); p.z = lerp(p.z, 0.45, chao);
    const porta = janela(39.3, 40.1, 41.9, 42.7, t); p.lerp(V(0.12, 1.5, -0.42), porta);
    if (t > 42.7) p.lerp(V(0.42, 1.62, 0.38), smooth(42.0, 42.8, t));
    if (t > T_PORTA) p.z += 0.12 * smooth(T_PORTA, T_PORTA + 1, t);
    return p;
  }
  function dirCam(t, p) {
    let i = 0; while (i < OLHA.length - 2 && OLHA[i + 1][0] <= t) i++;
    const a = ALVO[OLHA[i][1]]().sub(p).normalize(); if (i === 0 && t < OLHA[1][0]) { const b = ALVO[OLHA[1][1]]().sub(p).normalize(); return a.lerp(b, inOutExpo(clamp(t / OLHA[1][0]))).normalize(); }
    const b = ALVO[OLHA[i + 1]?.[1] || OLHA[i][1]]().sub(p).normalize();
    const prev = i > 0 ? ALVO[OLHA[i - 1][1]]().sub(p).normalize() : a;
    const k = inOutExpo(clamp((t - OLHA[i][0]) / 0.32)); return prev.clone().lerp(a, k).normalize();
  }
  const tremor = (t) => 0.35 + 2.2 * tranco(t) + 1.4 * naQueda(t) + 0.6 * janela(7.45, 7.6, 12, 14, t) + 0.5 * janela(T_FREIO, T_FREIO + 0.1, 36, 38, t) + 0.8 * janela(39.4, 39.8, 41.8, 42.2, t);
  function poseCamera(t) {
    const p = posCam(t), eb = bocaDe("EU", t) * (0.4 + 0.6 * ((t > 10 && t < 14) || (t > 31 && t < 34.3) || t > 60.9 || (t > 39.4 && t < 42.1) ? 1 : 0)), s = tremor(t) + 1.2 * eb;
    const off = V(ruido(t, 0.7) * 0.02 + ruido(t + 9, 14) * 0.012 * s, ruido(t + 3, 0.6) * 0.02 + ruido(t + 5, 15) * 0.012 * s, ruido(t + 21, 0.5) * 0.015);
    const dir = dirCam(t, p).applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.45) * 0.05 + ruido(t + 11, 11) * 0.02 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.4) * 0.035 + ruido(t + 13, 10) * 0.018 * s);
    const roll = ruido(t + 7, 0.35) * 0.06 + ruido(t + 17, 9) * 0.035 * s + 0.25 * naQueda(t) * Math.sin(t * 3);
    const fov = 70 - 9 * eb - 6 * janela(57.0, 57.4, 60.6, 61, t);
    return { p: p.add(off), dir, fov, roll };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = 2 * Math.atan(Math.tan(cm.fov * D / 2) * 1.158) / D; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(66, W / H, 0.03, 200);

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
    mat.customProgramCacheKey = () => "toon|" + suja + "|" + (prev ? prev.toString() : "");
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
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.0008 }, uRes: { value: new THREE.Vector2(RW, RH) }, uMolhado: { value: 0 }, uAgua: { value: 0 }, uBranco: { value: 0 }, uPreto: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uMolhado,uAgua,uBranco,uPreto; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente olho-de-peixe (barril) como na referência; a câmera renderiza mais aberta para compensar o zoom do centro
        { vec2 q = (uv - .5) * vec2(0.5625, 1.) * 2.; float r2 = dot(q, q); q *= (1. + 0.12*r2) / (1. + 0.12*1.3164); uv = q / vec2(0.5625, 1.) * .5 + .5; }
        // lente molhada: gotas grandes escorrendo
        if(uMolhado>0.){ for(int i=0;i<9;i++){ float fi=float(i); vec2 c=vec2(fract(sin(fi*12.7)*437.5), fract(sin(fi*7.3)*91.1)*1.2 - uT*0.05*(1.+fract(fi*0.37))); c.y=fract(c.y);
            vec2 q=(uv-c)*vec2(1.,1.78); float r=length(q); float rr=0.03+0.03*fract(fi*0.61); float g=smoothstep(rr, rr*0.4, r);
            uv += q*(-1.6)*g*uMolhado; } }
        if(uAgua>0.){ uv += vec2(sin(uv.y*22.+uT*3.), cos(uv.x*18.+uT*2.6))*0.004*uAgua; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        { vec2 px = 1./uRes; vec3 m = texture2D(tDiffuse, uv).rgb;   // nitidez (unsharp) para o quadro não parecer embaçado
          vec3 v = (texture2D(tDiffuse, uv+vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv-vec2(px.x,0.)).rgb + texture2D(tDiffuse, uv+vec2(0.,px.y)).rgb + texture2D(tDiffuse, uv-vec2(0.,px.y)).rgb)*0.25;
          c += (m - v) * 0.85; c = max(c, 0.); }
        c = mix(c, c*vec3(0.45,0.95,1.0)+vec3(0.0,0.06,0.07), uAgua);
        // gradação da referência: quente, um pouco dessaturada, contraste baixo, pretos levantados (marrom), vinheta, grão
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 0.9);
        c = c*vec3(1.05, 0.985, 0.88) + vec3(0.035, 0.022, 0.012)*(1.-l);
        c = mix(c, smoothstep(0.0, 1.0, c), 0.12);
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.82,.2,length(q)), .38 + .3*uAgua);
        
        c = mix(c, vec3(0.97,1.,1.), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================

  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const chave = (L, t) => { let i = 0; while (i < L.length - 2 && L[i + 1][0] <= t) i++; const [t0, a] = L[i], [t1, b] = L[i + 1]; const u = clamp((t - t0) / (t1 - t0)); return lerp(a, b, u * u * (3 - 2 * u)); };
  const viraPara = (de, para) => Math.atan2(para.x - de.x, para.z - de.z);   // rotation.y para o boneco (que olha +z) encarar um ponto
  const andaEntre = (pts, t) => { let i = 0; while (i < pts.length - 2 && pts[i + 1][0] <= t) i++; const [t0, x0, z0] = pts[i], [t1, x1, z1] = pts[i + 1]; const k = clamp((t - t0) / (t1 - t0)); return { x: lerp(x0, x1, k), z: lerp(z0, z1, k), anda: t > t0 && t < t1 && (x0 !== x1 || z0 !== z1), dir: Math.atan2(x1 - x0, z1 - z0) }; };

  // ---------- poses de todo mundo ----------
  const SEM = { cida: 1.3, vend: 2.9, juve: 4.1, mrb: 5.7, bomb: 7.3 };
  const LEVANTA = { cida: 43.6, vend: 47.0, juve: 41.3, mrb: 45.5 };
  function posePessoas(t, camPos) {
    const fala = falaAtual(t), alvoFala = fala && fala !== "EU" ? cabeca(ELENCO[fala]) : camPos;
    for (const [nome, P] of Object.entries({ cida, vend, juve, mrb, bomb })) {
      const sem = SEM[nome], L = LUGAR[nome], quem = Object.keys(ELENCO).find((k) => ELENCO[k] === P);
      const boca = bocaDe(quem, t), falandoAgora = boca > 0.02 || (fala === quem);
      let p = ociosa(t, sem);
      // tranco: cambaleia
      const tr = tranco(t); if (tr > 0.01) p = somaPose(p, { torso: [0.2 * tr * Math.sin(t * 17 + sem), 0, 0.25 * tr * Math.sin(t * 13 + sem)], alt: -0.05 * tr, joeD: 0.3 * tr, joeE: 0.3 * tr, quadD: [-0.15 * tr, 0, 0], quadE: [-0.15 * tr, 0, 0] });
      // susto geral depois do primeiro tranco
      const medo = janela(7.5, 7.8, 13, 15, t) + janela(30.2, 30.4, 33.7, 34, t);
      // falas e gestos
      if (falandoAgora && quem !== "EU") p = misturaPose(p, falando(t, sem, nome === "vend" ? 1 : 1), smooth(0, 0.25, boca + 0.2));
      if (nome === "mrb") {
        p = misturaPose(p, flexiona(t), janela(0.2, 0.7, 3.9, 4.6, t) + janela(47.6, 48.2, 50.8, 51.4, t));
        const pula = janela(20.6, 20.9, 23.0, 23.4, t); if (pula > 0) { const ph = Math.max(0, Math.sin(t * 9)); p = misturaPose(p, { alt: -0.18 + 0.32 * ph, quadD: [-0.9 * (1 - ph), 0, 0.15], quadE: [-0.9 * (1 - ph), 0, -0.15], joeD: 1.4 * (1 - ph), joeE: 1.4 * (1 - ph), ombD: [-2.8 * ph, 0, 0.3], ombE: [-2.8 * ph, 0, -0.3], cotD: -0.2, cotE: -0.2, torso: [0.3 * (1 - ph), 0, 0] }, pula); }
      }
      if (nome === "juve") {
        const aponta = janela(15.4, 15.8, 17.6, 18.0, t) + janela(52.6, 53.0, 54.4, 54.8, t);
        if (aponta > 0) p = misturaPose(p, { ombD: [-2.85, 0.1, 0.15], cotD: -0.15, cab: [-0.45, 0, 0] }, aponta);
        const pare = janela(42.0, 42.3, 44.0, 44.4, t); if (pare > 0) p = misturaPose(p, { ombD: [-1.5, 0, 0.5], ombE: [-1.5, 0, -0.5], cotD: -1.4, cotE: -1.4, cab: [0, 0.3 * Math.sin(t * 9), 0] }, pare);
        const faceMao = janela(55.3, 55.6, 56.5, 56.9, t); if (faceMao > 0) p = misturaPose(p, { ombD: [-2.2, 0.4, 0.6], cotD: -2.4, cab: [0.35, 0, 0] }, faceMao);
        const nao = janela(23.4, 23.7, 26.5, 27, t); if (nao > 0) p = misturaPose(p, { ombD: [-1.4, 0, 0.3], cotD: -1.9 + 0.25 * Math.sin(t * 14), cab: [0, 0.35 * Math.sin(t * 7), 0] }, nao);
      }
      if (nome === "vend") { const grita = janela(27.9, 28.1, 31.0, 31.4, t) + janela(63.0, 63.4, 66, 67, t); if (grita > 0) p = misturaPose(p, { ombD: [-2.7 + 0.25 * Math.sin(t * 6), 0, 0.2], cotD: -0.3, cab: [-0.2, 0, 0.08 * Math.sin(t * 5)] }, grita); }
      if (nome === "cida") { const aperta = janela(43.9, 44.3, 45.1, 45.5, t); if (aperta > 0) { p = misturaPose(p, { ombD: [-1.45, -0.6, 0.15], cotD: -0.15, torso: [0.15, -0.5, 0], cab: [0.1, -0.4, 0] }, aperta); } }
      if (medo > 0 && !falandoAgora) p = misturaPose(p, panico(t, sem), clamp(medo) * 0.8);
      // queda livre: todo mundo flutua; freio: todo mundo no chão
      const q = naQueda(t); if (q > 0) p = misturaPose(p, flutua(t, sem), q);
      if (nome !== "bomb") { const c = noChao(t, LEVANTA[nome]); if (c > 0) { let s = sentado(t, sem); if (falandoAgora) s = somaPose(s, { ombD: [-1.8, 0, -0.2], cotD: -0.9 + 0.3 * Math.sin(t * 7), cab: [-0.1, 0, 0.05 * Math.sin(t * 5)] }); p = misturaPose(p, s, c); } }
      // expressão
      p.boca = boca; p.pisca = pisca(t, sem);
      p.espanto = Math.max(p.espanto || 0, 0.9 * medo, q, nome === "mrb" && t > 47.6 && t < 51 ? 0.8 : 0, quem === "JUVENAL" ? 0 : 0.5 * tr);
      if (quem === "JUVENAL") p.espanto = Math.min(p.espanto, 0.35);
      p.riso = (nome === "vend" && t > 27.9 && t < 31.4 ? 0.7 : 0) + (nome === "juve" && t > 34.3 && t < 39.6 ? 0.8 : 0) + (nome === "mrb" && t < 4.5 ? 0.7 : 0) + (nome === "cida" && t > 61 ? 0.6 : 0) + (nome === "bomb" ? 0.15 : 0);
      if (nome === "bomb") { p = somaPose(p, { ombD: [-0.3, 0, 0.2], cotD: -0.6 }); }
      P.pose(p);
      // posição e rotação: de frente para a porta; vira para quem fala (ou para a câmera quando é ele que fala)
      const r = P.raiz; r.position.set(L.x + 0.01 * Math.sin(t * 0.7 + sem), L.y, L.z);
      { const abre = smooth(T_PORTA - 0.3, T_PORTA + 0.8, t); if (nome === "juve") r.position.add(V(0.2, 0, 0.22).multiplyScalar(abre)); if (nome === "mrb") r.position.add(V(-0.12, 0, 0.18).multiplyScalar(abre)); }
      if (nome === "bomb") { r.visible = t > T_PORTA - 0.2; r.position.z = lerp(L.z - 0.6, L.z, smooth(T_PORTA, T_PORTA + 1.2, t)); r.rotation.y = viraPara(r.position, camPos); }
      else {
        const alvo = falandoAgora ? camPos : alvoFala; const ry = viraPara(r.position, alvo);
        const peso = falandoAgora ? 0.95 : fala ? 0.6 : 0.15; let base = Math.PI; if (t > T_PORTA + 0.5) base = viraPara(r.position, cabeca(bomb));
        let d = ry - base; d = Math.atan2(Math.sin(d), Math.cos(d)); r.rotation.y = base + d * peso;
      }
      P.olhar(falandoAgora ? camPos : alvoFala, 1);
    }
    // suor do maromba
    suor.forEach((g, i) => { const k = ((t * 0.5 + i * 0.27) % 1); g.visible = t > 44; g.position.set((i % 2 ? 1 : -1) * (0.04 + 0.02 * i), 0.22 - 0.12 * k, 0.07); });
    // objetos voam na queda livre
    const q = naQueda(t); picole.rotation.z = 2.5 * q * Math.sin(t * 4); balde.rotation.z = 1.2 * q * Math.sin(t * 3); caixaFer.position.y = 0.12 * q;
  }

  function quadro(t) {
    uTempo.value = t;
    { const c0 = poseCamera(t); aplicaCamera(c0, camera); posePessoas(t, camera.position); }
    const cm = poseCamera(t); aplicaCamera(cm, camera); aplicaCamera(poseCamera(Math.max(0, t - 1 / 120)), camAnt);
    posePessoas(t, camera.position);
    // painel
    desenhaVisor(andarDe(t), t > 1.6 && t < T_FREIO);
    const sinoOn = t > 44.4 && t < 46.5 && Math.floor(t * 6) % 2 === 0; sino.material.emissiveIntensity = sinoOn ? 2.5 : 0;
    // porta: abre no fim (o bombeiro força com o pé de cabra); fresta de faíscas no freio
    const ab = smooth(T_PORTA, T_PORTA + 0.9, t); folhas.forEach((f, i) => { f.position.x = (i ? 1 : -1) * (PORTA_W / 4 + ab * (PORTA_W / 2 - 0.04)); });
    saguao.visible = ab > 0; fora.visible = !saguao.visible;
    // luzes: pisca no tranco, apaga na queda, emergência vermelha depois do freio, dia do saguão no fim
    const pisc = (a, b) => (t > a && t < b) ? (n1(t * 31) > 0.1 ? 1 : 0.15) : 1;
    let li = pisc(7.45, 8.9) * pisc(29.9, T_FREIO + 0.6);
    if (t > T_FREIO + 0.6) li = 0.06 + 0.05 * (n1(t * 9) > 0.6);
    if (t > T_PORTA) li = lerp(li, 0.5, smooth(T_PORTA, T_PORTA + 1, t));
    luzTeto.intensity = 26 * li; luzPreenche.intensity = 2.2 * Math.max(li, 0.2); matLuz.emissiveIntensity = 2.2 * li;
    luzEmerg.intensity = t > T_FREIO + 0.5 ? (2.6 + 0.8 * Math.sin(t * 2.2)) * (1 - 0.6 * smooth(T_PORTA, T_PORTA + 1, t)) : 0;
    hemi.intensity = lerp(0.55 * Math.max(li, 0.35), 0.9, smooth(T_PORTA, T_PORTA + 1, t));
    luzSaguao.intensity = 3.2 * ab;
    // faíscas do freio
    const fs = janela(T_FREIO - 0.05, T_FREIO, T_FREIO + 0.9, T_FREIO + 1.6, t); faiscas.visible = fs > 0; luzFaisca.intensity = fs * (3 + 3 * n1(t * 40));
    if (fs > 0) { const mt = new THREE.Matrix4(), qq = new THREE.Quaternion(); camera.getWorldQuaternion(qq);
      dadosF.forEach((d, i) => { const k = ((t - T_FREIO) * 2.2 + d.f) % 1; const pp = V(d.x * 0.9, 0.05 + k * d.v * 0.25 - k * k * 0.6, -CD / 2 + 0.02 + k * 0.55 * (0.6 + d.a * 0.3)); const s = fs * (1 - k); mt.compose(pp, qq, V(s, s * (1.5 + d.v * 0.3), s)); faiscas.setMatrixAt(i, mt); });
      faiscas.instanceMatrix.needsUpdate = true; }
    renderer.toneMappingExposure = 1.1;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.0022); }
    final.uniforms.uT.value = t;
    final.uniforms.uBranco.value = 0.5 * janela(T_FREIO - 0.02, T_FREIO + 0.02, T_FREIO + 0.08, T_FREIO + 0.25, t);
    final.uniforms.uPreto.value = smooth(DUR - 0.45, DUR - 0.05, t);
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far; renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
