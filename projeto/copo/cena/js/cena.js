// Copo — formiga POV sendo bebida. 60 s, 9:16, desenhado em 1440x2560. Unidade = milímetro.
// Contrato: criarCena(canvas, tempo) -> { quadro(t) } ; cada quadro é determinístico (nada depende do relógio).
// Gerado por: cat src/a_mundo.js src/b_formigas.js src/c_camera.js src/d_quadro.js > cena.js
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
const texBrilho = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.45)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const RUIDO_GLSL = `
  float hash3(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm3(vec3 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*noise3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s/.97; }`;

// ---------- medidas (mm) ----------
const R_EXT = 38, R_INT = 35.5, ALT = 110, FUNDO = 6, NIVEL0 = 80;   // copo
const HM = V(0, 250, 345);                                             // boca do Tio (centro dos lábios)
const HINGE = V(0, 18, 80);                                            // dobradiça da mandíbula (referencial da cabeça)
const P_POUSO = V(-34, 0, 150);                                        // onde a formiga cai depois da tosse
const G_MESA2 = V(96, 0, 104);                                         // onde o copo volta para a mesa

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur, PR = window.devicePixelRatio || 1, W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(PR); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.localClippingEnabled = true;

  const scene = new THREE.Scene(); scene.background = new THREE.Color("#f3e6cf");
  const camera = new THREE.PerspectiveCamera(80, W / H, 0.08, 9000); scene.add(camera);
  const std = (cor, rug = 0.6, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: metal, ...extra });
  const sombras = (o, cast = true, rec = true) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = rec; } }); return o; };
  const M = {};

  // ---------- cozinha colorida (ambiente para reflexos) ----------
  function salaCores(g, emis = 1) {
    const add = (geo, cor, pos, rot = [0, 0, 0], e = 0) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(e ? e * emis : 1), side: THREE.BackSide })); m.position.set(...pos); m.rotation.set(...rot); g.add(m); return m; };
    add(new THREE.BoxGeometry(3200, 2400, 3000), "#a8e0c8", [0, 900, 0]);
    const f = (geo, cor, pos, e) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(e || 1), side: THREE.DoubleSide })); m.position.set(...pos); g.add(m); return m; };
    f(new THREE.PlaneGeometry(900, 800), "#fff6e0", [-200, 1100, -1490], 3.2);                 // janela (luz forte)
    f(new THREE.PlaneGeometry(400, 1600).rotateY(Math.PI / 2), "#ff7a4a", [1590, 400, 300]);   // geladeira laranja
    f(new THREE.PlaneGeometry(3000, 900), "#ffd34a", [0, 300, 1490]);                           // parede amarela
    f(new THREE.PlaneGeometry(3000, 2900).rotateX(Math.PI / 2), "#ffffff", [0, 2090, 0], 1.6); // teto claro
    f(new THREE.PlaneGeometry(3000, 2900).rotateX(-Math.PI / 2), "#b8743a", [0, -290, 0]);     // chão
  }
  const envCena = new THREE.Scene(); salaCores(envCena);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(envCena, 0, 1, 5000).texture;
  scene.environmentIntensity = 0.75;

  // luzes: sol entrando pela janela, preenchimento quente, luminária
  const hemi = new THREE.HemisphereLight("#fff1dd", "#c07a46", 0.38); scene.add(hemi);
  const DIR_SOL = V(-0.25, 0.72, -0.64).normalize();
  const sol = new THREE.DirectionalLight("#fff0d8", 3.6); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0003; sol.shadow.normalBias = 0.03;
  scene.add(sol); scene.add(sol.target);
  function solEm(c, raio) {
    sol.position.copy(c).addScaledVector(DIR_SOL, 1500); sol.target.position.copy(c);
    const s = sol.shadow.camera; s.left = -raio; s.right = raio; s.top = raio; s.bottom = -raio; s.near = 10; s.far = 3200; s.updateProjectionMatrix();
  }
  const luzBoca = new THREE.PointLight("#ff9a7a", 0, 160, 1.6); scene.add(luzBoca);

  // ---------- texturas por canvas ----------
  function texToalha() {
    // toalha de plástico azul-claro com limões e folhinhas (repetição de 120 mm)
    return canvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#bfe8ff"; c.fillRect(0, 0, w, h);
      c.fillStyle = "#a6dcff"; for (let i = 0; i < 8; i++) c.fillRect(i * 64 + 28, 0, 8, h);
      const r = rng(4);
      const limao = (x, y, a, s) => { c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s);
        c.fillStyle = "#3fae4a"; c.beginPath(); c.ellipse(26, -22, 22, 9, -0.6, 0, Math.PI * 2); c.fill();
        c.fillStyle = "#ffd21f"; c.beginPath(); c.ellipse(0, 0, 40, 28, 0, 0, Math.PI * 2); c.fill();
        c.beginPath(); c.ellipse(-40, 0, 9, 7, 0, 0, Math.PI * 2); c.fill(); c.beginPath(); c.ellipse(40, 0, 8, 6, 0, 0, Math.PI * 2); c.fill();
        c.fillStyle = "rgba(255,255,255,0.55)"; c.beginPath(); c.ellipse(-12, -10, 12, 6, -0.4, 0, Math.PI * 2); c.fill(); c.restore(); };
      for (const [x, y] of [[100, 110], [360, 130], [230, 300], [470, 380], [90, 420], [380, 0], [380, 512], [0, 260], [512, 260]]) limao(x, y, r() * 3, 0.85 + r() * 0.3);
      c.fillStyle = "#ff5f7e"; for (let i = 0; i < 26; i++) { const x = r() * w, y = r() * h; for (let k = 0; k < 5; k++) { c.beginPath(); c.arc(x + 7 * Math.cos(k * 1.256), y + 7 * Math.sin(k * 1.256), 5, 0, 7); c.fill(); } c.fillStyle = "#fff4b0"; c.beginPath(); c.arc(x, y, 3.5, 0, 7); c.fill(); c.fillStyle = "#ff5f7e"; }
    });
  }
  const tToalha = texToalha(); tToalha.wrapS = tToalha.wrapT = THREE.RepeatWrapping; tToalha.repeat.set(3000 / 120, 3000 / 120);
  const tToalhaN = (() => { const n = 256, d = new Uint8Array(n * n * 4), r = rng(9); const h = new Float32Array(n * n); for (let i = 0; i < n * n; i++) h[i] = r();
    for (let p = 0; p < 2; p++) for (let i = 0; i < n * n; i++) h[i] = (h[i] + h[(i + 1) % (n * n)] + h[(i + n) % (n * n)]) / 3;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x; const gx = h[y * n + (x + 1) % n] - h[i], gy = h[((y + 1) % n) * n + x] - h[i]; const v = V(-gx * 3, -gy * 3, 1).normalize(); d[i * 4] = (v.x * 0.5 + 0.5) * 255; d[i * 4 + 1] = (v.y * 0.5 + 0.5) * 255; d[i * 4 + 2] = (v.z * 0.5 + 0.5) * 255; d[i * 4 + 3] = 255; }
    const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3000 / 6, 3000 / 6); t.needsUpdate = true; return t; })();
  const texOnda = (() => {
    const n = 256, d = new Uint8Array(n * n * 4), r = rng(3), h = new Float32Array(n * n);
    for (let k = 0; k < 40; k++) { const cx = r() * n, cy = r() * n, rr = 8 + r() * 30, a = r() - 0.5; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let dx = Math.abs(x - cx), dy = Math.abs(y - cy); dx = Math.min(dx, n - dx); dy = Math.min(dy, n - dy); h[y * n + x] += a * Math.exp(-(dx * dx + dy * dy) / (rr * rr)); } }
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const gx = h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n], gy = h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]; const v = V(-gx * 6, -gy * 6, 1).normalize(); const i = (y * n + x) * 4; d[i] = (v.x * 0.5 + 0.5) * 255; d[i + 1] = (v.y * 0.5 + 0.5) * 255; d[i + 2] = (v.z * 0.5 + 0.5) * 255; d[i + 3] = 255; }
    const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t;
  })();

  // ---------- mesa e cozinha ----------
  const mesa = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000).rotateX(-Math.PI / 2), new THREE.MeshPhysicalMaterial({ map: tToalha, normalMap: tToalhaN, normalScale: new THREE.Vector2(0.25, 0.25), roughness: 0.32, clearcoat: 0.5, clearcoatRoughness: 0.2 }));
  mesa.position.set(0, 0, -1500 + 300); mesa.receiveShadow = true; scene.add(mesa);       // vai de z=-2700 até z=+300
  const borda = new THREE.Mesh(new THREE.BoxGeometry(3000, 30, 30), std("#e0a060", 0.5)); borda.position.set(0, -15, 300); scene.add(borda);
  const cozinha = new THREE.Group(); scene.add(cozinha);
  {
    const parede = (w, h, cor, pos, ry = 0, extra = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), std(cor, 0.85, 0, extra)); m.position.set(...pos); m.rotation.y = ry; cozinha.add(m); return m; };
    const azulejo = canvasTex(256, 256, (c, w) => { c.fillStyle = "#e9fbf2"; c.fillRect(0, 0, w, w); c.fillStyle = "#7fd6b4"; for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) if ((x + y) % 2 === 0) c.fillRect(x * 64 + 3, y * 64 + 3, 58, 58); c.strokeStyle = "#ffffff"; c.lineWidth = 6; for (let i = 0; i <= 4; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64, w); c.stroke(); c.beginPath(); c.moveTo(0, i * 64); c.lineTo(w, i * 64); c.stroke(); } });
    azulejo.wrapS = azulejo.wrapT = THREE.RepeatWrapping; azulejo.repeat.set(24, 10);
    parede(3400, 2600, "#ffffff", [0, 900, 1500], Math.PI, { map: azulejo });               // atrás do Tio
    parede(3400, 2600, "#ffd84d", [0, 900, -2600]);                                          // parede da janela
    parede(4200, 2600, "#ff9b6b", [-1700, 900, -550], Math.PI / 2);
    parede(4200, 2600, "#8fd3ff", [1700, 900, -550], -Math.PI / 2);
    { const teto = new THREE.Mesh(new THREE.PlaneGeometry(3400, 4200).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#efe6d6" })); teto.position.set(0, 2200, -550); cozinha.add(teto);
      const chao = new THREE.Mesh(new THREE.PlaneGeometry(3400, 4200).rotateX(-Math.PI / 2), std("#c98a4e", 0.8)); chao.position.set(0, -760, -550); cozinha.add(chao);
      const lum = new THREE.Mesh(new THREE.SphereGeometry(160, 32, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff3d6").multiplyScalar(2.2) })); lum.position.set(0, 1900, -100); cozinha.add(lum); }
    const janela = new THREE.Mesh(new THREE.PlaneGeometry(1300, 900), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff7e6").multiplyScalar(2.4) })); janela.position.set(-150, 900, -2590); cozinha.add(janela);
    for (const s of [-1, 1]) { const cort = new THREE.Mesh(new THREE.PlaneGeometry(380, 1100), std("#ff4f6d", 0.9)); cort.position.set(-150 + s * 760, 850, -2580); cozinha.add(cort); }
    const geladeira = new THREE.Mesh(new RoundedBoxGeometry(700, 1700, 700, 4, 60), std("#ff6a3d", 0.35)); geladeira.position.set(1250, 550, 800); cozinha.add(geladeira);
    const armario = new THREE.Mesh(new RoundedBoxGeometry(1400, 500, 400, 3, 30), std("#3fbf8f", 0.5)); armario.position.set(-700, 1150, 1280); cozinha.add(armario);
    // coisas na mesa: fruteira, açucareiro, garrafa térmica, prato de pão de queijo
    const fr = new THREE.Group(); fr.position.set(-300, 0, -60); cozinha.add(fr);
    const tigela = new THREE.Mesh(new THREE.SphereGeometry(120, 40, 20, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std("#ffffff", 0.25, 0, { side: THREE.DoubleSide })); tigela.position.y = 110; fr.add(tigela);
    const r = rng(8); for (let i = 0; i < 7; i++) { const a = i * 0.9 + r(); const lar = new THREE.Mesh(new THREE.SphereGeometry(36 + r() * 6, 32, 20), std(i % 3 === 2 ? "#9cd43a" : "#ff8a1c", 0.55)); lar.position.set(Math.cos(a) * 55, 120 + r() * 30, Math.sin(a) * 55); fr.add(lar); }
    const banana = new THREE.Mesh(new THREE.TorusGeometry(90, 16, 12, 30, 1.6), std("#ffd83a", 0.5)); banana.position.set(-20, 175, 0); banana.rotation.set(0.4, 0.3, 2.2); fr.add(banana);
    const acucar = new THREE.Mesh(new THREE.CylinderGeometry(55, 60, 110, 40), std("#e8304a", 0.3)); acucar.position.set(260, 55, -240); cozinha.add(acucar);
    const tampa = new THREE.Mesh(new THREE.SphereGeometry(56, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), std("#ffffff", 0.3)); tampa.position.set(260, 110, -240); cozinha.add(tampa);
    const garrafa = new THREE.Mesh(new THREE.CylinderGeometry(55, 55, 300, 40), std("#2f6fd6", 0.35, 0.2)); garrafa.position.set(330, 150, 260); cozinha.add(garrafa);
    const bico = new THREE.Mesh(new THREE.CylinderGeometry(30, 50, 60, 30), std("#1d1d22", 0.4)); bico.position.set(330, 330, 260); cozinha.add(bico);
    const prato = new THREE.Mesh(new THREE.CylinderGeometry(130, 110, 12, 48), std("#fff4dd", 0.3)); prato.position.set(-240, 6, -330); cozinha.add(prato);
    for (let i = 0; i < 6; i++) { const a = i * 1.05 + r(); const p = new THREE.Mesh(new THREE.SphereGeometry(28, 24, 16), std("#f2b54a", 0.7)); p.scale.y = 0.8; p.position.set(-240 + Math.cos(a) * 55 * (i ? 1 : 0), 32, -330 + Math.sin(a) * 55 * (i ? 1 : 0)); cozinha.add(p); }
    // enfeites: relógio, quadro, prateleiras com potes, vaso de planta, azulejos coloridos
    const relogio = new THREE.Mesh(new THREE.CylinderGeometry(170, 170, 30, 48).rotateZ(Math.PI / 2), std("#ffffff", 0.4)); relogio.position.set(1680, 1150, -300); cozinha.add(relogio);
    const aro = new THREE.Mesh(new THREE.TorusGeometry(172, 22, 12, 48).rotateY(Math.PI / 2), std("#ff3d6e", 0.4)); aro.position.copy(relogio.position); cozinha.add(aro);
    for (const [L, a] of [[120, 0.6], [80, 2.2]]) { const pt = new THREE.Mesh(new THREE.BoxGeometry(12, L, 14).translate(0, L / 2, 0), std("#1d1d22", 0.5)); pt.position.set(1660, 1150, -300); pt.rotation.x = a; cozinha.add(pt); }
    const quadro = new THREE.Mesh(new THREE.PlaneGeometry(520, 380), std("#ffffff", 0.6, 0, { map: canvasTex(256, 190, (c, w, h) => { c.fillStyle = "#ffe066"; c.fillRect(0, 0, w, h); c.fillStyle = "#ff6b6b"; c.beginPath(); c.arc(80, 80, 50, 0, 7); c.fill(); c.fillStyle = "#3dbfa0"; c.fillRect(0, 130, w, 60); c.fillStyle = "#4d7cff"; c.beginPath(); c.moveTo(130, 130); c.lineTo(190, 50); c.lineTo(250, 130); c.fill(); c.strokeStyle = "#5a3a1a"; c.lineWidth = 14; c.strokeRect(0, 0, w, h); }) }));
    quadro.position.set(-1690, 1150, -900); quadro.rotation.y = Math.PI / 2; cozinha.add(quadro);
    const cores = ["#ff5f7e", "#ffd23a", "#3fbf8f", "#4d7cff", "#ff8a1c", "#b06bff"];
    for (const [x, z, ry] of [[-1600, 300, Math.PI / 2], [-1600, -500, Math.PI / 2], [1600, 400, -Math.PI / 2]]) {
      const prat = new THREE.Mesh(new THREE.BoxGeometry(600, 26, 180), std("#c98a4e", 0.6)); prat.position.set(x, 820, z); prat.rotation.y = ry; cozinha.add(prat);
      for (let i = 0; i < 5; i++) { const pote = new THREE.Mesh(new THREE.CylinderGeometry(48, 48, 120 + (i % 2) * 50, 24), std(cores[(i + Math.abs(z)) % 6 | 0], 0.3)); const off = (i - 2) * 115; pote.position.set(x + (ry > 0 ? 40 : -40), 900 + (i % 2) * 25, z + off); cozinha.add(pote); }
    }
    const vaso = new THREE.Mesh(new THREE.CylinderGeometry(110, 80, 200, 32), std("#ff6a3d", 0.5)); vaso.position.set(-520, 100, 420); cozinha.add(vaso);
    for (let i = 0; i < 9; i++) { const fol = new THREE.Mesh(new THREE.SphereGeometry(90, 20, 12), std("#3fae4a", 0.6)); fol.scale.set(0.45, 1.5, 0.18); fol.position.set(-520 + 70 * Math.cos(i * 0.7), 300 + 40 * Math.sin(i), 420 + 70 * Math.sin(i * 0.7)); fol.rotation.set(0.5 * Math.cos(i * 0.7), i * 0.7, 0.5 * Math.sin(i * 0.7)); cozinha.add(fol); }
    sombras(cozinha, true, true);
  }

  // ---------- copo ----------
  const copo = new THREE.Group(); scene.add(copo);
  {
    const prof = [];
    prof.push(V(0, 0, 0), V(R_EXT - 2, 0, 0), V(R_EXT - 0.5, 0.6, 0), V(R_EXT, 2.5, 0));
    for (let i = 1; i <= 8; i++) prof.push(V(R_EXT - 0.15 * Math.sin(i / 8 * Math.PI), 2.5 + (ALT - 4) * i / 8, 0));
    for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI; prof.push(V((R_EXT + R_INT) / 2 + Math.cos(a) * (R_EXT - R_INT) / 2, ALT - 1.25 + Math.sin(a) * 1.25, 0)); }
    prof.push(V(R_INT, ALT - 3, 0), V(R_INT, FUNDO + 2, 0), V(R_INT - 1.5, FUNDO, 0), V(0, FUNDO + 0.6, 0));
    const geo = new THREE.LatheGeometry(prof.map((p) => new THREE.Vector2(p.x, p.y)), 128);
    const vidro = new THREE.MeshPhysicalMaterial({ color: "#f4fbff", roughness: 0.03, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 1.6, specularIntensity: 1 });
    vidro.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <dithering_fragment>", "#include <dithering_fragment>\n float frV = pow(1.0 - abs(dot(normalize(vViewPosition), normal)), 2.5); gl_FragColor.a = clamp(0.03 + 0.5 * frV, 0., 1.); gl_FragColor.rgb *= 0.92 + 0.25 * frV;"); };
    const m = new THREE.Mesh(geo, vidro); m.renderOrder = 3; copo.add(m); copo.userData.vidro = m;
    const somb = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); somb.castShadow = true; copo.add(somb);
  }
  // líquido: corpo (cilindro cortado pelo plano da superfície, horizontal no mundo) + tampa (superfície com ondinhas)
  const planoLiq = new THREE.Plane(V(0, -1, 0), NIVEL0);
  const liqMat = new THREE.MeshPhysicalMaterial({ color: "#ff9a2e", roughness: 0.08, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false, emissive: "#b04400", emissiveIntensity: 0.22, clippingPlanes: [planoLiq] });
  const liqCorpo = new THREE.Mesh(new THREE.CylinderGeometry(R_INT - 0.12, R_INT - 0.12, ALT - FUNDO - 0.5, 128, 1, false).translate(0, (ALT + FUNDO + 0.5) / 2, 0), liqMat); liqCorpo.renderOrder = 1; copo.add(liqCorpo);
  const uInvCopo = { value: new THREE.Matrix4() };
  const tampaMat = new THREE.MeshPhysicalMaterial({ color: "#ffa640", roughness: 0.04, transparent: true, opacity: 0.72, side: THREE.DoubleSide, depthWrite: false, emissive: "#c85000", emissiveIntensity: 0.18, normalMap: texOnda, normalScale: new THREE.Vector2(0.5, 0.5), clearcoat: 1, clearcoatRoughness: 0.03 });
  tampaMat.onBeforeCompile = (s) => {
    s.uniforms.uInvCopo = uInvCopo;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n varying vec3 vMundoL;").replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\n vMundoL = (modelMatrix * vec4(transformed, 1.0)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n varying vec3 vMundoL; uniform mat4 uInvCopo;").replace("void main() {", "void main() {\n vec3 lc = (uInvCopo * vec4(vMundoL, 1.0)).xyz; if (length(lc.xz) > " + (R_INT - 0.1).toFixed(2) + " || lc.y < " + FUNDO.toFixed(1) + " || lc.y > " + (ALT - 0.3).toFixed(1) + ") discard;");
  };
  const tampa = new THREE.Mesh(new THREE.CircleGeometry(150, 96).rotateX(-Math.PI / 2), tampaMat); tampa.renderOrder = 2; scene.add(tampa);
  // bolhas subindo e grudadas no vidro
  const bolhaMat = new THREE.MeshPhysicalMaterial({ color: "#fff2d6", roughness: 0.02, transparent: true, opacity: 0.55, clearcoat: 1, envMapIntensity: 2.0, emissive: "#ffb060", emissiveIntensity: 0.25, clippingPlanes: [planoLiq], depthWrite: false });
  const N_BOLHA = 170, bolhas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), bolhaMat, N_BOLHA); bolhas.renderOrder = 2; copo.add(bolhas);
  const dadosBolha = (() => { const r = rng(21); return Array.from({ length: N_BOLHA }, (_, i) => { const parede = i < 60; const a = r() * 6.283, rr = parede ? R_INT - 0.6 : Math.sqrt(r()) * (R_INT - 4);
    return { x: Math.cos(a) * rr, z: Math.sin(a) * rr, v: parede ? 0 : 6 + r() * 16, f: r(), s: parede ? 0.3 + r() * 0.9 : 0.25 + r() * 0.7, y0: FUNDO + 2 + r() * (NIVEL0 - FUNDO - 6), parede }; }); })();
  // gotinhas de condensação por fora
  const gotaMat = new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.0, transparent: true, opacity: 0.32, clearcoat: 1, envMapIntensity: 2.2, depthWrite: false });
  const N_GOTA = 1300, gotas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 14, 7, 0, Math.PI * 2, 0, Math.PI / 2), gotaMat, N_GOTA); gotas.renderOrder = 4; copo.add(gotas);
  { const r = rng(31), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(); for (let i = 0; i < N_GOTA; i++) { const a = r() * 6.283, y = 3 + r() * (NIVEL0 + 4); let s = 0.25 + 2.2 * Math.pow(r(), 3.2); const x = Math.cos(a) * (R_EXT - 0.15), z = Math.sin(a) * (R_EXT - 0.15); if (Math.abs(x) < 5 && z < 0) s = Math.min(s, 0.45);
    q.setFromUnitVectors(V(0, 1, 0), V(Math.cos(a), 0, Math.sin(a))); m4.compose(V(x, y, z), q, V(s, s * 0.55, s * 1.15)); gotas.setMatrixAt(i, m4); } }
  // cubos de gelo
  const geloMat = new THREE.MeshPhysicalMaterial({ color: "#eef8ff", roughness: 0.14, transparent: true, opacity: 0.62, clearcoat: 1, clearcoatRoughness: 0.08, normalMap: texOnda, normalScale: new THREE.Vector2(0.35, 0.35), emissive: "#cfe8ff", emissiveIntensity: 0.08, envMapIntensity: 1.5, depthWrite: false });
  const gelos = [0, 1, 2].map((i) => { const g = new THREE.Mesh(new RoundedBoxGeometry(22, 20, 22, 4, 3.5), geloMat); g.renderOrder = 2 + i * 0.01; g.castShadow = true; scene.add(g); return g; });
  // respingos
  const respMat = new THREE.MeshPhysicalMaterial({ color: "#ffa640", roughness: 0.03, transparent: true, opacity: 0.8, clearcoat: 1, emissive: "#c85000", emissiveIntensity: 0.25, depthWrite: false });
  const N_RESP = 90, resp = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), respMat, N_RESP); resp.renderOrder = 5; scene.add(resp);
  const dadosResp = (() => { const r = rng(41); return Array.from({ length: N_RESP }, () => ({ a: r() * 6.283, v: 6 + r() * 30, vy: 10 + r() * 55, s: 0.2 + Math.pow(r(), 2) * 1.2, d: r() })); })();

  // ---------- o Tio ----------
  const tio = new THREE.Group(); scene.add(tio);
  const cabeca = new THREE.Group(); tio.add(cabeca);
  const uJaw = { value: 0 };
  const pele = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.5, sheen: 0.35, sheenRoughness: 0.6, sheenColor: new THREE.Color("#ffb59a"), clearcoat: 0.08, clearcoatRoughness: 0.4, side: THREE.DoubleSide });
  const JAW_GLSL = `
    float wJ = smoothstep(1.2, -3.2, P.y) * smoothstep(122.0, 92.0, P.z);
    float aJ = -uJaw * wJ; float cJ = cos(aJ), sJ = sin(aJ);`;
  pele.onBeforeCompile = (s) => {
    s.uniforms.uJaw = uJaw;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n uniform float uJaw;")
      .replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\n { vec3 P = position; " + JAW_GLSL + " objectNormal = vec3(objectNormal.x, objectNormal.y * cJ - objectNormal.z * sJ, objectNormal.y * sJ + objectNormal.z * cJ); }")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\n { vec3 P = position; " + JAW_GLSL + " vec3 q = P - vec3(0., 18., 80.); q = vec3(q.x, q.y * cJ - q.z * sJ, q.y * sJ + q.z * cJ); transformed = q + vec3(0., 18., 80.); }");
  };
  const jawPonto = (p) => { const wJ = smooth(1.2, -3.2, p.y) * smooth(122, 92, p.z); const a = -uJaw.value * wJ, c = Math.cos(a), s = Math.sin(a); const q = p.clone().sub(HINGE); return V(q.x, q.y * c - q.z * s, q.y * s + q.z * c).add(HINGE); };
  const geoCab = await carregaMalha("cabeca");
  const rosto = new THREE.Mesh(geoCab, pele); rosto.castShadow = true; rosto.receiveShadow = true; cabeca.add(rosto);
  // olhos
  const texOlho = canvasTex(512, 256, (c, w, h) => { c.fillStyle = "#fbf7f2"; c.fillRect(0, 0, w, h);
    const g = c.createRadialGradient(w / 2, 0, 0, w / 2, 0, 90); c.fillStyle = "#f4e6e0"; c.fillRect(0, 150, w, 106);
    // íris no polo (v=0 -> topo do canvas)
    const ir = c.createLinearGradient(0, 0, 0, 62); ir.addColorStop(0, "#1a0d05"); ir.addColorStop(0.42, "#1a0d05"); ir.addColorStop(0.45, "#6b3d1c"); ir.addColorStop(0.85, "#a0662e"); ir.addColorStop(0.95, "#2b1a10"); ir.addColorStop(1, "#fbf7f2");
    c.fillStyle = ir; c.fillRect(0, 0, w, 62); c.strokeStyle = "rgba(200,60,60,0.35)"; c.lineWidth = 1.5; const r = rng(5); for (let i = 0; i < 30; i++) { const x = r() * w; c.beginPath(); c.moveTo(x, h); c.bezierCurveTo(x + 20, h * 0.7, x - 15, h * 0.5, x + 5, 70 + r() * 40); c.stroke(); } });
  const olhoMatT = new THREE.MeshPhysicalMaterial({ map: texOlho, roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 1.3 });
  const olhosT = [-1, 1].map((s) => { const g = new THREE.Group(); g.position.set(30 * s, 78, -2); cabeca.add(g); const o = new THREE.Mesh(new THREE.SphereGeometry(13.5, 48, 32).rotateX(-Math.PI / 2), olhoMatT); g.add(o);
    const palp = new THREE.Mesh(new THREE.SphereGeometry(14.4, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.5), new THREE.MeshPhysicalMaterial({ color: "#d48a66", roughness: 0.55, sheen: 0.3, sheenColor: new THREE.Color("#ffb59a") })); g.add(palp);
    const palpB = new THREE.Mesh(new THREE.SphereGeometry(14.2, 40, 20, 0, Math.PI * 2, Math.PI * 0.62, Math.PI * 0.38), palp.material); g.add(palpB);
    return { s, g, o, palp, palpB }; });
  // pelos: bigode e sobrancelhas (fios instanciados sobre a pele)
  const pelos = (() => {
    const pos = geoCab.attributes.position, nor = geoCab.attributes.normal, r = rng(77);
    const fios = [];
    for (let i = 0; i < pos.count; i += 1) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), nz = nor.getZ(i), ny = nor.getY(i);
      if (nz > -0.25) continue;
      const big = Math.abs(x) < 30 - 0.3 * Math.max(0, y - 14) && y > 10.5 && y < 26 && Math.abs(x) > (y > 22 ? 9 : 0) && !(Math.abs(x) < 9 && y > 22);
      const sob = Math.abs(Math.abs(x) - 28) < 17 && Math.abs(y - (100 - 0.004 * (Math.abs(x) - 26) ** 2 + 0.06 * (Math.abs(x) - 28))) < 3.6;
      if (big && r() < 0.5) fios.push({ p: V(x, y, z), n: V(nor.getX(i), ny, nz), tipo: 0 });
      else if (sob && r() < 0.45) fios.push({ p: V(x, y, z), n: V(nor.getX(i), ny, nz), tipo: 1 });
    }
    const geo = new THREE.CylinderGeometry(0.16, 0.34, 1, 5, 1).translate(0, 0.5, 0);
    const mat = new THREE.MeshStandardMaterial({ color: "#2d1f18", roughness: 0.55 });
    const mk = (lista, alvo) => { const im = new THREE.InstancedMesh(geo, mat, Math.max(1, lista.length)); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), r2 = rng(lista.length);
      lista.forEach((f, k) => { let d; let L;
        if (f.tipo === 0) { d = f.n.clone().multiplyScalar(0.35).add(V(Math.sign(f.p.x) * 0.25 * Math.abs(f.p.x) / 30, -1, -0.15)).normalize(); L = 6 + 6 * r2(); }
        else { d = f.n.clone().multiplyScalar(0.3).add(V(Math.sign(f.p.x) * 1.0, 0.25, 0)).normalize(); L = 3 + 3 * r2(); }
        d.x += (r2() - 0.5) * 0.3; d.y += (r2() - 0.5) * 0.3; d.normalize(); q.setFromUnitVectors(V(0, 1, 0), d); m4.compose(f.p.clone().addScaledVector(f.n, -0.3), q, V(1, L, 1)); im.setMatrixAt(k, m4); });
      im.castShadow = true; alvo.add(im); return im; };
    const bigode = mk(fios.filter((f) => f.tipo === 0), cabeca);
    const sobE = new THREE.Group(), sobD = new THREE.Group(); cabeca.add(sobE, sobD);
    mk(fios.filter((f) => f.tipo === 1 && f.p.x < 0), sobE); mk(fios.filter((f) => f.tipo === 1 && f.p.x > 0), sobD);
    return { bigode, sob: [sobE, sobD] };
  })();
  // corpo: pescoço, tronco com camisa listrada, braço
  const camisa = canvasTex(256, 256, (c, w) => { c.fillStyle = "#ff8a2a"; c.fillRect(0, 0, w, w); c.fillStyle = "#fff3da"; for (let i = 0; i < 8; i += 2) c.fillRect(0, i * 32, w, 32); c.fillStyle = "#2fbf8a"; for (let i = 1; i < 8; i += 4) c.fillRect(0, i * 32 + 12, w, 8); });
  camisa.wrapS = camisa.wrapT = THREE.RepeatWrapping; camisa.repeat.set(4, 3);
  const panoMat = new THREE.MeshStandardMaterial({ map: camisa, roughness: 0.85 });
  const pescoco = new THREE.Mesh(new THREE.CylinderGeometry(52, 60, 120, 40), new THREE.MeshPhysicalMaterial({ color: "#d48a66", roughness: 0.55, sheen: 0.3 })); pescoco.position.set(0, -78, 90); cabeca.add(pescoco); pescoco.castShadow = true;
  const tronco = new THREE.Mesh(new RoundedBoxGeometry(500, 620, 270, 6, 100), panoMat); tronco.position.set(HM.x, HM.y - 82 - 310, HM.z + 115); tio.add(tronco); tronco.castShadow = true;
  const gola = new THREE.Mesh(new THREE.TorusGeometry(58, 14, 12, 40), panoMat); gola.rotation.x = Math.PI / 2; gola.position.set(HM.x, HM.y - 90, HM.z + 95); tio.add(gola);
  const braco1 = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 24, 1).translate(0, 0.5, 0), panoMat); tio.add(braco1); braco1.castShadow = true;
  const braco2 = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 24, 1).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ color: "#2f6fd6", roughness: 0.8 })); tio.add(braco2); braco2.castShadow = true;
  const geoMao = await carregaMalha("mao");
  const mao = new THREE.Mesh(geoMao, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.5, sheen: 0.35, sheenColor: new THREE.Color("#ffb59a"), clearcoat: 0.06 })); mao.castShadow = true; mao.receiveShadow = true; scene.add(mao);
  const cotovelo = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), braco2.material); tio.add(cotovelo); const ombro = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), panoMat); tio.add(ombro);

  // ======================= FORMIGAS (rig procedural) =======================
  const G = {};
  for (const n of ["corpo", "coxa", "femur", "tibia", "tarso", "escapo", "funiculo", "mandibula"]) G[n] = await carregaMalha(n);
  const quitina = (cor, rug = 0.34) => new THREE.MeshPhysicalMaterial({ vertexColors: true, color: cor, roughness: rug, clearcoat: 0.9, clearcoatRoughness: 0.18 });
  const olhoMat = new THREE.MeshPhysicalMaterial({ color: "#0c0b0e", roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.6 });
  const geoOlho = new THREE.SphereGeometry(1, 32, 24);
  const _q = new THREE.Quaternion(), _v = V(0, 0, 0), _w = V(0, 0, 0), UP = V(0, 1, 0);
  // coloca uma peça unitária (eixo +y) entre A e B; k = espessura relativa
  function liga(m, A, B, k = 1, roll = null) {
    _v.subVectors(B, A); const L = _v.length(); m.position.copy(A); m.quaternion.setFromUnitVectors(UP, _v.divideScalar(L || 1));
    m.scale.set(L * k, L, L * k);
  }
  // IK de dois ossos: joelho entre H e T, dobrado para o lado do "polo"
  function ik2(H, Tg, L1, L2, polo) {
    const d = V(0, 0, 0).subVectors(Tg, H); let dist = d.length(); d.divideScalar(dist || 1);
    dist = clamp(dist, Math.abs(L1 - L2) + 0.01, (L1 + L2) * 0.999);
    const a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
    const per = polo.clone().addScaledVector(d, -polo.dot(d)).normalize();
    return { K: H.clone().addScaledVector(d, a).addScaledVector(per, h), T: H.clone().addScaledVector(d, dist) };
  }
  // pernas: [lado, par]; ancoragem no tórax, pé em repouso (referencial do corpo)
  const PERNAS = [];
  for (const par of [0, 1, 2]) for (const lado of [-1, 1]) PERNAS.push({ lado, par,
    anc: V(0.4 * lado, [1.38, 1.32, 1.3][par], [-1.25, -0.55, 0.05][par]),
    pe: V([3.0, 3.7, 3.4][par] * lado, 0, [-3.9, -0.5, 3.0][par]),
    L: [[0.55, 1.45, 1.5, 1.2], [0.5, 1.5, 1.5, 1.2], [0.55, 1.7, 1.8, 1.4]][par],
    grupo: (par + (lado > 0 ? 1 : 0)) % 2 });

  class Formiga {
    constructor(cor, { corpo = true, olhos = true, escala = 1, corPernas = null } = {}) {
      this.esc = escala; this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala); scene.add(this.raiz);
      this.mundo = new THREE.Group(); scene.add(this.mundo);           // pernas ficam em coordenadas do mundo
      const mc = quitina(cor), mp = quitina(corPernas || cor, 0.4);
      if (corpo) { this.corpo = new THREE.Mesh(G.corpo, mc); this.raiz.add(this.corpo); }
      if (olhos) for (const s of [-1, 1]) { const o = new THREE.Mesh(geoOlho, olhoMat); o.scale.set(0.27, 0.34, 0.33); o.position.set(0.72 * s, 1.88, -2.68); o.rotation.y = -0.5 * s; this.raiz.add(o); }
      this.pernas = PERNAS.map((p) => { const ms = ["coxa", "femur", "tibia", "tarso"].map((n) => { const m = new THREE.Mesh(G[n], mp); m.castShadow = true; this.mundo.add(m); return m; }); return { ...p, ms }; });
      this.antenas = [-1, 1].map((s) => { const e = new THREE.Mesh(G.escapo, mp), f = new THREE.Mesh(G.funiculo, mp); e.castShadow = f.castShadow = true; this.mundo.add(e, f); return { s, e, f }; });
      this.mands = [-1, 1].map((s) => { const m = new THREE.Mesh(G.mandibula, mp); m.castShadow = true; this.raiz.add(m); return { s, m }; });
      sombras(this.raiz);
      this.mat = new THREE.Matrix4();
    }
    set visivel(v) { this.raiz.visible = v; this.mundo.visible = v; }
    // st: { pos, yaw, pitch, roll, s (distância andada), alt, empina (0..1), gesto:{i:Vector3 no corpo}, antena:{abre, sobe, onda, t}, boca, t, cab (inclina cabeça) }
    pose(st) {
      const e = this.esc, t = st.t || 0;
      const empina = st.empina || 0;
      this.raiz.position.copy(st.pos); this.raiz.rotation.set(0, 0, 0); this.raiz.rotation.order = "YXZ";
      this.raiz.rotation.y = st.yaw || 0; this.raiz.rotation.x = (st.pitch || 0) + empina * 0.55; this.raiz.rotation.z = st.roll || 0;
      this.raiz.position.y += (st.alt || 0) * e + empina * 0.9 * e + Math.abs(Math.sin((st.s || 0) * 1.9)) * 0.06 * e;
      this.raiz.updateMatrixWorld(true); this.mat.copy(this.raiz.matrixWorld);
      const B = this.mat, S = 1.7, s = (st.s || 0) / e;
      const nivel = new THREE.Matrix4().compose(st.pos, _q.setFromEuler(new THREE.Euler(0, st.yaw || 0, 0)), V(e, e, e));
      for (const p of this.pernas) {
        const A = p.anc.clone().applyMatrix4(B), C = p.anc.clone().add(V(0.32 * p.lado, -0.22, 0)).applyMatrix4(B);
        let F;
        const g = st.gesto && st.gesto[p.par * 2 + (p.lado > 0 ? 1 : 0)];
        if (g && g.peso > 0) F = g.v.clone().applyMatrix4(B);
        if (!g || g.peso < 1) {
          const c = s / S + p.grupo * 0.5 + p.par * 0.04, f = c - Math.floor(c);
          let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.55; }
          const pe = p.pe.clone(); pe.z += dz; if (empina > 0 && p.par === 2) pe.z += 0.6 * empina;
          const Fw = pe.applyMatrix4(nivel); Fw.y = (st.chao ? st.chao(Fw.x, Fw.z) : st.pos.y) + lev * e + 0.05 * e;
          F = F ? F.lerp(Fw, 1 - g.peso) : Fw;
        }
        const [Lc, Lf, Lt, Lta] = p.L.map((x) => x * e);
        // tarso: parte do pé e aponta para fora/baixo
        const fora = F.clone().sub(C); fora.y = 0; fora.normalize();
        const Ts = F.clone().addScaledVector(fora, -Lta * 0.78).add(V(0, Lta * 0.55, 0));
        const polo = fora.clone().add(V(0, 0.75, 0));
        const { K, T: Tt } = ik2(C, Ts, Lf, Lt, polo);
        liga(p.ms[0], A, C, 2.2); liga(p.ms[1], C, K, 1.0); liga(p.ms[2], K, Tt, 1.0); liga(p.ms[3], Tt, F, 1.0);
      }
      // antenas: escapo sai da testa, funículo dobra para a frente ("cotovelo")
      const an = st.antena || {};
      for (const a of this.antenas) {
        const base = V(0.3 * a.s, 2.05, -3.05).applyMatrix4(B);
        const onda = an.onda ?? 1, ab = an.abre ?? 0.5, so = an.sobe ?? 0.4;
        const yaw = (st.yaw || 0) + a.s * (-0.45 - ab * 0.5) + onda * 0.25 * ruido(t + a.s * 3.1, 1.3);
        const pit = (st.pitch || 0) + empina * 0.55 + so + onda * 0.2 * ruido(t + 7 + a.s, 1.1);
        const d1 = V(Math.sin(yaw) * Math.cos(pit), Math.sin(pit), -Math.cos(yaw) * Math.cos(pit));
        const cot = base.clone().addScaledVector(d1, 1.7 * e);
        const pit2 = pit - 0.9 - (an.cai || 0) + onda * 0.3 * ruido(t + 11 + a.s * 5, 1.7), yaw2 = yaw + a.s * 0.5;
        const d2 = V(Math.sin(yaw2) * Math.cos(pit2), Math.sin(pit2), -Math.cos(yaw2) * Math.cos(pit2));
        liga(a.e, base, cot, 1.0); liga(a.f, cot, cot.clone().addScaledVector(d2, 1.9 * e), 1.0);
      }
      // mandíbulas abrem com a fala
      const boca = st.boca || 0;
      for (const m of this.mands) { m.m.position.set(0.26 * m.s, 1.28, -3.2); m.m.rotation.set(-Math.PI / 2 - 0.25, 0, 0, "XYZ"); m.m.rotateZ(-m.s * (0.12 + boca * 0.55)); m.m.scale.set(m.s * 0.95, 0.95, 0.95); }
    }
  }

  // ---------- EU: patas, antenas e mandíbulas em primeira pessoa ----------
  const eu = new Formiga("#d4561a", { corpo: false, olhos: false });
  eu.mands.forEach((m) => eu.raiz.remove(m.m));
  const euMand = [-1, 1].map((s) => { const m = new THREE.Mesh(G.mandibula, new THREE.MeshPhysicalMaterial({ vertexColors: true, color: "#4a200c", roughness: 0.6, clearcoat: 0.2, clearcoatRoughness: 0.3 })); camera.add(m); return { s, m }; });

  // ======================= COPO, TIO, CORPO DA FORMIGA E CÂMERA =======================
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const _m = new THREE.Matrix4();
  const qDe = (up, fwd) => { const u = up.clone().normalize(), z = fwd.clone().negate(); z.addScaledVector(u, -z.dot(u)).normalize(); const x = V(0, 0, 0).crossVectors(u, z).normalize(); return new THREE.Quaternion().setFromRotationMatrix(_m.makeBasis(x, u, z)); };
  const slerp = (a, b, k) => a.clone().slerp(b, clamp(k));
  const rotX = (v, a) => V(v.x, v.y * Math.cos(a) - v.z * Math.sin(a), v.y * Math.sin(a) + v.z * Math.cos(a));
  const curva = (pts, k) => new THREE.CatmullRomCurve3(pts).getPointAt(clamp(k));

  // ---------- copo: posição e inclinação ----------
  const G1 = V(0, 190, 175), RL = V(0, ALT, R_EXT - 1), MC = HM.clone().add(V(0, -1, -13));
  const posBeber = (th) => MC.clone().sub(rotX(RL, th));
  function copoPose(t) {
    let p = V(0, 0, 0), th = 0;
    if (t >= 20.4) { const k = smooth(20.4, 21.6, t); p = V(0, 0, 0).lerp(G1, k); p.y += 25 * Math.sin(k * Math.PI); }
    if (t >= 21.6 && t < 30) { p = G1.clone().add(V(3 * ruido(t, 0.4), 2.5 * ruido(t + 4, 0.5), 2 * ruido(t + 8, 0.45))); th = 0.03 * ruido(t + 2, 0.5); }
    if (t >= 30) {
      const th1 = t < 34.5 ? 0.95 * smooth(30, 34.5, t) : t < 37.6 ? lerp(0.95, 1.2, smooth(34.5, 37.6, t)) : lerp(1.2, 1.32, smooth(37.6, 39.4, t));
      const k = smooth(30, 33.2, t); th = th1; p = G1.clone().lerp(posBeber(th1), k);
      if (t > 39.8) { const k2 = smooth(39.8, 41.8, t); th = lerp(th1, 0, k2); p = posBeber(th1).lerp(G1, k2); }
      if (t > 41.8) { const k3 = smooth(41.8, 44.4, t); th = 0; p = G1.clone().lerp(G_MESA2, k3); p.y += 20 * Math.sin(k3 * Math.PI); }
    }
    return { p, th };
  }
  function nivel(t, cp) {
    const bebeu = smooth(37.8, 40.2, t), loc = lerp(NIVEL0, 44, bebeu);
    const k = smooth(0.05, 1.15, cp.th);
    return lerp(cp.p.y + loc * Math.cos(cp.th), MC.y + 1.2, t < 41 ? k : 0);
  }
  // ponto flutuando na superfície: (x,z) no referencial do copo
  function flutua(x, z, cp, L) { const c = Math.cos(cp.th), s = Math.sin(cp.th); const yl = (L - cp.p.y + z * s) / c; return cp.p.clone().add(rotX(V(x, yl, z), cp.th)); }
  // cubos de gelo: posições no plano do copo ao longo do tempo
  const GELO = [
    (t) => { const sl = smooth(30.5, 37.4, t), volta = smooth(40, 42.5, t); return { x: lerp(lerp(-6, -1, sl), -4, volta), z: lerp(lerp(6, R_INT - 12.2, sl), 4, volta) + 1.2 * Math.sin(t * 0.7) }; },
    (t) => { const sl = smooth(30.2, 37.0, t), volta = smooth(40, 42.5, t); return { x: lerp(16, 14, sl) + 1.5 * Math.sin(t * 0.5), z: lerp(lerp(2, 19, sl), -6, volta) }; },
    (t) => { const sl = smooth(30.4, 37.2, t), volta = smooth(40, 42.5, t); return { x: lerp(-20, -15, sl) + 1.2 * Math.sin(t * 0.6 + 2), z: lerp(lerp(-12, 18, sl), 10, volta) }; },
  ];
  function geloPose(i, t, cp, L) {
    const g = GELO[i](t), p = flutua(g.x, g.z, cp, L); p.y = L + 3.5 + 0.6 * Math.sin(t * 2.1 + i * 2) + (t > 9.0 && t < 10.5 ? 1.5 * Math.exp(-(t - 9.0) * 3) * Math.sin((t - 9.0) * 14) : 0);
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.06 * Math.sin(t * 1.7 + i), 0.5 + i * 1.3 + 0.15 * Math.sin(t * 0.3 + i), 0.06 * Math.sin(t * 1.3 + i * 3)));
    return { p, q };
  }

  // ---------- cabeça do Tio ----------
  function cabecaPose(t) {
    let rx = -0.12, ry = 0;
    rx += -0.06 * janela(21.3, 21.7, 26.8, 27.4, t);                              // olha o copo
    ry += 0.42 * janela(24.2, 24.6, 26.4, 26.9, t);                               // vira pra Tia
    rx += 0.16 * janela(30.5, 33.0, 39.6, 41.0, t);                               // inclina pra trás pra beber
    const tos = bocaDe("TIO", t) * janela(46.95, 47.05, 49.6, 49.8, t);
    rx += -0.22 * tos;                                                            // tosse: joga a cabeça pra frente
    rx += -0.48 * smooth(49.6, 50.8, t);                                          // olha a formiga na mesa
    ry += -0.1 * smooth(49.6, 50.8, t);
    const p = HM.clone().add(V(0, 0, -14 * tos)).add(V(2 * ruido(t, 0.3), 2 * ruido(t + 3, 0.35), 0));
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx + 0.02 * ruido(t + 9, 0.4), ry + 0.03 * ruido(t + 5, 0.3), 0.02 * ruido(t + 1, 0.25), "YXZ"));
    return { p, q };
  }
  function jawDe(t) {
    const fala = bocaDe("TIO", t), tos = janela(46.95, 47.05, 49.6, 49.8, t);
    return 0.02 + 0.17 * fala * (1 - tos) + 0.13 * janela(30.5, 33, 39.4, 40.0, t) + 0.36 * fala * tos + 0.08 * janela(51.4, 51.6, 55.0, 55.4, t);
  }
  const cabMundo = (pl, hp) => pl.clone().applyQuaternion(hp.q).add(hp.p);

  // ---------- corpo da formiga (referencial: y = normal da superfície, -z = frente) ----------
  const UPm = V(0, 1, 0);
  const qMesa = qDe(UPm, V(0, 0, 1)), qParede = qDe(V(0, 0, -1), V(0, 1, 0));
  const P_A0 = V(16, 0, -176), P_A1 = V(0, 0, -R_EXT - 3.2);
  const T_BOCA = 39.5, T_TOSSE = 47.2, T_POUSA = 48.65;
  function giro(k, voltas, eixo) { return new THREE.Quaternion().setFromAxisAngle(eixo.clone().normalize(), voltas * Math.PI * 2 * k); }
  function corpoEu(t) {
    const cp = copoPose(t), L = nivel(t, cp);
    let p, q, s = 0, agita = 0, nado = 0, ergue = 0, onde = "mesa";
    if (t < 5.2) {
      const k = clamp((t - 0.45) / (5.2 - 0.45)), kk = k < 0.08 ? k * k / 0.16 : k - 0.04;
      const c = (u) => V(lerp(P_A0.x, P_A1.x, u) + 6 * Math.sin(u * 5), 0, lerp(P_A0.z, P_A1.z, u));
      p = c(clamp(kk / 0.96)); const f = c(clamp(kk / 0.96 + 0.02)).sub(c(clamp(kk / 0.96))); if (f.lengthSq() < 1e-8) f.set(0, 0, 1);
      q = qDe(UPm, f); s = P_A0.distanceTo(P_A1) * kk / 0.96;
    } else if (t < 7.45) {
      const kt = smooth(5.2, 5.6, t), h = t < 5.6 ? lerp(0, 3, kt) : lerp(3, ALT - 2.5, (t - 5.6) / (7.45 - 5.6));
      p = V(0.6 * Math.sin(t * 4), h, lerp(-R_EXT - 3.2, -R_EXT, kt)); q = slerp(qMesa, qParede, kt); s = 180 + h + 3.2 * kt; onde = "parede";
    } else if (t < 8.35) {
      const k = smooth(7.45, 7.8, t); p = V(0, ALT, -R_EXT).lerp(V(0, ALT, -(R_EXT + R_INT) / 2), k); q = slerp(qParede, qMesa, k);
      q.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 0.12 * Math.sin(t * 13) * smooth(7.8, 8.0, t)))); s = 300 + 4 * k; onde = "borda";
    } else if (t < 9.0) {
      const k = (t - 8.35) / 0.65; p = V(2 * k, ALT + 5 * Math.sin(k * Math.PI) * (1 - k) - (ALT - L) * k * k, lerp(-(R_EXT + R_INT) / 2, -24, k));
      q = qMesa.clone().multiply(giro(k, 1.15, V(1, 0, 0.3))); agita = 1; onde = "caindo";
    } else if (t < 10.1) {
      const k = (t - 9.0) / 1.1; p = V(2 - 1.5 * k, L - 9 * Math.sin(Math.min(1, k * 1.25) * Math.PI * 0.75) * (1 - smooth(0.6, 1, k)) + 0.25 * smooth(0.6, 1, k), -24 + 2 * k);
      q = qMesa.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5 * Math.sin(k * 7), 0.8 * k, 0.4 * Math.sin(k * 5)))); agita = 1; nado = 1; onde = "fundo";
    } else if (t < 13.5) {
      const g = geloPose(0, t, cp, L), alvo = g.p.clone().add(V(0, 0, -12.5)).setY(L + 0.25), ini = V(0.5, L + 0.25, -22);
      const k = smooth(10.1, 13.5, t); p = ini.lerp(alvo, k); p.x += 2.2 * Math.sin(t * 2.3) * (1 - k); p.y = L + 0.25 + 0.35 * Math.sin(t * 9);
      q = qDe(V(0.08 * Math.sin(t * 7), 1, 0.08 * Math.cos(t * 6)), V(0.3 * Math.sin(t * 1.7), 0, 1)); agita = 1; nado = 1; onde = "nadando";
    } else if (t < 37.6) {
      const g = geloPose(0, t, cp, L), up = V(0, 1, 0).applyQuaternion(g.q), topo = g.p.clone().addScaledVector(up, 10);
      if (t < 14.6) { const k = smooth(13.5, 14.6, t); const borda = g.p.clone().add(V(0, 0, -12.5)).setY(L + 0.25); p = borda.lerp(topo.clone().add(V(0, 0, -2)), k); p.y += 3 * Math.sin(k * Math.PI);
        q = slerp(qDe(UPm, V(0, 0.6, 1)), qDe(up, V(0, 0, 1)), k); agita = 1 - k; nado = 1 - smooth(13.5, 13.9, t); s = 400 + 10 * k; onde = "subindo";
      } else { p = topo.clone().add(V(0, 0, -2 + 3 * smooth(30.5, 36.5, t))); const fw = V(0.12 * Math.sin(t * 0.4), 0, 1); q = qDe(up, fw); s = 410 + 2 * smooth(14.6, 15.2, t); onde = "gelo";
        ergue = janela(27.0, 27.3, 29.8, 30.2, t); agita = 0.6 * janela(31.4, 31.7, 36.0, 37.0, t); }
    } else if (t < T_BOCA) {
      const k = (t - 37.6) / (T_BOCA - 37.6), hp = cabecaPose(t);
      const g = geloPose(0, 37.6, copoPose(37.6), nivel(37.6, copoPose(37.6))), up0 = V(0, 1, 0).applyQuaternion(g.q);
      const a = g.p.clone().addScaledVector(up0, 10).add(V(0, 0, 1)), lingua = cabMundo(jawPontoA(V(0, -6.4, 27), uJawAt(t)), hp);
      p = curva([a, MC.clone().add(V(0, 5, -2)), cabMundo(V(0, -1.5, 6), hp), lingua], smooth(0, 1, k));
      q = qMesa.clone().multiply(giro(smooth(0, 1, k), 1.0, V(1, 0.2, 0))); agita = 1; onde = "engolido";
    } else if (t < T_TOSSE) {
      const hp = cabecaPose(t), j = uJawAt(t);
      const pl = jawPontoA(V(0, -6.4, 27 + 1.5 * Math.sin(t * 0.8)), j); p = cabMundo(pl, hp);
      const up = rotX(V(0, 1, 0), -j).applyQuaternion(hp.q), fw = rotX(V(0, 0, 1), -j).applyQuaternion(hp.q);
      q = qDe(up, fw); s = 500 + smooth(39.5, 40.2, t) * 3; onde = "boca"; agita = 0.25 * janela(40.4, 40.6, 46.8, 47.1, t);
    } else if (t < T_POUSA) {
      const k = (t - T_TOSSE) / (T_POUSA - T_TOSSE), hp = cabecaPose(T_TOSSE), a = cabMundo(V(0, 0, -16), hp);
      p = a.clone().lerp(P_POUSO, k); p.y = lerp(a.y, 0.3, k) + 150 * Math.sin(k * Math.PI) * (1 - 0.3 * k);
      q = qDe(UPm, V(0, 0, -1)).multiply(giro(k, 2.3, V(1, 0.3, 0.5))); agita = 1; onde = "voando";
    } else {
      const k = t - T_POUSA, bate = Math.abs(Math.sin(k * 9)) * 5 * Math.exp(-k * 5);
      p = P_POUSO.clone().add(V(-3 * smooth(0, 0.6, k), bate, 4 * smooth(0, 0.6, k)));
      const tont = Math.exp(-k * 0.25) * (1 - smooth(55, 57, t)) + 0.6 * smooth(57.4, 58.6, t);
      q = qDe(V(0.12 * tont * Math.sin(t * 2.2), 1, 0.08 * tont * Math.cos(t * 1.7)), V(0.25 * Math.sin(t * 0.9) * tont, 0, 1));
      const deita = smooth(57.6, 58.6, t); p.y -= 1.2 * deita; s = 600; agita = 0.2 * Math.exp(-k * 2) + 0.0; onde = "mesa2";
    }
    let extra = 0;
    if (onde === "gelo" || onde === "boca" || onde === "mesa2") { const y = angulos(t).yaw; extra = y - clamp(y, -40 * D, 40 * D); q = q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -extra)); s += Math.abs(extra) * 2.2; }
    return { p, q, s, agita, nado, ergue, onde, cp, L, extra };
  }
  // mandíbula: ponto com o ângulo dado
  function jawPontoA(pl, j) { const wJ = smooth(1.2, -3.2, pl.y) * smooth(122, 92, pl.z); const a = -j * wJ, c = Math.cos(a), s = Math.sin(a); const q = pl.clone().sub(HINGE); return V(q.x, q.y * c - q.z * s, q.y * s + q.z * c).add(HINGE); }
  const uJawAt = (t) => jawDe(t);

  // ---------- olhar (relativo ao corpo): [t, yaw°, pitch°, chicote] ----------
  const KEYS = [[0, -75, 10, 0], [1.1, -70, 12, 0], [1.45, 55, 14, 1], [2.3, 60, 16, 0], [2.65, 0, 42, 1], [4.7, 0, 46, 0], [5.2, 0, 30, 0],
    [5.6, -42, -12, 0], [6.5, -46, -10, 0], [6.8, 40, -12, 1], [7.25, 36, -8, 0], [7.45, 0, -10, 0], [7.8, 0, -48, 0], [8.35, 0, -42, 0],
    [9.0, 0, -20, 0], [9.2, 0, 62, 0], [10.1, 0, 20, 0], [10.6, 0, -2, 0], [11.15, -65, 2, 1], [11.75, 55, 4, 1], [12.35, 0, -4, 1], [13.5, 0, -6, 0], [14.6, 0, -6, 0],
    [15.2, 0, 4, 0], [15.6, -70, 6, 1], [16.8, -64, 10, 0], [17.15, 75, 8, 1], [18.2, 68, 12, 0], [18.6, 0, 50, 1], [19.7, 0, 46, 0], [20.05, 20, 8, 1], [21.5, 0, 16, 0],
    [24.3, 0, 18, 0], [24.55, -80, 12, 1], [26.4, -76, 14, 0], [26.75, 0, 20, 1], [30.0, 0, 26, 0], [33.3, 0, 10, 0], [33.6, 0, -40, 1], [34.6, 0, -35, 0], [34.9, 0, 14, 1], [37.6, 0, 10, 0],
    [39.5, 0, 4, 0], [41.2, 10, 34, 0], [42.6, 0, 30, 0], [42.95, 170, 8, 1], [44.2, 180, 4, 0], [44.6, 135, 18, 1], [45.4, 150, 14, 0], [45.75, 180, 62, 1], [46.9, 180, 60, 0],
    [48.65, 0, -10, 0], [49.4, 25, -6, 0], [50.5, 0, 48, 0], [55.2, 0, 46, 0], [55.6, -55, 6, 1], [57.2, -40, 10, 0], [57.6, 0, 40, 1], [58.8, 0, 70, 0], [60, 0, 74, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.34, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  const olhoTio = (t) => { const hp = cabecaPose(t); return cabMundo(V(0, 70, -10), hp); };
  const tremor = (t) => {
    let s = 0; const pulso = (a, f = 5, k = 1) => (t > a ? k * Math.exp(-(t - a) * f) : 0);
    s += pulso(9.0, 4, 1.4) + pulso(20.45, 3, 0.8) + pulso(37.6, 2.5, 1.2) + pulso(T_TOSSE, 3, 2.2) + pulso(47.95, 4, 1.4) + pulso(48.8, 4, 1.2) + pulso(T_POUSA, 4, 1.6);
    s += 0.5 * janela(5.6, 5.8, 7.2, 7.45, t) + 0.6 * janela(10.1, 10.3, 13.3, 13.5, t) + 0.5 * janela(31.4, 31.8, 37.4, 37.6, t) + 0.35 * janela(27.0, 27.2, 29.8, 30.0, t);
    return s;
  };
  function cam(t) {
    const c = corpoEu(t), up = V(0, 1, 0).applyQuaternion(c.q), fw = V(0, 0, -1).applyQuaternion(c.q);
    let { yaw, pitch } = angulos(t); yaw -= c.extra; pitch += 0.5 * c.ergue;
    const p = c.p.clone().addScaledVector(up, 2.5).addScaledVector(fw, 2.0);
    p.addScaledVector(up, 0.07 * Math.abs(Math.sin(c.s * Math.PI / 0.85)));
    let dir = dirDe(yaw, pitch).applyQuaternion(c.q);
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, clamp(k)).normalize(); };
    const cpN = c.cp;
    seg(cpN.p.clone().add(V(0, ALT * 0.8, 0)), janela(2.6, 3.0, 4.8, 5.2, t) * 0.5);
    seg(olhoTio(t), janela(21.2, 21.7, 24.3, 24.55, t) * 0.85 + janela(26.7, 27.0, 30.4, 31.0, t) * 0.9 + janela(50.3, 50.9, 55.2, 55.6, t) * 0.9 + janela(57.4, 57.8, 58.4, 58.9, t) * 0.6);
    seg(MC.clone().add(V(0, 4, 0)), janela(31.0, 31.5, 33.3, 33.6, t) * 0.8 + janela(34.9, 35.3, 37.5, 37.9, t) * 0.85);
    let upCam = up.clone(); if (c.onde === "caindo" || c.onde === "voando" || c.onde === "engolido") upCam = up.clone().lerp(V(0, 1, 0), 0.25).normalize();
    let roll = 0;
    if (c.onde === "mesa2") roll += 0.12 * Math.sin(t * 1.3) * Math.exp(-(t - T_POUSA) * 0.3);
    const fov = 80 + 4 * (c.onde === "boca" ? 1 : 0) + 6 * janela(47.2, 47.4, 48.5, 48.8, t);
    return { p, dir, up: upCam, fov, roll, corpo: c };
  }
  function poseCamera(t) {
    const c = cam(t), sh = tremor(t), mao = 0.035;
    const off = V(ruido(t, 0.7) * mao + ruido(t + 9, 17) * 0.06 * sh, ruido(t + 3, 0.6) * mao + ruido(t + 5, 16) * 0.06 * sh, ruido(t + 6, 0.5) * mao);
    const ax = V(0, 0, 0).crossVectors(c.dir, c.up).normalize();
    const dir = c.dir.clone().applyAxisAngle(c.up, ruido(t + 2, 0.5) * 0.035 + ruido(t + 11, 13) * 0.025 * sh).applyAxisAngle(ax, ruido(t + 4, 0.45) * 0.025 + ruido(t + 13, 12) * 0.02 * sh);
    return { ...c, p: c.p.clone().add(off), dir, roll: c.roll + ruido(t + 7, 0.4) * 0.04 + ruido(t + 17, 10) * 0.035 * sh };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.copy(cm.up); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(80, W / H, 0.08, 9000);

  // ======================= PÓS: profundidade de campo macro, bloom, tone mapping, lente =======================
  const RW = Math.round(W * PR), RH = Math.round(H * PR);
  const rtCena = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, samples: 2 });
  rtCena.depthTexture = new THREE.DepthTexture(RW, RH); rtCena.depthTexture.type = THREE.FloatType;
  const rtDof = new THREE.WebGLRenderTarget(Math.round(RW / 2), Math.round(RH / 2), { type: THREE.HalfFloatType });
  const COC_GLSL = `uniform sampler2D tProf; uniform float uNear, uFar, uFoco, uK, uKPerto, uCocMax;
    float distDe(vec2 uv){ float d = texture2D(tProf, uv).x; return (uNear*uFar)/(uFar - d*(uFar-uNear)); }
    float cocDe(float z){ float c = 1. - uFoco/z; c = c>0. ? c*uK : -c*uK*uKPerto; return min(c, uCocMax); }`;
  const uDof = { tCor: { value: rtCena.texture }, tProf: { value: rtCena.depthTexture }, uNear: { value: 0.08 }, uFar: { value: 9000 }, uFoco: { value: 20 }, uK: { value: 0.016 }, uKPerto: { value: 0.06 }, uCocMax: { value: 0.012 }, uAsp: { value: W / H }, uRes: { value: new THREE.Vector2(RW / 2, RH / 2) } };
  const quadDof = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uDof, depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D tCor; uniform float uAsp; uniform vec2 uRes; ${COC_GLSL} varying vec2 vUv;
      void main(){ float zc = distDe(vUv); float cc = cocDe(zc);            // coc em fração da largura
        vec3 s = texture2D(tCor, vUv).rgb; float w = 1.; float px = 1./uRes.x;
        for(int i=1;i<56;i++){ float fi=float(i); float r = sqrt(fi/55.)*uCocMax; float a = fi*2.39996;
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
      void main(){ vec3 a = texture2D(tCor, vUv).rgb; vec4 b = texture2D(tDof, vUv); float c = max(cocDe(distDe(vUv)), b.a);
        float k = smoothstep(0.7/uRes.x, 2.6/uRes.x, c); gl_FragColor = vec4(mix(a, b.rgb, k), 1.); }` }));
  composer.addPass(combina);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.12, 0.45, 0.95); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0.004 }, uVin: { value: 1.0 }, uRes: { value: new THREE.Vector2(RW, RH) }, uMolhado: { value: 0 }, uLaranja: { value: 0 }, uBranco: { value: 0 }, uPreto: { value: 0 }, uDesmaio: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur, uRes; uniform float uT,uAb,uVin,uMolhado,uLaranja,uBranco,uPreto,uDesmaio; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec2 uv = vUv;
        // lente molhada: gota escorrendo distorce a imagem
        if(uMolhado>0.){ vec2 q = uv-vec2(.5,.62); q.x*=0.56; float r=length(q); float bolha = smoothstep(.42,.05,r);
          uv += normalize(q+1e-4)*(-0.06*bolha + 0.012*sin(r*60.-uT*8.))*uMolhado; }
        vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=uv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        if(uMolhado>0.){ vec3 bl=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; bl+=texture2D(tDiffuse, uv+vec2(cos(a),sin(a)*0.56)*0.012).rgb; } c=mix(c, bl/8., uMolhado*0.7); }
        c = mix(c, c*vec3(1.25,0.75,0.35)+vec3(0.12,0.05,0.), uLaranja);
        float l = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l), c, 1.14);   // cores vivas
        c = mix(c, c*c*(3.-2.*c), 0.18);
        vec2 q=vUv-.5; q.x*=0.6; c*=mix(1., smoothstep(.8,.18,length(q)), .3*uVin);
        c *= 1. - uDesmaio*smoothstep(0.12, 0.5, length(q)*(1.6 - uDesmaio));
        float g=h(floor(vUv*uRes)+fract(uT*7.)*91.)-.5; c+=g*0.02;
        c = mix(c, vec3(1.,0.98,0.94), uBranco); c *= 1.-uPreto;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ======================= QUADRO =======================
  const bocaDe = (quem, t) => { let b = 0; for (const f of T.falas) { if (f.quem !== quem) continue; const i = Math.floor((t - f.ini) * 30); if (i >= 0 && i < f.boca.length) b = Math.max(b, f.boca[i]); } return b; };
  const HIP_CAM = [V(-0.55, -1.05, 0.7), V(0.55, -1.05, 0.7), V(-0.65, -1.15, 1.4), V(0.65, -1.15, 1.4), V(-0.6, -1.25, 2.1), V(0.6, -1.25, 2.1)];
  const PE_EU = [V(-1.6, 0, -5.7), V(1.6, 0, -5.7), V(-3.3, 0, -1.8), V(3.3, 0, -1.8), V(-2.7, 0, 2.4), V(2.7, 0, 2.4)];
  const LEU = [[0.55, 1.9, 1.9, 1.45], [0.55, 1.9, 1.9, 1.45], [0.5, 1.7, 1.7, 1.3], [0.5, 1.7, 1.7, 1.3], [0.55, 1.8, 1.9, 1.4], [0.55, 1.8, 1.9, 1.4]];
  const mB = new THREE.Matrix4();
  function pernasEu(t, cm) {
    const c = cm.corpo, S = 1.7, s = c.s;
    mB.compose(c.p, c.q, V(1, 1, 1));
    const camM = camera.matrixWorld;
    eu.pernas.forEach((p, i) => {
      const lado = p.lado, par = p.par, Ls = LEU[i];
      const Hw = p.anc.clone().applyMatrix4(mB);
      const cc = s / S + p.grupo * 0.5 + par * 0.04, f = cc - Math.floor(cc);
      let dz, lev = 0; if (f < 0.5) dz = lerp(-S / 2, S / 2, f / 0.5); else { const k = (f - 0.5) / 0.5; dz = lerp(S / 2, -S / 2, k); lev = Math.sin(k * Math.PI) * 0.6; }
      const pe = PE_EU[i].clone(); pe.z += dz; pe.y = lev + 0.05;
      if (c.onde === "borda") pe.y -= Math.max(0, Math.abs(pe.x) - 1.2) * 0.9;
      if (c.onde === "mesa2") { const tre = Math.exp(-(t - T_POUSA) * 0.4); pe.x *= 1 + 0.12 * tre * Math.sin(t * 7 + i); pe.x *= 1 + 0.35 * smooth(57.6, 58.6, t); }
      const Fw = pe.applyMatrix4(mB);
      // referencial da câmera: debatendo / nadando / gritando
      const fase = t * (c.nado ? 9 : 13) + i * 1.1;
      const bate = 0.45 * Math.sin(fase) + 0.3 * ruido(t + i * 3, 4);
      let Fc = V([0.6, 1.0, 1.1][par] * lado + 0.3 * bate, -0.5 + [0.55, 0.0, -0.45][par] + 0.35 * bate, -2.1 - 0.35 * par + 0.25 * bate);
      if (c.nado) Fc = V([0.75, 1.15, 1.25][par] * lado + 0.25 * Math.sin(fase), -0.95 - 0.2 * par + 0.3 * Math.sin(fase + 1.4), -1.7 - 0.4 * par + 0.55 * Math.cos(fase));
      let w = c.agita;
      if (par === 0 && c.ergue > 0) { const Fe = V(0.8 * lado, 0.1 + 0.18 * Math.sin(t * 12 + lado), -1.9); Fc.lerp(Fe, c.ergue / Math.max(c.ergue, c.agita, 1e-3)); w = Math.max(w, c.ergue); }
      if (c.onde === "boca" && par === 0) { const reza = janela(45.6, 45.8, 46.8, 47.0, t); if (reza > 0) { Fc.lerp(V(0.18 * lado, -0.35 + 0.05 * Math.sin(t * 9), -1.5), reza / Math.max(reza, w, 1e-3)); w = Math.max(w, reza); } }
      Fc.applyMatrix4(camM);
      const Hc = HIP_CAM[i].clone().applyMatrix4(camM);
      const H = Hw.lerp(Hc, w), F = Fw.lerp(Fc, w);
      const latW = V(lado, 0, 0).applyQuaternion(w > 0.5 ? camera.quaternion : c.q);
      const upW = V(0, 1, 0).applyQuaternion(c.q);
      const C = H.clone().addScaledVector(upW, -0.22).addScaledVector(latW, 0.32);
      const fora = F.clone().sub(C); const foraH = fora.clone().addScaledVector(upW, -fora.dot(upW));
      const fd = foraH.lengthSq() > 1e-6 ? foraH.normalize() : fora.normalize();
      const Ts = F.clone().addScaledVector(fd, -Ls[3] * 0.78).addScaledVector(upW, Ls[3] * 0.55).lerp(F.clone().addScaledVector(C.clone().sub(F).normalize(), Ls[3] * 0.9), w);
      const polo = fd.clone().addScaledVector(upW, 1.4).lerp(V(lado, 0, 0).applyQuaternion(camera.quaternion), w);
      const { K, T: Tt } = ik2(C, Ts, Ls[1], Ls[2], polo);
      liga(p.ms[0], H, C, 2.2); liga(p.ms[1], C, K, 1.45); liga(p.ms[2], K, Tt, 1.5); liga(p.ms[3], Tt, F, 1.5);
    });
    // antenas (referencial da câmera)
    const panico = clamp(c.agita), murcha = smooth(48.7, 49.5, t) * (1 - 0.6 * janela(50.3, 50.8, 55.0, 55.4, t)) + smooth(57.6, 58.6, t), alerta = c.ergue + janela(21.4, 21.7, 23.9, 24.4, t);
    const relax = janela(15.0, 15.4, 19.8, 20.1, t);
    for (const a of eu.antenas) {
      const sd = a.s, onda = 0.6 + 2.2 * panico + 0.6 * relax;
      const base = V(0.36 * sd, 0.5, -0.05);
      let d1 = V(0.38 * sd + 0.15 * relax * sd, 0.78 - 0.4 * murcha + 0.2 * alerta - 0.15 * relax, -0.5);
      d1.x += 0.08 * onda * ruido(t + sd * 3, 1.6); d1.y += 0.08 * onda * ruido(t + 5 + sd, 1.9);
      let d2 = V(0.12 * sd, -0.25 - 0.6 * murcha + 0.45 * alerta, -1);
      d2.x += 0.15 * onda * ruido(t + 9 + sd * 7, 2.3); d2.y += 0.15 * onda * ruido(t + 2 + sd * 4, 2.1);
      const B0 = base.applyMatrix4(camM), Cc = camera.localToWorld(V(0.36 * sd, 0.5, -0.05).addScaledVector(d1.normalize(), 1.75));
      const dirW = d2.normalize().transformDirection(camM);
      liga(a.e, B0, Cc, 0.75); liga(a.f, Cc, Cc.clone().addScaledVector(dirW, 1.95), 0.6);
    }
    const bocaEu = bocaDe("EU", t);
    for (const m of euMand) {
      m.m.position.set(0.2 * m.s, -0.86, -0.45);
      m.m.quaternion.setFromUnitVectors(UP, V(-0.1 * m.s, 0.2, -1).normalize());
      m.m.rotateZ(-m.s * (0.08 + bocaEu * 0.45 + 0.15 * clamp(c.agita) * Math.max(0, Math.sin(t * 17))));
      m.m.scale.set(m.s * 0.5, 0.5, 0.5);
    }
  }

  const FOCO = [[0, 120], [2.6, 70], [5.2, 45], [5.6, 16], [7.45, 18], [7.8, 30], [8.35, 25], [9.0, 14], [10.1, 20], [13.5, 15], [14.6, 26], [15.6, 90], [18.6, 60], [20.0, 45], [21.3, 120], [24.4, 160], [26.7, 115],
    [31.0, 70], [33.5, 25], [34.9, 45], [37.6, 18], [39.5, 12], [42.9, 20], [44.6, 16], [46.9, 14], [47.2, 60], [48.65, 40], [50.4, 190], [55.4, 60], [57.6, 190], [58.8, 300]];
  const foco = (t) => { let i = 0; while (i < FOCO.length - 2 && FOCO[i + 1][0] <= t) i++; const [a, fa] = FOCO[i], [b, fb] = FOCO[i + 1]; const k = smooth(a, a + Math.min(0.45, b - a), t); return Math.exp(lerp(Math.log(fa), Math.log(fb), k)); };
  const piscadas = [3.2, 11.0, 18.4, 23.2, 28.6, 44.0, 50.6, 53.4, 57.0];
  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), qI = new THREE.Quaternion();
  const MAO_DESC = new THREE.Matrix4().compose(V(230, -300, 430), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -0.3, 0)), V(1, 1, 1));
  const pA = V(0, 0, 0), qA = new THREE.Quaternion(), sA = V(0, 0, 0), pB = V(0, 0, 0), qB2 = new THREE.Quaternion(), sB = V(0, 0, 0);
  const ligaBraco = (m, A, B, r) => { const d = B.clone().sub(A); const L2 = d.length(); m.position.copy(A); m.quaternion.setFromUnitVectors(UP, d.divideScalar(L2 || 1)); m.scale.set(r, L2, r); };

  function quadro(t) {
    t = clamp(t, 0, DUR);
    // ---------- copo e líquido ----------
    const cp = copoPose(t), L = nivel(t, cp);
    copo.position.copy(cp.p); copo.rotation.set(cp.th, 0, 0); copo.updateMatrixWorld(true);
    uInvCopo.value.copy(copo.matrixWorld).invert();
    planoLiq.constant = L;
    tampa.position.set(cp.p.x, L, cp.p.z); texOnda.offset.set(t * 0.03, t * 0.05); texOnda.repeat.set(3, 3);
    for (let i = 0; i < N_BOLHA; i++) { const b = dadosBolha[i]; let y;
      if (b.parede) y = b.y0 + 0.5 * Math.sin(t + i); else { const h = ALT - FUNDO - 4; y = FUNDO + 2 + ((b.y0 - FUNDO + b.v * t + b.f * h) % h); }
      const sc = b.s * (b.parede ? 1 : 0.6 + 0.6 * (y - FUNDO) / (NIVEL0 - FUNDO));
      m4.compose(V(b.x + (b.parede ? 0 : 0.6 * Math.sin(t * 3 + i)), y, b.z), qI, V(sc, sc, sc)); bolhas.setMatrixAt(i, m4); }
    bolhas.instanceMatrix.needsUpdate = true;
    gelos.forEach((g, i) => { const gp = geloPose(i, t, cp, L); g.position.copy(gp.p); g.quaternion.copy(gp.q); });
    // respingos: queda no guaraná (9.0) e tosse (47.2)
    { let vis = false; for (let i = 0; i < N_RESP; i++) { const d = dadosResp[i]; let p = null, sc = d.s;
        if (i < 45) { const dt = t - 9.0; if (dt > 0 && dt < 0.9) { p = V(Math.cos(d.a) * d.v * dt, d.vy * dt - 160 * dt * dt, Math.sin(d.a) * d.v * dt).add(flutua(0, -24, cp, L)); if (p.y < L - 0.5) p = null; } }
        else { const dt = t - T_TOSSE; if (dt > 0 && dt < 1.3) { const hp = cabecaPose(T_TOSSE), o = cabMundo(V(0, -1, -16), hp); const dir = V(Math.cos(d.a) * 0.45, 0.25 + 0.5 * d.d, -1).normalize(); p = o.addScaledVector(dir, (60 + 160 * d.v / 36) * dt).add(V(0, -260 * dt * dt, 0)); if (p.y < 0.4) p = null; sc *= 1.6; } }
        if (p) { vis = true; m4.compose(p, qI, V(sc, sc * 1.25, sc)); } else m4.compose(V(0, -1e4, 0), qI, V(0.001, 0.001, 0.001));
        resp.setMatrixAt(i, m4); } resp.instanceMatrix.needsUpdate = true; resp.visible = vis; }
    // ---------- Tio ----------
    const hp = cabecaPose(t); cabeca.position.copy(hp.p); cabeca.quaternion.copy(hp.q); uJaw.value = jawDe(t);
    cabeca.updateMatrixWorld(true);
    // ---------- câmera ----------
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    const ca = poseCamera(Math.max(0, t - 1 / 120)); aplicaCamera(ca, camAnt);
    // olhos do Tio seguem a formiga
    const alvoOlho = cabeca.worldToLocal(camera.position.clone());
    const pisca = piscadas.reduce((a, p) => Math.max(a, janela(p, p + 0.06, p + 0.1, p + 0.18, t)), 0);
    const espanto = janela(21.4, 21.7, 23.6, 24.2, t) * 0.6 + janela(51.4, 51.7, 55.0, 55.6, t) + janela(47.0, 47.1, 49.6, 49.9, t) * -0.6;
    olhosT.forEach((o) => { const d = alvoOlho.clone().sub(o.g.position).normalize(); const dl = V(0, 0, -1).lerp(d, 0.85).normalize(); o.o.quaternion.setFromUnitVectors(V(0, 0, -1), dl);
      o.palp.rotation.x = lerp(0.42 + 0.3 * espanto, -0.42, pisca); });
    pelos.sob.forEach((g, i) => { g.position.y = 5 * espanto + (i === 1 ? 2.5 * janela(21.4, 21.7, 23.6, 24.2, t) : 0); });
    // mão: descansando na mesa ou segurando o copo
    { const pega = smooth(19.5, 20.35, t) * (1 - smooth(44.6, 45.6, t));
      MAO_DESC.decompose(pA, qA, sA); copo.matrixWorld.decompose(pB, qB2, sB);
      const sobe = V(0, 70 * Math.sin(pega * Math.PI), 0);
      mao.matrixAutoUpdate = false; mao.matrix.compose(pA.clone().lerp(pB, pega).add(sobe), qA.clone().slerp(qB2, pega), V(1, 1, 1)); mao.matrixWorldNeedsUpdate = true; mao.updateMatrixWorld(true);
      const Fm = V(8, 25, 228).applyMatrix4(mao.matrix), S = V(HM.x + 170, HM.y - 215, HM.z + 140);
      const E = S.clone().lerp(Fm, 0.5).add(V(95, -110, 30));
      ligaBraco(braco1, S, E, 46); ligaBraco(braco2, E, Fm, 33); cotovelo.position.copy(E); cotovelo.scale.setScalar(36); ombro.position.copy(S); ombro.scale.setScalar(52); }
    // ---------- luz ----------
    const c = cm.corpo;
    const naBoca = c.onde === "boca" || (c.onde === "engolido" && t > 38.6) ? 1 : 0;
    luzBoca.position.copy(cabMundo(V(0, 2, 12), hp)); luzBoca.intensity = 140 * naBoca;
    renderer.toneMappingExposure = 1.0 + 0.25 * naBoca;
    solEm(camera.position.clone().addScaledVector(cm.dir, 60), 280);
    // ---------- eu ----------
    pernasEu(t, cm);
    // ---------- foco, pós ----------
    uDof.uFoco.value = foco(t);
    uDof.uK.value = 0.007;
    { const d = camera.getWorldDirection(V(0, 0, 0)).add(camera.position); const a = d.project(camAnt); final.uniforms.uBlur.value.set(-a.x * 0.5, -a.y * 0.5).clampLength(0, 0.015); }
    final.uniforms.uT.value = t;
    const lc = camera.position.clone().applyMatrix4(uInvCopo.value), dentro = Math.hypot(lc.x, lc.z) < R_INT && lc.y > FUNDO && lc.y < ALT;
    const sub = dentro && camera.position.y < L ? 1 : 0;
    final.uniforms.uMolhado.value = 0;
    final.uniforms.uLaranja.value = 0.42 * sub;
    final.uniforms.uBranco.value = 0;
    final.uniforms.uDesmaio.value = 0.6 * smooth(58.4, 59.6, t);
    final.uniforms.uPreto.value = smooth(59.35, 59.8, t);
    // ---------- desenha ----------
    renderer.setRenderTarget(rtCena); renderer.render(scene, camera);
    uDof.uNear.value = camera.near; uDof.uFar.value = camera.far;
    renderer.setRenderTarget(rtDof); renderer.render(cenaDof, camOrto); renderer.setRenderTarget(null);
    composer.render();
  }
  return { quadro };
}
