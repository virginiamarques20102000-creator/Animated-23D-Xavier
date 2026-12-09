// Tornado — POV cômico, 60 s, 1080x1920. three.js puro; o tempo vem de tempo.json (mesmo arquivo do som).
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
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.7;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(new THREE.Color("#8d9488"), 40, 420);
  const camera = new THREE.PerspectiveCamera(64, 1080 / 1920, 0.03, 3000);
  scene.add(camera);
  const hemi = new THREE.HemisphereLight("#e4eadc", "#6e6a58", 3.0); scene.add(hemi);
  const sol = new THREE.DirectionalLight("#fff4e0", 1.6); sol.position.set(60, 160, 80); scene.add(sol);
  const preench = new THREE.PointLight("#fff0dc", 0.5, 4, 1.6); camera.add(preench); preench.position.set(0.3, 0.5, 0.4);
  const aditivo = (cor, mapa = texBrilho, op = 1) => new THREE.SpriteMaterial({ map: mapa, color: cor, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op, fog: false });

  // ---------- tornado: caminho ----------
  const posTornado = (t) => {
    if (t < 33) return V(lerp(-70, -22, t / 33), 0, lerp(-330, -95, (t / 33) ** 1.3));
    if (t < 53) return V(lerp(-22, 2, smooth(33, 46, t)), 0, lerp(-95, -30, smooth(33, 44, t)));
    return V(lerp(2, 160, smooth(53, 60, t)), 0, lerp(-30, -160, smooth(53, 60, t)));
  };
  const forca = (t) => clamp(0.25 + 0.75 * smooth(2, 30, t)) * (1 - smooth(52.6, 54.2, t));

  // ---------- céu de tempestade (gira em volta do tornado), abre no fim ----------
  const ceuMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: { value: 0 }, uCalma: { value: 0 }, uTor: { value: V(0, 0, -1) } },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT,uCalma; uniform vec3 uTor; varying vec3 vD;
      float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*nz(p);p*=2.03;a*=.5;}return s;}
      void main(){ vec3 d=normalize(vD); float e=clamp(d.y,0.,1.);
        vec2 uv=d.xz/(d.y+.2); vec2 c0=uTor.xz/(.2+.25); vec2 r=uv-c0; float ang=atan(r.y,r.x), rad=length(r);
        float giro=uT*(0.35/(0.4+rad)); vec2 q=vec2(cos(ang+giro),sin(ang+giro))*rad+c0;
        float cl=fbm(q*1.1+vec2(uT*.02,0.));
        vec3 tempest=mix(vec3(0.62,0.68,0.60),vec3(0.30,0.34,0.32),smoothstep(.3,.75,cl));
        tempest=mix(vec3(0.72,0.76,0.66),tempest,smoothstep(0.0,.18,e));
        vec3 limpo=mix(vec3(0.85,0.90,0.95),vec3(0.42,0.62,0.90),smoothstep(0.,.6,e)); limpo=mix(limpo,vec3(1.),smoothstep(.55,.75,cl)*.6*smoothstep(.05,.3,e));
        vec3 c=mix(tempest,limpo,uCalma);
        if(d.y<0.) c=mix(vec3(0.55,0.58,0.5),vec3(0.6,0.7,0.6),uCalma);
        gl_FragColor=vec4(c,1.); }`,
  });
  scene.add(Object.assign(new THREE.Mesh(new THREE.SphereGeometry(2000, 48, 24), ceuMat), { renderOrder: -10 }));

  // ---------- funil do tornado ----------
  const funilMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uA: { value: 1 } },
    vertexShader: `varying vec2 vU; varying vec3 vN; void main(){ vU=uv; vN=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT,uA; varying vec2 vU; varying vec3 vN;
      float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){ float s=nz(vec2(vU.x*18.+uT*6.+vU.y*14.,vU.y*10.))*.6+nz(vec2(vU.x*40.+uT*9.,vU.y*30.))*.4;
        float borda=pow(abs(vN.z),0.6);
        vec3 c=mix(vec3(0.42,0.44,0.40),vec3(0.66,0.66,0.60),s);
        float a=(0.65+0.35*s)*mix(0.55,1.,borda)*smoothstep(0.,.08,vU.y)*uA;
        gl_FragColor=vec4(c,a); }` });
  const funil = new THREE.Group(); scene.add(funil);
  { const g = new THREE.CylinderGeometry(42, 5, 150, 48, 12, true); g.translate(0, 75, 0); funil.add(new THREE.Mesh(g, funilMat));
    const g2 = new THREE.CylinderGeometry(30, 3, 140, 40, 10, true); g2.translate(0, 70, 0); funil.add(new THREE.Mesh(g2, funilMat)); }
  const poeiraBase = []; for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texFumaca, color: "#8a8270", transparent: true, depthWrite: false, opacity: 0.8 })); s.userData = { a: i / 14 * 6.28, r: 10 + (i % 3) * 8, h: 4 + (i % 4) * 5, s: 30 + (i % 5) * 8 }; scene.add(s); poeiraBase.push(s); }

  // ---------- bairro ----------
  const R = rng(21);
  const grama = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), new THREE.MeshLambertMaterial({ map: canvasTex(256, 256, (g, w) => { const Rr = rng(4); g.fillStyle = "#6e9a4a"; g.fillRect(0, 0, w, w); for (let i = 0; i < 4000; i++) { const v = Rr(); g.fillStyle = v < 0.5 ? "#5f8a3e" : "#82ad58"; g.fillRect(Rr() * w, Rr() * w, 2, 3); } }) }));
  grama.material.map.wrapS = grama.material.map.wrapT = THREE.RepeatWrapping; grama.material.map.repeat.set(200, 200);
  grama.rotation.x = -Math.PI / 2; scene.add(grama);
  const ruaM = new THREE.Mesh(new THREE.PlaneGeometry(900, 9), new THREE.MeshLambertMaterial({ map: canvasTex(512, 64, (g, w, h) => { g.fillStyle = "#4e4e50"; g.fillRect(0, 0, w, h); g.fillStyle = "#e8e0b0"; for (let x = 0; x < w; x += 64) g.fillRect(x, h / 2 - 2, 34, 4); }) }));
  ruaM.material.map.wrapS = THREE.RepeatWrapping; ruaM.material.map.repeat.set(60, 1); ruaM.rotation.x = -Math.PI / 2; ruaM.position.set(0, 0.01, -13); scene.add(ruaM);
  const caixa = (w, h, d, x, y, z, cor, pai = scene) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), cor.isMaterial ? cor : new THREE.MeshLambertMaterial({ color: cor })); b.position.set(x, y, z); pai.add(b); return b; };
  function telhado(w, d, alt, cor) { const s = new THREE.Shape(); s.moveTo(-w / 2 - 0.4, 0); s.lineTo(w / 2 + 0.4, 0); s.lineTo(0, alt); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, { depth: d + 0.8, bevelEnabled: false }); g.translate(0, 0, -(d + 0.8) / 2); return new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: cor })); }
  const CORES_CASA = ["#f2d7a8", "#a8d0e6", "#f0b8b0", "#c8e0b0", "#e8e0f0", "#ffe08a", "#d8c0a0"];
  function casa(x, z, w, d, rot, cor, telhaCor) { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
    caixa(w, 3, d, 0, 1.5, 0, cor, g); const tl = telhado(w, d, 1.8, telhaCor); tl.position.y = 3; g.add(tl);
    caixa(1.0, 2.1, 0.1, 0, 1.05, d / 2 + 0.03, "#7a4a2a", g); for (const s of [-1, 1]) caixa(1.2, 1.0, 0.1, s * w * 0.28, 1.7, d / 2 + 0.03, "#bcd6e6", g); return g; }
  // casas do outro lado da rua
  for (let i = -6; i <= 6; i++) { const x = i * 14 + (R() - 0.5) * 3; if (Math.abs(x) < 2) continue; casa(x, -24 - R() * 3, 9 + R() * 3, 8, 0, CORES_CASA[(R() * 7) | 0], ["#a04030", "#5a5a6a", "#7a4a2a"][(R() * 3) | 0]); }
  for (let i = -5; i <= 5; i++) { const x = i * 16; if (x > -10 && x < 26) continue; casa(x, 4, 10, 8, Math.PI, CORES_CASA[(R() * 7) | 0], "#8a3a2a"); }
  // árvores (balançam com o vento)
  const arvores = [];
  function arvore(x, z, s) { const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.15 * s, 0.22 * s, 2.4 * s, 8), new THREE.MeshLambertMaterial({ color: "#6a4a30" })); tr.position.y = 1.2 * s; g.add(tr);
    const copa = new THREE.Group(); copa.position.y = 2.2 * s; g.add(copa);
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry((0.9 + R() * 0.5) * s, 1), new THREE.MeshLambertMaterial({ color: ["#4f8a3a", "#5e9a44", "#467d34"][k % 3] })); b.position.set((R() - 0.5) * 1.4 * s, (0.6 + R()) * s, (R() - 0.5) * 1.4 * s); copa.add(b); }
    arvores.push({ g, f: R() * 6 }); }
  for (let i = 0; i < 26; i++) { const x = (R() - 0.5) * 160, z = -17 - R() * 3 - (R() < 0.5 ? 0 : 14); if (Math.abs(x) < 3) continue; arvore(x, z, 0.9 + R() * 0.6); }
  arvore(-8, -4, 1.3); arvore(24, -3, 1.1); arvore(-14, 2, 1.2);
  // cerquinha branca
  for (let x = -9; x <= 26; x += 0.5) caixa(0.08, 0.8, 0.06, x, 0.4, -8.2, "#f4f2ea");
  caixa(36, 0.06, 0.06, 8.5, 0.65, -8.2, "#f4f2ea");

  // ---------- a casa dele (porta em z=0, corredor até o banheiro) ----------
  const casaCor = new THREE.MeshLambertMaterial({ color: "#f6e6c4" }), dentroCor = new THREE.MeshLambertMaterial({ color: "#efe4d0" });
  caixa(5.6, 3, 0.25, -3.3, 1.5, 0, casaCor); caixa(5.6, 3, 0.25, 3.3, 1.5, 0, casaCor); caixa(1.0, 0.8, 0.25, 0, 2.6, 0, casaCor); // fachada com o vão da porta
  caixa(0.25, 3, 9, -6.0, 1.5, 4.5, casaCor); caixa(0.25, 3, 9, 6.0, 1.5, 4.5, casaCor); caixa(12.2, 3, 0.25, 0, 1.5, 9.0, casaCor);
  for (const s of [-1, 1]) { const j = caixa(1.6, 1.2, 0.08, s * 3.2, 1.7, -0.15, "#bcd8ea"); caixa(1.8, 0.1, 0.12, s * 3.2, 1.05, -0.18, "#ffffff"); }
  // corredor e banheiro (paredes internas)
  caixa(0.15, 2.8, 6.0, -0.75, 1.4, 3.0, dentroCor); caixa(0.15, 2.8, 6.0, 0.75, 1.4, 3.0, dentroCor);
  const azulejo = new THREE.MeshLambertMaterial({ map: canvasTex(128, 128, (g, w) => { g.fillStyle = "#cfe6ea"; g.fillRect(0, 0, w, w); g.strokeStyle = "#a8c4c8"; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, w); g.stroke(); g.beginPath(); g.moveTo(0, i * 32); g.lineTo(w, i * 32); g.stroke(); } }) });
  azulejo.map.wrapS = azulejo.map.wrapT = THREE.RepeatWrapping; azulejo.map.repeat.set(3, 3);
  caixa(0.15, 2.8, 2.8, -1.35, 1.4, 7.5, azulejo); caixa(0.15, 2.8, 2.8, 1.35, 1.4, 7.5, azulejo); caixa(2.8, 2.8, 0.15, 0, 1.4, 8.85, azulejo);
  caixa(0.95, 2.8, 0.15, -0.88, 1.4, 6.05, azulejo); caixa(0.95, 2.8, 0.15, 0.88, 1.4, 6.05, azulejo); caixa(0.8, 0.7, 0.15, 0, 2.45, 6.05, azulejo);
  const pisoB = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 2.8), new THREE.MeshLambertMaterial({ map: canvasTex(128, 128, (g, w) => { for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { g.fillStyle = (i + j) % 2 ? "#f4f4f0" : "#3a4a5a"; g.fillRect(i * w / 6, j * w / 6, w / 6, w / 6); } }) }));
  pisoB.rotation.x = -Math.PI / 2; pisoB.position.set(0, 0.012, 7.45); scene.add(pisoB);
  const pisoC = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 6), new THREE.MeshLambertMaterial({ color: "#b0784a" })); pisoC.rotation.x = -Math.PI / 2; pisoC.position.set(0, 0.012, 3); scene.add(pisoC);
  // pia, espelho, papel higiênico, quadro no corredor
  caixa(0.7, 0.15, 0.45, 1.0, 0.85, 7.2, "#ffffff"); caixa(0.15, 0.7, 0.3, 1.05, 0.45, 7.2, "#e8e8e8");
  caixa(0.04, 0.7, 0.55, 1.26, 1.65, 7.2, new THREE.MeshLambertMaterial({ color: "#d8eef4", emissive: "#3a4a50" }));
  { const rolo = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.11, 14), new THREE.MeshLambertMaterial({ color: "#fff" })); rolo.rotation.z = Math.PI / 2; rolo.position.set(-1.2, 0.75, 7.6); scene.add(rolo); }
  const quadroP = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.4), new THREE.MeshBasicMaterial({ map: canvasTex(200, 160, (g, w, h) => { g.fillStyle = "#8a5a2a"; g.fillRect(0, 0, w, h); g.fillStyle = "#bfe4ff"; g.fillRect(12, 12, w - 24, h - 24); g.fillStyle = "#ffd24a"; g.beginPath(); g.arc(150, 50, 18, 0, 7); g.fill(); g.fillStyle = "#4a8a3a"; g.fillRect(12, 100, w - 24, h - 112); g.fillStyle = "#222"; g.font = "800 20px Montserrat"; g.fillText("LAR DOCE LAR", 24, 90); }) }));
  quadroP.rotation.y = Math.PI / 2; quadroP.position.set(-0.66, 1.6, 3.2); scene.add(quadroP);
  // vaso sanitário
  { const g = new THREE.Group(); g.position.set(0, 0, 8.25); scene.add(g); const b = new THREE.MeshLambertMaterial({ color: "#ffffff" });
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.17, 0.42, 16), b); base.position.y = 0.21; g.add(base);
    const ass = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.04, 8, 20), b); ass.rotation.x = Math.PI / 2; ass.position.set(0, 0.44, -0.05); g.add(ass);
    const cx = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.4, 0.18), b); cx.position.set(0, 0.62, 0.42); g.add(cx); }
  // porta do banheiro (dobradiça em x=-0.4)
  const portaB = new THREE.Group(); portaB.position.set(-0.4, 0, 6.05); scene.add(portaB);
  caixa(0.8, 2.1, 0.05, 0.4, 1.05, 0, "#8a5a36", portaB); caixa(0.05, 0.05, 0.1, 0.72, 1.0, -0.04, "#d8c060", portaB);
  // teto e telhado (são arrancados em 41,6 s)
  const teto = new THREE.Group(); scene.add(teto);
  { caixa(12.2, 0.2, 9.2, 0, 3.0, 4.5, dentroCor, teto); const tl = telhado(12.2, 9.2, 2.2, "#b04a32"); tl.rotation.y = Math.PI / 2; tl.scale.set(0.75, 1, 1.3); tl.position.set(0, 3.1, 4.5); teto.add(tl); }
  const lampadaB = new THREE.PointLight("#fff2d8", 0, 6, 1.4); lampadaB.position.set(0, 2.6, 7.4); scene.add(lampadaB);
  const lampVis = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), new THREE.MeshBasicMaterial({ color: "#fff6dc" })); lampVis.position.set(0, 2.85, 7.4); teto.add(lampVis);
  // varanda, varal da vizinha
  caixa(4, 0.15, 2.2, 0, 0.075, -1.1, "#b8a080");
  for (const x of [6.5, 10.5]) caixa(0.08, 2.1, 0.08, x, 1.05, -5.5, "#8a8a8a");
  caixa(4.0, 0.015, 0.015, 8.5, 2.0, -5.5, "#ddd");
  const texCalcinha = (cor, bolinha) => canvasTex(128, 96, (g, w, h) => { g.fillStyle = cor; g.beginPath(); g.moveTo(4, 6); g.lineTo(w - 4, 6); g.quadraticCurveTo(w - 30, 60, w / 2 + 12, h - 4); g.lineTo(w / 2 - 12, h - 4); g.quadraticCurveTo(30, 60, 4, 6); g.fill(); g.strokeStyle = "#222"; g.lineWidth = 3; g.stroke(); if (bolinha) { g.fillStyle = "#fff"; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(20 + (i % 5) * 22, 20 + Math.floor(i / 5) * 22, 4, 0, 7); g.fill(); } } });
  const calcinhas = ["#ff6aa8", "#ffe24a", "#6ac8ff", "#ff4a3a", "#ffffff", "#a86aff"].map((c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.6), new THREE.MeshLambertMaterial({ map: texCalcinha(c, i % 2 === 0), transparent: true, side: THREE.DoubleSide, alphaTest: 0.5 })); scene.add(m); return { m, x0: 6.8 + i * 0.65, f: i * 1.37 }; });
  // casa da vizinha (à direita), janela virada para ele
  { const rosa = new THREE.MeshLambertMaterial({ color: "#f0c0c8" });
    caixa(8, 3.2, 10, 16.6, 1.6, -1, rosa); const tl = telhado(10, 9, 2, "#6a6a7a"); tl.rotation.y = Math.PI / 2; tl.position.set(16, 3.2, -1); scene.add(tl);
    caixa(0.12, 1.2, 10, 11.5, 0.6, -1, rosa); caixa(0.12, 0.6, 10, 11.5, 2.9, -1, rosa); caixa(0.12, 1.4, 3.3, 11.5, 1.9, 2.35, rosa); caixa(0.12, 1.4, 4.9, 11.5, 1.9, -4.95, rosa);
    caixa(1.1, 3.2, 0.12, 12.05, 1.6, 4.0, rosa); caixa(1.1, 3.2, 0.12, 12.05, 1.6, -6.0, rosa);
    caixa(0.05, 3.2, 10, 12.55, 1.6, -1, "#6a4a52");
    caixa(0.16, 0.1, 2.0, 11.45, 2.6, -1.6, "#ffffff"); caixa(0.2, 0.1, 2.0, 11.43, 1.2, -1.6, "#ffffff"); caixa(0.14, 1.5, 0.08, 11.45, 1.9, -0.6, "#ffffff"); caixa(0.14, 1.5, 0.08, 11.45, 1.9, -2.6, "#ffffff");
    const cort = new THREE.MeshLambertMaterial({ color: "#ffe08a" }); caixa(0.04, 1.3, 0.35, 11.58, 1.95, -0.8, cort); caixa(0.04, 1.3, 0.35, 11.58, 1.95, -2.4, cort);
    const luzN = new THREE.PointLight("#ffe6c0", 3, 4, 1.5); luzN.position.set(12.2, 2.3, -1.6); scene.add(luzN); }

  // ---------- bonecos (personagens novos) ----------
  const grad = new THREE.DataTexture(new Uint8Array([95, 95, 95, 255, 180, 180, 180, 255, 255, 255, 255, 255]), 3, 1); grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
  const toon = (c) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad });
  const contorno = new THREE.MeshBasicMaterial({ color: "#0d0907", side: THREE.BackSide });
  function peca(geo, mat, pai, pos) { const m = new THREE.Mesh(geo, mat); if (pos) m.position.copy(pos); const o = new THREE.Mesh(geo, contorno); o.scale.setScalar(1.07); m.add(o); pai.add(m); return m; }
  const texOlho = canvasTex(128, 128, (g) => { g.fillStyle = "#fff"; g.beginPath(); g.arc(64, 64, 60, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = "#111"; g.stroke(); g.fillStyle = "#2a1a10"; g.beginPath(); g.arc(64, 70, 24, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(56, 60, 7, 0, 7); g.fill(); });
  const texBoca = canvasTex(128, 64, (g) => { g.fillStyle = "#5a1414"; g.beginPath(); g.ellipse(64, 32, 58, 28, 0, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = "#1a0606"; g.stroke(); g.fillStyle = "#f0ece4"; g.fillRect(30, 6, 68, 8); });
  // Dona Neide: roupão rosa, bobes no cabelo, óculos
  const neide = new THREE.Group(); scene.add(neide); const nq = {};
  { const P = toon("#e9b896"), Ro = toon("#ff8fb8"), H = toon("#cfcfd4");
    nq.tronco = new THREE.Group(); nq.tronco.position.y = 0.95; neide.add(nq.tronco);
    peca(new THREE.CapsuleGeometry(0.2, 0.36, 4, 12), Ro, nq.tronco, V(0, 0.25, 0));
    peca(new THREE.CylinderGeometry(0.2, 0.28, 0.55, 14), Ro, nq.tronco, V(0, -0.2, 0));
    nq.cab = new THREE.Group(); nq.cab.position.y = 0.68; nq.tronco.add(nq.cab);
    const c = peca(new THREE.SphereGeometry(0.17, 20, 16), P, nq.cab, V(0, 0.12, 0)); c.scale.set(0.95, 1.05, 0.95);
    const cab = peca(new THREE.SphereGeometry(0.18, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), H, nq.cab, V(0, 0.14, -0.01)); cab.rotation.x = -0.3;
    for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.09, 8), toon(["#4ac0ff", "#ffd23a", "#ff5a8a"][i % 3])); const a = (i / 6) * Math.PI * 1.6 - 0.3; b.position.set(Math.sin(a) * 0.15, 0.27 + 0.03 * Math.cos(a * 2), -Math.cos(a) * 0.12 - 0.02); b.rotation.z = Math.PI / 2; nq.cab.add(b); }
    const olhoM = new THREE.MeshBasicMaterial({ map: texOlho, transparent: true });
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.CircleGeometry(0.042, 20), olhoM); o.position.set(s * 0.062, 0.15, 0.16); nq.cab.add(o);
      const ar = new THREE.Mesh(new THREE.TorusGeometry(0.052, 0.008, 6, 20), new THREE.MeshBasicMaterial({ color: "#7a3a1a" })); ar.position.set(s * 0.062, 0.15, 0.168); nq.cab.add(ar); }
    nq.boca = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.04), new THREE.MeshBasicMaterial({ map: texBoca, transparent: true })); nq.boca.position.set(0, 0.05, 0.168); nq.cab.add(nq.boca);
    nq.bracos = []; for (const s of [-1, 1]) { const omb = new THREE.Group(); omb.position.set(s * 0.25, 0.45, 0); nq.tronco.add(omb); peca(new THREE.CapsuleGeometry(0.06, 0.28, 4, 8), Ro, omb, V(0, -0.18, 0)); const cot = new THREE.Group(); cot.position.y = -0.36; omb.add(cot); peca(new THREE.CapsuleGeometry(0.05, 0.2, 4, 8), P, cot, V(0, -0.13, 0)); nq.bracos.push({ omb, cot }); }
    nq.pernas = []; for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * 0.1, 0.45, 0); neide.add(p); peca(new THREE.CapsuleGeometry(0.06, 0.35, 4, 8), P, p, V(0, -0.22, 0)); peca(new THREE.BoxGeometry(0.11, 0.07, 0.2), toon("#ff8fb8"), p, V(0, -0.45, 0.05)); nq.pernas.push(p); }
    // agulhas de tricô e novelo
    nq.tricô = new THREE.Group(); nq.bracos[0].cot.add(nq.tricô); nq.tricô.position.y = -0.28;
    for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.3, 6), new THREE.MeshBasicMaterial({ color: "#c0c0c0" })); a.rotation.z = s * 0.6 + Math.PI / 2; nq.tricô.add(a); }
    const nov = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), toon("#ff4a4a")); nov.position.set(0, -0.06, 0.05); nq.tricô.add(nov); }
  // cadeira de balanço da Dona Neide
  const cadeira = new THREE.Group(); scene.add(cadeira);
  { const m = new THREE.MeshLambertMaterial({ color: "#8a5a30" });
    caixa(0.6, 0.06, 0.55, 0, 0.45, 0, m, cadeira); caixa(0.6, 0.75, 0.06, 0, 0.85, -0.26, m, cadeira);
    for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.025, 6, 20, 1.6), m); b.rotation.set(0, Math.PI / 2, Math.PI + 0.75); b.position.set(s * 0.27, 0.62, 0.0); cadeira.add(b); caixa(0.04, 0.4, 0.04, s * 0.27, 0.25, 0.2, m, cadeira); caixa(0.04, 0.4, 0.04, s * 0.27, 0.25, -0.22, m, cadeira); } }
  // a vaca
  const vaca = new THREE.Group(); scene.add(vaca); const vq = {};
  { const texV = canvasTex(256, 128, (g, w, h) => { g.fillStyle = "#f6f4ee"; g.fillRect(0, 0, w, h); const Rr = rng(8); g.fillStyle = "#1e1c1a"; for (let i = 0; i < 9; i++) { g.beginPath(); g.ellipse(Rr() * w, Rr() * h, 14 + Rr() * 26, 10 + Rr() * 18, Rr() * 3, 0, 7); g.fill(); } });
    const Mv = new THREE.MeshToonMaterial({ map: texV, gradientMap: grad }), Rosa = toon("#f2a0a8"), Pr = toon("#2a2624");
    const corpo = peca(new THREE.CapsuleGeometry(0.42, 0.9, 6, 14), Mv, vaca, V(0, 1.05, 0)); corpo.rotation.z = Math.PI / 2;
    vq.cab = new THREE.Group(); vq.cab.position.set(0.95, 1.35, 0); vaca.add(vq.cab);
    peca(new THREE.BoxGeometry(0.42, 0.38, 0.36), Mv, vq.cab); peca(new THREE.BoxGeometry(0.2, 0.24, 0.34), Rosa, vq.cab, V(0.24, -0.08, 0));
    for (const s of [-1, 1]) { const ch = peca(new THREE.ConeGeometry(0.035, 0.16, 6), toon("#f0e6c8"), vq.cab, V(-0.05, 0.24, s * 0.14)); ch.rotation.x = s * 0.5; const or = peca(new THREE.BoxGeometry(0.06, 0.08, 0.16), Mv, vq.cab, V(-0.08, 0.12, s * 0.24)); or.rotation.x = s * 0.6; }
    const olhoM = new THREE.MeshBasicMaterial({ map: texOlho, transparent: true });
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.CircleGeometry(0.055, 16), olhoM); o.position.set(0.1, 0.07, s * 0.185); o.rotation.y = s > 0 ? 0 : Math.PI; o.rotation.y += s * 0.0; vq.cab.add(o); const o2 = o.clone(); o2.position.set(0.215, 0.07, s * 0.09); o2.rotation.y = Math.PI / 2; vq.cab.add(o2); }
    vq.pernas = []; for (const [x, z] of [[0.5, 0.22], [0.5, -0.22], [-0.5, 0.22], [-0.5, -0.22]]) { const g = new THREE.Group(); g.position.set(x, 0.75, z); vaca.add(g); peca(new THREE.CapsuleGeometry(0.08, 0.5, 4, 8), Mv, g, V(0, -0.3, 0)); peca(new THREE.CylinderGeometry(0.09, 0.09, 0.08, 8), Pr, g, V(0, -0.62, 0)); vq.pernas.push(g); }
    peca(new THREE.SphereGeometry(0.13, 10, 8), Rosa, vaca, V(-0.25, 0.62, 0));
    vq.rabo = peca(new THREE.CapsuleGeometry(0.025, 0.5, 3, 6), Mv, vaca, V(-0.95, 1.0, 0)); vq.rabo.rotation.z = -0.5; }
  // destroços que voam (tábuas, lixeira, cadeira de plástico, folhas, placa)
  const destrocos = [];
  { const Rd = rng(31); const tipos = [() => new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.08, 0.22), new THREE.MeshLambertMaterial({ color: "#a07040" })), () => new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 0.5), new THREE.MeshLambertMaterial({ color: "#b8b0a0" })), () => new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.04, 0.6), new THREE.MeshLambertMaterial({ color: "#a04030" })), () => new THREE.Mesh(new THREE.TetrahedronGeometry(0.25), new THREE.MeshLambertMaterial({ color: "#4a8a3a" }))];
    for (let i = 0; i < 70; i++) { const m = tipos[i % 4](); scene.add(m); destrocos.push({ m, a: Rd() * 6.28, r: 6 + Rd() * 26, h: 2 + Rd() * 24, w: 0.6 + Rd() * 0.9, sp: V(Rd() * 4, Rd() * 4, Rd() * 4), perto: i < 24 }); } }
  const lixeira = new THREE.Group(); scene.add(lixeira); { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.26, 0.8, 14), new THREE.MeshLambertMaterial({ color: "#3a8a4a" })); lixeira.add(l); const tp = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.06, 14), new THREE.MeshLambertMaterial({ color: "#2a6a3a" })); tp.position.y = 0.45; lixeira.add(tp); }
  const cadPlast = new THREE.Group(); scene.add(cadPlast); { const m = new THREE.MeshLambertMaterial({ color: "#ffffff" }); caixa(0.5, 0.05, 0.5, 0, 0.45, 0, m, cadPlast); caixa(0.5, 0.5, 0.05, 0, 0.72, -0.24, m, cadPlast); for (const [x, z] of [[-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22], [0.22, 0.22]]) caixa(0.04, 0.45, 0.04, x, 0.22, z, m, cadPlast); }
  // poeira e folhinhas no ar (presas à câmera)
  const NP = 1400, pGeo = new THREE.BufferGeometry(), pBase = new Float32Array(NP * 3), pPos = new Float32Array(NP * 3);
  for (let i = 0; i < NP * 3; i++) pBase[i] = R();
  pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
  const particulas = new THREE.Points(pGeo, new THREE.PointsMaterial({ map: texBrilho, color: "#c8c0a8", size: 0.035, transparent: true, opacity: 0.75, depthWrite: false })); particulas.frustumCulled = false; scene.add(particulas);

  // ---------- mãos do POV, caneca e celular ----------
  const mPele = toon("#c48e6c"), mManga = toon("#2f5d9a");
  function bracoPOV() { const g = new THREE.Group(); camera.add(g);
    const ante = peca(new THREE.CapsuleGeometry(0.03, 1, 4, 10), mManga, g); const mao = peca(new THREE.SphereGeometry(0.027, 12, 10), mPele, g); mao.scale.set(1.1, 0.8, 1.5);
    const dedos = peca(new THREE.CapsuleGeometry(0.02, 0.05, 3, 6), mPele, mao, V(0, 0, -0.06)); dedos.rotation.x = Math.PI / 2;
    return { g, ante, mao, set(ombro, m) { const d = m.clone().sub(ombro), L = d.length(); this.ante.position.copy(ombro).add(m).multiplyScalar(0.5); this.ante.scale.set(1, (L - 0.06) / 1.09, 1); this.ante.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); this.mao.position.copy(m); this.g.visible = true; } };
  }
  const bE = bracoPOV(), bD = bracoPOV();
  const caneca = new THREE.Group(); camera.add(caneca);
  { peca(new THREE.CylinderGeometry(0.03, 0.027, 0.065, 16), toon("#d8d2c8"), caneca); const a = new THREE.Mesh(new THREE.TorusGeometry(0.017, 0.005, 6, 12), toon("#ffffff")); a.position.x = 0.035; caneca.add(a);
    const cafe = new THREE.Mesh(new THREE.CircleGeometry(0.027, 16), new THREE.MeshBasicMaterial({ color: "#3a2010" })); cafe.rotation.x = -Math.PI / 2; cafe.position.y = 0.028; caneca.add(cafe);
    const letra = new THREE.Mesh(new THREE.PlaneGeometry(0.04, 0.025), new THREE.MeshBasicMaterial({ map: canvasTex(128, 80, (g, w, h) => { g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.fillStyle = "#d02a2a"; g.font = "800 30px Montserrat"; g.textAlign = "center"; g.fillText("Nº 1", w / 2, 34); g.font = "800 20px Montserrat"; g.fillText("CORAJOSO", w / 2, 66); }) })); letra.position.set(0, 0, 0.031); caneca.add(letra); }
  const canecaMundo = new THREE.Group(); scene.add(canecaMundo); { const c = caneca.clone(true); canecaMundo.add(c); }
  const cacos = []; for (let i = 0; i < 10; i++) { const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.025 + (i % 3) * 0.01), toon("#ffffff")); scene.add(m); const r = rng(i + 3); m.userData = { v: V((r() - 0.5) * 2.4, 0.8 + r() * 1.4, (r() - 0.5) * 2.4) }; cacos.push(m); }
  const celular = new THREE.Group(); camera.add(celular);
  { const c = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.15, 0.01), new THREE.MeshLambertMaterial({ color: "#151515" })); celular.add(c);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.138), new THREE.MeshBasicMaterial({ map: canvasTex(264, 552, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#1a3a2a"); q.addColorStop(1, "#0a1a12"); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.textAlign = "center"; g.font = "800 30px Montserrat"; g.fillText("DEFESA CIVIL", w / 2, 120); g.font = "800 64px Montserrat"; g.fillText("199", w / 2, 200); g.font = "800 26px Montserrat"; g.fillStyle = "#9fe0b0"; g.fillText("chamada em andamento", w / 2, 250); g.fillStyle = "#e23a3a"; g.beginPath(); g.arc(w / 2, h - 90, 42, 0, 7); g.fill(); g.fillStyle = "#fff"; g.fillRect(w / 2 - 22, h - 96, 44, 12); for (let i = 0; i < 6; i++) { g.fillStyle = "#2a5a3a"; g.beginPath(); g.arc(60 + (i % 3) * 72, 330 + Math.floor(i / 3) * 72, 26, 0, 7); g.fill(); } }) }));
    tela.position.z = 0.0056; celular.add(tela); }

  // ---------- câmera: posição + direção por ângulos (guinadas grandes de até 150°) ----------
  const dirDe = (yaw, pitch) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
  const D = Math.PI / 180;
  // [tempo, yaw°, pitch°, curva]  curva: 0 = suave, 1 = chicote
  const KEYS = [[0, -14, 12, 0], [3.4, -10, 10, 0], [4.45, -16, 5, 1], [7.4, -14, 4, 0], [7.9, -10, 6, 0], [8.65, 92, 4, 1], [11.3, 88, 6, 0], [11.65, 62, 30, 1],
    [14.6, -18, 42, 0], [15.05, -80, 18, 1], [18.9, 0, 6, 1], [23.4, 2, 4, 0], [23.75, 44, 12, 1], [24.9, 6, 6, 1], [27.2, 2, 6, 0], [27.8, -4, 48, 0], [29.6, -2, 50, 0], [30.3, 0, 6, 0],
    [33.85, 4, 4, 0], [34.2, 180, 0, 1], [36.15, 180, -2, 0], [36.55, 336, -6, 1], [39.5, 344, -4, 0], [41.6, 340, -2, 0], [42.0, 372, 68, 1], [44.6, 340, 60, 0], [45.4, 352, 30, 0], [46.0, 290, 38, 1],
    [50.6, 445, 34, 0], [51.4, 420, 52, 0], [52.9, 380, 45, 0], [53.4, 360, 2, 1], [55.3, 360, 0, 0], [55.45, 362, 62, 1], [56.0, 360, -28, 1], [56.6, 360, -10, 0], [60, 360, -6, 0]];
  function angulos(t) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const [t0, y0, p0] = KEYS[i], [t1, y1, p1, c] = KEYS[i + 1]; const u = clamp((t - t0) / (t1 - t0));
    const k = c ? inOutExpo(clamp((t - t0) / Math.min(0.32, t1 - t0))) : u * u * (3 - 2 * u);
    return { yaw: lerp(y0, y1, k) * D, pitch: lerp(p0, p1, k) * D };
  }
  const trajVaca = (t) => { const k = clamp((t - 15.0) / 3.9); return V(lerp(-34, 30, k), 6 + 6 * Math.sin(k * Math.PI), lerp(-15, -11, k)); };
  const trajNeide = (t) => { const k = clamp((t - 46.0) / 4.6); return V(lerp(-18, 18, k), 7.5 + 1.5 * Math.sin(k * Math.PI), lerp(1.5, -1.0, k)); };
  function cam(t) {
    let p = V(0.5, 1.62, -1.25), fov = 64;
    p.z += 0.3 * expoOut(clamp((t - 5.25) / 0.4)) * (t > 5.25) * (1 - smooth(33.9, 34.3, t));
    if (t >= 33.9) { // corre para dentro: varanda → porta → corredor → banheiro
      const k = smooth(34.15, 36.05, t);
      const pts = [V(0.5, 1.62, -0.95), V(0.0, 1.62, 0.4), V(0.0, 1.62, 4.8), V(0.0, 1.62, 7.5)];
      const s = k * 3, j = Math.min(2, Math.floor(s)); p = pts[j].clone().lerp(pts[j + 1], s - j);
      const senta = smooth(36.6, 37.0, t); p.y = lerp(p.y, 1.12, senta); p.z = lerp(p.z, 7.95, senta);
    }
    let { yaw, pitch } = angulos(t);
    let dir = dirDe(yaw, pitch);
    // segue a vaca e a Dona Neide voando
    const seg = (alvo, k) => { if (k <= 0) return; const d2 = alvo.clone().sub(p).normalize(); dir.lerp(d2, k).normalize(); };
    seg(trajVaca(t).add(V(0, 1, 0)), smooth(15.2, 15.6, t) * (1 - smooth(18.4, 18.8, t)));
    seg(trajNeide(t).add(V(0, 1, 0)), smooth(46.3, 46.8, t) * (1 - smooth(50.2, 50.6, t)));
    seg(posVacaCai(t).add(V(0, 1.2, 0)), smooth(55.5, 55.7, t) * (1 - smooth(57.2, 58.5, t)) * 0.85);
    { const k = clamp(t - 11.9); seg(V(8.4 - 3 * k - 0.3 * k * k, 1.86 + 2.2 * k + 0.2 * k * k, -5.5 - 1.5 * k), smooth(11.9, 12.3, t) * (1 - smooth(14.3, 14.7, t)) * 0.9); }
    seg(V(11.4, 2.1, -1.6), smooth(8.8, 9.2, t) * (1 - smooth(11.2, 11.5, t)) * 0.7);
    fov = 64 + 6 * smooth(41.6, 42.2, t) * (1 - smooth(45, 46, t)) + 10 * smooth(36.4, 37.0, t) * (1 - smooth(41.4, 41.8, t)) + 8 * smooth(55.6, 56.2, t);
    return { p, dir, fov };
  }
  const posVacaCai = (t) => { const k = clamp((t - 55.4) / 0.6); return V(0.05, lerp(16, 0.0, k * k), 6.55); };
  const tremor = (t) => {
    let s = 0.35 * forca(t);
    s += 1.0 * Math.exp(-Math.max(0, t - 4.5) * 3) * (t > 4.5);
    s += 1.2 * Math.exp(-Math.max(0, t - 41.6) * 1.2) * (t > 41.6);
    s += 1.6 * Math.exp(-Math.max(0, t - 56.0) * 4) * (t > 56.0);
    s += 0.6 * Math.exp(-Math.max(0, t - 23.7) * 4) * (t > 23.7);
    s *= (t > 36.6 && t < 41.6) ? 0.6 : 1;
    return s;
  };
  function poseCamera(t) {
    const c = cam(t), s = tremor(t), mao = 0.03;
    let by = 0, bx = 0; for (const ps of T.passos) { const d = t - ps; if (d > 0 && d < 0.3) { by -= 0.06 * Math.exp(-d * 12); bx += 0.03 * Math.sin(ps * 9) * Math.exp(-d * 10); } }
    const off = V(bx + ruido(t, 0.7) * mao + ruido(t + 9, 16) * 0.03 * s, by + ruido(t + 3, 0.6) * mao + ruido(t + 5, 15) * 0.03 * s, 0);
    const dir = c.dir.clone().applyAxisAngle(V(0, 1, 0), ruido(t + 2, 0.5) * 0.03 + ruido(t + 11, 13) * 0.014 * s).applyAxisAngle(V(1, 0, 0), ruido(t + 4, 0.45) * 0.02 + ruido(t + 13, 12) * 0.012 * s);
    return { p: c.p.clone().add(off), dir, fov: c.fov, roll: ruido(t + 7, 0.4) * 0.04 + ruido(t + 17, 10) * 0.025 * s + bx * 0.8 };
  }
  function aplicaCamera(cm, cmr) { cmr.position.copy(cm.p); cmr.up.set(0, 1, 0); cmr.lookAt(cm.p.clone().add(cm.dir)); cmr.rotateZ(cm.roll); cmr.fov = cm.fov; cmr.updateProjectionMatrix(); cmr.updateMatrixWorld(); }
  const camAnt = new THREE.PerspectiveCamera(64, 1080 / 1920, 0.03, 3000);

  // ---------- pós ----------
  const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(1080, 1920);
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(540, 960), 0.3, 0.5, 0.92));
  const final = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uBlur: { value: new THREE.Vector2() }, uT: { value: 0 }, uAb: { value: 0 }, uVin: { value: 1.0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uBlur; uniform float uT,uAb,uVin; varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){ vec3 c=vec3(0.); float w=0.;
        for(int i=0;i<12;i++){ float k=float(i)/11.-.5; float wi=1.-abs(k); vec2 u=vUv+uBlur*k; vec2 dd=(u-.5)*uAb;
          c+=vec3(texture2D(tDiffuse,u+dd).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-dd).b)*wi; w+=wi; }
        c/=w;
        vec2 q=vUv-.5; q.x*=0.62; float v=smoothstep(.75,.18,length(q)); c*=mix(1.,v,.3*uVin);
        c+=(h(vUv*vec2(1080.,1920.)+fract(uT*7.))-.5)*.035;
        gl_FragColor=vec4(c,1.); }`,
  });
  composer.addPass(final);
  const ePreto = document.getElementById("preto");
  const falaEm = (t, quem) => { for (const f of T.falas) if (f.quem === quem && t >= f.ini && t < f.ini + f.dur) { const i = Math.floor((t - f.ini) * 30); return f.boca[Math.min(i, f.boca.length - 1)] || 0; } return 0; };

  // ---------- quadro ----------
  function quadro(t) {
    t = clamp(t, 0, DUR);
    const F = forca(t), calma = smooth(52.8, 55.5, t), tp = posTornado(t);
    ceuMat.uniforms.uT.value = t; ceuMat.uniforms.uCalma.value = calma; ceuMat.uniforms.uTor.value.copy(tp).setY(60).normalize();
    hemi.intensity = lerp(3.0, 2.7, calma) * (1 - 0.15 * smooth(30, 41, t) * (1 - calma)); sol.intensity = lerp(1.6, 1.5, calma);
    hemi.color.set("#e4eadc").lerp(new THREE.Color("#fffaf0"), calma);
    // funil
    funil.position.copy(tp); funil.rotation.y = t * 1.2; funilMat.uniforms.uT.value = t; funilMat.uniforms.uA.value = 1 - smooth(53, 57, t);
    funil.scale.set(1, 1, 1).multiplyScalar(0.8 + 0.2 * Math.sin(t * 0.7));
    poeiraBase.forEach((s, i) => { const d = s.userData, a = d.a + t * 1.4; s.position.set(tp.x + Math.cos(a) * d.r, d.h + 2 * Math.sin(t + i), tp.z + Math.sin(a) * d.r); s.scale.setScalar(d.s); s.material.opacity = 0.75 * (1 - smooth(53, 57, t)); });
    // árvores balançando
    arvores.forEach((a) => { a.g.rotation.z = (0.04 + 0.16 * F) * Math.sin(t * (1.5 + 2.5 * F) + a.f) + 0.12 * F; a.g.rotation.x = 0.05 * F * Math.sin(t * 2.3 + a.f); });
    // calcinhas: penduradas, depois voam embora
    calcinhas.forEach((c, i) => { const k = t - (11.6 + i * 0.12);
      if (k < 0) { c.m.position.set(c.x0, 1.86, -5.5); c.m.rotation.set(0.25 * Math.sin(t * 4 + c.f) * (0.4 + F), 0, 0.1 * Math.sin(t * 3 + c.f)); }
      else { c.m.position.set(c.x0 - 3 * k - 0.3 * k * k + Math.sin(k * 3 + c.f) * 1.2, 1.86 + 2.2 * k + 0.2 * k * k, -5.5 - 1.5 * k + Math.cos(k * 2.5 + c.f) * 1.2); c.m.rotation.set(k * 4 + c.f, k * 3, k * 5); }
      c.m.visible = k < 6; });
    // vaca voando (15–19) e caindo no banheiro (55,4)
    { const vis1 = t > 14.6 && t < 19.4, vis2 = t > 55.3;
      vaca.visible = vis1 || vis2;
      vaca.scale.setScalar(vis1 ? 1.4 : 0.6); if (vis1) { vaca.position.copy(trajVaca(t)); vaca.rotation.set(t * 1.3, t * 0.9, t * 2.1); vq.pernas.forEach((g, i) => g.rotation.z = 0.6 * Math.sin(t * 14 + i)); vq.rabo.rotation.z = -0.5 + Math.sin(t * 12); }
      if (vis2) { const k = clamp((t - 55.4) / 0.6); vaca.position.copy(posVacaCai(t)); vaca.rotation.set(0, -Math.PI / 2 + 0.35 + 0.2 * (1 - k), 0.3 * (1 - k)); const pousou = t > 56.0;
        const ach = pousou ? Math.exp(-(t - 56) * 8) : 0; vaca.scale.set(0.6 * (1 + 0.12 * ach), 0.6 * (1 - 0.2 * ach), 0.6 * (1 + 0.12 * ach));
        vq.pernas.forEach((g, i) => g.rotation.z = pousou ? 0 : 0.7 * Math.sin(t * 16 + i)); vq.cab.rotation.z = pousou ? 0.15 * Math.sin(t * 1.5) - 0.25 * smooth(56.3, 56.5, t) * (1 - smooth(57.1, 57.4, t)) : 0.4; vq.rabo.rotation.z = -0.5 + 0.4 * Math.sin(t * 3); } }
    // Dona Neide: na janela, depois voando na cadeira de balanço
    { const fala = falaEm(t, "NEIDE");
      if (t < 30) { neide.visible = t > 7.5; neide.position.set(11.85, 0.35, -1.6); neide.rotation.set(0, -Math.PI / 2, 0); cadeira.visible = false;
        nq.bracos[0].omb.rotation.set(-2.4 + 0.4 * Math.sin(t * 8), 0, 0.3); nq.bracos[1].omb.rotation.set(-0.3, 0, -0.2); nq.bracos[0].cot.rotation.x = -0.6; nq.tronco.rotation.x = 0.15; }
      else if (t > 45.6 && t < 51.2) { neide.visible = cadeira.visible = true; const p = trajNeide(t); cadeira.position.copy(p); cadeira.rotation.set(0.25 * Math.sin(t * 3), Math.PI / 2 + 0.3 * Math.sin(t * 1.3), 0.3 * Math.sin(t * 2.2));
        neide.position.copy(p).add(V(0, 0.05, 0)); neide.rotation.copy(cadeira.rotation); nq.tronco.rotation.x = -0.15;
        nq.bracos[0].omb.rotation.set(-0.9, 0, 0.3); nq.bracos[0].cot.rotation.x = -1.0 + 0.3 * Math.sin(t * 14); nq.bracos[1].omb.rotation.set(-0.9 + 0.2 * Math.sin(t * 14), 0, -0.3); nq.bracos[1].cot.rotation.x = -1.1;
        nq.pernas.forEach((g, i) => g.rotation.x = -1.4 + 0.15 * Math.sin(t * 9 + i)); }
      else { neide.visible = cadeira.visible = false; }
      nq.boca.scale.set(1, 0.2 + fala * 1.3, 1); nq.cab.rotation.set(0.05 * Math.sin(t * 2), 0.1 * Math.sin(t * 1.4), 0); }
    // destroços: giram em volta do tornado; os "perto" passam perto da casa (de 19 s) e acima do banheiro (de 41,6 s)
    destrocos.forEach((d, i) => { const a = d.a + t * d.w * (0.6 + F);
      let c, r = d.r, h = d.h;
      if (d.perto) { c = t > 41.4 ? V(0, 0, 7) : V(-4, 0, -12); r = 5 + (d.r % 10); h = t > 41.4 ? 5 + (d.h % 12) : 2 + (d.h % 8); }
      else c = tp;
      d.m.visible = d.perto ? (t > 19 && t < 53.2) : t < 54;
      d.m.position.set(c.x + Math.cos(a) * r, h + Math.sin(t * 1.3 + i) * 1.5, c.z + Math.sin(a) * r); d.m.rotation.set(t * d.sp.x, t * d.sp.y, t * d.sp.z); });
    // lixeira que passa voando (23,7) e cadeira de plástico (28)
    { const k = clamp((t - 23.2) / 1.6); lixeira.visible = k > 0 && k < 1; lixeira.position.set(lerp(18, -14, k), 1.4 + 3 * Math.sin(k * Math.PI), lerp(-6, -4, k)); lixeira.rotation.set(k * 9, k * 4, k * 7);
      const k2 = clamp((t - 27.6) / 2.2); cadPlast.visible = k2 > 0 && k2 < 1; cadPlast.position.set(lerp(-20, 22, k2), 5 + 4 * Math.sin(k2 * Math.PI), lerp(-14, -10, k2)); cadPlast.rotation.set(k2 * 6, k2 * 8, k2 * 3); }
    // teto arrancado
    { const k = clamp((t - 41.6) / 2.4); teto.visible = k < 1; teto.position.set(-3 * k * k, 14 * k * k + 0.3 * smooth(41.3, 41.6, t) * Math.sin(t * 40), -8 * k * k); teto.rotation.set(-1.2 * k, 0.8 * k, 0.6 * k); }
    portaB.rotation.y = -1.5 * (1 - smooth(36.45, 36.75, t));
    const dentro = t > 34.6 && t < 41.8;
    const pisca = t > 37 && t < 41.6 ? (Math.sin(t * 29) + Math.sin(t * 11.3) > -1.1 ? 1 : 0.2) : 1;
    lampadaB.intensity = t > 34 && t < 41.7 ? 6 * pisca : 0; lampVis.material.color.setScalar(pisca);
    hemi.intensity *= dentro ? 0.55 : 1;
    // câmera
    const cm = poseCamera(t); aplicaCamera(cm, camera);
    aplicaCamera(poseCamera(Math.max(0, t - 1 / 60)), camAnt);
    const pAnt = camAnt.position.clone().add(camAnt.getWorldDirection(V(0, 0, 0)).multiplyScalar(10)).project(camera);
    final.uniforms.uBlur.value.set(clamp(-pAnt.x * 0.5, -0.12, 0.12), clamp(-pAnt.y * 0.5, -0.12, 0.12));
    final.uniforms.uT.value = t; final.uniforms.uAb.value = 0.003 + 0.01 * clamp(tremor(t) * 0.5); final.uniforms.uVin.value = dentro ? 1.2 : 1.0;
    // poeira/folhas no vento
    const cp = camera.position, vel = 2 + 10 * F;
    for (let i = 0; i < NP; i++) { const S = 16; let x = pBase[i * 3] * S + t * vel, y = pBase[i * 3 + 1] * 8 + Math.sin(t * 2 + i) * 0.4, z = pBase[i * 3 + 2] * S + t * vel * 0.3;
      pPos[i * 3] = ((x - cp.x + S * 20) % S) - S / 2 + cp.x; pPos[i * 3 + 1] = ((y - cp.y + 80) % 8) - 4 + cp.y; pPos[i * 3 + 2] = ((z - cp.z + S * 20) % S) - S / 2 + cp.z; }
    pGeo.attributes.position.needsUpdate = true; particulas.material.opacity = 0.75 * (0.3 + 0.7 * F);
    // mãos
    bE.g.visible = bD.g.visible = caneca.visible = celular.visible = canecaMundo.visible = false;
    const OD = V(0.34, -0.62, 0.1), OE = V(-0.34, -0.62, 0.1);
    if (t < 5.25) { const gole = smooth(1.0, 1.5, t) * (1 - smooth(2.4, 2.9, t)); const m = V(lerp(0.16, 0.05, gole), lerp(-0.3, -0.1, gole), lerp(-0.36, -0.22, gole)); bD.set(OD, m); caneca.visible = true; caneca.position.copy(m).add(V(-0.02, 0.05, -0.02)); caneca.rotation.set(-0.7 * gole, 0, 0.15 + 0.2 * Math.sin(t * 6) * smooth(4.5, 4.8, t)); }
    if (t >= 5.25 && t < 7) { canecaMundo.visible = t < 5.62; const k = clamp((t - 5.25) / 0.37); canecaMundo.position.set(0.62, lerp(1.3, 0.12, k * k), -1.6 - 0.2 * k); canecaMundo.rotation.set(k * 5, 0, k * 3); }
    cacos.forEach((m) => { const k = t - 5.62; m.visible = k > 0 && t < 33.9; if (!m.visible) return; const kk = Math.min(k, 0.45); m.position.set(0.62 + m.userData.v.x * kk, Math.max(0.17, 0.12 + m.userData.v.y * kk - 4.9 * kk * kk), -1.8 + m.userData.v.z * kk); m.rotation.set(kk * 9, kk * 7, 0); });
    if (t >= 4.6 && t < 8.6) { const ab = smooth(5.6, 6.0, t) * (1 - smooth(8.1, 8.5, t)); if (ab > 0.01) { bE.set(OE, V(-0.16, lerp(-0.55, -0.2, ab), lerp(-0.3, -0.42, ab))); bD.set(OD, V(0.16, lerp(-0.55, -0.2, ab), lerp(-0.3, -0.42, ab))); } }
    if (t >= 11.7 && t < 14.6) { const ap = smooth(12.0, 12.4, t) * (1 - smooth(14.2, 14.6, t)); bD.set(OD, V(0.14, lerp(-0.5, -0.05, ap), lerp(-0.3, -0.5, ap))); }
    if (t >= 19.2 && t < 33.9) { const sob = smooth(19.25, 19.7, t) * (1 - smooth(33.4, 33.85, t)); const m = V(-0.1, lerp(-0.6, -0.17, sob), lerp(-0.3, -0.36, sob)); bE.set(OE, m); celular.visible = true; celular.position.copy(m).add(V(0.01, 0.075, -0.015)); celular.rotation.set(0.25, 0.12, 0.05 + 0.04 * Math.sin(t * 9) * F);
      const reza = smooth(27.6, 28.0, t) * (1 - smooth(29.6, 30.0, t)); if (reza > 0.01) bD.set(OD, V(0.05, lerp(-0.6, -0.15, reza), lerp(-0.3, -0.33, reza))); }
    if (t >= 34.15 && t < 36.1) { const s = Math.sin((t - 34.15) * 3.3 * Math.PI); bD.set(OD, V(0.2, -0.42 + 0.08 * s, -0.28 - 0.12 * s)); bE.set(OE, V(-0.2, -0.42 - 0.08 * s, -0.28 + 0.12 * s)); }
    if (t >= 36.3 && t < 36.85) { const em = smooth(36.35, 36.7, t); bD.set(OD, V(lerp(0.3, 0.12, em), -0.2, lerp(-0.3, -0.5, em))); }
    if (t >= 37.0 && t < 55.4) { const tr = 0.006 * Math.sin(t * 27) * (t < 53 ? 1 : 0.3); const up = smooth(41.8, 42.2, t) * (1 - smooth(44.6, 45.2, t)) + smooth(42.6, 43.0, t) * 0;
      bD.set(OD, V(0.15, -0.46 + tr + 0.25 * up, -0.34)); bE.set(OE, V(-0.15, -0.46 - tr + 0.25 * up, -0.34)); }
    if (t >= 55.4) { const sus = smooth(55.95, 56.15, t); bD.set(OD, V(0.15, lerp(-0.46, -0.15, sus), lerp(-0.34, -0.42, sus))); bE.set(OE, V(-0.15, lerp(-0.46, -0.15, sus), lerp(-0.34, -0.42, sus))); }
    ePreto.style.opacity = t >= T.preto ? 1 : 0;
    composer.render();
  }
  return { quadro };
}
