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
