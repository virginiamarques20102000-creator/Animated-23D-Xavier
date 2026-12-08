// O fim do mundo — POV estilo trailer, 62 s, 1080x1920. three.js puro; o tempo vem de tempo.json (mesmo arquivo do som).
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
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.95;

  const scene = new THREE.Scene();
  const FOGC = new THREE.Color("#c06a3a");
  scene.fog = new THREE.Fog(FOGC, 25, 430);
  const camera = new THREE.PerspectiveCamera(62, 1080 / 1920, 0.05, 5000);
  scene.add(camera);

  const hemi = new THREE.HemisphereLight("#ffb588", "#8a5a45", 3.4); scene.add(hemi);
  const sol = new THREE.DirectionalLight("#ffc090", 3.2); sol.position.set(-120, 300, -500); scene.add(sol);
  const preench = new THREE.PointLight("#ffe2c8", 1.3, 6, 1.6); camera.add(preench); preench.position.set(0.3, 0.6, 0.5);
  const fogoLuz = [V(-6, 3, -10), V(6.5, 4, -22), V(-5, 3, -38), V(0, 6, 4)].map((o) => { const l = new THREE.PointLight("#ff7a30", 160, 30, 1.6); l.userData.o = o; scene.add(l); return l; });
  const flashLuz = new THREE.PointLight("#ffb060", 0, 0, 1.4); scene.add(flashLuz);

  // ---------- céu ----------
  const ceuMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uT: { value: 0 }, uAst: { value: V(0, 0.36, -0.93) }, uBranco: { value: 0 }, uFlash: { value: 0 }, uFlashDir: { value: V(0.0, 0.03, -1).normalize() } },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT,uBranco,uFlash; uniform vec3 uAst,uFlashDir; varying vec3 vD;
      float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*nz(p);p*=2.03;a*=.5;}return s;}
      void main(){ vec3 d=normalize(vD); float e=clamp(d.y,0.,1.);
        vec3 hor=vec3(1.15,0.62,0.26), mid=vec3(0.95,0.36,0.14), top=vec3(0.42,0.16,0.12);
        vec3 c=mix(hor,mid,smoothstep(0.,.22,e)); c=mix(c,top,smoothstep(.2,.75,e));
        vec2 uv=d.xz/(d.y+.25)*1.6; float cl=fbm(uv*1.3+vec2(uT*.02,uT*.035));
        float sm=smoothstep(.45,.8,cl); c=mix(c, c*0.35+vec3(0.05,0.02,0.02), sm*smoothstep(0.02,.25,e)*0.85);
        float a=max(dot(d,normalize(uAst)),0.); c+=vec3(1.,.55,.2)*pow(a,24.)*0.9+vec3(1.,.35,.1)*pow(a,4.)*0.25;
        float f=max(dot(d,uFlashDir),0.); c+=vec3(1.,.8,.55)*pow(f,5.)*uFlash*4.0 + vec3(1.,.6,.3)*uFlash*0.6*(1.-e);
        c=mix(c,vec3(1.,.97,.9)*2.0,uBranco);
        if(d.y<0.) c=mix(hor*0.6,vec3(0.12,0.05,0.03),smoothstep(0.,-.2,d.y));
        gl_FragColor=vec4(c,1.); }`,
  });
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(3000, 48, 24), ceuMat); ceu.renderOrder = -10; scene.add(ceu);

  // ---------- asteroide ----------
  const texRocha = canvasTex(512, 256, (g, w, h) => {
    const R = rng(3); g.fillStyle = "#4a3a33"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { const v = 40 + R() * 70 | 0; g.fillStyle = `rgba(${v},${v * 0.8 | 0},${v * 0.7 | 0},0.35)`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 14, 0, 7); g.fill(); }
    for (let i = 0; i < 70; i++) { const x = R() * w, y = R() * h, r = 4 + R() * 22; g.strokeStyle = "rgba(20,12,10,0.6)"; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); g.fillStyle = "rgba(15,10,8,0.35)"; g.fill(); }
  });
  const astGeo = new THREE.IcosahedronGeometry(1, 5);
  { const p = astGeo.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 1 + 0.16 * n1(v.x * 2.1 + 5) * n1(v.y * 2.3 + 9) + 0.08 * n1(v.z * 5 + 1); v.multiplyScalar(k); p.setXYZ(i, v.x, v.y, v.z); } astGeo.computeVertexNormals(); }
  const astMat = new THREE.MeshStandardMaterial({ map: texRocha, roughness: 1, emissive: new THREE.Color("#ff5a10"), emissiveIntensity: 1.6, fog: false });
  astMat.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n vec3 nn=normalize(vNormal); float msk=smoothstep(0.0,0.9, nn.z*0.7 - nn.y*0.6 + 0.25*sin(nn.x*11.+nn.y*7.)); totalEmissiveRadiance *= msk*msk*2.4 + 0.15;"); };
  const asteroide = new THREE.Group(); scene.add(asteroide);
  const astMesh = new THREE.Mesh(astGeo, astMat); asteroide.add(astMesh);
  const aditivo = (cor, mapa = texBrilho, op = 1) => new THREE.SpriteMaterial({ map: mapa, color: cor, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op, fog: false });
  const astBrilho = new THREE.Sprite(aditivo("#ff7a30", texBrilho, 0.9)); astBrilho.scale.set(9, 9, 1); asteroide.add(astBrilho);
  const caudaMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide,
    uniforms: { uT: { value: 0 } },
    vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT; varying vec2 vU; float h(float x){return fract(sin(x*91.7)*437.5);} void main(){ float a=(1.-vU.y); float s=0.6+0.4*sin(vU.x*40.+uT*3.+vU.y*20.); vec3 c=mix(vec3(1.,.9,.6),vec3(1.,.35,.08),vU.y); gl_FragColor=vec4(c*a*a*s*1.2, a*a); }` });
  const cauda = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 0.25, 14, 24, 1, true), caudaMat); cauda.position.y = 7; asteroide.add(cauda);
  const DIR_AST = V(0.0, 0.34, -0.94).normalize();
  const DIR_VIAGEM = V(0.15, -0.5, 0.85).normalize(); // de onde vem: a cauda aponta para trás
  cauda.quaternion.setFromUnitVectors(V(0, 1, 0), DIR_VIAGEM.clone().negate());
  cauda.position.copy(DIR_VIAGEM.clone().multiplyScalar(-7));
  function posAsteroide(t) {
    const D = t < 46 ? lerp(1500, 900, t / 46) : lerp(900, 120, smooth(46, 52.6, t) ** 1.6);
    const R = t < 46 ? lerp(95, 130, t / 46) : lerp(130, 190, smooth(46, 52.6, t));
    return { p: DIR_AST.clone().multiplyScalar(D).add(V(0, 0, -60)), r: R };
  }
  // meteoros cruzando o céu
  const meteoros = [];
  { const R = rng(11); for (let i = 0; i < 22; i++) {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.0, 1.0, 1, 6, 1, true), new THREE.MeshBasicMaterial({ color: "#ffd9a0", blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false }));
      const b = new THREE.Sprite(aditivo("#ffb060")); m.add(b); b.position.y = -0.5; b.scale.set(0.12, 0.012, 1);
      scene.add(m); meteoros.push({ m, b, t0: 3 + R() * 50, dur: 1.4 + R() * 1.4, a: V(-400 + R() * 800, 380 + R() * 200, -500 - R() * 600), v: V(-60 + R() * 120, -260 - R() * 80, 40 + R() * 60), len: 50 + R() * 70, w: 1.2 + R() * 1.4 });
    } }
  // meteoro que atinge o prédio (20,3 s) e o da explosão distante (10,5 s)
  const IMPACTOS = [{ t: 20.3, alvo: V(-11, 14, -52), de: V(-140, 300, -260) }, { t: 10.5, alvo: V(6, 0, -1300), de: V(-200, 900, -1500) }];
  for (const I of IMPACTOS) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.0, 1, 1, 8, 1, true), new THREE.MeshBasicMaterial({ color: "#fff0c0", blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); const b = new THREE.Sprite(aditivo("#ffc070")); m.add(b); b.position.y = -0.5; scene.add(m); I.m = m; I.b = b; }

  // ---------- cidade ----------
  const R = rng(42);
  const texJanelas = (aceso) => canvasTex(128, 256, (g, w, h) => {
    const Rr = rng(aceso ? 5 : 9); g.fillStyle = aceso ? "#000" : "#b3a090"; g.fillRect(0, 0, w, h);
    for (let y = 8; y < h - 6; y += 16) for (let x = 6; x < w - 6; x += 20) {
      const on = Rr() < 0.035; if (aceso) { g.fillStyle = on ? `rgba(255,${150 + Rr() * 60 | 0},70,1)` : "#000"; } else { const v = 55 + Rr() * 35 | 0; g.fillStyle = `rgb(${v},${v * 0.9 | 0},${v * 0.95 | 0})`; }
      g.fillRect(x, y, 13, 10);
    }
  });
  const tJan = texJanelas(false), tJanE = texJanelas(true);
  for (const t of [tJan, tJanE]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; }
  const corPredio = ["#f2e2d2", "#d9cfc8", "#ecd6c0", "#c8c0bc", "#e6d2c6", "#fff0e0"];
  const fogos = []; const fumacas = [];
  function predio(x0, x1, z0, z1, hgt, queimando) {
    const w = Math.abs(x1 - x0), d = Math.abs(z1 - z0);
    const geo = new THREE.BoxGeometry(w, hgt, d);
    const uv = geo.attributes.uv, nrm = geo.attributes.normal;
    for (let i = 0; i < uv.count; i++) { const ax = Math.abs(nrm.getX(i)) > 0.5 ? d : w; uv.setXY(i, uv.getX(i) * ax / 7, uv.getY(i) * hgt / 7); }
    const mat = new THREE.MeshLambertMaterial({ color: corPredio[(R() * corPredio.length) | 0], map: tJan, emissive: "#ff8a40", emissiveMap: tJanE, emissiveIntensity: 0.4 });
    const m = new THREE.Mesh(geo, mat); m.position.set((x0 + x1) / 2, hgt / 2, (z0 + z1) / 2); scene.add(m);
    if (queimando) {
      const fx = x0 > 0 ? Math.min(x0, x1) - 0.3 : Math.max(x0, x1) + 0.3;
      for (let k = 0; k < 2; k++) { const y = 6 + R() * (hgt - 10), z = lerp(z0, z1, 0.2 + R() * 0.6); const base = 4 + R() * 4; for (let j = 0; j < 3; j++) { const s = new THREE.Sprite(aditivo("#ffffff", texFogo, 0.6)); s.position.set(fx, y + j * base * 0.25, z + (j - 1) * base * 0.3); s.userData = { base: base * (1 - j * 0.2), f: R() * 10 }; scene.add(s); fogos.push(s); } }
      fumacas.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, y: hgt, s: 18 + R() * 16 });
    }
    return m;
  }
  for (const lado of [-1, 1]) {
    let z = 40;
    while (z > -430) { const larg = 12 + R() * 16, alt = (z > -60 ? 14 + R() * 30 : 18 + R() * 60), prof = 14 + R() * 18; const x0 = lado * (9 + R() * 1.5);
      if (!(lado === -1 && z < -44 && z > -64)) predio(x0, x0 + lado * prof, z, z - larg, alt, R() < 0.32 || (z < 0 && z > -40 && R() < 0.5));
      z -= larg + 2 + R() * 4; }
  }
  // prédio que é atingido (esquerda, z -44..-64)
  const alvo = predio(-9.5, -27, -44, -63, 46, false);
  // fundo distante: silhuetas
  for (let i = 0; i < 70; i++) { let x = (R() - 0.5) * 1400; if (Math.abs(x) < 160) x += Math.sign(x || 1) * 160; const z = -520 - R() * 500, h = 30 + R() * 140; const m = new THREE.Mesh(new THREE.BoxGeometry(20 + R() * 40, h, 20 + R() * 30), new THREE.MeshBasicMaterial({ color: "#3a1a12", fog: true })); m.position.set(x, h / 2, z); scene.add(m); }
  // rua
  const texAsfalto = canvasTex(256, 1024, (g, w, h) => { const Rr = rng(2); g.fillStyle = "#4a403c"; g.fillRect(0, 0, w, h); for (let i = 0; i < 6000; i++) { const v = 45 + Rr() * 45 | 0; g.fillStyle = `rgb(${v},${v * 0.92 | 0},${v * 0.9 | 0})`; g.fillRect(Rr() * w, Rr() * h, 2, 2); } g.fillStyle = "#c9b27a"; for (let y = 0; y < h; y += 128) { g.fillRect(w * 0.25 - 3, y, 6, 64); g.fillRect(w * 0.75 - 3, y, 6, 64); } for (let i = 0; i < 14; i++) { g.strokeStyle = "rgba(10,8,8,0.8)"; g.lineWidth = 2; g.beginPath(); let x = Rr() * w, y = Rr() * h; g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (Rr() - 0.5) * 40; y += Rr() * 30; g.lineTo(x, y); } g.stroke(); } });
  texAsfalto.wrapS = texAsfalto.wrapT = THREE.RepeatWrapping; texAsfalto.repeat.set(1, 30);
  const rua = new THREE.Mesh(new THREE.PlaneGeometry(14, 480), new THREE.MeshLambertMaterial({ map: texAsfalto })); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0, -200); scene.add(rua);
  for (const lado of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(3, 0.18, 480), new THREE.MeshLambertMaterial({ color: "#5a504a" })); c.position.set(lado * 8.4, 0.09, -200); scene.add(c); }
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshLambertMaterial({ color: "#2a1712" })); chao.rotation.x = -Math.PI / 2; chao.position.y = -0.02; scene.add(chao);
  // postes
  for (let z = 10; z > -400; z -= 24) for (const lado of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 7, 6), new THREE.MeshLambertMaterial({ color: "#2a2a2c" })); p.position.set(lado * 7.3, 3.5, z); scene.add(p); const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.25), p.material); b.position.set(lado * 6.6, 7, z); scene.add(b); }
  // carros abandonados
  const piscas = [];
  function carro(x, z, rot, cor) {
    const g = new THREE.Group(); const m = new THREE.MeshLambertMaterial({ color: cor });
    const c = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.7, 4.2), m); c.position.y = 0.65; g.add(c);
    const tp = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.55, 2.2), new THREE.MeshLambertMaterial({ color: "#1c1e22" })); tp.position.set(0, 1.25, -0.2); g.add(tp);
    const rodaG = new THREE.CylinderGeometry(0.34, 0.34, 0.25, 12), rm = new THREE.MeshLambertMaterial({ color: "#111" });
    for (const [a, b] of [[-0.85, 1.3], [0.85, 1.3], [-0.85, -1.3], [0.85, -1.3]]) { const r = new THREE.Mesh(rodaG, rm); r.rotation.z = Math.PI / 2; r.position.set(a, 0.34, b); g.add(r); }
    for (const s of [-0.7, 0.7]) { const l = new THREE.Sprite(aditivo("#ff9a30")); l.scale.set(0.7, 0.7, 1); l.position.set(s, 0.75, -2.15); g.add(l); piscas.push({ l, f: R() }); }
    g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
  }
  const cores = ["#7a1f1f", "#2d3e5c", "#c9c3b8", "#3d3d40", "#6b5a2a", "#22442e"];
  for (let z = 6; z > -122; z -= 7 + R() * 8) { const lado = R() < 0.5 ? -1 : 1; carro(lado * (3 + R() * 1.8), z, (R() - 0.5) * 0.9 + (R() < 0.3 ? Math.PI : 0), cores[(R() * cores.length) | 0]); }
  carro(-1.2, -60, 1.1, "#5c2a20"); carro(3.0, -24, 0.4, "#2d3e5c");

  // ---------- entrada do metrô (abrigo) ----------
  const ZM = -128;
  const concreto = new THREE.MeshLambertMaterial({ color: "#6e6862" });
  const parede = (w, h, d, x, y, z, m = concreto) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); scene.add(b); return b; };
  parede(5.2, 4.6, 1, -4.6, 2.3, ZM); parede(5.2, 4.6, 1, 4.6, 2.3, ZM); parede(4.0, 1.4, 1, 0, 3.9, ZM); parede(14.6, 0.5, 6, 0, 4.85, ZM - 2.5);
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(8, 1.1), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 140, (g, w, h) => { g.fillStyle = "#11307a"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.font = "800 92px Montserrat"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("METRÔ  •  ABRIGO", w / 2, h / 2 + 6); }) }));
  placa.position.set(0, 5.6, ZM + 0.55); scene.add(placa);
  const giroflex = []; for (const x of [-3.4, 3.4]) { const s = new THREE.Sprite(aditivo("#ff2a1a")); s.scale.set(2.5, 2.5, 1); s.position.set(x, 4.4, ZM + 0.7); scene.add(s); giroflex.push(s); }
  // escada: túnel descendo
  const ZE = ZM - 13, YE = -4.6;
  const degraus = new THREE.Group(); scene.add(degraus);
  for (let i = 0; i < 26; i++) { const k = i / 26; const d = new THREE.Mesh(new THREE.BoxGeometry(4, 0.18, 0.5), new THREE.MeshLambertMaterial({ color: i % 2 ? "#5b5650" : "#66605a" })); d.position.set(0, lerp(0, YE, k) - 0.09, ZM - 0.5 - k * 13); degraus.add(d); }
  const tunelMat = new THREE.MeshLambertMaterial({ color: "#c8bcb0" });
  parede(0.4, 9, 14, -2.2, -1.2, ZM - 7, tunelMat); parede(0.4, 9, 14, 2.2, -1.2, ZM - 7, tunelMat);
  const teto = parede(4.8, 0.4, 14, 0, 0, ZM - 7, tunelMat); teto.rotation.x = -Math.atan2(4.6, 13); teto.position.y = 2.3;
  parede(4.8, 6, 0.4, 0, YE + 1, ZE - 0.5, tunelMat);
  const luzEmerg = new THREE.PointLight("#ffb48a", 0, 16, 1.4); const luzEmerg2 = new THREE.PointLight("#ff4a2a", 0, 12, 1.5); luzEmerg2.position.set(-1.5, -0.5, ZM - 5); scene.add(luzEmerg2); luzEmerg.position.set(0, -1.6, ZM - 9); scene.add(luzEmerg);
  const lampada = new THREE.Sprite(aditivo("#ff3a20")); lampada.scale.set(0.9, 0.9, 1); lampada.position.set(1.9, -1.2, ZM - 9); scene.add(lampada);
  // porta de aço (enrolar): cai de 3,2 m até 0
  const portaTex = canvasTex(64, 256, (g, w, h) => { g.fillStyle = "#7c8086"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 12) { g.fillStyle = "#4b4e53"; g.fillRect(0, y, w, 3); g.fillStyle = "#a3a7ad"; g.fillRect(0, y + 3, w, 1); } });
  portaTex.wrapT = THREE.RepeatWrapping;
  const porta = new THREE.Mesh(new THREE.BoxGeometry(4.0, 1, 0.12), new THREE.MeshLambertMaterial({ map: portaTex })); porta.geometry.translate(0, -0.5, 0); porta.position.set(0, 3.2, ZM - 0.2); scene.add(porta);
  const feixeMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uI: { value: 0 } },
    vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uI; varying vec2 vU; void main(){ float a=(1.-vU.y)*smoothstep(0.,.25,vU.x)*smoothstep(1.,.75,vU.x); gl_FragColor=vec4(vec3(1.,.82,.6)*a*uI, a*uI); }` });
  const feixe = new THREE.Mesh(new THREE.PlaneGeometry(4, 9), feixeMat); feixe.geometry.translate(0, -4.5, 0); feixe.position.set(0, 0.6, ZM - 0.3); feixe.rotation.x = -1.1; scene.add(feixe);
  const fresta = new THREE.Mesh(new THREE.PlaneGeometry(4, 1), new THREE.MeshBasicMaterial({ color: "#ffe8c8", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); fresta.geometry.translate(0, 0.5, 0); fresta.position.set(0, 0, ZM - 0.35); scene.add(fresta);
  const alturaPorta = (t) => t < 42 ? 3.2 : t < 45 ? lerp(3.2, 1.35, (t - 42) / 3) : t < 52.6 ? lerp(1.35, 0.0, (t - 45) / 7.6) : 0;

  // ---------- partículas: cinza e brasas ----------
  const NC = 2600, cinzaGeo = new THREE.BufferGeometry(), cinzaBase = new Float32Array(NC * 3), cinzaPos = new Float32Array(NC * 3);
  for (let i = 0; i < NC * 3; i++) cinzaBase[i] = R();
  cinzaGeo.setAttribute("position", new THREE.BufferAttribute(cinzaPos, 3));
  const cinza = new THREE.Points(cinzaGeo, new THREE.PointsMaterial({ map: texBrilho, color: "#c9b8ac", size: 0.035, transparent: true, opacity: 0.8, depthWrite: false })); cinza.frustumCulled = false; scene.add(cinza);
  const NB = 500, brasaGeo = new THREE.BufferGeometry(), brasaPos = new Float32Array(NB * 3);
  brasaGeo.setAttribute("position", new THREE.BufferAttribute(brasaPos, 3));
  const brasas = new THREE.Points(brasaGeo, new THREE.PointsMaterial({ map: texBrilho, color: "#ffa040", size: 0.09, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); brasas.frustumCulled = false; scene.add(brasas);
  const fumacaSpr = [];
  for (const f of fumacas) for (let k = 0; k < 4; k++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texFumaca, color: "#2a1c18", transparent: true, depthWrite: false, opacity: 0.85 })); s.userData = { ...f, k }; scene.add(s); fumacaSpr.push(s); }

  // ---------- explosões ----------
  const exp = {};
  { // distante (cogumelo na linha do horizonte)
    const P = V(6, 0, -1300);
    const domo = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#ffb050", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    domo.position.copy(P); scene.add(domo);
    const anel = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 64), new THREE.MeshBasicMaterial({ color: "#ffd0a0", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    anel.rotation.x = -Math.PI / 2; anel.position.copy(P).setY(3); scene.add(anel);
    const clarao = new THREE.Sprite(aditivo("#fff0d0")); clarao.position.copy(P).setY(40); scene.add(clarao);
    const coluna = []; for (let i = 0; i < 9; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texFumaca, color: "#5a3020", transparent: true, depthWrite: false, fog: false })); s.position.copy(P); scene.add(s); coluna.push(s); }
    exp.longe = { P, domo, anel, clarao, coluna };
  }
  { // perto (meteoro no prédio)
    const P = V(-10.5, 14, -52);
    const bolas = []; const Rr = rng(77);
    for (let i = 0; i < 12; i++) { const s = new THREE.Sprite(aditivo(i % 3 ? "#ff8a30" : "#ffe0a0", texFogo)); s.userData = { o: V((Rr() - 0.3) * 6, (Rr() - 0.4) * 6, (Rr() - 0.5) * 8), s: 5 + Rr() * 6 }; scene.add(s); bolas.push(s); }
    const fum = []; for (let i = 0; i < 10; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texFumaca, color: "#241812", transparent: true, depthWrite: false })); s.userData = { o: V((Rr() - 0.2) * 10, Rr() * 10, (Rr() - 0.5) * 10), s: 10 + Rr() * 10 }; scene.add(s); fum.push(s); }
    const detritos = []; const dg = new THREE.BoxGeometry(1, 1, 1), dm = new THREE.MeshLambertMaterial({ color: "#5a4a42" });
    for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(dg, dm); const sz = 0.2 + Rr() * 0.9; m.scale.set(sz, sz * (0.4 + Rr()), sz); m.userData = { v: V(4 + Rr() * 12, 2 + Rr() * 10, (Rr() - 0.5) * 16), w: V(Rr() * 8, Rr() * 8, Rr() * 8), d: 0.15 + Rr() * 0.1 }; scene.add(m); detritos.push(m); }
    exp.perto = { P, bolas, fum, detritos };
  }

  // ---------- bonecos ----------
  const grad = new THREE.DataTexture(new Uint8Array([80, 80, 80, 255, 170, 170, 170, 255, 255, 255, 255, 255]), 3, 1); grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
  const toon = (c) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad });
  const contorno = new THREE.MeshBasicMaterial({ color: "#0d0907", side: THREE.BackSide });
  function peca(geo, mat, pai, pos) { const m = new THREE.Mesh(geo, mat); if (pos) m.position.copy(pos); const o = new THREE.Mesh(geo, contorno); o.scale.setScalar(1.07); m.add(o); pai.add(m); return m; }
  const texOlho = canvasTex(128, 128, (g, w) => { g.fillStyle = "#fff"; g.beginPath(); g.arc(64, 64, 60, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = "#111"; g.stroke(); g.fillStyle = "#1a120e"; g.beginPath(); g.arc(64, 70, 24, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(56, 60, 7, 0, 7); g.fill(); });
  const texBoca = canvasTex(128, 64, (g, w, h) => { g.fillStyle = "#3a0c0c"; g.beginPath(); g.ellipse(64, 32, 58, 28, 0, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = "#120606"; g.stroke(); g.fillStyle = "#e9e2da"; g.fillRect(30, 6, 68, 8); });
  function boneco({ pele, roupa, calca, cabelo, alt = 1, capacete = false, colete = false, rabo = false }) {
    const raiz = new THREE.Group(), q = {}; scene.add(raiz);
    const P = toon(pele), Rm = toon(roupa), C = toon(calca), H = toon(cabelo);
    q.quadril = new THREE.Group(); q.quadril.position.y = 0.9 * alt; raiz.add(q.quadril);
    peca(new THREE.CapsuleGeometry(0.15, 0.12, 4, 10), C, q.quadril);
    q.tronco = new THREE.Group(); q.tronco.position.y = 0.08; q.quadril.add(q.tronco);
    peca(new THREE.CapsuleGeometry(0.17, 0.34, 4, 12), Rm, q.tronco, V(0, 0.27, 0));
    if (colete) { const c = peca(new THREE.CylinderGeometry(0.19, 0.18, 0.34, 12), toon("#e46a12"), q.tronco, V(0, 0.3, 0)); const f = new THREE.Mesh(new THREE.CylinderGeometry(0.195, 0.195, 0.05, 12), new THREE.MeshBasicMaterial({ color: "#e8e8d0" })); f.position.y = 0.05; c.add(f); }
    q.cabeca = new THREE.Group(); q.cabeca.position.y = 0.66; q.tronco.add(q.cabeca);
    peca(new THREE.CylinderGeometry(0.05, 0.06, 0.1, 8), P, q.cabeca, V(0, -0.06, 0));
    const cab = peca(new THREE.SphereGeometry(0.17, 20, 16), P, q.cabeca, V(0, 0.12, 0)); cab.scale.set(0.95, 1.08, 0.95);
    if (capacete) { peca(new THREE.SphereGeometry(0.185, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), toon("#46512e"), q.cabeca, V(0, 0.16, 0)); }
    else { const h = peca(new THREE.SphereGeometry(0.178, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), H, q.cabeca, V(0, 0.13, -0.01)); h.rotation.x = -0.35;
      if (rabo) { const r = peca(new THREE.CapsuleGeometry(0.06, 0.2, 4, 8), H, q.cabeca, V(0, 0.1, -0.2)); r.rotation.x = 0.6; q.rabo = r; } }
    const olhoM = new THREE.MeshBasicMaterial({ map: texOlho, transparent: true, color: "#cfc8c0" });
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.CircleGeometry(0.045, 20), olhoM); o.position.set(s * 0.062, 0.15, 0.158); o.rotation.y = s * 0.25; q.cabeca.add(o);
      const sb = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.014, 0.01), new THREE.MeshBasicMaterial({ color: "#1a100c" })); sb.position.set(s * 0.062, 0.21, 0.16); sb.rotation.z = s * -0.25; q.cabeca.add(sb); }
    q.boca = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.04), new THREE.MeshBasicMaterial({ map: texBoca, transparent: true })); q.boca.position.set(0, 0.055, 0.165); q.cabeca.add(q.boca);
    const braco = (s) => { const omb = new THREE.Group(); omb.position.set(s * 0.23, 0.48, 0); q.tronco.add(omb);
      peca(new THREE.CapsuleGeometry(0.055, 0.2, 4, 8), Rm, omb, V(0, -0.14, 0));
      const cot = new THREE.Group(); cot.position.y = -0.3; omb.add(cot);
      peca(new THREE.CapsuleGeometry(0.048, 0.2, 4, 8), Rm, cot, V(0, -0.13, 0));
      peca(new THREE.SphereGeometry(0.055, 10, 8), P, cot, V(0, -0.3, 0)); return { omb, cot }; };
    const perna = (s) => { const c = new THREE.Group(); c.position.set(s * 0.09, -0.02, 0); q.quadril.add(c);
      peca(new THREE.CapsuleGeometry(0.075, 0.3, 4, 8), C, c, V(0, -0.2, 0));
      const j = new THREE.Group(); j.position.y = -0.42; c.add(j);
      peca(new THREE.CapsuleGeometry(0.065, 0.3, 4, 8), C, j, V(0, -0.2, 0));
      peca(new THREE.BoxGeometry(0.11, 0.08, 0.22), toon("#1d1d22"), j, V(0, -0.42, 0.05)); return { c, j }; };
    q.bE = braco(1); q.bD = braco(-1); q.pE = perna(1); q.pD = perna(-1);
    const sombra = new THREE.Mesh(new THREE.CircleGeometry(0.4, 20), new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.35, depthWrite: false })); sombra.rotation.x = -Math.PI / 2; sombra.position.y = 0.02; raiz.add(sombra);
    raiz.scale.setScalar(alt);
    return { raiz, q };
  }
  // pose: valores em radianos
  function pose(b, p) {
    const q = b.q; const g = (k, d = 0) => p[k] ?? d;
    q.quadril.position.y = 0.9 + g("desce"); q.quadril.rotation.set(g("qx"), g("qy"), g("qz"));
    q.tronco.rotation.set(g("tx"), g("ty"), g("tz")); q.cabeca.rotation.set(g("cx"), g("cy"), g("cz"));
    q.bE.omb.rotation.set(g("beX"), 0, g("beZ", 0.12)); q.bE.cot.rotation.x = g("beC", -0.2);
    q.bD.omb.rotation.set(g("bdX"), 0, g("bdZ", -0.12)); q.bD.cot.rotation.x = g("bdC", -0.2);
    q.pE.c.rotation.set(g("peX"), 0, 0.03); q.pE.j.rotation.x = g("peJ");
    q.pD.c.rotation.set(g("pdX"), 0, -0.03); q.pD.j.rotation.x = g("pdJ");
    q.boca.scale.set(1, 0.15 + g("boca") * 1.1, 1);
  }
  const corrida = (fase, k = 1) => ({ peX: Math.sin(fase) * 0.8 * k, pdX: -Math.sin(fase) * 0.8 * k, peJ: Math.max(0, -Math.cos(fase)) * 1.2 * k + 0.2, pdJ: Math.max(0, Math.cos(fase)) * 1.2 * k + 0.2,
    beX: -Math.sin(fase) * 0.9 * k, bdX: Math.sin(fase) * 0.9 * k, beC: -1.3, bdC: -1.3, tx: 0.25 * k, desce: -0.04 * Math.abs(Math.cos(fase)) * k });
  const lia = boneco({ pele: "#8d5a3b", roupa: "#e8b020", calca: "#27375e", cabelo: "#1a110c", rabo: true, alt: 0.95 });
  const duarte = boneco({ pele: "#c98e66", roupa: "#4b5a32", calca: "#3d4a2a", cabelo: "#222", capacete: true, colete: true, alt: 1.06 });
  const lanterna = new THREE.Sprite(aditivo("#fff2d0")); lanterna.scale.set(0.8, 0.8, 1); duarte.q.bD.cot.add(lanterna); lanterna.position.y = -0.36;

  // ---------- braços do POV (presos na câmera) ----------
  const mPele = toon("#7a4e34"), mManga = toon("#2a3f66");
  function bracoPOV() { const g = new THREE.Group(); camera.add(g);
    const ante = peca(new THREE.CapsuleGeometry(0.03, 1, 4, 10), mManga, g); const mao = peca(new THREE.SphereGeometry(0.024, 12, 10), mPele, g); mao.scale.set(1.1, 0.8, 1.5);
    const dedos = peca(new THREE.CapsuleGeometry(0.02, 0.05, 3, 6), mPele, mao, V(0, 0, -0.06)); dedos.rotation.x = Math.PI / 2;
    return { g, ante, mao, set(ombro, m) { const d = m.clone().sub(ombro), L = d.length(); this.ante.position.copy(ombro).add(m).multiplyScalar(0.5); this.ante.scale.set(1, (L - 0.06) / 1.09, 1); this.ante.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); this.mao.position.copy(m); this.g.visible = true; } };
  }
  const bE = bracoPOV(), bD = bracoPOV();
  const celular = new THREE.Group(); camera.add(celular);
  { const c = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.15, 0.01), new THREE.MeshLambertMaterial({ color: "#151515" })); celular.add(c);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.138), new THREE.MeshBasicMaterial({ map: canvasTex(132, 276, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#3a0e0a"); q.addColorStop(0.6, "#d0581c"); q.addColorStop(1, "#ffb060"); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = "#ffe0a0"; g.beginPath(); g.arc(w * 0.45, h * 0.35, 16, 0, 7); g.fill(); g.fillStyle = "#e11"; g.beginPath(); g.arc(16, 18, 6, 0, 7); g.fill(); g.fillStyle = "#fff"; g.font = "800 14px Montserrat"; g.fillText("REC", 27, 23); }) }));
    tela.position.z = 0.0056; c.add(tela); }

  // ---------- câmera ----------
  const passos = T.passos;
  function balanco(t) { // pulo da corrida a partir da lista de passos (os mesmos do som)
    let i = -1; for (let k = 0; k < passos.length; k++) if (passos[k] <= t) i = k; else break;
    if (i < 0 || i >= passos.length - 1 || passos[i + 1] - passos[i] > 0.6) { const ok = i >= 0 && t - passos[i] < 0.4; return ok ? { y: -0.03 * Math.exp(-(t - passos[i]) * 8), x: 0, fase: 0, corre: 0 } : { y: 0, x: 0, fase: 0, corre: 0 }; }
    const k = (t - passos[i]) / (passos[i + 1] - passos[i]);
    return { y: -0.09 * Math.cos(k * Math.PI) ** 2 + 0.035, x: 0.05 * (i % 2 ? 1 : -1) * Math.sin(k * Math.PI), fase: (i + k) * Math.PI, corre: 1 };
  }
  // cada trecho: posição (função), alvo (função), fov
  const zCorre1 = (t) => -0.2 - 4.98 * clamp(t - 13.2, 0, 20.2);
  const zCorre2 = zCorre1;
  const zVolta = (t) => lerp(-109.9, -99.6, smooth(33.9, 35.7, t));
  const zMetro = (t) => lerp(-101.4, -126.4, clamp((t - 38.6) / 6.4, 0, 1));
  const astPosNow = (t) => posAsteroide(t).p;
  function cam(t) {
    let p, a, fov = 62;
    if (t < 9.0) { // olhando o asteroide, depois a Lia
      p = V(0.07 * Math.sin(t * 0.9), 1.62 + 0.03 * Math.sin(t * 1.7), 0.05 * Math.sin(t * 0.6));
      const ceuA = astPosNow(t).clone().sub(p).normalize().multiplyScalar(30).add(p), rua = V(0.3, 2.5, -40);
      a = ceuA.clone().lerp(rua, inOutExpo(clamp((t - 5.4) / 0.45)));
      fov = lerp(52, 62, smooth(0, 5.4, t));
      a.x += 1.2 * Math.sin(t * 0.7) * (t < 5.4); 
    } else if (t < 13.2) { // chicote para o horizonte
      p = V(0.1, 1.62, -0.2);
      const rua = V(0.3, 2.5, -40), hor = V(4, 40, -800);
      a = rua.clone().lerp(hor, inOutExpo(clamp((t - 9.0) / 0.3)));
      fov = lerp(60, 44, smooth(9.4, 12.2, t)) + 18 * smooth(12.3, 13.2, t);
      a.lerp(V(0.4, 1.3, -12), smooth(12.4, 13.2, t));
    } else if (t < 33.4) { // corrida contínua pela avenida até o metrô
      const z = zCorre1(t); p = V(0.15 + 0.35 * Math.sin(t * 0.55), 1.62, z);
      a = V(0.4, 1.3, z - 12);
      // olhadas para os lados (prédios em chamas, carros)
      const e1 = smooth(16.6, 17.1, t) * (1 - smooth(17.9, 18.4, t)), d1 = smooth(22.6, 23.0, t) * (1 - smooth(23.7, 24.1, t)), e2 = smooth(30.2, 30.6, t) * (1 - smooth(31.1, 31.5, t));
      a.lerp(V(-16, 9, z - 10), e1); a.lerp(V(15, 5, z - 9), d1); a.lerp(V(-12, 4, z - 6), e2 * 0.8);
      a.lerp(V(0.6, 2.0, -126), smooth(25.5, 27.5, t) * (1 - e2 * 0.8));
      const olha = inOutExpo(clamp((t - 20.3) / 0.22)) * (1 - inOutExpo(clamp((t - 21.7) / 0.3)));
      a.lerp(V(-11, 12, -52), olha);
      p.y -= 0.6 * smooth(20.55, 20.8, t) * (1 - smooth(21.4, 21.8, t));
      p.x = lerp(p.x, 0.2, smooth(31.5, 33.4, t));
    } else if (t < 38.6) { // tropeça e cai no asfalto
      const cai = expoOut(clamp((t - 33.45) / 0.35)), sobe = smooth(37.6, 38.5, t);
      const zc = zCorre2(33.4) - 1.0 * clamp((t - 33.4) / 0.35);
      p = V(0.2, lerp(1.62, 0.32, cai * (1 - sobe)), zc);
      const chao = V(0.1, 0, zc - 1.2), frente = V(0.6, 2.0, -126);
      const olhaChao = cai * (1 - smooth(34.4, 35.2, t));
      a = frente.clone().lerp(chao, olhaChao);
      fov = 60;
    } else if (t < 46.0) { // corrida para dentro
      const z = zMetro(t); p = V(lerp(0.2, 0.4, clamp((t - 38.6) / 6)), 1.62, z);
      a = V(0.2, 1.5, -134);
      const passa = smooth(44.3, 44.8, t) * (1 - smooth(45.2, 45.8, t)); p.y -= 0.75 * passa;
      const desce = smooth(45.0, 46.0, t); p.y = lerp(p.y, -1.2, desce); p.z = lerp(p.z, -134.5, desce); p.x = lerp(p.x, 0.45, desce); a.y = lerp(a.y, -3.5, desce * 0.8); a.z = lerp(a.z, -141, desce);
    } else { // dentro da escada, olhando a porta
      p = V(0.45 + 0.06 * Math.sin(t * 0.8), -1.2 + 0.025 * Math.sin(t * 2.2) - 0.28 * smooth(54.6, 56.4, t), -134.5 + 0.08 * Math.sin(t * 0.5));
      const vira = inOutExpo(clamp((t - 46.0) / 0.45));
      a = V(0.2, -3.5, -141).lerp(V(0.1, 1.2, ZM), vira);
      const olhaLia = smooth(50.0, 50.35, t) * (1 - smooth(51.9, 52.15, t));
      a.lerp(V(0.3, -2.1, -135.3), olhaLia * 0.0);
      fov = lerp(58, 50, smooth(46.6, 52.4, t)) + 6 * smooth(54.6, 56.4, t);
      a.x += 1.4 * Math.sin(t * 0.45) * smooth(55, 57, t); a.y += 0.4 * Math.sin(t * 0.33) * smooth(55, 57, t);
    }
    return { p, a, fov };
  }
  const tremor = (t) => {
    let s = 0;
    s += 0.25 * Math.exp(-Math.max(0, t - 11.1) * 2.2) * (t > 11.1);
    s += 1.0 * Math.exp(-Math.max(0, t - 20.35) * 2.5) * (t > 20.35);
    s += 2.4 * Math.exp(-Math.max(0, t - 53.0) * 1.4) * (t > 53.0);
    s += 1.2 * Math.exp(-Math.max(0, t - 33.78) * 5) * (t > 33.78);
    s += 0.5 * Math.exp(-Math.max(0, t - 57.6) * 2) * (t > 57.6);
    s += 0.12 * smooth(30, 52, t) + 0.3 * smooth(50.5, 52.4, t);
    return s;
  };
  function poseCamera(t) {
    const c = cam(t), b = t >= 13 && t < 46 && !(t > 33.4 && t < 38.6) ? balanco(t) : { y: 0, x: 0 };
    const s = tremor(t), mao = 0.032; // câmera na mão: sempre um pouco viva
    const off = V(b.x + ruido(t, 0.7) * mao + ruido(t + 9, 18) * 0.025 * s, b.y + ruido(t + 3, 0.6) * mao + ruido(t + 5, 17) * 0.025 * s, 0);
    const dir = c.a.clone().sub(c.p).normalize();
    const dir2 = dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.5) * 0.03 + ruido(t + 21, 2.2) * 0.008 + ruido(t + 11, 15) * 0.012 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.45) * 0.022 + ruido(t + 23, 2.0) * 0.006 + ruido(t + 13, 14) * 0.01 * s);
    return { p: c.p.clone().add(off), dir: dir2, fov: c.fov, roll: (t > 33.5 && t < 38.6 ? 0.35 * expoOut(clamp((t - 33.5) / 0.3)) * (1 - smooth(37.6, 38.4, t)) : 0) + ruido(t + 7, 0.4) * 0.035 + ruido(t + 17, 12) * 0.02 * s + (b.x || 0) * 0.6 + 0.05 * Math.sin(t * 0.7) * smooth(55, 57, t) };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(Math.sin(cm.roll), Math.cos(cm.roll), 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(62, 1080 / 1920, 0.05, 5000);

  // ---------- pós: brilho + passe final (borrão de movimento, aberração, vinheta, grão, cor) ----------
  const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(1080, 1920);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(540, 960), 0.5, 0.6, 0.9); composer.addPass(bloom);
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0 }, uVin: { value: 1.0 }, uSat: { value: 1.0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur; uniform float uT,uAb,uVin,uSat; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=vUv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w; float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,uSat);
        c=pow(c,vec3(1.04)); c=mix(c,c*vec3(1.05,.98,.92),.5);
        vec2 q=vUv-.5; q.x*=0.62; float v=smoothstep(.75,.18,length(q)); c*=mix(1.,v,.38*uVin);
        c+=(h(vUv*vec2(1080.,1920.)+fract(uT*7.))-.5)*.05;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);

  // ---------- HTML ----------
  const el = (id) => document.getElementById(id);
  const ePreto = el("preto"), eBranco = el("branco"), eCart = el("cartao"), eLeg = el("legenda");
  const CORES = { LIA: "#ffd23a", RAFA: "#ffffff", DUARTE: "#8ee06a", RADIO: "#8fd0ff" };
  const NOMES = { LIA: "LIA", RAFA: "VOCÊ", DUARTE: "SARGENTO DUARTE", RADIO: "RÁDIO" };
  let legAtual = -1, cartAtual = -1;
  const falaEm = (t, quem) => { for (const f of T.falas) if (f.quem === quem && t >= f.ini && t < f.ini + f.dur) { const i = Math.floor((t - f.ini) * 30); return f.boca[Math.min(i, f.boca.length - 1)] || 0; } return 0; };
  const falando = (t, quem, folga = 0.3) => T.falas.some((f) => f.quem === quem && t >= f.ini - folga && t < f.ini + f.dur + folga);

  // ---------- quadro ----------
  function quadro(t) {
    t = clamp(t, 0, DUR);
    // asteroide
    const A = posAsteroide(t); asteroide.position.copy(A.p); asteroide.scale.setScalar(A.r); astMesh.rotation.set(t * 0.05, t * 0.08, 0);
    astMat.emissiveIntensity = 1.6 + 1.0 * smooth(40, 52, t); astBrilho.material.opacity = 0.95 + 0.05 * Math.sin(t * 9);
    caudaMat.uniforms.uT.value = t; ceuMat.uniforms.uT.value = t; ceuMat.uniforms.uAst.value.copy(A.p).normalize();
    const branco = smooth(46.5, 52.5, t) * 0.85; ceuMat.uniforms.uBranco.value = branco;
    sol.intensity = 3.2 + 6 * branco; sol.position.copy(A.p);
    // meteoros
    for (const m of meteoros) { const k = (t - m.t0) / m.dur; m.m.visible = k > 0 && k < 1; if (!m.m.visible) continue;
      const pos = m.a.clone().addScaledVector(m.v, k * m.dur); m.m.position.copy(pos); m.m.quaternion.setFromUnitVectors(V(0, 1, 0), m.v.clone().normalize().negate());
      m.m.scale.set(m.w, m.len, m.w); m.m.material.opacity = Math.sin(k * Math.PI); m.b.material.opacity = m.m.material.opacity; }
    for (const I of IMPACTOS) { const k = (t - (I.t - 1.1)) / 1.1; I.m.visible = k > 0 && k < 1; if (!I.m.visible) continue;
      const d = I.alvo.clone().sub(I.de), pos = I.de.clone().addScaledVector(d, k); I.m.position.copy(pos).addScaledVector(d.clone().normalize(), -20); I.m.quaternion.setFromUnitVectors(V(0, 1, 0), d.clone().normalize().negate());
      const L = Math.min(60, d.length() * k * 0.5); I.m.scale.set(1.6, L, 1.6); I.b.scale.set(10 / 1.6, 10 / L, 1); }
    // explosão distante (luz em 10,5 s)
    { const E = exp.longe, k = t - 10.5, on = k > 0;
      E.domo.visible = E.anel.visible = E.clarao.visible = on;
      const fl = on ? Math.exp(-k * 3.5) : 0; ceuMat.uniforms.uFlash.value = fl;
      if (on) { const r = 230 * expoOut(clamp(k / 3.5)); E.domo.scale.set(r, r * 0.8, r); E.domo.material.color.setRGB(1, 0.55 + 0.3 * fl, 0.25 * fl + 0.12).multiplyScalar(0.55 + 0.6 * fl);
        E.anel.scale.setScalar(1000 * expoOut(clamp(k / 4))); E.anel.material.opacity = 0.6 * (1 - clamp(k / 4));
        E.clarao.scale.setScalar(420 * (0.3 + fl)); E.clarao.material.opacity = fl; }
      E.coluna.forEach((s, i) => { s.visible = on && k > 0.4; if (!s.visible) return; const u = clamp((k - 0.4) / 8); s.position.set(E.P.x + (i - 4) * 12 * u, 40 + i * 45 * u * 1.6 + 60 * u, E.P.z); s.scale.setScalar(120 + 160 * u + i * 10); s.material.opacity = 0.75 * clamp((k - 0.4) * 2); });
      hemi.intensity = 3.4 + fl * 2.5; }
    // explosão perto (20,3 s)
    { const E = exp.perto, k = t - 20.3, on = k > 0;
      E.bolas.forEach((s) => { s.visible = on && k < 3.5; if (!s.visible) return; const u = expoOut(clamp(k / 0.6)); s.position.copy(E.P).addScaledVector(s.userData.o, u).add(V(0, k * 1.5, 0)); s.scale.setScalar(s.userData.s * (0.3 + u)); s.material.opacity = clamp(1 - (k - 0.4) / 2.6); });
      E.fum.forEach((s) => { s.visible = on; if (!on) return; const u = clamp(k / 6); s.position.copy(E.P).addScaledVector(s.userData.o, 0.3 + u).add(V(0, k * 2.2, 0)); s.scale.setScalar(s.userData.s * (0.4 + u * 1.2)); s.material.opacity = 0.85 * clamp(k * 2); });
      E.detritos.forEach((m) => { m.visible = on; if (!on) return; const d = m.userData, kk = Math.min(k, 6); let y = E.P.y + d.v.y * kk - 4.9 * kk * kk; let kk2 = kk; if (y < 0.15) { const tc = (d.v.y + Math.sqrt(d.v.y ** 2 + 19.6 * (E.P.y - 0.15))) / 9.8; kk2 = tc; y = 0.15; }
        m.position.set(E.P.x + 2 + d.v.x * kk2 * 0.9, y, E.P.z + d.v.z * kk2 * 0.5); m.rotation.set(d.w.x * kk2, d.w.y * kk2, d.w.z * kk2); });
      flashLuz.position.copy(E.P).add(V(4, 0, 0)); flashLuz.intensity = on ? 9000 * Math.exp(-k * 2.2) : 0;
      alvo.material.emissiveIntensity = on ? 0.4 + 2 * Math.exp(-k) : 0.4; }
    // fogo e fumaça dos prédios
    fogos.forEach((s, i) => { const f = 1 + 0.18 * Math.sin(t * 13 + s.userData.f * 7) + 0.1 * Math.sin(t * 29 + i); s.scale.set(s.userData.base * 0.6 * f, s.userData.base * f, 1); });
    fumacaSpr.forEach((s) => { const d = s.userData, u = ((t * 0.04 + d.k * 0.25) % 1); s.position.set(d.x + u * 30, d.y + 4 + u * 70, d.z - u * 10); s.scale.setScalar(d.s * (0.6 + u * 1.6)); s.material.opacity = 0.8 * Math.sin(u * Math.PI); });
    piscas.forEach((p) => { p.l.material.opacity = Math.sin((t + p.f) * Math.PI * 1.6) > 0 ? 0.9 : 0.05; });
    giroflex.forEach((s, i) => { s.material.opacity = 0.35 + 0.65 * Math.max(0, Math.sin(t * 7 + i * Math.PI)); });
    // porta e luz de emergência
    porta.scale.y = 3.2 - alturaPorta(t) + 0.001; { const hp = Math.max(alturaPorta(t), 0.02); fresta.scale.y = hp; fresta.material.opacity = t > 45.5 ? 0.25 + 0.75 * smooth(47, 52.3, t) : 0; feixe.scale.set(1, 0.3 + hp, 1); feixeMat.uniforms.uI.value = t > 45.5 ? (0.12 + 0.6 * smooth(48, 52.4, t)) * (t < 52.7 ? 1 : 0) : 0; } portaTex.repeat.y = porta.scale.y / 3.2; porta.position.y = 3.2;
    const piscaE = t < 53 ? 0.85 + 0.15 * Math.sin(t * 3) : t < 54.3 ? (Math.sin(t * 47) > 0.2 ? 1 : 0.1) * (1 - smooth(53.9, 54.4, t)) : t < 55.2 ? 0 : (Math.sin(t * 23) + Math.sin(t * 7.3) > -1.2 ? 0.5 : 0.12) * smooth(55.2, 55.5, t);
    luzEmerg.intensity = 22 * piscaE; luzEmerg2.intensity = 10 * piscaE; preench.intensity = t > 46 ? (t > 54.3 && t < 55.4 ? 0.15 : 0.8) : 1.3; lampada.material.opacity = piscaE;
    // câmera
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    fogoLuz.forEach((l, i) => { l.position.copy(camera.position).add(l.userData.o); l.position.y = l.userData.o.y; l.intensity = t < 46 ? 320 * (0.85 + 0.15 * Math.sin(t * 11 + i * 3)) : 0; });
    aplicaCamera(poseCamera(Math.max(0, t - 1 / 60)), camAnt);
    // borrão de movimento: para onde o centro do quadro anterior foi
    const pAnt = camAnt.position.clone().add(camAnt.getWorldDirection(V(0, 0, 0)).multiplyScalar(10)).project(camera);
    final.uniforms.uBlur.value.set(clamp(-pAnt.x * 0.5, -0.12, 0.12), clamp(-pAnt.y * 0.5, -0.12, 0.12));
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.004 + 0.012 * clamp(tremor(t) * 0.5);
    final.uniforms.uVin.value = t > 46 ? 1.1 : 1.0;
    // partículas presas à câmera
    const cp = camera.position;
    for (let i = 0; i < NC; i++) { const bx = cinzaBase[i * 3], by = cinzaBase[i * 3 + 1], bz = cinzaBase[i * 3 + 2];
      const S = 24; let x = bx * S + t * 0.6, y = by * 14 - t * (0.4 + bx * 0.3), z = bz * S + t * 0.3;
      x = ((x - cp.x + S * 10) % S) - S / 2 + cp.x; y = ((y - cp.y + 140) % 14) - 7 + cp.y; z = ((z - cp.z + S * 10) % S) - S / 2 + cp.z;
      x += Math.sin(t * 1.3 + i) * 0.15; cinzaPos[i * 3] = x; cinzaPos[i * 3 + 1] = y; cinzaPos[i * 3 + 2] = z; }
    cinzaGeo.attributes.position.needsUpdate = true; cinza.visible = t < 46.2 || t > 53.1;
    for (let i = 0; i < NB; i++) { const bx = cinzaBase[i * 3 + 1], by = cinzaBase[i * 3 + 2], bz = cinzaBase[i * 3];
      const S = 30; let x = bx * S + Math.sin(t * 0.8 + i) * 0.5, y = by * 20 + t * (0.8 + bz), z = bz * S - t * 0.4;
      brasaPos[i * 3] = ((x - cp.x + S * 10) % S) - S / 2 + cp.x; brasaPos[i * 3 + 1] = ((y + 200) % 20) - 2; brasaPos[i * 3 + 2] = ((z - cp.z + S * 10) % S) - S / 2 + cp.z; }
    brasaGeo.attributes.position.needsUpdate = true; brasas.visible = t < 46.2;
    // Lia
    { const L = lia, bocaL = falaEm(t, "LIA"); let p = {}, pos, rot = 0;
      if (t < 9.2) { const ent = smooth(4.6, 5.3, t); pos = V(lerp(1.8, 0.35, ent), 0, -1.75); rot = lerp(-0.9, 0.1, ent);
        const ap = smooth(6.4, 6.8, t) * (1 - smooth(8.2, 8.7, t));
        p = { bdX: -1.2 * ap - 0.1, bdZ: -0.3 - 0.5 * ap, bdC: -0.1, beX: -0.3, beC: -0.9, cy: 0.05 * Math.sin(t * 2), cx: -0.05, tx: 0.05, desce: 0 };
        if (t < 5.3) Object.assign(p, corrida(t * 9, 0.6)); }
      else if (t < 13) { pos = V(1.5, 0, -0.9); rot = Math.PI; p = { cx: -0.3, beX: -0.2, bdX: -0.2, beC: -0.6, bdC: -0.6 }; }
      else if (t < 28.0) { const b = balanco(t); const z = zCorre1(t) - 3.4; pos = V(0.75, 0, z); rot = Math.PI; p = corrida(b.fase + 0.6, 1);
        if (falando(t, "LIA", 0.15)) p.cy = Math.PI * 0.8 * smooth(0, 0.3, Math.min(t - 14.4, t - 23.8)) ; if (t > 23.7 && t < 26.9) p.cy = Math.PI * 0.75; if (t > 14.4 && t < 16.6) p.cy = Math.PI * 0.75;
        const ag = smooth(20.45, 20.7, t) * (1 - smooth(21.5, 21.9, t)); if (ag > 0) { p.desce = -0.35 * ag; p.tx = 0.25 + 0.6 * ag; p.beX = lerp(p.beX, -2.6, ag); p.bdX = lerp(p.bdX, -2.6, ag); p.beC = lerp(-1.3, -2.0, ag); p.bdC = p.beC; } }
      else if (t < 40.0) { pos = V(-0.7, 0, -97.2); rot = Math.PI + 0.25; // caída no chão, apoiada num braço
        const levanta = smooth(39.4, 40.0, t);
        p = { desce: lerp(-0.66, 0, levanta), tx: lerp(-0.45, 0.1, levanta), peX: lerp(-1.4, 0, levanta), pdX: lerp(-1.1, 0, levanta), peJ: lerp(0.3, 0.1, levanta), pdJ: lerp(1.2, 0.1, levanta),
          beX: lerp(0.5, -0.3, levanta), beZ: 0.5, beC: -0.2, bdX: lerp(-1.3, -1.6, levanta), bdZ: -0.1, bdC: -0.1, cx: -0.1, cy: 0.1 * Math.sin(t * 3) };
        if (t > 38.6) { p.bdX = lerp(-1.3, -1.75, smooth(38.6, 39.2, t)); } }
      else if (t < 46.2) { const z = zMetro(t) - 1.0; pos = V(-0.85, 0, Math.min(z, -97)); rot = Math.PI; p = corrida(balanco(t).fase + 2, 1);
        const passa = smooth(44.2, 44.7, t) * (1 - smooth(45.1, 45.6, t)); p.desce = -0.4 * passa; p.tx = 0.25 + 0.7 * passa;
        if (t > 45.0) { const k = smooth(45.0, 46.2, t); pos.z = lerp(-126.4, -134.3, k); pos.y = lerp(0, -2.06, k); } }
      else { pos = V(-0.75, -2.06, -134.3); rot = Math.PI / 2 - 0.2; const olha = smooth(50.0, 50.4, t) * (1 - smooth(52.0, 52.3, t));
        p = { desce: -0.5, tx: 0.45, peX: -1.6, pdX: -1.4, peJ: 2.0, pdJ: 2.1, beX: -0.45, beC: -1.9, bdX: -0.4, bdC: -1.95, cy: lerp(-0.6, 0.1, olha), cx: lerp(-0.35, 0, olha) };
        if (t > 52.9) { p.beX = -2.7; p.bdX = -2.7; p.beC = -2.2; p.bdC = -2.2; p.tx = 0.9; p.cx = 0.5; } }
      p.boca = bocaL; L.raiz.visible = false; L.raiz.position.copy(pos); L.raiz.rotation.y = rot; pose(L, p);
      if (L.q.rabo) L.q.rabo.rotation.x = 0.6 + 0.3 * Math.sin(t * 9); }
    // Duarte
    { const D = duarte, b = falaEm(t, "DUARTE"); D.raiz.visible = t > 27.5 && t < 45.6;
      const acena = Math.sin(t * 7);
      D.raiz.position.set(1.7, 0, -125.4); D.raiz.rotation.y = -0.25;
      pose(D, { bdX: -2.3 + 0.25 * acena, bdZ: -0.5 + 0.35 * acena, bdC: -0.4, beX: -0.6, beZ: 0.5 + 0.4 * Math.max(0, acena), beC: -1.2, cy: 0.1 * Math.sin(t * 1.5), cx: -0.1, boca: b }); }
    // braços do POV
    bE.g.visible = bD.g.visible = celular.visible = false;
    if (t < 6.4) { // segura o celular filmando o céu, depois abaixa quando a Lia chega
      const ab = smooth(5.0, 5.9, t); const m = V(0.12, lerp(-0.2, -0.7, ab), -0.5); bD.set(V(0.36, -0.7, 0.15), m); celular.position.copy(m).add(V(-0.02, 0.09, -0.04)); celular.rotation.set(0.15 - ab * 0.6, 0.1, 0.05); celular.visible = true; }
    if (t >= 13 && t < 46) { const b = balanco(t); if (b.corre) { const s = Math.sin(b.fase);
        bD.set(V(0.34, -0.62, 0.1), V(0.2, -0.42 + 0.08 * s, -0.28 - 0.12 * s)); bE.set(V(-0.34, -0.62, 0.1), V(-0.2, -0.42 - 0.08 * s, -0.28 + 0.12 * s)); } }
    if (t >= 33.6 && t < 38.4) { const ap = expoOut(clamp((t - 33.6) / 0.2)) * (1 - smooth(37.7, 38.3, t)); const resp = 0.01 * Math.sin(t * 7);
      bD.set(V(0.34, -0.62, 0.1), V(0.2, lerp(-0.6, -0.3, ap) + resp, lerp(-0.2, -0.45, ap))); bE.set(V(-0.34, -0.62, 0.1), V(-0.22, lerp(-0.6, -0.3, ap) + resp, lerp(-0.2, -0.5, ap))); }
    if (t >= 47.0 && t < 52.3) { const ap = smooth(47.0, 47.6, t) * (1 - smooth(51.9, 52.3, t)); const tr = 0.006 * Math.sin(t * 31);
      bD.set(V(0.34, -0.62, 0.1), V(0.12, -0.32 + tr, -0.42)); bE.set(V(-0.34, -0.62, 0.1), V(-0.1, -0.34 - tr, -0.44)); bD.g.visible = bE.g.visible = ap > 0.5; }
    if (false) { const est = smooth(36.0, 37.0, t), ag = smooth(38.6, 39.4, t), puxa = smooth(39.6, 40.3, t);
      const m = V(lerp(-0.12, -0.16, ag), lerp(-0.45, -0.28, ag) + 0.12 * puxa, lerp(-0.3, -0.62, ag) + 0.25 * puxa); bE.set(V(-0.32, -0.62, 0.1), V(lerp(-0.2, m.x, est), lerp(-0.6, m.y, est), lerp(-0.2, m.z, est))); bE.mao.rotation.set(-0.3, 0, 0.6); }
    // HTML: preto, branco, cartões, legenda
    let preto = 0;
    
    for (const [a, b] of T.cartoes) if (t >= a && t < b) preto = 1;
    preto = Math.max(preto, smooth(T.preto, 61.95, t), 0.85 * smooth(54.1, 54.4, t) * (1 - smooth(55.2, 55.8, t)));
    ePreto.style.opacity = preto;
    eBranco.style.opacity = t >= 52.4 && t < 53.0 ? (t < 52.5 ? smooth(52.4, 52.5, t) : 1 - smooth(52.8, 53.0, t) * 0.0) : 0;
    let ci = -1; T.cartoes.forEach(([a, b], i) => { if (t >= a && t < b) ci = i; });
    if (ci !== cartAtual) { cartAtual = ci; if (ci >= 0) { const [, , l1, l2] = T.cartoes[ci]; eCart.querySelector(".l1").textContent = l1; eCart.querySelector(".l2").innerHTML = ci === 3 ? `<span class="selo">${l2}</span>` : l2; } }
    if (ci >= 0) { const [a, b] = T.cartoes[ci]; const k = (t - a) / (b - a); const fade = ci === 3 ? smooth(a, a + 0.6, t) : smooth(a, a + 0.12, t) * (1 - smooth(b - 0.15, b, t));
      eCart.style.opacity = fade; eCart.style.transform = `scale(${lerp(1.12, 1.0, expoOut(k * 1.5))})`; eCart.style.letterSpacing = "0px";
      if (ci === 3) { const sub = eCart.querySelector(".l2"); sub.style.opacity = smooth(56.5, 57.0, t); } }
    else eCart.style.opacity = 0;
    let li = -1; T.falas.forEach((f, i) => { if (t >= f.ini && t < f.ini + f.dur + 0.25) li = i; });
    if (t >= 52.4 && t < 53.0) li = -1;
    if (li !== legAtual) { legAtual = li; if (li >= 0) { const f = T.falas[li]; const n = eLeg.querySelector(".nome"); n.textContent = NOMES[f.quem]; n.style.background = CORES[f.quem]; eLeg.querySelector(".fala").textContent = f.texto; eLeg.querySelector(".fala").style.color = CORES[f.quem]; } }
    eLeg.style.opacity = 0;
    // render
    composer.render();
  }
  return { quadro };
}
