// Apocalipse zumbi — POV cômico, 59 s, 1080x1920. three.js puro; o tempo vem de tempo.json (mesmo arquivo do som).
// Contrato: criarCena(canvas, tempo) -> { quadro(t) } ; cada quadro é determinístico (nada depende do relógio).
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const expoOut = (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k));
const inOutExpo = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const n1 = (x) => { const i = Math.floor(x), f = x - i, h = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1; };
const ruido = (t, s) => n1(t * s) * 0.6 + n1(t * s * 2.13 + 7.1) * 0.3 + n1(t * s * 4.7 + 3.3) * 0.1;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

function canvasTex(w, h, desenhar, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const texBrilho = canvasTex(256, 256, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.25, "rgba(255,255,255,0.55)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, w, w); });
const texFumaca = canvasTex(256, 256, (g, w) => { const R = rng(7); for (let i = 0; i < 40; i++) { const x = w / 2 + (R() - 0.5) * w * 0.5, y = w / 2 + (R() - 0.5) * w * 0.5, r = w * (0.12 + R() * 0.2); const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, "rgba(255,255,255,0.22)"); q.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = q; g.fillRect(0, 0, w, w); } });
const texFogo = canvasTex(128, 256, (g, w, h) => { const q = g.createRadialGradient(w / 2, h * 0.7, 2, w / 2, h * 0.62, h * 0.5); q.addColorStop(0, "rgba(255,250,210,1)"); q.addColorStop(0.25, "rgba(255,190,60,0.95)"); q.addColorStop(0.6, "rgba(230,70,10,0.6)"); q.addColorStop(1, "rgba(120,10,0,0)"); g.fillStyle = q; g.beginPath(); g.ellipse(w / 2, h * 0.62, w * 0.48, h * 0.42, 0, 0, 7); g.fill(); });

// ---------- montagem ----------
export async function criarCena(canvas, T) {
  const DUR = T.dur;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.8;

  const scene = new THREE.Scene();
  const FOGC = new THREE.Color("#a7ae98");
  scene.fog = new THREE.Fog(FOGC, 30, 260);
  const camera = new THREE.PerspectiveCamera(62, 1080 / 1920, 0.05, 3000);
  scene.add(camera);

  const hemi = new THREE.HemisphereLight("#eef3e6", "#7d7a6c", 3.3); scene.add(hemi);
  const sol = new THREE.DirectionalLight("#fff1d8", 2.4); sol.position.set(80, 200, 60); scene.add(sol);
  const preench = new THREE.PointLight("#fff0dc", 1.2, 6, 1.6); camera.add(preench); preench.position.set(0.3, 0.6, 0.5);

  // ---------- céu nublado (meio esverdeado) ----------
  const ceuMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: { value: 0 } },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT; varying vec3 vD;
      float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*nz(p);p*=2.03;a*=.5;}return s;}
      void main(){ vec3 d=normalize(vD); float e=clamp(d.y,0.,1.);
        vec3 hor=vec3(0.86,0.88,0.76), mid=vec3(0.66,0.71,0.62), top=vec3(0.42,0.47,0.44);
        vec3 c=mix(hor,mid,smoothstep(0.,.25,e)); c=mix(c,top,smoothstep(.25,.85,e));
        vec2 uv=d.xz/(d.y+.25)*1.4; float cl=fbm(uv*1.2+vec2(uT*.015,uT*.03));
        c=mix(c, c*0.62, smoothstep(.45,.8,cl)*smoothstep(0.02,.3,e));
        if(d.y<0.) c=hor*0.6;
        gl_FragColor=vec4(c,1.); }`,
  });
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(2000, 48, 24), ceuMat); ceu.renderOrder = -10; scene.add(ceu);
  const aditivo = (cor, mapa = texBrilho, op = 1) => new THREE.SpriteMaterial({ map: mapa, color: cor, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op, fog: false });

  // ---------- cidade ----------
  const R = rng(42);
  const texJanelas = canvasTex(128, 256, (g, w, h) => {
    const Rr = rng(9); g.fillStyle = "#ece6da"; g.fillRect(0, 0, w, h);
    for (let y = 8; y < h - 6; y += 16) for (let x = 6; x < w - 6; x += 20) { const v = 110 + Rr() * 60 | 0; g.fillStyle = Rr() < 0.15 ? "#3a4048" : `rgb(${v},${v + 12 | 0},${v + 18 | 0})`; g.fillRect(x, y, 13, 10); }
    for (let i = 0; i < 25; i++) { g.fillStyle = "rgba(40,30,20,0.25)"; g.fillRect(Rr() * w, Rr() * h, 2 + Rr() * 4, 10 + Rr() * 40); } // escorridos de sujeira
  });
  texJanelas.wrapS = texJanelas.wrapT = THREE.RepeatWrapping;
  const corPredio = ["#e8e0d0", "#d4cdbf", "#cfd6cc", "#e6d8c4", "#c8ccd2", "#f0e6d6", "#d8c4b4"];
  const fogos = [], fumacas = [];
  function predio(x0, x1, z0, z1, hgt, queimando, y0 = 0) {
    const w = Math.abs(x1 - x0), d = Math.abs(z1 - z0);
    const geo = new THREE.BoxGeometry(w, hgt, d);
    const uv = geo.attributes.uv, nrm = geo.attributes.normal;
    for (let i = 0; i < uv.count; i++) { const ax = Math.abs(nrm.getX(i)) > 0.5 ? d : w; uv.setXY(i, uv.getX(i) * ax / 7, uv.getY(i) * hgt / 7); }
    const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: corPredio[(R() * corPredio.length) | 0], map: texJanelas }));
    m.position.set((x0 + x1) / 2, y0 + hgt / 2, (z0 + z1) / 2); scene.add(m);
    if (queimando) {
      const fx = x0 > 0 ? Math.min(x0, x1) - 0.3 : Math.max(x0, x1) + 0.3;
      const y = 6 + R() * (hgt - 10), z = lerp(z0, z1, 0.3 + R() * 0.4); const base = 3 + R() * 3;
      for (let j = 0; j < 3; j++) { const s = new THREE.Sprite(aditivo("#ffffff", texFogo, 0.55)); s.position.set(fx, y + j * base * 0.25, z + (j - 1) * base * 0.3); s.userData = { base: base * (1 - j * 0.2), f: R() * 10 }; scene.add(s); fogos.push(s); }
      fumacas.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, y: hgt, s: 14 + R() * 12 });
    }
    return m;
  }
  for (const lado of [-1, 1]) {
    let z = 40;
    while (z > -330) { const larg = 12 + R() * 16, alt = 14 + R() * 40, prof = 14 + R() * 18; const x0 = lado * (9 + R() * 1.2);
      const livre = lado === 1 ? (z - larg < 4 && z > -12) : (z - larg < -95 && z > -112);
      if (!livre) predio(x0, x0 + lado * prof, z, z - larg, alt, R() < 0.12);
      z -= larg + 2 + R() * 4; }
  }
  for (let i = 0; i < 50; i++) { let x = (R() - 0.5) * 900; if (Math.abs(x) < 120) x += Math.sign(x || 1) * 120; const z = -360 - R() * 400, h = 30 + R() * 110; const m = new THREE.Mesh(new THREE.BoxGeometry(20 + R() * 40, h, 20 + R() * 30), new THREE.MeshLambertMaterial({ color: "#8c9188" })); m.position.set(x, h / 2, z); scene.add(m); }
  // rua
  const texAsfalto = canvasTex(256, 1024, (g, w, h) => { const Rr = rng(2); g.fillStyle = "#5a5a56"; g.fillRect(0, 0, w, h); for (let i = 0; i < 6000; i++) { const v = 60 + Rr() * 45 | 0; g.fillStyle = `rgb(${v},${v | 0},${v * 0.95 | 0})`; g.fillRect(Rr() * w, Rr() * h, 2, 2); } g.fillStyle = "#e0d8b8"; for (let y = 0; y < h; y += 128) { g.fillRect(w * 0.5 - 3, y, 6, 64); } for (let i = 0; i < 10; i++) { g.fillStyle = "rgba(90,20,15,0.55)"; g.beginPath(); g.ellipse(Rr() * w, Rr() * h, 6 + Rr() * 16, 4 + Rr() * 10, Rr() * 3, 0, 7); g.fill(); } for (let i = 0; i < 14; i++) { g.strokeStyle = "rgba(20,18,16,0.8)"; g.lineWidth = 2; g.beginPath(); let x = Rr() * w, y = Rr() * h; g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (Rr() - 0.5) * 40; y += Rr() * 30; g.lineTo(x, y); } g.stroke(); } });
  texAsfalto.wrapS = texAsfalto.wrapT = THREE.RepeatWrapping; texAsfalto.repeat.set(1, 25);
  const rua = new THREE.Mesh(new THREE.PlaneGeometry(14, 400), new THREE.MeshLambertMaterial({ map: texAsfalto })); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0, -150); scene.add(rua);
  for (const lado of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(3, 0.16, 400), new THREE.MeshLambertMaterial({ color: "#9a958c" })); c.position.set(lado * 8.4, 0.08, -150); scene.add(c); }
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshLambertMaterial({ color: "#5d5f56" })); chao.rotation.x = -Math.PI / 2; chao.position.y = -0.02; scene.add(chao);
  for (let z = 10; z > -300; z -= 24) for (const lado of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 7, 6), new THREE.MeshLambertMaterial({ color: "#3a3c3e" })); p.position.set(lado * 7.3, 3.5, z); scene.add(p); const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.25), p.material); b.position.set(lado * 6.6, 7, z); scene.add(b); }
  // carros abandonados (alguns pegando fogo)
  function carro(x, z, rot, cor, fogo) {
    const g = new THREE.Group(); const m = new THREE.MeshLambertMaterial({ color: cor });
    const c = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.7, 4.2), m); c.position.y = 0.65; g.add(c);
    const tp = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.55, 2.2), new THREE.MeshLambertMaterial({ color: "#2a2e34" })); tp.position.set(0, 1.25, -0.2); g.add(tp);
    const rodaG = new THREE.CylinderGeometry(0.34, 0.34, 0.25, 12), rm = new THREE.MeshLambertMaterial({ color: "#151515" });
    for (const [a, b] of [[-0.85, 1.3], [0.85, 1.3], [-0.85, -1.3], [0.85, -1.3]]) { const r = new THREE.Mesh(rodaG, rm); r.rotation.z = Math.PI / 2; r.position.set(a, 0.34, b); g.add(r); }
    if (fogo) for (let j = 0; j < 3; j++) { const s = new THREE.Sprite(aditivo("#ffffff", texFogo, 0.6)); s.position.set((j - 1) * 0.5, 1.6 + j * 0.3, 0.3); s.userData = { base: 2.2 - j * 0.4, f: R() * 10 }; g.add(s); fogos.push(s); }
    g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
    if (fogo) fumacas.push({ x, z, y: 2, s: 6 });
  }
  const cores = ["#8a2a24", "#2d4a6c", "#d9d4c8", "#4a4a4e", "#7d6a32", "#2e5a3a", "#b8b0a0"];
  for (let z = 4; z > -135; z -= 8 + R() * 8) { const lado = R() < 0.5 ? -1 : 1; carro(lado * (3.4 + R() * 1.6), z, (R() - 0.5) * 0.7 + (R() < 0.3 ? Math.PI : 0), cores[(R() * cores.length) | 0], R() < 0.22); }

  // ---------- padaria (direita, onde tudo começa) ----------
  const ZP = -3.2; // centro da porta
  const parede = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); scene.add(b); return b; };
  {
    const fachada = new THREE.MeshLambertMaterial({ color: "#fff4dc" });
    parede(0.3, 3.2, 4.6, 10.15, 1.6, ZP + 3.05, fachada); parede(0.3, 3.2, 4.6, 10.15, 1.6, ZP - 3.05, fachada); parede(0.3, 0.9, 1.5, 10.15, 2.75, ZP, fachada);
    const dentro = new THREE.MeshLambertMaterial({ color: "#3a2a20", side: THREE.BackSide }); parede(5, 3.2, 10.6, 12.8, 1.6, ZP, dentro);
    const luzPad = new THREE.PointLight("#ffb070", 6, 8, 1.5); luzPad.position.set(12.5, 2.4, ZP); scene.add(luzPad);
    // vitrines com pão
    const vitrine = canvasTex(256, 160, (g, w, h) => { g.fillStyle = "#6a4a2a"; g.fillRect(0, 0, w, h); g.fillStyle = "#ffd890"; g.fillRect(6, 6, w - 12, h - 12); for (let s = 0; s < 3; s++) { g.fillStyle = "#8a5a30"; g.fillRect(10, 40 + s * 40, w - 20, 5); for (let i = 0; i < 9; i++) { g.fillStyle = ["#c8823a", "#e0a050", "#b06a2a"][i % 3]; g.beginPath(); g.ellipse(24 + i * 26, 30 + s * 40, 11, 8, 0, 0, 7); g.fill(); } } const k = g.createLinearGradient(0, 0, w, h); k.addColorStop(0, "rgba(255,255,255,0.35)"); k.addColorStop(0.5, "rgba(255,255,255,0)"); g.fillStyle = k; g.fillRect(0, 0, w, h); });
    for (const dz of [2.9, -2.9]) { const v = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 1.9), new THREE.MeshBasicMaterial({ map: vitrine })); v.rotation.y = -Math.PI / 2; v.position.set(9.98, 1.55, ZP + dz); scene.add(v); }
    // toldo listrado e letreiro
    const toldoT = canvasTex(256, 64, (g, w, h) => { for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? "#f4efe6" : "#c8362a"; g.fillRect(i * 16, 0, 16, h); } });
    const toldo = new THREE.Mesh(new THREE.PlaneGeometry(10.6, 1.6), new THREE.MeshLambertMaterial({ map: toldoT, side: THREE.DoubleSide })); toldo.rotation.set(-Math.PI / 2 + 0.55, -Math.PI / 2, 0, "YXZ"); toldo.position.set(9.4, 3.45, ZP); scene.add(toldo);
    const letreiro = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 1.1), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 176, (g, w, h) => { g.fillStyle = "#5a2e14"; g.fillRect(0, 0, w, h); g.strokeStyle = "#f2c26a"; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = "#ffe2a0"; g.font = "800 112px Montserrat"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("PADARIA", w / 2, h / 2 + 6); }) }));
    letreiro.rotation.y = -Math.PI / 2; letreiro.position.set(9.98, 4.35, ZP); scene.add(letreiro);
    predio(10, 26, ZP + 5.4, ZP - 5.4, 16, false, 3.2);
    predio(12.5, 26, ZP + 5.4, ZP - 5.4, 3.2, false);
  }

  // ---------- pet shop (esquerda, onde ele se esconde) ----------
  const XF = -9.2, ZD = -103.5; // fachada e centro da porta
  const pet = { x0: XF, x1: -15.5, z0: -100.0, z1: -107.0 };
  {
    const fach = new THREE.MeshLambertMaterial({ color: "#7fb7c2" }), pare = new THREE.MeshLambertMaterial({ color: "#e9dcc0" });
    parede(0.25, 3.0, 3.0, XF, 1.5, -101.5, fach); parede(0.25, 3.0, 2.4, XF, 1.5, -106.2, fach); parede(0.25, 0.8, 1.6, XF, 2.6, ZD, fach);
    // vidro da fachada (vitrine com o pet shop por dentro)
    const vit = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 1.5), new THREE.MeshLambertMaterial({ color: "#9fc6cc", transparent: true, opacity: 0.45 })); vit.rotation.y = Math.PI / 2; vit.position.set(XF + 0.14, 1.5, -101.4); scene.add(vit);
    const placa = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 1.0), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 184, (g, w, h) => { g.fillStyle = "#1f6f8a"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.font = "800 100px Montserrat"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("PET SHOP", w / 2 - 40, h / 2 + 6); g.font = "800 90px Montserrat"; g.fillText("🐾", w - 110, h / 2 + 6); }) }));
    placa.rotation.y = Math.PI / 2; placa.position.set(XF + 0.16, 3.6, ZD); scene.add(placa);
    // sala
    parede(0.2, 3.0, 7.0, pet.x1, 1.5, ZD, pare); parede(6.3, 3.0, 0.2, (XF + pet.x1) / 2, 1.5, pet.z0, pare); parede(6.3, 3.0, 0.2, (XF + pet.x1) / 2, 1.5, pet.z1, pare);
    parede(6.5, 0.2, 7.2, (XF + pet.x1) / 2, 3.05, ZD, new THREE.MeshLambertMaterial({ color: "#d8d0c0" }));
    const piso = new THREE.Mesh(new THREE.PlaneGeometry(6.3, 7.0), new THREE.MeshLambertMaterial({ map: canvasTex(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? "#d6d0c2" : "#bfb7a6"; g.fillRect(i * 32, j * 32, 32, 32); } }) }));
    piso.rotation.x = -Math.PI / 2; piso.position.set((XF + pet.x1) / 2, 0.012, ZD); scene.add(piso);
    // prateleiras com sacos de ração e brinquedos
    const cs = ["#e05a3a", "#3a8ae0", "#f2c230", "#4ab06a", "#a05ad0"];
    for (const zz of [pet.z0 + 0.35, pet.z1 - 0.35]) for (let k = 0; k < 3; k++) { parede(4.6, 0.06, 0.6, -12.6, 0.6 + k * 0.8, zz, new THREE.MeshLambertMaterial({ color: "#8a6a4a" }));
      for (let i = 0; i < 7; i++) parede(0.42, 0.5, 0.35, -14.6 + i * 0.66, 0.88 + k * 0.8, zz, new THREE.MeshLambertMaterial({ color: cs[(i + k * 2) % 5] })); }
    // janela de luz do dia no fundo
    const jan = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.2), new THREE.MeshBasicMaterial({ color: "#e8f2e0" })); jan.rotation.y = Math.PI / 2; jan.position.set(pet.x1 + 0.12, 1.9, -102.2); scene.add(jan);
    for (let k = 0; k < 3; k++) parede(0.05, 1.2, 0.06, pet.x1 + 0.14, 1.9, -102.2 + (k - 1) * 0.8, new THREE.MeshLambertMaterial({ color: "#555" }));
    // andares de cima e laterais
    predio(XF, -28, -95.5, -111.5, 20, false, 3.15);
    predio(-15.6, -28, -99.9, -107.1, 3.15, false);
    predio(XF, -28, -95.5, -99.9, 3.15, false); predio(XF, -28, -107.1, -111.5, 3.15, false);
  }
  { const cs = ["#e05a3a", "#3a8ae0", "#f2c230", "#4ab06a", "#a05ad0"];
    for (let k = 0; k < 3; k++) { parede(0.5, 0.06, 2.6, pet.x1 + 0.35, 0.5 + k * 0.7, -105.2, new THREE.MeshLambertMaterial({ color: "#8a6a4a" }));
      for (let i = 0; i < 5; i++) parede(0.35, 0.42, 0.4, pet.x1 + 0.35, 0.74 + k * 0.7, -106.2 + i * 0.5, new THREE.MeshLambertMaterial({ color: cs[(i + k) % 5] })); }
    const cama = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.6, 0.18, 20), new THREE.MeshLambertMaterial({ color: "#c84a5a" })); cama.position.set(-14.4, 0.09, -106.2); scene.add(cama);
    const tigela = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.09, 14), new THREE.MeshLambertMaterial({ color: "#3a7ae0" })); tigela.position.set(-13.4, 0.05, -105.6); scene.add(tigela);
    const cartaz = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.9), new THREE.MeshBasicMaterial({ map: canvasTex(512, 288, (g, w, h) => { g.fillStyle = "#ffe25a"; g.fillRect(0, 0, w, h); g.fillStyle = "#c8201e"; g.font = "800 64px Montserrat"; g.textAlign = "center"; g.fillText("PROMOÇÃO", w / 2, 100); g.fillStyle = "#222"; g.font = "800 46px Montserrat"; g.fillText("BANHO E TOSA", w / 2, 175); g.fillText("R$ 29,90", w / 2, 240); }) }));
    cartaz.rotation.y = Math.PI / 2; cartaz.position.set(pet.x1 + 0.12, 1.7, -104.6); scene.add(cartaz); }
  const luzPet = new THREE.PointLight("#ffe6c0", 0, 12, 1.3); luzPet.position.set(-12.3, 2.7, ZD); scene.add(luzPet);
  const luzJan = new THREE.PointLight("#e0f0e0", 0, 10, 1.4); luzJan.position.set(-14.6, 1.9, -102.2); scene.add(luzJan);
  // porta de vidro (dobradiça no lado z0)
  const portaG = new THREE.Group(); portaG.position.set(XF, 0, ZD + 0.78); scene.add(portaG);
  { const q = new THREE.Mesh(new THREE.BoxGeometry(0.06, 2.2, 1.56), new THREE.MeshLambertMaterial({ color: "#2b5d6e" })); q.position.set(0, 1.1, -0.78); portaG.add(q);
    const vd = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.5), new THREE.MeshLambertMaterial({ color: "#bfe0e6", transparent: true, opacity: 0.55 })); vd.rotation.y = Math.PI / 2; vd.position.set(0.035, 1.3, -0.78); portaG.add(vd);
    const vd2 = vd.clone(); vd2.rotation.y = -Math.PI / 2; vd2.position.x = -0.035; portaG.add(vd2);
    const mac = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.05, 0.25), new THREE.MeshLambertMaterial({ color: "#ccc" })); mac.position.set(0.06, 1.05, -1.35); portaG.add(mac); }
  const anguloPorta = (t) => { if (t < 42.45) return 0; if (t < 42.8) return -1.5 * expoOut((t - 42.45) / 0.35); if (t < 44.0) return -1.5; if (t < 44.15) return lerp(-1.5, 0, ((t - 44.0) / 0.15) ** 2); if (t < 56.2) return 0; return -1.6 * expoOut(clamp((t - 56.2) / 0.4)); };

  // ---------- fumaça ----------
  const fumacaSpr = [];
  for (const f of fumacas) for (let k = 0; k < 4; k++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texFumaca, color: "#3a3a36", transparent: true, depthWrite: false, opacity: 0.8 })); s.userData = { ...f, k }; scene.add(s); fumacaSpr.push(s); }
  // poeira/cinza no ar
  const NC = 1600, poGeo = new THREE.BufferGeometry(), poBase = new Float32Array(NC * 3), poPos = new Float32Array(NC * 3);
  for (let i = 0; i < NC * 3; i++) poBase[i] = R();
  poGeo.setAttribute("position", new THREE.BufferAttribute(poPos, 3));
  const poeira = new THREE.Points(poGeo, new THREE.PointsMaterial({ map: texBrilho, color: "#d8d4c8", size: 0.03, transparent: true, opacity: 0.6, depthWrite: false })); poeira.frustumCulled = false; scene.add(poeira);

  // ---------- bonecos ----------
  const grad = new THREE.DataTexture(new Uint8Array([90, 90, 90, 255, 175, 175, 175, 255, 255, 255, 255, 255]), 3, 1); grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
  const toon = (c) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad });
  const contorno = new THREE.MeshBasicMaterial({ color: "#0d0907", side: THREE.BackSide });
  function peca(geo, mat, pai, pos) { const m = new THREE.Mesh(geo, mat); if (pos) m.position.copy(pos); const o = new THREE.Mesh(geo, contorno); o.scale.setScalar(1.07); m.add(o); pai.add(m); return m; }
  const texOlhoZ = canvasTex(128, 128, (g) => { g.fillStyle = "#f3f0c8"; g.beginPath(); g.arc(64, 64, 60, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = "#111"; g.stroke(); g.fillStyle = "#b01818"; g.beginPath(); g.arc(64, 68, 9, 0, 7); g.fill(); for (let i = 0; i < 6; i++) { g.strokeStyle = "rgba(200,30,30,0.7)"; g.lineWidth = 2; g.beginPath(); const a = i; g.moveTo(64 + Math.cos(a) * 58, 64 + Math.sin(a) * 58); g.lineTo(64 + Math.cos(a + 0.3) * 30, 64 + Math.sin(a + 0.3) * 30); g.stroke(); } });
  const texBoca = canvasTex(128, 64, (g) => { g.fillStyle = "#3a0c0c"; g.beginPath(); g.ellipse(64, 32, 58, 28, 0, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = "#120606"; g.stroke(); g.fillStyle = "#d8d0a0"; for (let i = 0; i < 6; i++) g.fillRect(24 + i * 14, 6, 9, 10 + (i % 2) * 5); });
  function boneco({ pele, roupa, calca, cabelo, alt = 1, capacete = false, colete = false, chapeu = false, avental = false, saia = false, faixa = null, gordo = 1 }) {
    const raiz = new THREE.Group(), q = {}; scene.add(raiz);
    const P = toon(pele), Rm = toon(roupa), C = toon(calca), H = toon(cabelo);
    q.quadril = new THREE.Group(); q.quadril.position.y = 0.9; raiz.add(q.quadril);
    peca(new THREE.CapsuleGeometry(0.15 * gordo, 0.12, 4, 10), saia ? Rm : C, q.quadril);
    if (saia) peca(new THREE.CylinderGeometry(0.17, 0.27, 0.42, 14), Rm, q.quadril, V(0, -0.2, 0));
    q.tronco = new THREE.Group(); q.tronco.position.y = 0.08; q.quadril.add(q.tronco);
    const tr = peca(new THREE.CapsuleGeometry(0.17 * gordo, 0.34, 4, 12), Rm, q.tronco, V(0, 0.27, 0));
    if (avental) { const a = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.55), toon("#f4f2ea")); a.position.set(0, -0.08, 0.175 * gordo); tr.add(a); }
    if (colete) peca(new THREE.CylinderGeometry(0.19 * gordo, 0.18 * gordo, 0.34, 12), toon("#e46a12"), q.tronco, V(0, 0.3, 0));
    q.cabeca = new THREE.Group(); q.cabeca.position.y = 0.66; q.tronco.add(q.cabeca);
    peca(new THREE.CylinderGeometry(0.05, 0.06, 0.1, 8), P, q.cabeca, V(0, -0.06, 0));
    const cab = peca(new THREE.SphereGeometry(0.17, 20, 16), P, q.cabeca, V(0, 0.12, 0)); cab.scale.set(0.95, 1.08, 0.95);
    if (capacete) peca(new THREE.SphereGeometry(0.185, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), toon("#f2c21a"), q.cabeca, V(0, 0.16, 0));
    else if (chapeu) { peca(new THREE.CylinderGeometry(0.2, 0.16, 0.24, 16), toon("#f8f6f0"), q.cabeca, V(0, 0.36, 0)); }
    else { const h = peca(new THREE.SphereGeometry(0.178, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), H, q.cabeca, V(0, 0.13, -0.01)); h.rotation.x = -0.35; }
    if (faixa) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.168, 0.168, 0.05, 18), toon(faixa)); f.position.y = 0.2; q.cabeca.add(f); }
    const olhoM = new THREE.MeshBasicMaterial({ map: texOlhoZ, transparent: true, color: "#e6e2c0" });
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.CircleGeometry(0.045, 20), olhoM); o.position.set(s * 0.062, 0.15, 0.158); o.rotation.y = s * 0.25; o.scale.setScalar(s > 0 ? 1 : 0.8); q.cabeca.add(o); }
    q.boca = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.05), new THREE.MeshBasicMaterial({ map: texBoca, transparent: true })); q.boca.position.set(0, 0.04, 0.166); q.cabeca.add(q.boca);
    const braco = (s) => { const omb = new THREE.Group(); omb.position.set(s * 0.23 * gordo, 0.48, 0); q.tronco.add(omb);
      peca(new THREE.CapsuleGeometry(0.055, 0.2, 4, 8), Rm, omb, V(0, -0.14, 0));
      const cot = new THREE.Group(); cot.position.y = -0.3; omb.add(cot);
      peca(new THREE.CapsuleGeometry(0.048, 0.2, 4, 8), P, cot, V(0, -0.13, 0));
      peca(new THREE.SphereGeometry(0.055, 10, 8), P, cot, V(0, -0.3, 0)); return { omb, cot }; };
    const perna = (s) => { const c = new THREE.Group(); c.position.set(s * 0.09, -0.02, 0); q.quadril.add(c);
      peca(new THREE.CapsuleGeometry(0.075, 0.3, 4, 8), C, c, V(0, -0.2, 0));
      const j = new THREE.Group(); j.position.y = -0.42; c.add(j);
      peca(new THREE.CapsuleGeometry(0.065, 0.3, 4, 8), C, j, V(0, -0.2, 0));
      peca(new THREE.BoxGeometry(0.11, 0.08, 0.22), toon("#2a2a2e"), j, V(0, -0.42, 0.05)); return { c, j }; };
    q.bE = braco(1); q.bD = braco(-1); q.pE = perna(1); q.pD = perna(-1);
    const sombra = new THREE.Mesh(new THREE.CircleGeometry(0.4, 20), new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.3, depthWrite: false })); sombra.rotation.x = -Math.PI / 2; sombra.position.y = 0.02; raiz.add(sombra);
    raiz.scale.setScalar(alt);
    return { raiz, q };
  }
  function pose(b, p) {
    const q = b.q; const g = (k, d = 0) => p[k] ?? d;
    q.quadril.position.y = 0.9 + g("desce"); q.quadril.rotation.set(g("qx"), g("qy"), g("qz"));
    q.tronco.rotation.set(g("tx"), g("ty"), g("tz")); q.cabeca.rotation.set(g("cx"), g("cy"), g("cz"));
    q.bE.omb.rotation.set(g("beX"), 0, g("beZ", 0.12)); q.bE.cot.rotation.x = g("beC", -0.2);
    q.bD.omb.rotation.set(g("bdX"), 0, g("bdZ", -0.12)); q.bD.cot.rotation.x = g("bdC", -0.2);
    q.pE.c.rotation.set(g("peX"), 0, 0.03); q.pE.j.rotation.x = g("peJ");
    q.pD.c.rotation.set(g("pdX"), 0, -0.03); q.pD.j.rotation.x = g("pdJ");
    q.boca.scale.set(1, 0.3 + g("boca") * 1.2, 1);
  }
  const corrida = (fase, k = 1) => ({ peX: Math.sin(fase) * 0.8 * k, pdX: -Math.sin(fase) * 0.8 * k, peJ: Math.max(0, -Math.cos(fase)) * 1.2 * k + 0.2, pdJ: Math.max(0, Math.cos(fase)) * 1.2 * k + 0.2,
    beX: -Math.sin(fase) * 0.9 * k, bdX: Math.sin(fase) * 0.9 * k, beC: -1.3, bdC: -1.3, tx: 0.25 * k, desce: -0.04 * Math.abs(Math.cos(fase)) * k });
  // andar de zumbi: arrastado, braços para frente, cabeça torta
  const arrasta = (t, f, k = 1) => { const fase = t * 3.2 * k + f * 9; const c = corrida(fase, 0.32);
    return { ...c, beX: -1.4 + 0.12 * Math.sin(fase + f), bdX: -1.25 + 0.12 * Math.sin(fase * 1.3 + f), beC: -0.12, bdC: -0.25, beZ: 0.05, bdZ: -0.05, tx: 0.18, tz: 0.08 * Math.sin(fase * 0.5),
      cz: 0.3 * Math.sin(f * 5) + 0.08 * Math.sin(t * 2 + f), cx: 0.15, boca: 0.55 + 0.35 * Math.max(0, Math.sin(t * 2.3 + f * 4)), qy: 0.1 * Math.sin(fase * 0.5) }; };
  const PELES = ["#8fa878", "#9aae86", "#7f9a6c", "#a4b48e", "#88a084"];
  const ROUPAS = [["#6a4a8a", "#3a3a48"], ["#b04a3a", "#2e3a52"], ["#3a6a8a", "#4a4036"], ["#7a7a62", "#2a2a30"], ["#c8b070", "#3e4a5a"], ["#4a7a4a", "#5a4a3a"], ["#d07a9a", "#2c2c34"], ["#8a5a3a", "#40404a"]];
  const zumbis = [];
  function zumbi(opts, mov) { const b = boneco({ cabelo: "#2a221c", ...opts }); const Z = { b, mov, f: zumbis.length * 0.731 % 1 }; zumbis.push(Z); return Z; }
  const Rz = rng(99);
  const novo = (alt) => { const r = ROUPAS[(Rz() * ROUPAS.length) | 0]; return { pele: PELES[(Rz() * PELES.length) | 0], roupa: r[0], calca: r[1], cabelo: ["#2a221c", "#5a3a20", "#8a8a80", "#1a1a1a"][(Rz() * 4) | 0], alt: alt ?? 0.95 + Rz() * 0.12 }; };

  // ---------- trajeto da câmera (posição base) ----------
  const VC = 5.0;
  const sCorre = (t) => { if (t < 11.7) return 0; const u = t - 11.7; const acel = 0.6; const s0 = u < acel ? VC * u * u / (2 * acel) : VC * (u - acel / 2);
    const tf = 29.4 - 11.7; if (u < tf) return s0; const sF = VC * (tf - acel / 2); const w = Math.min(u - tf, 0.8); return sF + VC * (w - w * w / 1.6); };
  const zC = (t) => -4.6 - sCorre(t);
  const Z_PARA = zC(31); // onde ele para
  const xC = (t) => { let x = lerp(1.0, 0.0, smooth(11.7, 13.0, t)) + 0.55 * Math.sin((t - 11.7) * 0.9) * smooth(11.7, 13, t) * (1 - smooth(28.6, 29.8, t));
    x = lerp(x, 1.9, smooth(26.6, 27.3, t) * (1 - smooth(28.4, 29.2, t))); return x; };

  // padeiro zumbi (sai da padaria e persegue)
  const padeiro = zumbi({ pele: "#9ab084", roupa: "#f4f2ea", calca: "#e8e4da", chapeu: true, avental: true, alt: 1.0 }, (t) => {
    if (t < 9.0) { const x = t < 1.0 ? 11.6 : t < 7.0 ? 11.6 - 0.58 * (t - 1.0) : 8.12 - 1.7 * expoOut(clamp((t - 7.0) / 0.35)) + 0.4 * smooth(7.6, 8.6, t);
      return { p: V(x, 0, ZP + 0.15 * Math.sin(t)), anda: t > 1.0 && t < 7.0 ? 1 : 0.3, bote: smooth(6.9, 7.1, t) * (1 - smooth(7.5, 8.2, t)) }; }
    const gap = lerp(2.6, 8.5, smooth(9, 20, t)); const z = t < 30 ? zC(t) + gap : zC(30) + lerp(2.6, 8.5, smooth(9, 20, 30)) - 0.9 * (t - 30);
    return { p: V(lerp(6.4, xC(t) + 0.8, smooth(9, 11.5, t)), 0, lerp(ZP, z, smooth(9, 11.8, t))), anda: t < 11.7 ? 0.8 : 1.7 };
  });
  // atleta zumbi (corre de verdade)
  const atleta = zumbi({ pele: "#8aa47a", roupa: "#d42a2a", calca: "#d42a2a", faixa: "#ffffff", alt: 1.02 }, (t) => {
    const gap = t < 15 ? 30 : lerp(16, 3.4, smooth(15.5, 19.2, t)) + 1.2 * Math.sin(t * 1.7) * smooth(19, 20, t);
    return { p: V(xC(t) - 0.9, 0, t < 30 ? zC(t) + gap : zC(30) + 3.4 + 5 * (t - 30)), corre: 1, vis: t > 14.5 && t < 31 };
  });
  // perseguidores
  for (let i = 0; i < 5; i++) { const gx = (i - 2) * 1.3, g0 = 5.5 + i * 1.6 + Rz() * 1.5;
    zumbi(novo(), (t) => { const z = t < 30 ? zC(t) + g0 : zC(30) + g0 - 1.0 * (t - 30); return { p: V(clamp(xC(Math.min(t, 30)) + gx, -6, 6), 0, Math.max(z, -4.2 + i * 1.5 - 2)), anda: 1.4, vis: t > 9.5 }; }); }
  // zumbis espalhados pela rua
  for (let i = 0; i < 20; i++) { const z0 = -12 - i * 4.4 - Rz() * 2.5; let x0 = (Rz() < 0.5 ? -1 : 1) * (2.3 + Rz() * 3.6); const vx = -Math.sign(x0) * (0.05 + Rz() * 0.12), vz = 0.25 + Rz() * 0.4;
    zumbi(novo(), (t) => ({ p: V(Math.sign(x0) * Math.max(2.1, Math.abs(x0 + vx * t)), 0, z0 + vz * t), anda: 1 })); }
  // a senhora zumbi (vestido roxo)
  const senhora = zumbi({ pele: "#a2b290", roupa: "#7a3a9a", calca: "#7a3a9a", cabelo: "#d8d6d0", saia: true, alt: 0.9 }, (t) => ({ p: V(0.15, 0, -87.0 + 0.25 * t), anda: 0.7 }));
  // o grandão de capacete que leva a baguetada
  const grandao = zumbi({ pele: "#86a070", roupa: "#5a6a7a", calca: "#2e3440", capacete: true, colete: true, alt: 1.22, gordo: 1.25 }, (t) => ({ p: V(0.25, 0, Z_PARA - 2.9 + 0.08 * Math.min(t, 30.6) - 0.08 * 30.6), anda: 0.5, cai: expoOut(clamp((t - 31.1) / 0.45)) }));
  // a horda de doze
  const HORDA = [];
  for (let i = 0; i < 12; i++) { const P0 = V(-5 + (i % 6) * 2.0 + Rz(), 0, -114 - Math.floor(i / 6) * 3 - Rz() * 2); const P1 = V(-6.2 + (i % 4) * 0.9 + Rz() * 0.4, 0, ZD - 2.2 + Math.floor(i / 4) * 1.5 + Rz() * 0.5);
    HORDA.push(zumbi(novo(), (t) => { const k = smooth(35.0, 47.0, t); const p = P0.clone().lerp(P1, k); if (t < 35) p.z -= 0; return { p, anda: k < 1 ? 1.1 : 0.45 }; })); }

  // ---------- cachorro zumbi ----------
  const cao = new THREE.Group(); scene.add(cao);
  const caoQ = {};
  { const Pm = toon("#7d8a6a"), Mm = toon("#5d6650"), Rosa = toon("#b0505a");
    caoQ.corpo = peca(new THREE.CapsuleGeometry(0.17, 0.5, 4, 10), Pm, cao, V(0, 0.48, 0)); caoQ.corpo.rotation.x = Math.PI / 2;
    caoQ.cab = new THREE.Group(); caoQ.cab.position.set(0, 0.7, 0.42); cao.add(caoQ.cab);
    peca(new THREE.SphereGeometry(0.15, 16, 12), Pm, caoQ.cab);
    peca(new THREE.BoxGeometry(0.14, 0.11, 0.2), Mm, caoQ.cab, V(0, -0.04, 0.16));
    peca(new THREE.SphereGeometry(0.03, 8, 6), toon("#111"), caoQ.cab, V(0, 0.0, 0.27));
    for (const s of [-1, 1]) { const o = peca(new THREE.ConeGeometry(0.05, 0.13, 6), Mm, caoQ.cab, V(s * 0.09, 0.14, -0.02)); o.rotation.z = -s * 0.4; }
    caoQ.boca = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.05), new THREE.MeshBasicMaterial({ map: texBoca, transparent: true })); caoQ.boca.position.set(0, -0.085, 0.262); caoQ.cab.add(caoQ.boca);
    caoQ.olhos = []; for (const s of [-1, 1]) { const o = new THREE.Sprite(aditivo("#c8ff50")); o.scale.set(0.09, 0.09, 1); o.position.set(s * 0.06, 0.04, 0.13); caoQ.cab.add(o); caoQ.olhos.push(o); }
    caoQ.pernas = []; for (const [x, z] of [[-0.1, 0.28], [0.1, 0.28], [-0.1, -0.28], [0.1, -0.28]]) { const g = new THREE.Group(); g.position.set(x, 0.42, z); cao.add(g); peca(new THREE.CapsuleGeometry(0.045, 0.3, 4, 8), Pm, g, V(0, -0.2, 0)); caoQ.pernas.push(g); }
    caoQ.rabo = peca(new THREE.CapsuleGeometry(0.03, 0.22, 3, 6), Pm, cao, V(0, 0.62, -0.38)); caoQ.rabo.rotation.x = -0.8;
    const somb = new THREE.Mesh(new THREE.CircleGeometry(0.4, 16), new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.3, depthWrite: false })); somb.rotation.x = -Math.PI / 2; somb.position.y = 0.015; cao.add(somb); }
  const CAO0 = V(-14.4, 0, -106.2);

  // ---------- braços do POV e a baguete ----------
  const mPele = toon("#c98e66"), mManga = toon("#3a7a5a");
  function bracoPOV() { const g = new THREE.Group(); camera.add(g);
    const ante = peca(new THREE.CapsuleGeometry(0.03, 1, 4, 10), mManga, g); const mao = peca(new THREE.SphereGeometry(0.026, 12, 10), mPele, g); mao.scale.set(1.1, 0.8, 1.5);
    const dedos = peca(new THREE.CapsuleGeometry(0.02, 0.05, 3, 6), mPele, mao, V(0, 0, -0.06)); dedos.rotation.x = Math.PI / 2;
    return { g, ante, mao, set(ombro, m) { const d = m.clone().sub(ombro), L = d.length(); this.ante.position.copy(ombro).add(m).multiplyScalar(0.5); this.ante.scale.set(1, (L - 0.06) / 1.09, 1); this.ante.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); this.mao.position.copy(m); this.g.visible = true; } };
  }
  const bE = bracoPOV(), bD = bracoPOV();
  const texPao = canvasTex(64, 256, (g, w, h) => { const q = g.createLinearGradient(0, 0, w, 0); q.addColorStop(0, "#c08a4a"); q.addColorStop(0.5, "#f0cc8a"); q.addColorStop(1, "#c08a4a"); g.fillStyle = q; g.fillRect(0, 0, w, h); g.strokeStyle = "#f6dca0"; g.lineWidth = 5; for (let y = 30; y < h; y += 46) { g.beginPath(); g.moveTo(10, y); g.lineTo(w - 10, y + 18); g.stroke(); } });
  const baguete = new THREE.Group();
  const pao = peca(new THREE.CapsuleGeometry(0.016, 0.24, 4, 10), new THREE.MeshToonMaterial({ map: texPao, gradientMap: grad }), baguete); pao.position.y = 0.09;
  camera.add(baguete);
  const bagMundo = new THREE.Group(); scene.add(bagMundo); { const p2 = peca(new THREE.CapsuleGeometry(0.03, 0.42, 4, 10), new THREE.MeshToonMaterial({ map: texPao, gradientMap: grad }), bagMundo); p2.position.y = 0.0; }
  const migalhas = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.006 + (i % 3) * 0.003, 6, 4), toon("#e0a858")); scene.add(m); m.userData = { v: V((rng(i)() - 0.5) * 1.6, 0.4 + rng(i + 50)() * 1.2, (rng(i + 9)() - 0.3) * 1.6) }; migalhas.push(m); }

  // ---------- câmera ----------
  const passos = T.passos;
  function balanco(t) {
    let i = -1; for (let k = 0; k < passos.length; k++) if (passos[k] <= t) i = k; else break;
    if (i < 0 || i >= passos.length - 1 || passos[i + 1] - passos[i] > 0.6) { const ok = i >= 0 && t - passos[i] < 0.4; return ok ? { y: -0.03 * Math.exp(-(t - passos[i]) * 8), x: 0, fase: 0, corre: 0 } : { y: 0, x: 0, fase: 0, corre: 0 }; }
    const k = (t - passos[i]) / (passos[i + 1] - passos[i]);
    return { y: -0.09 * Math.cos(k * Math.PI) ** 2 + 0.035, x: 0.05 * (i % 2 ? 1 : -1) * Math.sin(k * Math.PI), fase: (i + k) * Math.PI, corre: 1 };
  }
  const cabeca = (Z, t) => { const m = Z.mov(t); return m.p.clone().add(V(0, 1.55 * Z.b.raiz.scale.x, 0)); };
  const mistura = (a, b, k) => a.clone().lerp(b, k);
  function cam(t) {
    let p, a, fov = 62;
    if (t < 8.75) { // na porta da padaria
      const recua = smooth(4.8, 8.6, t) * 1.1 + 0.5 * expoOut(clamp((t - 7.05) / 0.3)) * (t > 7.05);
      p = V(5.4 - recua + 0.06 * Math.sin(t * 0.9), 1.62, ZP - 0.4 + 0.05 * Math.sin(t * 0.7));
      const porta = V(11, 1.5, ZP), cab = cabeca(padeiro, t);
      a = mistura(V(10, 2.6, ZP - 1.2), porta, smooth(0.0, 1.0, t)); a = mistura(a, cab, smooth(1.2, 2.4, t));
      a.y += 0.25 * Math.sin(t * 1.3) * smooth(2.5, 4, t) * (1 - smooth(6.6, 7, t));
      fov = lerp(60, 52, smooth(1.5, 6.8, t)) + 10 * expoOut(clamp((t - 7.05) / 0.3)) * (t > 7.05);
    } else if (t < 11.7) { // vira para a rua: zumbi pra todo lado
      const k = clamp((t - 8.75) / 0.3);
      p = V(lerp(4.3, 1.0, smooth(9.0, 11.6, t)), 1.62, lerp(ZP - 0.4, -4.6, smooth(9.0, 11.6, t)));
      const rua = V(0.5, 1.5, -30), esq = V(-14, 1.6, -14), dir = V(14, 1.6, -16);
      a = mistura(cabeca(padeiro, t), rua, inOutExpo(k));
      a = mistura(a, esq, inOutExpo(clamp((t - 9.6) / 0.3)) * (1 - inOutExpo(clamp((t - 10.25) / 0.3))));
      a = mistura(a, dir, inOutExpo(clamp((t - 10.3) / 0.3)) * (1 - inOutExpo(clamp((t - 10.95) / 0.3))));
      fov = 62 + 4 * smooth(11, 11.7, t);
    } else if (t < 30.3) { // corrida pela avenida
      const z = zC(t), x = xC(t); p = V(x, 1.62, z);
      a = V(x * 0.4, 1.35, z - 12);
      const atras = (t0, t1) => inOutExpo(clamp((t - t0) / 0.28)) * (1 - inOutExpo(clamp((t - t1) / 0.28)));
      const tras = V(x + 0.6, 1.3, z + 12);
      a = mistura(a, tras, atras(12.9, 14.5));
      a = mistura(a, cabeca(atleta, t).add(V(0, -0.2, 0)), atras(17.5, 19.4));
      a = mistura(a, cabeca(senhora, t), smooth(25.4, 26.0, t) * (1 - smooth(27.6, 28.1, t)) * 0.85);
      a = mistura(a, cabeca(grandao, t), smooth(28.8, 29.6, t));
      fov = 66;
    } else if (t < 38.0) { // a baguetada
      p = V(0.0, 1.62, Z_PARA);
      const cab = cabeca(grandao, Math.min(t, 31.05));
      a = cab.clone(); a.x += -0.5 * smooth(30.5, 30.95, t) * (1 - smooth(31.0, 31.2, t)) + 0.4 * smooth(31.0, 31.15, t) * (1 - smooth(31.6, 32.2, t));
      a = mistura(a, V(0.25, 0.1, Z_PARA - 3.5), smooth(31.6, 32.3, t) * (1 - smooth(33.4, 33.9, t)));
      a = mistura(a, V(0.2, 2.6, Z_PARA - 6), smooth(33.6, 34.1, t) * (1 - smooth(35.4, 35.9, t)));
      a = mistura(a, V(0.4, 1.5, -116), inOutExpo(clamp((t - 36.0) / 0.3)));
      a = mistura(a, V(0.5, 1.4, Z_PARA + 12), inOutExpo(clamp((t - 37.25) / 0.25)) * (1 - inOutExpo(clamp((t - 37.75) / 0.25))));
      p.y += 0.08 * smooth(33.6, 34, t) * (1 - smooth(35.4, 35.9, t)) - 0.05 * smooth(36.2, 36.5, t);
      fov = lerp(64, 58, smooth(29.8, 30.6, t)) + 6 * smooth(35.9, 36.3, t);
    } else if (t < 43.65) { // corre até a porta e entra
      const k = smooth(38.0, 41.0, t), ent = smooth(42.8, 43.55, t);
      p = V(lerp(0.0, -7.0, k), 1.62, lerp(Z_PARA, ZD, k)); p.x = lerp(p.x, -8.2, smooth(42.5, 42.85, t)); p.x = lerp(p.x, -10.6, ent);
      a = mistura(V(-4, 1.5, Z_PARA - 10), V(-9.2, 1.4, ZD), smooth(38.0, 38.6, t));
      a = mistura(a, V(-15.5, 1.4, ZD), ent);
      a = mistura(a, V(-6.5, 1.3, ZD - 3), inOutExpo(clamp((t - 39.6) / 0.25)) * (1 - inOutExpo(clamp((t - 40.1) / 0.25))) * 0.9);
      fov = 64 + 8 * smooth(39.5, 41, t) * (1 - ent);
    } else if (t < 55.3) { // dentro do pet shop
      const vira = inOutExpo(clamp((t - 43.65) / 0.35)), volta = inOutExpo(clamp((t - 44.55) / 0.45));
      const senta = smooth(45.3, 46.5, t), bot = 0.35 * expoOut(clamp((t - 54.75) / 0.25)) * (t > 54.75);
      p = V(lerp(-10.6, -9.65, smooth(43.7, 44.15, t)) - 0.15 * senta + 0.03 * Math.sin(t * 0.8) - bot * 0.6, lerp(1.62, 0.92, senta) + 0.02 * Math.sin(t * 2.6) - bot * 0.2, ZD + 0.04 * Math.sin(t * 0.55));
      a = mistura(V(-15.5, 1.4, ZD), V(-5, 1.3, ZD), vira);
      a = mistura(a, V(-15.5, 0.9, ZD + 0.3), volta);
      a = mistura(a, V(-10.6, 0.6, ZD - 0.2), smooth(46.9, 47.4, t) * (1 - smooth(48.3, 48.7, t)));
      const cabC = V(CAO0.x + 0.1, 0.62, CAO0.z + 0.6);
      a = mistura(a, V(-14.0, 0.8, -105.0), smooth(49.7, 50.6, t) * 0.6);
      a = mistura(a, cabC, smooth(50.4, 51.5, t));
      fov = lerp(60, 47, smooth(50.6, 54.4, t)) + 14 * expoOut(clamp((t - 54.75) / 0.25)) * (t > 54.75);
    } else { // levanta, abre a porta… e a horda está lá
      const vira = inOutExpo(clamp((t - 55.35) / 0.35)), sobe = smooth(55.4, 55.9, t);
      p = V(lerp(-9.95, -9.8, sobe) + 0.9 * smooth(56.4, 57.0, t), lerp(0.75, 1.62, sobe), ZD - 0.1);
      a = mistura(V(-13.6, 0.7, -105.4), V(-5, 1.5, ZD), vira);
      a = mistura(a, V(-6.4, 1.55, ZD - 0.4), smooth(56.3, 56.8, t));
      p.x -= 0.6 * expoOut(clamp((t - 57.25) / 0.3)) * (t > 57.25);
      fov = 66 + 6 * smooth(56.4, 57.0, t);
    }
    return { p, a, fov };
  }
  const tremor = (t) => {
    let s = 0;
    s += 1.3 * Math.exp(-Math.max(0, t - 7.05) * 4) * (t > 7.05);
    s += 1.6 * Math.exp(-Math.max(0, t - 31.08) * 5) * (t > 31.08);
    s += 0.8 * Math.exp(-Math.max(0, t - 44.15) * 5) * (t > 44.15);
    s += 1.4 * Math.exp(-Math.max(0, t - 54.8) * 3) * (t > 54.8);
    s += 0.7 * Math.exp(-Math.max(0, t - 57.25) * 3) * (t > 57.25);
    s += 0.25 * smooth(49.6, 50.5, t) * (1 - smooth(54.6, 55, t));
    return s;
  };
  function poseCamera(t) {
    const c = cam(t), b = balanco(t);
    const s = tremor(t), mao = 0.03;
    const off = V(b.x + ruido(t, 0.7) * mao + ruido(t + 9, 18) * 0.025 * s, b.y + ruido(t + 3, 0.6) * mao + ruido(t + 5, 17) * 0.025 * s, 0);
    const dir = c.a.clone().sub(c.p).normalize();
    const dir2 = dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.5) * 0.03 + ruido(t + 21, 2.2) * 0.008 + ruido(t + 11, 15) * 0.012 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.45) * 0.022 + ruido(t + 23, 2.0) * 0.006 + ruido(t + 13, 14) * 0.01 * s);
    const golpeRoll = -0.18 * smooth(30.5, 30.95, t) * (1 - smooth(31.0, 31.15, t)) + 0.14 * smooth(31.0, 31.12, t) * (1 - smooth(31.5, 32.0, t));
    return { p: c.p.clone().add(off), dir: dir2, fov: c.fov, roll: ruido(t + 7, 0.4) * 0.035 + ruido(t + 17, 12) * 0.02 * s + (b.x || 0) * 0.6 + golpeRoll };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(62, 1080 / 1920, 0.05, 3000);

  // ---------- pós: brilho + passe final (borrão de movimento, aberração, vinheta, grão, cor) ----------
  const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(1080, 1920);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(540, 960), 0.35, 0.5, 0.92); composer.addPass(bloom);
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0 }, uVin: { value: 1.0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur; uniform float uT,uAb,uVin; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=vUv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w; c=mix(c,c*vec3(0.97,1.03,0.95),.6);
        vec2 q=vUv-.5; q.x*=0.62; float v=smoothstep(.75,.18,length(q)); c*=mix(1.,v,.32*uVin);
        c+=(h(vUv*vec2(1080.,1920.)+fract(uT*7.))-.5)*.04;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  const ePreto = document.getElementById("preto");
  const falaEm = (t) => { for (const f of T.falas) if (t >= f.ini && t < f.ini + f.dur) { const i = Math.floor((t - f.ini) * 30); return f.boca[Math.min(i, f.boca.length - 1)] || 0; } return 0; };
  const voa = (o, de, para, k, alt) => { o.position.copy(de).lerp(para, k); o.position.y += alt * 4 * k * (1 - k); };

  // ---------- quadro ----------
  function quadro(t) {
    t = clamp(t, 0, DUR);
    ceuMat.uniforms.uT.value = t;
    fogos.forEach((s, i) => { const f = 1 + 0.18 * Math.sin(t * 13 + s.userData.f * 7) + 0.1 * Math.sin(t * 29 + i); s.scale.set(s.userData.base * 0.6 * f, s.userData.base * f, 1); });
    fumacaSpr.forEach((s) => { const d = s.userData, u = ((t * 0.05 + d.k * 0.25) % 1); s.position.set(d.x + u * 10, d.y + 2 + u * 40, d.z - u * 6); s.scale.setScalar(d.s * (0.6 + u * 1.6)); s.material.opacity = 0.75 * Math.sin(u * Math.PI); });
    // dentro do pet shop: menos luz de fora, luz da loja
    const dentro = t > 43.3 && t < 56.3;
    hemi.intensity = dentro ? 1.3 : 3.3; sol.intensity = dentro ? 0.5 : 2.8;
    const pisca = t > 49.6 && t < 55.3 ? (Math.sin(t * 31) + Math.sin(t * 13.7) > -1.0 ? 1 : 0.35) : 1;
    luzPet.intensity = dentro ? 7 * pisca : 2; luzJan.intensity = dentro ? 4 : 0;
    portaG.rotation.y = anguloPorta(t);
    // zumbis
    for (const Z of zumbis) { const m = Z.mov(t); const b = Z.b; b.raiz.visible = m.vis ?? true; if (!b.raiz.visible) continue;
      b.raiz.position.copy(m.p);
      const alvo = camera.position; const ang = Math.atan2(alvo.x - m.p.x, alvo.z - m.p.z); b.raiz.rotation.set(0, ang, 0);
      let p;
      if (m.corre) { p = corrida(t * 11, 1.0); p.boca = 0.9; p.beX -= 0.4; p.bdX -= 0.4; p.cz = 0.2; }
      else p = arrasta(t, Z.f, m.anda ?? 1);
      if (m.bote) { p.beX = lerp(p.beX, -1.75, m.bote); p.bdX = lerp(p.bdX, -1.75, m.bote); p.tx = lerp(p.tx, 0.55, m.bote); p.boca = lerp(p.boca, 1.2, m.bote); p.cx = lerp(p.cx, -0.2, m.bote); }
      if (m.cai) { b.raiz.rotation.x = -1.45 * m.cai; b.raiz.position.y = 0.05 * m.cai; if (m.cai > 0.2) { p.beX = -2.8; p.bdX = -2.6; p.peX = -0.4; p.boca = 0.2; p.cx = -0.4; } }
      if (Z === grandao && t > 30.3 && t < 31.1) { p.beX = -1.9; p.bdX = -1.8; p.boca = 1.1; }
      pose(b, p); }
    // cachorro
    { let pos = CAO0.clone(), rot = 0.7, crouch = 0, pulo = 0;
      const k = clamp((t - 54.7) / 0.45); if (t > 54.7) { pulo = k; pos.lerp(V(-11.1, 0, ZD - 0.1), expoOut(k)); pos.y = 0.7 * 4 * k * (1 - k) + 0.25 * k; }
      crouch = smooth(52.6, 53.6, t) * (1 - pulo);
      cao.position.copy(pos); cao.rotation.set(-0.35 * pulo, Math.atan2(camera.position.x - pos.x, camera.position.z - pos.z), 0);
      cao.visible = t > 43 && t < 56.5;
      caoQ.cab.rotation.x = 0.35 * crouch - 0.4 * pulo + 0.05 * Math.sin(t * 2); caoQ.cab.position.y = 0.7 - 0.12 * crouch;
      caoQ.corpo.position.y = 0.48 - 0.12 * crouch; caoQ.corpo.rotation.x = Math.PI / 2 + 0.15 * crouch;
      caoQ.pernas.forEach((g, i) => { g.rotation.x = (i < 2 ? -1.2 : 0.9) * pulo + (i < 2 ? 0.25 : -0.35) * crouch; g.position.y = 0.42 - 0.1 * crouch; });
      const rosna = t > 49.6 ? 0.5 + 0.5 * Math.abs(Math.sin(t * 9)) : 0.15; caoQ.boca.scale.set(1, 0.3 + rosna * (1 + 0.6 * crouch + pulo), 1);
      caoQ.olhos.forEach((o) => { o.material.opacity = t > 49.6 ? 0.7 + 0.3 * Math.sin(t * 6) : 0.5; o.scale.setScalar(t > 50.3 ? 0.12 : 0.08); });
      caoQ.rabo.rotation.x = -0.8 + 0.15 * Math.sin(t * 3); }
    // câmera
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    aplicaCamera(poseCamera(Math.max(0, t - 1 / 60)), camAnt);
    const pAnt = camAnt.position.clone().add(camAnt.getWorldDirection(V(0, 0, 0)).multiplyScalar(10)).project(camera);
    final.uniforms.uBlur.value.set(clamp(-pAnt.x * 0.5, -0.12, 0.12), clamp(-pAnt.y * 0.5, -0.12, 0.12));
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.003 + 0.012 * clamp(tremor(t) * 0.5);
    final.uniforms.uVin.value = dentro ? 1.2 : 1.0;
    // poeira presa à câmera
    const cp = camera.position;
    for (let i = 0; i < NC; i++) { const S = 20; let x = poBase[i * 3] * S + t * 0.5, y = poBase[i * 3 + 1] * 10 - t * 0.15, z = poBase[i * 3 + 2] * S + t * 0.2;
      poPos[i * 3] = ((x - cp.x + S * 10) % S) - S / 2 + cp.x + Math.sin(t + i) * 0.1; poPos[i * 3 + 1] = ((y - cp.y + 100) % 10) - 5 + cp.y; poPos[i * 3 + 2] = ((z - cp.z + S * 10) % S) - S / 2 + cp.z; }
    poGeo.attributes.position.needsUpdate = true;
    // braços do POV
    bE.g.visible = bD.g.visible = false; baguete.visible = false; bagMundo.visible = false;
    const OD = V(0.34, -0.62, 0.1), OE = V(-0.34, -0.62, 0.1);
    let mD = null, mE = null, rotB = V(-0.9, 0, 0.35);
    if (t < 8.75) { // segura a baguete e levanta a mão livre
      const ab = smooth(1.6, 2.6, t), med = smooth(5.0, 5.6, t);
      mD = V(0.2, -0.42 + 0.04 * med, -0.38); mE = ab > 0.01 ? V(-0.16, lerp(-0.6, -0.22, ab) + 0.08 * med, lerp(-0.3, -0.48, ab)) : null;
      if (mE) { mE.x += 0.03 * Math.sin(t * 6) * med; }
      rotB = V(-0.7, 0.2, 0.4 + 0.25 * med);
    }
    if ((t >= 11.7 && t < 30.3) || (t >= 38 && t < 41.0) || (t >= 55.5)) { const b = balanco(t); if (b.corre) { const s = Math.sin(b.fase); mD = V(0.2, -0.42 + 0.08 * s, -0.28 - 0.12 * s); mE = V(-0.2, -0.42 - 0.08 * s, -0.28 + 0.12 * s); rotB = V(-1.1 + 0.3 * s, 0, 0.3); } }
    if (t >= 30.3 && t < 38) { // baguetada e vitória
      const arma = smooth(30.35, 30.9, t), bate = smooth(30.98, 31.12, t), volta = smooth(31.5, 32.2, t), ergue = smooth(33.6, 34.0, t) * (1 - smooth(35.4, 35.9, t));
      mD = V(lerp(0.2, 0.38, arma), lerp(-0.42, -0.02, arma), lerp(-0.35, -0.22, arma)); mD.lerp(V(-0.12, -0.3, -0.52), bate); mD.lerp(V(0.18, -0.4, -0.38), volta); mD.lerp(V(0.1, 0.12, -0.42), ergue);
      rotB = V(lerp(-0.9, -0.2, arma), 0, lerp(0.35, -0.9, arma)); rotB.lerp(V(-1.4, 0, 1.4), bate); rotB.lerp(V(-0.9, 0, 0.35), volta); rotB.lerp(V(0.1, 0, 0.1 + 0.15 * Math.sin(t * 12)), ergue);
      mE = V(-0.2, -0.5, -0.3); }
    if (t >= 41.0 && t < 42.6) { const bat = Math.abs(Math.sin((t - 41) * 14)) * 0.05; mE = V(-0.13, -0.08, -0.34 - bat); mD = V(0.14, -0.06, -0.36 - bat * 0.7); rotB = V(-0.2, 0, 0.6); }
    if (t >= 43.8 && t < 44.4) { const em = smooth(43.85, 44.1, t); mE = V(-0.14, -0.1, lerp(-0.25, -0.42, em)); mD = V(0.15, -0.12, lerp(-0.25, -0.4, em)); rotB = V(-0.3, 0, 0.5); }
    if (t >= 46.5 && t < 48.9) { const ol = smooth(46.6, 47.2, t), joga = smooth(48.35, 48.6, t); mD = V(lerp(0.2, 0.06, ol), lerp(-0.5, -0.17, ol) + 0.15 * joga, lerp(-0.3, -0.42, ol)); rotB = V(lerp(-1.2, -1.5, ol), 0.2, lerp(0.3, 1.4, ol) - 1.6 * joga); }
    if (t >= 55.9 && t < 56.5) { const ab = smooth(55.95, 56.25, t); mD = V(0.1, -0.15, lerp(-0.3, -0.45, ab)); }
    const temBag = t < 48.6;
    if (mD) { bD.set(OD, mD); if (temBag) { baguete.visible = true; baguete.position.copy(mD); baguete.rotation.set(rotB.x, rotB.y, rotB.z); } }
    if (mE) bE.set(OE, mE);
    if (t >= 48.6) { bagMundo.visible = true; const de = V(-10.4, 0.6, ZD - 0.3), para = V(-12.6, 0.05, ZD + 0.9); const k = clamp((t - 48.6) / 0.35); voa(bagMundo, de, para, k, 0.5); bagMundo.rotation.set(1.57 * k + 0.2, 0.5, 2.5 * k); }
    // migalhas da baguetada
    migalhas.forEach((m) => { const k = t - 31.08; m.visible = k > 0 && k < 1.2; if (!m.visible) return; const c = V(0.25, 1.85, Z_PARA - 2.5); m.position.set(c.x + m.userData.v.x * k, Math.max(0.02, c.y + m.userData.v.y * k - 4.9 * k * k), c.z + m.userData.v.z * k); });
    // preto do fim
    ePreto.style.opacity = t >= T.preto ? 1 : 0;
    composer.render();
  }
  return { quadro };
}
