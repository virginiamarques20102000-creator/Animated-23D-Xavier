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
